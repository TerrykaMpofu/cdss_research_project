# Tools and agents — what they are, when they run, what they do

Read this beside the figures. **Less prose on the diagrams, more objects here.**

![Sepsis visual](../figures/08_sepsis_sage_visual_pipeline.png)

![Cardio visual](../figures/09_cardioguard_visual_pipeline.png)

---

## 1. Shared lifecycle (both projects)

```text
Environment → Data → Verify → Clean → Agents → LLM → GUI → Train → Test → Metrics
```

Training happens **before** live infer in a real week plan (Segment 4 before 5), even though some figures place Train after GUI to tell a “product tour” story. For engineering, **train models first**, then attach them as tools.

---

## 2. Data and provenance tools

| Tool / module you will write | When it is used | Function |
|---|---|---|
| `src/data/uci.py` | Cohort build | Public tables calibrate synthetic *distributions* |
| `src/data/synthetic.py` | Always (offline) | Multi-hospital rows + intentional missing/stale cases |
| `src/data/mimic.py` | After you obtain full MIMIC-IV | Map hosp/icu tables onto the canonical columns |
| `src/data/provenance.py` | Before imputation | Identity, source, join keys, freshness stamps |
| `src/data/loaders.py` | `download` / `build_cohort` | Concatenate, write `patients_canonical.csv` |
| `src/utils/codes.py` | Reporting + treatment | Teaching ICD-10 / CPT / RxNorm dictionaries |
| `datasets/reference/drug_interactions.csv` | Treatment agent | **You create** this teaching table and cite it |

**Challenge.** If `source` and `hospital_id` are missing, can Verification honestly claim provenance? Implement a fail-closed check.

---

## 3. Cleaning and scoring tools (not agents)

| Tool | When | Function |
|---|---|---|
| `src/data/preprocess.py` | After Verification records issues | Impute **for scoring only**; attach qSOFA / SOFA-lite |
| `src/models/pce.py` | Cardio risk + comparator | 2013 ACC/AHA Pooled Cohort Equations |
| sklearn / XGBoost / MLP | Train + Risk Scoring tool | Probability of `sepsis_flag` or `ascvd_event` |
| `src/models/timeseries.py` | Sepsis optional | 6-hour window features or LSTM if torch exists |
| `src/models/shap_explain.py` | Explanation agent | Ranked drivers + fallback if SHAP fails |

Cleaning **must not** erase the Verification record. Store imputations under `preprocessing.imputed_fields`.

---

## 4. The eight agents

Every agent implements `run(state) -> dict`. They do **not** call each other. The orchestrator merges keys.

| # | Agent | Tools it may call | Writes | When a clinician should care |
|---|---|---|---|---|
| 1 | Data Verification | schema + YAML freshness rules | `verification` | Incomplete / stale / missing id |
| 2 | Preprocessing | preprocess helpers | `preprocessing`, updated `patient` | What was filled in |
| 3 | Risk Scoring | `.joblib` model, PCE | `risk` | Probability + comparator |
| 4 | Diagnosis support | bands from YAML | `diagnosis` | Support category, **not** a diagnosis |
| 5 | Treatment + med safety | `DRUG_INTERACTIONS` | `treatment` | Dual blockade, bleed risk, bundle *language* |
| 6 | Validation / QC | physiologic ranges | `qc` | Impossible HR, clipped 0/1 probability |
| 7 | Escalation | policy YAML | `escalation` | Route to human queue; `auto_acted=False` |
| 8 | Explanation & Audit | SHAP + LLM | `explanation` + JSONL | Why, in plain language, with a log row |

**Syllabus four** are 1, 3, 7, 8. The others exist so the demo also covers analysis, recommendations, and QC.

**Challenge.** Implement sequential orchestration first. Only then wrap LangGraph. If LangGraph import fails, the same `.run()` methods must still work.

---

## 5. LLM tools

| Backend | When to use | Function |
|---|---|---|
| `mock` | Default, CI, class demo | Restate JSON; no network |
| `openai` | Hosted chat | `gpt-4o-mini` or similar |
| `ollama` | Local | Llama-class models at localhost |
| `huggingface` | Local transformers | e.g. Phi-3; optional extra |

LLMs **do not** choose the route. Escalation is deterministic policy. LLMs narrate and chat.

---

## 6. GUI (Gradio or equivalent)

| Control | When | Function |
|---|---|---|
| Patient picker | Always | Load a canonical row |
| Run pipeline | On demand or on new alert | Execute the graph |
| Alert banner | Route is `human_review` | Why it stopped |
| **Approve / Modify / Deny** | Required HITL | Clinician decision; audit event |
| Chat box | Optional | Multi-turn on **bound case state** |

You may use Streamlit or a small FastAPI page instead of Gradio, but the three actions and the audit event names must stay the same so evaluation stays comparable.

---

## 7. Evaluation tools

| Tool | Layer | Function |
|---|---|---|
| `evaluate_models` | A | AUROC, AUPRC, Brier, sens/spec, comparator |
| `evaluate_agents` | B | Routing / verification / QC rates |
| `subgroup_table` | Fairness discussion | Hospital, age band, comorbidity |
| `ablation_summary` | Paper table | Official order vs swapped order (H1) |

---

## 8. Orchestrators

| Name | When | Function |
|---|---|---|
| `sequential` | Tests, first implementation | `for node in NODE_ORDER: merge(run())` |
| `langgraph` | Default once it works | Compiled state graph |
| `crew` | Optional labels | CrewAI-style names around the same tools |
