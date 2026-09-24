# Implementation Guide — CDSS Agentic AI (Sepsis-SAGE & CardioGuard)

This document explains **how the project is put together and why**, so a new reader can set up the environment, follow the code, understand the data, retrain models, run the agents, and interpret tests and evaluation. It is written for classmates, graders, and anyone reproducing the SAT5141 prototype.

This system is a **teaching prototype**. It does not diagnose, prescribe, or place orders. Escalation never auto-acts.

---

## How to read this document

| If you want to… | Start at |
|---|---|
| Install and run the project | [1. Environment](#1-environment) then [9. End-to-end runbook](#9-end-to-end-runbook) |
| Understand folder layout and control flow | [2. Code organization](#2-code-organization) |
| Understand patients, labels, and codes | [3. Datasets](#3-datasets) |
| Understand models and how they are called | [4. Implementation logic](#4-implementation-logic) |
| Understand the 8 agents and message order | [5. Agent development](#5-agent-development) |
| Retrain or change algorithms | [6. Training](#6-training) |
| Run pytest and know what each test proves | [7. Testing](#7-testing) |
| Read AUROC vs. agent metrics | [8. Evaluation](#8-evaluation) |

Related files:

- `README.md` — short start commands
- `SAT5141_Agentic_AI_CDS_Semester_Project.md` — week-by-week syllabus
- `SAT5141_Literature_Analysis_AgenticAI_Project.md` — assigned literature
- `config/config.yaml` — all tunables (thresholds, features, LLM provider)

---

## 1. Environment

### 1.1 What “environment” means here

The same Python package is meant to run in two places:

1. **VS Code / local venv** — `python -m src.main …` and the `scripts/` entry points.
2. **Google Colab** — the `notebooks/` series, which adds the repo root to `sys.path` and installs packages in the first cell.

Both paths read `config/config.yaml`. Clinical policy (risk cutoffs, required labs, max lab age) is **not** hard-coded in agents. Change the YAML; do not edit Python to try a different threshold.

### 1.2 Python version

**Use Python 3.9 or newer.**

On some macOS machines the command `python3` is still 3.7. That version cannot install current `pandas` / `scikit-learn` wheels and will fail. Check first:

```bash
python3 --version
python3.9 --version    # use this if python3 is 3.7
```

If `python3` is 3.7, create the venv with `python3.9` (or Conda/Miniforge 3.9+).

### 1.3 Local setup (VS Code)

```bash
cd cdss_agentic_ai_project-main
python3.9 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # optional; mock LLM needs no keys
```

What each file does:

| File | Role |
|---|---|
| `requirements.txt` | Core stack: pandas, scikit-learn, XGBoost, SHAP, LangChain/LangGraph, Gradio, pytest |
| `requirements-optional.txt` | PyTorch LSTM, Hugging Face local LLM, CrewAI package, FastAPI |
| `.env.example` | Template for `OPENAI_API_KEY`, `LLM_PROVIDER`, Ollama URL |
| `config/config.yaml` | Dataset sizes, model features, agent policy, LLM provider |
| `pyproject.toml` | Package metadata and pytest `pythonpath = ["."]` so `import src` works |

Optional extras (only if you need them):

```bash
pip install -r requirements-optional.txt
```

### 1.4 Google Colab setup

1. Open `notebooks/00_colab_setup.ipynb`.
2. The first cell detects Colab, clones the repo if `src/` is missing, and installs packages.
3. Continue in order: `01_data_exploration` → `02_model_training` → `03_agent_orchestration` → `04_evaluation_dashboard`.

Notebooks call `src.utils.bootstrap.ensure_repo_on_path()` so imports work whether the kernel’s working directory is the repo root or `notebooks/`.

### 1.5 LLM backends (no key required to run)

`config/config.yaml` → `llm.provider` (or env `LLM_PROVIDER`):

| Provider | When to use | What you need |
|---|---|---|
| `mock` (default) | CI, class demo, no internet key | Nothing. Restates structured agent JSON. |
| `openai` | Hosted chat (e.g. `gpt-4o-mini`) | `OPENAI_API_KEY` |
| `ollama` | Local Llama / similar | Ollama running at `http://localhost:11434` |
| `huggingface` | Local transformers (e.g. Phi-3) | `transformers` from optional extras |

If OpenAI is selected but the key is missing, the code **drops to mock** instead of crashing. Multi-turn clinician chat (`src/agents/conversation.py`) uses LangChain session memory when `langchain-openai` is installed; otherwise it keeps a Python list of turns.

### 1.6 Known environment issues

| Symptom | Cause | What the code does |
|---|---|---|
| `python3` cannot pip-install pandas | System Python is 3.7 | Use 3.9+ venv |
| Process abort (exit 134) during XGBoost fit | Some macOS OpenMP + numpy 2 wheels crash inside `libxgboost` | Probe in a subprocess; fall back to sklearn `GradientBoostingClassifier`. Or set `CDSS_SKIP_XGBOOST=1` |
| LangGraph import error | Package not installed or version drift | Same agent `.run()` methods run in **sequential** order |
| No PhysioNet access | Firewall / offline | Synthetic multi-hospital EHR is always generated |

---

## 2. Code organization

### 2.1 Directory map

```
cdss_agentic_ai_project-main/
├── config/config.yaml          # single source of truth for policy
├── src/
│   ├── main.py                 # CLI: download | train | infer | evaluate | chat | dashboard
│   ├── agents/                 # 8 agents + LangGraph / Crew wrappers + chat
│   ├── models/                 # train, LR/RF/XGB/MLP, LSTM, PCE, SHAP
│   ├── data/                   # UCI, MIMIC-IV demo, synthetic EHR, preprocess
│   ├── llm/                    # OpenAI / Ollama / HF / mock + prompts
│   ├── eval/                   # model metrics + agent-routing metrics
│   ├── dashboard/app.py        # Gradio human-in-the-loop UI
│   └── utils/                  # config, codes (ICD/CPT/RxNorm), logging
├── scripts/                    # thin wrappers around src (download, train, evaluate)
├── notebooks/                  # Colab-ready walkthrough
├── datasets/                   # raw / processed / MIMIC demo (generated)
├── artifacts/                  # trained .joblib models + JSONL logs (gitignored)
└── tests/test_pipeline.py      # offline pytest (mock LLM, no API key)
```

### 2.2 How a request moves through the code

```
CLI / notebook / Gradio
        │
        ▼
src/main.py  (load_config → ensure_dirs)
        │
        ├── download  → src/data/loaders.download_all + build_cohort
        ├── train     → src/models/train.train_all
        ├── infer     → AgentPipeline.run(patient)
        ├── evaluate  → src/eval/evaluate.py
        ├── chat      → ConversationAgent (bound to last case state)
        └── dashboard → src/dashboard/app.py
```

`src/utils/config.py` always resolves paths against the **repository root** (two levels above `src/utils/`), so running from `notebooks/` or `scripts/` still finds `config/config.yaml`.

### 2.3 Shared state (why every agent uses a dict)

Agents do not call each other directly. Each agent implements:

```text
run(state: dict) -> dict   # returns only the keys it updates
```

The orchestrator merges those keys into one `state`. That is what makes LangGraph, CrewAI-style `CDSCrew`, and the sequential fallback interchangeable: they all invoke the same `.run()` methods.

Typical keys after a full pass:

| Key | Written by | Meaning |
|---|---|---|
| `patient` | input, then Preprocessing | Canonical row (vitals, labs, codes, labels) |
| `track` | input / Verification | `sepsis_sage` or `cardioguard` |
| `verification` | Data Verification | missing/stale flags, provenance |
| `preprocessing` | Preprocessing | which fields were imputed; qSOFA / SOFA-lite |
| `risk` | Risk Scoring | model probability; PCE on cardio |
| `diagnosis` | Diagnosis | support category / ASCVD band |
| `treatment` | Treatment | recommendations + interaction hits |
| `qc` | Validation / QC | out-of-range flags |
| `escalation` | Escalation | `route`, `reasons`, `auto_acted=False` |
| `explanation` | Explanation & Audit | SHAP drivers, plain language, LLM text |

---

## 3. Datasets

### 3.1 Design logic

Three sources are stacked on purpose:

1. **Synthetic multi-hospital EHR** — always available, no PHI, enough N to train and to stress-test missingness.
2. **UCI medical tables** — public, no PHI; used to **calibrate** synthetic age / SBP / cholesterol / glucose / BMI rather than inventing means.
3. **MIMIC-IV Clinical Database Demo** — real de-identified ICU structure (~100 patients, PhysioNet, **no credentialing**). Full MIMIC-IV is intentionally not downloaded (CITI + Data Use Agreement).

If MIMIC download fails, the pipeline still runs on synthetic data. That is required for Colab and offline grading.

### 3.2 Canonical patient schema

Every source is mapped onto the **same columns** so agents never branch on “MIMIC vs synthetic” except for `source` / `hospital_id`. Important fields:

| Group | Columns | Used by |
|---|---|---|
| Identity | `patient_id`, `hospital_id`, `source`, `track` | Verification (provenance) |
| Demographics | `age`, `sex`, `sex_male`, `race`, `race_aa` | Cardio model + PCE |
| Vitals | `heart_rate`, `resp_rate`, `temperature`, `sbp`, `map`, `spo2`, `gcs_altered` | Sepsis model, qSOFA |
| Labs | `wbc`, `lactate`, `creatinine`, `platelets`, `total_chol`, `hdl`, `a1c` | Both tracks |
| Freshness | `last_lab_hours_ago`, `last_vital_hours_ago`, `last_visit_days_ago` | Verification |
| Codes | `diagnoses_icd10`, `procedures`, `medication_names` | Diagnosis context, drug safety |
| Labels | `sepsis_flag`, `ascvd_event` | Training targets only (not shown as “the diagnosis”) |

Hourly ICU vitals live in a second table (`vitals_timeseries.csv`) keyed by `patient_id` and `hour` (default 24 hours).

### 3.3 Synthetic hospitals (why three sites)

Configured under `data.hospitals` in `config/config.yaml`:

| Hospital | Type | Missingness | Acuity shift | Intent |
|---|---|---|---|---|
| Hospital_A | Academic medical center | 4% | +0.15 (sicker ICU) | More complete labs, higher sepsis mix |
| Hospital_B | Community hospital | 12% | 0 | More missing labs → Verification / Escalation work |
| Hospital_C | Outpatient clinic | 8% | −0.10 | Mostly CardioGuard / chronic care |

A fraction of rows are intentionally **stale** (old labs or last visit > 365 days) so the Escalation Agent has incomplete cases to route. Sepsis labels include a small amount of overlap so the ML task is not trivially separable (otherwise AUROC ≈ 1.0 looks like leakage).

Generator: `src/data/synthetic.py` → `generate_synthetic_ehr()`.

### 3.4 UCI tables

Loaded in `src/data/uci.py`:

| Dataset | Role |
|---|---|
| Heart Disease (Cleveland) | Age, SBP, cholesterol distributions; disease prevalence |
| Pima Indians Diabetes | Glucose, BMI, diabetes prevalence |
| Breast Cancer Wisconsin | Always available via sklearn (offline) |
| Hepatitis | Small table with real missingness patterns |

If a download URL fails, each loader has a **statistical fallback** with published-like means so `download_datasets.py` never hard-fails.

### 3.5 MIMIC-IV demo

- URL: `https://physionet.org/files/mimic-iv-demo/2.2` (version in config).
- Downloader: `src/data/mimic.py`.
- Mapped tables: patients, admissions, diagnoses, labevents, chartevents, ICU stays.
- Sepsis flag: ICD prefixes such as `A41`, `R652` (ICD-10) and older ICD-9 sepsis codes.
- Vitals/labs: standard MIMIC-IV itemids (HR 220045, lactate 50813, creatinine 50912, etc.).

Citation to use in write-ups: Johnson et al., *Scientific Data*, 2023.

### 3.6 Clinical codes (syllabus requirement)

Human-readable dictionaries live in `src/utils/codes.py` (not a licensed terminology server):

| Track | ICD-10 examples | Procedures / CPT | RxNorm examples |
|---|---|---|---|
| Sepsis-SAGE | A41.9, R65.20, R65.21 | Ventilation / airway / central line (ICD-10-PCS) | norepinephrine, vancomycin |
| CardioGuard | I10, E11.9, I25.10 | 80061 lipid panel, 83036 A1c | simvastatin, lisinopril, metformin |

A small **drug-interaction** table (ACEI+ARB, warfarin+aspirin, etc.) is in the same module and in `datasets/reference/drug_interactions.csv`. It is a teaching subset, not a complete interaction database.

### 3.7 How to build the working cohort

```bash
python scripts/download_datasets.py
```

Logic inside `src/data/loaders.build_cohort()`:

1. Ensure `datasets/raw`, `datasets/processed`, `datasets/mimic-iv-demo` exist.
2. Download or cache UCI files; summarize means.
3. Generate ~900 synthetic patients (config) + 24-hour vitals.
4. If MIMIC files exist, concatenate mapped demo rows.
5. Add `qsofa` and `sofa_lite` (`src/data/preprocess.py`).
6. Write `datasets/processed/patients_canonical.csv` and `vitals_timeseries.csv`.

---

## 4. Implementation logic

### 4.1 Two clinical tracks, one architecture

| | Sepsis-SAGE | CardioGuard |
|---|---|---|
| Population | Adult ICU-style encounters | Outpatient adults with CV risk factors |
| Target | `sepsis_flag` (near-term deterioration / sepsis) | `ascvd_event` (noisy 10-year-style event) |
| Clinical comparator | qSOFA ≥ 2 (Sepsis-3 bedside screen) | ACC/AHA Pooled Cohort Equations (Goff 2014) |
| Primary learned model (config) | XGBoost (GBM fallback if XGB crashes) | Random forest |
| Extra logic | Time-series vitals | Medication-safety flags |

The **same four-role agent pattern** is applied to both tracks. That is the point of the assignment: compare acute vs. chronic agentic CDS, not invent two unrelated apps.

### 4.2 Clinical scores (non-ML)

`src/data/preprocess.py` and the Preprocessing Agent compute:

- **qSOFA:** +1 if RR ≥ 22, +1 if SBP ≤ 100, +1 if altered mentation (`gcs_altered`). Used as the sepsis **rule baseline**.
- **SOFA-lite:** a small organ-dysfunction proxy from SpO2, platelets, MAP, creatinine. Teaching only — not a billing SOFA.

`src/models/pce.py` implements the 2013 ACC/AHA **Pooled Cohort Equations** (White / African American × sex). Patients outside those race groups are scored on the White equation and a **caveat** is attached. PCE age is clipped to 40–79 (derivation range).

### 4.3 Learned models

`src/models/baseline.py` and `src/models/neural_net.py`:

| Name | Implementation | Notes |
|---|---|---|
| `logistic_regression` | sklearn, scaled + imputed | Linear, inspectable coefficients |
| `random_forest` | sklearn, imputed, no scale | Default cardio primary |
| `xgboost` | XGBClassifier or sklearn GBM | Sepsis primary; probed for crash-prone wheels |
| `mlp` | sklearn `MLPClassifier` (32, 16) | Neural net without requiring PyTorch |

Time-series (`src/models/timeseries.py`):

- Always: last 6 hours → mean / std / slope of HR, RR, temp, SBP, SpO2 → random forest.
- If PyTorch is installed: 1-layer LSTM on the raw 6-hour window.

### 4.4 How the Risk Scoring Agent calls a model

1. Load `artifacts/models/<track>_primary.joblib` (or use an in-memory bundle after `train_all`).
2. Build a one-row feature vector in the **saved feature order**.
3. `predict_proba` → `risk["probability"]`.
4. On CardioGuard, also run PCE and store `disagreement = |ML − PCE|`.

If no model file exists yet, infer will **train on the fly** (`src/main.py` → `_bundles(..., train_if_missing=True)`), or fall back to qSOFA / PCE heuristics so the graph still completes.

### 4.5 Explainability

`src/models/shap_explain.py`:

- Tree models → SHAP `TreeExplainer`.
- Logistic regression → `LinearExplainer`.
- MLP / SHAP failure → coefficient or impurity fallback (still produces a ranked “raises / lowers risk” list).
- `plain_language()` writes a one-paragraph rationale the Explanation Agent logs even when the LLM is mock.

---

## 5. Agent development

### 5.1 Why agents (not one script)

Literature for this course (Collaço 2026; Kolbinger 2026; Acharya 2025) treats **agentic** CDS as role-specialized steps with an auditable trace: observe → verify → score → escalate → record. A single “predict and print” notebook cannot show:

- refusal to trust stale labs,
- routing to a human instead of acting,
- a structured decision log.

The four **syllabus** agents are Verification, Risk Scoring, Escalation, and Explanation & Audit. Four **supporting** agents (preprocess, diagnosis, treatment, QC) sit in the same graph so the demo also covers analysis, prediction support, recommendations, and quality control.

### 5.2 Execution order (important)

Configured in `src/agents/graph.py` as `NODE_ORDER`:

```
data_verification
    → preprocessing
    → risk_scoring
    → diagnosis
    → treatment
    → validation_qc
    → escalation
    → explanation_audit
```

**Verification runs on the raw row, before imputation.** If preprocess ran first, missing lactate would be filled with 1.0 and Verification would incorrectly report “complete.” Incomplete cases still continue so Escalation can send them to human review rather than dropping the patient.

### 5.3 Agent responsibilities

**1. Data Verification** — `src/agents/data_verification.py`

- Sepsis: required vitals (HR, RR, temp, SBP) and labs (WBC, lactate, creatinine, platelets); labs ≤ 24 h; vitals ≤ 4 h; completeness ≥ 75%.
- Cardio: required `total_chol` and `hdl`; last visit ≤ 365 days.
- Also checks `patient_id` (identity / provenance).
- Output: `ok`, `issues[]`, `missing_*`, `stale_*`, `provenance`.

**2. Preprocessing** — `src/agents/preprocessing.py`

- Median-like defaults for scoring only.
- Records `imputed_fields` so the audit trail shows what was filled.
- Adds qSOFA and SOFA-lite onto the working patient copy.

**3. Risk Scoring** — `src/agents/risk_scoring.py`

- Tool-call to the trained pipeline.
- Cardio: ML probability **and** PCE 10-year risk.

**4. Diagnosis support** — `src/agents/diagnosis.py`

- Sepsis: high / possible / low concern using probability + qSOFA + SOFA-lite.
- Cardio: low / borderline / intermediate / high using PCE bands (5%, 7.5%, 20%).
- Always includes a disclaimer: not a diagnosis.

**5. Treatment + medication safety** — `src/agents/treatment.py`

- Sepsis: culture-before-antibiotics language, bundle review, hypotension / lactate prompts. **No auto-orders.**
- Cardio: statin discussion language, BP / diabetes reminders.
- Pairwise check against `DRUG_INTERACTIONS`.

**6. Validation / QC** — `src/agents/validation_qc.py`

- Physiologic ranges (e.g. HR 20–250, lactate 0.1–30).
- Probability must be numeric and not stuck at 0/1 clipping bounds.

**7. Escalation** — `src/agents/escalation.py`

Routes to `human_review` when any of these hold (config-driven):

- Sepsis probability ≥ 0.35, or in the ambiguous band [0.20, 0.35].
- Cardio risk ≥ 7.5% (high) or ≥ 5% (clinician notify).
- Verification failed (incomplete / stale).
- Major drug interaction.
- QC flags.

`auto_acted` is **always** `False`. Human-review rows are appended to `artifacts/logs/human_review_queue.jsonl`.

**8. Explanation & Audit** — `src/agents/explanation_audit.py`

- SHAP (or fallback) top features.
- Template sentence + LLM paragraph (mock or live).
- Appends one JSON object to `artifacts/logs/decision_audit.jsonl`.

### 5.4 Orchestrators

| Mode | Module | When it is used |
|---|---|---|
| `langgraph` (default) | `AgentPipeline.compile_langgraph()` | LangGraph installed; on invoke error, falls back |
| `sequential` | `AgentPipeline.run_sequential()` | Tests, missing LangGraph, or `--orchestrator sequential` |
| `crew` | `src/agents/crew.py` → `CDSCrew` | Same `.run()` tools; optional `crewai` package for labels only |

CLI:

```bash
python -m src.main --mode infer --patient-id P0001 --orchestrator langgraph
python scripts/run_pipeline.py --patient-id P0001 --orchestrator sequential
```

### 5.5 Multi-turn conversation

`ConversationAgent` binds to the **last case state** (not a raw EHR dump). It strips bulky arrays (`risk.x`) before prompting so the model cannot “see” a training matrix. Follow-up questions (“why was this escalated?”, “which lab is missing?”) are answered from that JSON plus chat history (`max_turns` in config).

---

## 6. Training

### 6.1 What gets trained

`src/models/train.train_all(patients, timeseries, cfg)` fits:

1. **Sepsis-SAGE** on rows with `track == sepsis_sage` (falls back to all rows if a split would have one class).
2. **CardioGuard** on `track == cardioguard`.
3. **Time-series** windowed model if `models.timeseries.enabled` is true and hourly data exist.

Each track writes:

- `artifacts/models/<track>_primary.joblib` — model, feature list, hold-out metrics, a small SHAP background sample
- `artifacts/models/<track>_metrics.json` — AUROC, AUPRC, sensitivity, specificity, PPV, NPV, Brier, accuracy

Sepsis also records `qsofa_rule` metrics on the same hold-out indices (qSOFA/3 as a crude score).

### 6.2 Split and preprocessing

- Stratified 75/25 split (`models.test_size`), seed from `project.random_seed`.
- Median imputation for all models; StandardScaler only for logistic regression and MLP.
- Features are the lists in `config/config.yaml` (do not add columns only in a notebook if you want agents to see them).

### 6.3 How to train

```bash
# After download (or if processed CSVs already exist)
python scripts/train_models.py
# equivalent:
python -m src.main --mode train
```

From a notebook (`02_model_training.ipynb`):

```python
from src.data.loaders import load_processed
from src.models.train import train_all
from src.utils.config import load_config, ensure_dirs

cfg = load_config()
ensure_dirs(cfg)
patients, ts = load_processed(cfg)
bundles = train_all(patients, ts, cfg)
```

### 6.4 Changing the experiment (without rewriting agents)

Edit `config/config.yaml`:

- `models.sepsis.primary` / `models.cardio.primary` — which algorithm the Risk Scoring Agent loads.
- `models.sepsis.features` — feature set (must exist on the canonical table).
- `models.neural_net.hidden_layers` — MLP width.
- `models.timeseries.window_hours` / `horizon_hours`.
- `data.n_synthetic_patients` — smaller for a fast laptop demo.

Then re-run `train_models.py`. Agents pick up the new `.joblib` automatically.

### 6.5 How to think about metrics on this data

- Synthetic sepsis features are **related** to the label by construction (with added overlap). Expect strong but not perfect AUROC on the ICU track.
- Cardio events are a noisy function of PCE-like risk factors; AUROC will be modest, especially on small N. That is useful for discussing calibration vs. the official PCE, not a claim of a new risk equation.
- MIMIC demo N ≈ 100 is too small for a stable external test. Treat it as a **schema / provenance** check, not a pivotal trial.

---

## 7. Testing

### 7.1 Design of the test suite

`tests/test_pipeline.py` is **offline**:

- mock LLM (no API key),
- sequential orchestrator (no LangGraph required),
- synthetic N = 120,
- artifacts written to a temporary directory,
- time-series training off,
- `CDSS_SKIP_XGBOOST=1` so a bad XGBoost wheel cannot abort the process.

Run from the repo root with the 3.9+ venv:

```bash
source .venv/bin/activate
pytest tests/test_pipeline.py -q
```

`pyproject.toml` sets `pythonpath = ["."]` so pytest can `import src`.

### 7.2 What each test is proving

| Test | Logic |
|---|---|
| `test_qsofa_points` | RR 24 + SBP 95 + altered mentation → qSOFA = 3 (Sepsis-3 arithmetic) |
| `test_pce_range` | A high-risk PCE vignette lands in (0.05, 0.8), not NaN or 0/1 |
| `test_drug_interaction_dual_blockade` | lisinopril + losartan is a **major** flag |
| `test_models_train` | Both tracks produce hold-out AUROC keys |
| `test_pipeline_sepsis_writes_audit` | Full graph runs; probability in [0, 1]; `auto_acted` is false; audit JSONL has `event=cds_decision` |
| `test_incomplete_routes_to_human` | Null lactate/WBC + 72 h-old labs → `verification.ok` is false and route is `human_review` |
| `test_mock_conversation` | Two turns persist (4 messages: user/assistant × 2) |
| `test_codes_module_present` | A41.9 and I10 exist for the syllabus code list |
| `test_project_layout` | `config/config.yaml` and `src/agents/graph.py` are present |

The incomplete-data test is the **trust-check** regression: if someone reorders agents and imputes first, this test should fail.

### 7.3 Interpreting a failure

- Import errors → venv / `pythonpath` / running pytest from the wrong directory.
- Exit 134 during train → XGBoost abort; confirm `CDSS_SKIP_XGBOOST=1` or use the GBM fallback already in `src/models/baseline.py`.
- Audit file missing → Escalation/Explanation paths or temp `paths.audit_log` not created (`append_jsonl` should mkdir).

---

## 8. Evaluation

Evaluation is **two layers**, because agent papers that only report AUROC miss routing and safety behavior (Kehkashan et al. 2026; Liu et al. 2026).

### 8.1 Layer A — model quality (non-agentic baseline)

Produced at train time and re-emitted by `evaluate_models()`:

- AUROC, AUPRC, Brier, accuracy
- Sensitivity, specificity, PPV, NPV at probability 0.5
- Sepsis: **qSOFA ≥ 2** on the same test patients
- Cardio: compare ML probability to **PCE** (in the case JSON, not only in the metrics file)

```bash
python -m src.main --mode evaluate
# or
python scripts/evaluate.py
```

Writes:

- `artifacts/logs/model_metrics.json`
- `artifacts/logs/agent_eval.csv`
- `artifacts/logs/ablation.json`

`src/eval/evaluate.subgroup_table()` can slice AUROC by `hospital_id`, age band, or comorbidity (Week 10 severity / fairness discussion). Obermeyer 2019 is the assigned caution: lab completeness can proxy access, not only illness.

### 8.2 Layer B — agentic behavior

`evaluate_agents()` runs the full graph on a sample (default 60–80 rows) and scores:

| Metric | Meaning |
|---|---|
| `human_review_rate` | Share routed to a clinician (should be > 0; incomplete and high-risk cases exist by design) |
| `verification_fail_rate` | Share that failed completeness / freshness |
| `qc_fail_rate` | Share with impossible vitals or bad probabilities |
| `pipeline_error_rate` | Share of agent exceptions |
| `mean_probability` | Average model score on the sample |
| `model_available` | Whether the ML tool actually loaded |

`ablation_summary()` rolls those columns into one JSON object for the final notebook / PPT.

There is no claim that “agents beat XGBoost on AUROC.” The agent layer is judged on **whether it verifies, escalates, and records** — the comparison the syllabus asks for in Weeks 9–12.

### 8.3 Human-in-the-loop check

```bash
python -m src.main --mode dashboard
```

Or uncomment the Gradio cell in `notebooks/04_evaluation_dashboard.ipynb`.

A clinician (or teammate) can **agree / disagree / request more data**. Overrides append `event=clinician_override` to the same audit log. That is the Week 11 HITL deliverable, not a production EHR integration.

### 8.4 How to discuss results honestly

- Do **not** present this as deployment-ready SaMD (FDA 2025 draft; Cherecheș 2026 validation gap).
- MIMIC demo + synthetic data ≠ multi-site prospective validation.
- Mock LLM text is a restatement of JSON; a live LLM can still hallucinate — the **JSONL audit row** is the source of truth.
- PCE race grouping is a known equity limitation; the code surfaces it rather than hiding it.

---

## 9. End-to-end runbook

Do these steps in order the first time on a new machine.

### Step 1 — Environment

```bash
cd cdss_agentic_ai_project-main
python3.9 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### Step 2 — Data

```bash
python scripts/download_datasets.py
```

Confirm `datasets/processed/patients_canonical.csv` exists and has both `sepsis_sage` and `cardioguard` rows.

### Step 3 — Train

```bash
python scripts/train_models.py
```

Confirm `artifacts/models/sepsis_sage_primary.joblib` and `cardioguard_primary.joblib`.

### Step 4 — Infer one patient

```bash
python -m src.main --mode infer --patient-id P0001
```

Read `verification.ok`, `risk.probability`, `escalation.route`, and the printed explanation.

### Step 5 — Test

```bash
pytest tests/test_pipeline.py -q
```

Expect 9 passed.

### Step 6 — Evaluate

```bash
python -m src.main --mode evaluate
```

Open `artifacts/logs/ablation.json` and `model_metrics.json`.

### Step 7 — Optional LLM / chat / dashboard

```bash
# still works with mock
python -m src.main --mode chat --patient-id P0001

# live OpenAI (optional)
export LLM_PROVIDER=openai
export OPENAI_API_KEY=sk-...
python -m src.main --mode infer --patient-id P0001
```

Colab users: the same seven steps are the four notebooks after `00_colab_setup.ipynb`.

---

## 10. Suggested reading order for the source

1. `config/config.yaml` — policy before code  
2. `src/data/synthetic.py` + `src/data/loaders.py` — where patients come from  
3. `src/models/train.py` + `src/models/pce.py` — what “the model” is  
4. `src/agents/base.py` + `src/agents/graph.py` — state and order  
5. `src/agents/data_verification.py` → `escalation.py` → `explanation_audit.py` — the syllabus core  
6. `src/eval/evaluate.py` + `tests/test_pipeline.py` — how we know it works  
7. `src/llm/backends.py` + `src/agents/conversation.py` — language layer on top of structured state  

---

## 11. Limitations (keep in the README and final PPT)

- Synthetic labels and MIMIC-IV **demo** size limit external validity.
- Drug-interaction list is incomplete.
- Time-series LSTM is optional and unused if `torch` is absent.
- CrewAI’s pip package is optional; the crew wrapper always executes the local tool pipeline.
- Never set `auto_acted=True` for a class demo that is not connected to a real stewardship process.

For citations and weekly deliverable mapping, use the two SAT5141 markdown files in the repository root.
