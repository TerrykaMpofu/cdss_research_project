# Week 6 working session — Group 1

**What this file is.** The in-lab guide for SAT5141 Week 6. It follows the course week-by-week plan (core activity: *build and validate the baseline, non-agentic ML model; compute AUROC / sensitivity / specificity*) and the student kit (`START_HERE.md`, `STUDENT_BUILD_GUIDE.md` Segments 1–4, `config/config.yaml`).

**What this file is not.** It does not elements of the comparison-paper paper due this week. Paper work stays in `docs/paper/Comparison of Sepsis_SAGE_vs_CardioGuard_Paper.md`. After you run the session, copy numbers into `docs/results/metrics_tables.md`.

**Success when you leave.** You can run one command, see AUROC / sensitivity / specificity for **both** tracks, open a SQLite database that holds the cohort, and explain (in one sentence) why agents are *not* in this week’s code.

```bash
cd STUDENT_cdss_agentic_ai_project
python3.9 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/week6_run.py
```

Equivalent split:

```bash
python -m src.main --mode download
python -m src.main --mode train
```

---

## Architecture being built this week

Week 6 fills **Layer A** of the two-project architecture: data in, a teaching database, snapshot models, clinical comparators, hold-out metrics, and one SHAP row per track.

It does **not** build Layer B (the eight agents, HITL GUI, or audit JSONL). Those start Week 7 (design) and Week 8 (Verification + Risk Scoring wired to *this* model).

```mermaid
flowchart LR
  subgraph sources [Week 6 sources]
    D[MIMIC-IV Demo<br/>open ~100 ICU]
    S[Synthetic EHR<br/>Hospitals A/B/C]
    U[UCI means only<br/>not training rows]
  end
  subgraph store [Canonical store]
    C[patients_canonical.csv]
    Q[(SQLite<br/>cdss_week6.sqlite)]
  end
  subgraph layerA [Layer A — this week]
    M1[Sepsis-SAGE<br/>XGBoost + LR]
    M2[CardioGuard<br/>RF + LR]
    R1[qSOFA ≥ 2]
    R2[PCE ≥ 7.5%]
    SH[SHAP 1 row each]
  end
  subgraph later [Week 7 plus — not this session]
    A[8 agents]
    H[HITL GUI]
  end
  D --> C
  S --> C
  U -.-> S
  C --> Q
  Q --> M1
  Q --> M2
  M1 --- R1
  M2 --- R2
  M1 --> SH
  M2 --> SH
  SH -.-> A
```

| Track | Population this week | Measure | Learner (YAML `primary`) | Comparator | Why a DB |
|---|---|---|---|---|---|
| **Sepsis-SAGE** (acute) | MIMIC-IV **demo** rows for provenance + synthetic ICU-style rows for fitting | Early sepsis / deterioration flag | XGBoost (LR = alternative) | qSOFA ≥ 2 | Same cohort the Week 8 agent will read |
| **CardioGuard** (chronic) | Synthetic outpatient adults 40–75 (UCI Cleveland **shapes means only**) | 10-year ASCVD-style event | Random forest (LR = alternative) | Goff 2014 PCE ≥ 7.5% | Same |

**MIMIC-IV Demo vs full MIMIC-IV.** The group does not have the credentialed full extract yet. The demo is the syllabus-open source (PhysioNet, ~100 patients, no CITI). It is too small and too lab-sparse for a stable AUROC by itself, so training uses the synthetic sepsis block. Demo rows still land in SQLite with `source=mimic_iv_demo` so you can count them and talk about N honestly in the paper.

---

## Step-by-step (run in this order)

### Step 1 — Place Week 6 on the shared lifecycle

**Summary.** Both projects share observe → verify → score → escalate → record. This week you only **score** (with a train/test split). Verification and escalation are drawn so you do not wire them by accident.

**Focus.** `docs/figures/00_dual_project_overview.png`, `07_train_validate_test_evaluate.png`, this file.

```mermaid
flowchart TB
  O[Observe data] --> V[Verify raw row]
  V --> I[Impute for scoring]
  I --> SC[Score model]
  SC --> E[Escalate]
  E --> R[Record audit]
  style V fill:#eee
  style E fill:#eee
  style R fill:#eee
  style SC fill:#cfe8ff
```

Grey boxes = later weeks. Blue = Week 6. If you impute in a notebook and then “verify,” you have already violated H1 — even though the agent does not exist yet.

---

### Step 2 — Environment and the YAML control panel

**Summary.** Install the venv. Open `config/config.yaml`. Week 6 keys that matter: `data.use_mimic_demo: true`, `data.use_full_mimic: false`, `paths.sqlite_db`, `paths.mimic_demo_dir`, model `primary` names, `escalation.sepsis_high_risk: 0.35`, `cardio_high_risk: 0.075`.

**Focus.** `config/config.yaml`, `requirements.txt`, `.env.example` (LLM not needed this week).

```mermaid
flowchart LR
  Y[config.yaml] --> T[Train script]
  Y --> C[Comparators' cuts]
  Y --> P[Paths: demo dir, sqlite]
```

**You should see.** Python 3.9+ (`python3` on some of your machines may be using a different version — use `python3.9`as a minimum in your environment). No OpenAI key.

---

### Step 3 — Teaching database (SQLite)

**Summary.** A local file `artifacts/cdss_week6.sqlite` holds `patients`, `vitals_timeseries`, `model_metrics`, and `shap_explanations`. CSV is still written. The database is so you can query N by `source` and `track` without re-reading CSVs, and so train-run metrics do not live only in terminal scrollback.

**Focus.** `src/data/db.py` (new), `artifacts/cdss_week6.sqlite` (created on first run, gitignored).

```mermaid
erDiagram
  patients ||--o{ vitals_timeseries : hours
  patients ||--o{ model_metrics : evaluated_as
  patients ||--o{ shap_explanations : explained
  patients {
    text patient_id PK
    text source
    text track
    int sepsis_flag
    int ascvd_event
  }
```

**After the run, inspect:**

```bash
python - <<'PY'
import sqlite3
from pathlib import Path
p = Path("artifacts/cdss_week6.sqlite")
print("db exists", p.exists(), p)
con = sqlite3.connect(p)
print(con.execute("SELECT source, track, COUNT(*) FROM patients GROUP BY 1,2").fetchall())
print(con.execute("SELECT track, model_name, round(auroc,3), round(sensitivity,3) FROM model_metrics").fetchall())
PY
```

---

### Step 4 — Bring data in (MIMIC-IV Demo + synthetic + UCI means)

**Summary.** Download the **open demo** (no DUA). Generate synthetic EHR for both tracks. Optionally pull UCI Cleveland **means** to shift CardioGuard age/SBP/cholesterol. UCI *rows* are not training data (wrong target).

**Focus.** `src/data/mimic.py`, `src/data/synthetic.py`, `src/data/uci.py`, `src/data/loaders.py`, `datasets/mimic-iv-demo/` (downloaded, gitignored).

```mermaid
flowchart TB
  subgraph net [Network optional]
    P[PhysioNet demo CSVs]
    U[UCI Cleveland]
  end
  subgraph local [Always works]
    G[synthetic.py]
  end
  P -->|map_mimic_to_canonical| J[concat]
  G --> J
  U -.->|means only| G
  J --> CSV[patients_canonical.csv]
  J --> DB[(SQLite)]
```

**If PhysioNet is blocked** the download returns an error, the loader prints `no MIMIC-IV demo rows — training on synthetic only (allowed)`, and you still get metrics. Write that in `docs/environment_notes.md`.

Demo tables pulled: `hosp/patients`, `hosp/admissions`, `hosp/diagnoses_icd`, `icu/icustays`. We **do not** pull `chartevents` in this session (too large for a lab hour). Missing vitals/labs on demo rows are intentional — that is the Week 8 verification story.

---

### Step 5 — Canonical schema and provenance stamps

**Summary.** Every row, regardless of source, uses the same columns (`docs/canonical_schema.md`). `provenance_report()` checks `patient_id`, `source`, `hospital_id`, and MIMIC `subject_id` when `source` is the demo.

**Focus.** `docs/canonical_schema.md`, `src/data/provenance.py`, `src/data/preprocess.py` (`qsofa_points`).

```mermaid
flowchart LR
  R[Raw row] --> P[provenance_report]
  P -->|ok or issues[]| S[Stored in SQLite]
  S --> Q[qsofa_points on sepsis rows]
```

**Hand check you must pass before trusting qSOFA:** RR 24, SBP 95, `gcs_altered=1` → score **3**. That is `tests/test_specifications.py::test_qsofa_points_three_criteria`.

---

### Step 6 — Train, validate, test (non-agentic)

**Summary.** Stratified 75/25, seed 42, **per track**. Median impute inside the sklearn Pipeline (fit on train only). Scale LR only. Primary names come from YAML. Logistic regression is the required alternative. qSOFA / PCE are scored on the **same** hold-out indices.

**Focus.** `src/models/baseline.py`, `src/models/pce.py`, `src/models/neural_net.py`, `src/models/train.py`, `artifacts/models/*_primary.joblib`.

```mermaid
flowchart TB
  subgraph sepsis [Sepsis-SAGE]
    XS[Features: vitals + labs] --> SP[Pipeline impute then XGB]
    XS --> SL[Pipeline impute scale LR]
    XS --> SQ[qSOFA rule]
  end
  subgraph cardio [CardioGuard]
    XC[Features: PCE-like + A1c] --> RF[Pipeline impute then RF]
    XC --> CL[Pipeline impute scale LR]
    XC --> PCE[Goff 2014 PCE]
  end
  SP --> HO[Hold-out metrics]
  SL --> HO
  SQ --> HO
  RF --> HO
  CL --> HO
  PCE --> HO
```

**Declared positive calls (before looking at the test fold):**

- Sepsis model: probability ≥ **0.35** (`agents.escalation.sepsis_high_risk`)
- Cardio model: probability ≥ **0.50**
- qSOFA: score ≥ **2**
- PCE: 10-year risk ≥ **0.075**

Do not search the test fold for a nicer cut. Cardio sensitivity of 0 at 0.50 is an honest result (probabilities sat below one half); AUROC can still exceed 0.5.

**XGBoost abort on macOS.** `CDSS_SKIP_XGBOOST=1 python scripts/week6_run.py` uses sklearn GBM. Record it in `docs/environment_notes.md`. Do not label that run “XGBoost.”

---

### Step 7 — Metrics table + one SHAP row per track

**Summary.** Terminal printout is the live answer. Persist it in SQLite `model_metrics` / `shap_explanations` and copy headlines into `docs/results/metrics_tables.md`. SHAP is the Week 6 explainability topic (FDA/SaMD is discussion, not code). One row is enough to show probability, comparator, and a feature list a person can argue with.

**Focus.** `src/models/shap_explain.py`, `docs/results/metrics_tables.md`, `docs/results/shap_week6.md`, `notebooks/02_model_training.ipynb`.

```mermaid
flowchart LR
  H[Hold-out row] --> T[TreeExplainer]
  T --> F[Top features]
  F --> L[Plain-language sentence]
  L --> DB[(shap_explanations)]
```

**How to read SHAP.** Tree SHAP on XGBoost is often **log-odds**, not percentage points. A value of +0.75 is not “+75% risk.” If MAP is high and still *raises* the sepsis score, say so — that is a model story, not shock physiology.

**FDA / SaMD (talk, do not implement).** A semester notebook is not a marketed device. The 2025 FDA AI-enabled device draft is about lifecycle and change control. Your YAML + SQLite run_id is the teaching analogue of “which model, which data, which cut.”

---

### Step 8 — Confirm results, then stop (Week 7 is architecture)

**Summary.** You are done with Week 6 code when the commands below print AUROC lines for both tracks and SQLite has rows. Do not start LangGraph tonight.

**Focus.** `scripts/week6_run.py`, `notebooks/02_model_training.ipynb`, `notebooks/week6_reference_run.py` (older standalone script; the `src/` path is the one to learn).

```mermaid
flowchart LR
  OK[AUROC printed] --> T[Copy into metrics_tables.md]
  T --> W7[Week 7: draw 4-agent diagram]
```

---

## File map (what changed for this session)

| File | Role in Week 6 |
|---|---|
| `config/config.yaml` | `use_mimic_demo`, `use_full_mimic: false`, `sqlite_db`, `mimic_demo_dir` |
| `src/data/db.py` | SQLite schema + replace/load helpers |
| `src/data/mimic.py` | Demo download + canonical map |
| `src/data/synthetic.py` | Multi-hospital generator, noisy labels |
| `src/data/uci.py` | Cleveland means or offline fallback |
| `src/data/loaders.py` | `download_all` / `build_cohort` / `load_processed` |
| `src/data/provenance.py` | Fail-closed identity stamps |
| `src/data/preprocess.py` | `qsofa_points` (test must pass) |
| `src/models/pce.py` | Goff 2014 + vignette check |
| `src/models/baseline.py` | LR / RF / XGBoost / GBM fallback |
| `src/models/train.py` | Split, fit, metrics, SHAP, joblib |
| `src/models/shap_explain.py` | Tree/linear SHAP + plain language |
| `src/main.py` | `--mode download` and `--mode train` |
| `scripts/week6_run.py` | One-shot session command |
| `artifacts/cdss_week6.sqlite` | Created locally; gitignored |
| `artifacts/models/*_primary.joblib` | Created locally; gitignored |

Agents (`src/agents/*.py`) stay stubs. `infer` / `dashboard` print a “later week” message on purpose.

---

## Expected printout (shape, not your exact digits)

You should see PCE vignette lines near 0.021 / 0.030 / 0.054 / 0.061, qSOFA hand-check **3**, then blocks like:

```text
Sepsis-SAGE  xgboost                (primary    ) AUROC 0.6xx  Sens 0.xxx  Spec 0.xxx
Sepsis-SAGE  logistic_regression    (alternative) AUROC 0.6xx  ...
Sepsis-SAGE  qSOFA>=2               (comparator ) AUROC 0.5xx  Sens ... Spec ...
CardioGuard  random_forest          (primary    ) AUROC 0.5xx  ...
CardioGuard  PCE>=0.075             (comparator ) AUROC 0.6xx  ...
```

If sepsis AUROC is **1.000**, the label is too clean — stop and inspect `synthetic.py`, do not celebrate.

Copy live numbers into `docs/results/metrics_tables.md`. The table already in that file is from an earlier synthetic reference run; **replace it if your seed/N/demo mix differs**.

---

## Challenge questions ( Suha's Answers added to the Challenge log)

**W6.1** Why can MIMIC-IV demo N ≈ 100 sit in SQLite and still *not* be the model’s external test set?

**W6.2** Hospital_B is missing lactate on ~12% of synthetic sepsis rows *before* the imputer. After `SimpleImputer`, what does the model see? What will Verification have to see in Week 8?

**W6.3** YAML says XGBoost is primary. Logistic regression may win AUROC on this draw. Why do you still report XGBoost as primary?

**W6.4** PCE vignette failed (e.g. Black woman far from 3%). What do you fix first — the forest, or `pce.py`?

---

## Week 7 preview 

You will **draw** the four syllabus agents (Verification, Risk Scoring, Escalation, Explanation & Audit) plus the four supporting nodes, with `NODE_ORDER` verifying **before** imputation. Risk Scoring will `joblib.load` the files you just wrote. That is the only reason Week 6 models must live on disk, not only in a notebook cell.
