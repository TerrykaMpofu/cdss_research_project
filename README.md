# Comparing Agentic Clinical Decision Support for Sepsis and ASCVD Risk

**Sepsis-SAGE (Acute) | CardioGuard (Chronic)**

SAT 5141 — Clinical Decision Support Systems & AI Modeling

Michigan Technological University

**Authors:** Suha Khalil, Sandra Igboabuchukwu, Terence Mpofu, Guy Hembroff

## Project Overview

This project compares a shared agentic clinical decision support (CDS) workflow across two clinical settings: acute ICU sepsis risk assessment (Sepsis-SAGE) and chronic cardiovascular risk assessment (CardioGuard).

Rather than replacing clinical judgment or optimizing prediction alone, the system combines locked machine learning models, clinical comparators, raw-data verification, condition-specific escalation, explainability, audit logging and human review.

The research evaluates two layers:

- **Layer A — Predictive performance:** Evaluates machine learning models against established clinical comparators.
- **Layer B — Agentic performance:** Evaluates what the agentic workflow adds without changing the underlying model predictions.

Both tracks use the same five-agent architecture, with different clinical inputs, freshness requirements and escalation policies.

> **Clinical non-use:** This is an educational research prototype, not a validated medical device. It must not diagnose, prescribe, place orders, write back to an EHR or initiate autonomous clinical action. `auto_acted` remains `False` in the evaluated workflows.

## Submission Deliverables

| Deliverable | Direct Link |
|---|---|
| Comparative research paper | [Sepsis-SAGE vs. CardioGuard Paper](docs/paper/Comparing_Agentic_Clinical_Decision_Support_for_Sepsis_and_ASCVD_Risk_IEEE.pdf) |
| Editable Overleaf paper page | [Link To Paper on Overleaf](https://www.overleaf.com/project/6ac19e59b1b29fb31b7891d8/share#66e425bfdcd3eaf29e3e0fab08cec424c7a6f16668cb0a12) |
| Open-source vs. enterprise analysis | [Enterprise vs. Open-source Memo](docs/enterprise_vs_opensource_memo.md) |
| Presentation slides | [Research Presentation](docs/presentation/Agentic_CDS_Sepsis_CVD.pdf) |
| Recorded presentation | [Presentation Video](https://drive.google.com/file/d/1U20YtqxJFaf2OIb2czTovUXHK3s-QIzA/view?usp=drive_link) |
| Week 10 evaluation | [Layer A and Layer B Results](docs/results/week10_evaluation.json) |
| Human-in-the-loop evaluation | [Week 11 HITL Results](docs/results/week11_hitl.json) |
| Verification-order ablation | [Week 12 Ablation Results](docs/results/week12_ablation.json) |
| Architecture and evaluation figures | [Figures](docs/figures/) |

## 1. Clinical Populations and Measures

| Characteristic | Sepsis-SAGE (Acute) | CardioGuard (Chronic) |
|---|---|---|
| Intended population | Adult ICU patients with suspected infection or acute deterioration | Adults aged 40–75 in a primary-prevention ASCVD risk-assessment setting |
| Clinical objective | Flag elevated sepsis risk and unreliable or outdated data | Assess cardiovascular risk and flag cases requiring review |
| Clinical context | Sepsis-3 | Long-term ASCVD prevention |
| Synthetic outcome | `sepsis_flag` | `ascvd_event` |
| Evaluated cohort | 450 synthetic records | 450 synthetic records |
| Hold-out cohort | 113 records per evaluation | 113 records per evaluation |
| Positive hold-out events (Layer A / Layer B) | 35 / 35 | 28 / 24 |
| Clinical comparator | qSOFA ≥ 2 | Pooled Cohort Equations (PCE) ≥ 0.075 |
| Primary model | XGBoost | Random Forest |
| Model classification threshold | 0.35 | 0.50 |
| Data freshness | Vital signs ≤ 4 hours; laboratory results ≤ 24 hours | Most recent visit within 365 days |

### 1.1 Sepsis-SAGE — Acute Clinical Decision Support

Sepsis-SAGE focuses on early sepsis risk assessment in adult ICU patients.

The snapshot model uses the following clinical features:

- Age
- Comorbidity count
- Heart rate
- Respiratory rate
- Temperature
- Systolic blood pressure (SBP)
- Mean arterial pressure (MAP)
- White blood cell count
- Lactate
- Creatinine
- Platelet count

The clinical comparator is the Quick Sequential Organ Failure Assessment (qSOFA), which incorporates:

| Clinical Measure | qSOFA Criterion |
|---|---|
| Respiratory rate | ≥ 22 breaths/min |
| Systolic blood pressure | ≤ 100 mmHg |
| Mental status | Altered mental status |

A qSOFA score of at least two is used as the clinical comparator threshold. qSOFA is a clinical risk comparator, not a substitute for Sepsis-3 diagnosis.

Missing lactate, stale observations, elevated or ambiguous model risk and qSOFA ≥ 2 are relevant to the escalation workflow.

### 1.2 CardioGuard — Chronic Clinical Decision Support

CardioGuard focuses on cardiovascular risk assessment in adults aged 40–75 within a primary-prevention setting.

The snapshot model uses the following clinical features:

- Age
- Sex
- Race indicator
- Total cholesterol
- HDL cholesterol
- Systolic blood pressure
- Blood pressure treatment status
- Diabetes status
- Smoking status
- HbA1c

The Pooled Cohort Equations (PCE) provide a historical 10-year ASCVD risk comparator, with 7.5% used as the project's configured threshold.

Visit staleness, PCE risk bands and disagreement between the model and PCE can trigger additional review.

The synthetic binary outcome is not an observed 10-year ASCVD event. Therefore, the Random Forest probability is not interchangeable with a clinically validated PCE estimate.

Medication safety was part of the intended project scope, but major medication-interaction detection was not evaluated in the reported five-agent workflow.

### 1.3 Clinical Coding and Interoperability

The canonical schema includes diagnosis, procedure and medication fields.

The following are teaching vocabulary examples configured in [`config/config.yaml`](config/config.yaml), rather than evidence that each code was used in model fitting or evaluated by an agent.

| Coding System | Sepsis-SAGE | CardioGuard |
|---|---|---|
| ICD-10-CM | A41.9, A41.01, A41.02, R65.20, R65.21 | I10, E11.9, E11.65, I25.10, I25.9 |
| ICD-10-PCS | 5A1935Z, 0BH17EZ, 05HC33Z | Not applicable to the evaluated snapshot model |
| CPT | Not explicitly evaluated | 80061 — Lipid panel; 83036 — HbA1c |
| RxNorm | 3628, 11124, 36437, 161 | 36567, 29046, 6809, 20352 |

These coding systems provide a foundation for standardized representation of diagnoses, procedures and medications.

Additional documentation:

- [Clinical Code Inventory](docs/codes_inventory.md)
- [Canonical Data Schema](docs/canonical_schema.md)
- [Project Configuration](config/config.yaml)

The configured examples are not a validated terminology service or drug-interaction database.

## 2. Data and Experimental Design

### 2.1 Data Sources

| Data Source | Purpose |
|---|---|
| MIMIC-IV | Acute-care EHR infrastructure, clinical data exploration and provenance |
| UCI Heart Disease | Reference summary statistics for synthetic cardiovascular cohort generation |
| Synthetic EHR data | Model development, hold-out evaluation and controlled agentic experiments |
| Teaching vignettes | Verification, escalation, missingness, staleness and model-tool failure testing |

### MIMIC-IV

The project includes a PostgreSQL data-access workflow for MIMIC-IV 3.1 and a Week 6 demo-data provenance path.

MIMIC-IV diagnosis-code counts are not adjudicated Sepsis-3 labels. The reported model results use synthetic cohorts rather than a clinically validated MIMIC-IV cohort.

### UCI Heart Disease Dataset

Summary statistics from the UCI Heart Disease dataset inform synthetic CardioGuard cohort generation.

UCI records and angiographic disease labels are not treated as observed 10-year ASCVD outcomes. The synthetic generator supports documented fallback statistics if downloads fail.

### Synthetic EHR Dataset

The experimental dataset contains 900 synthetic records across both tracks.

| Track | Total Records | Training Records | Hold-out Records | Positive Hold-out Events |
|---|---:|---:|---:|---:|
| Sepsis-SAGE | 450 | 337 | 113 | 35 |
| CardioGuard | 450 | 337 | 113 | 28 |
| Total | 900 | 674 | 226 | 63 |

The table above describes the baseline cohorts. The paper's CardioGuard agentic evaluation reports 24 positive events rather than 28.

The synthetic datasets include condition-specific clinical features, simulated hospital-level missingness and data freshness indicators.

### 2.2 Preprocessing and Data Splitting

- Stratified 75/25 training and hold-out split.
- Random seed of 42.
- Separate data splitting for each clinical track.
- Median imputation fitted on the training partition only.
- Standardization for Logistic Regression.
- Pre-specified model thresholds.
- Clinical comparators evaluated on the same hold-out records.
- Locked primary models during agentic evaluation.



## 3. Machine Learning Models

Three machine learning models were evaluated for each clinical track alongside the corresponding clinical comparator.

| Model | Sepsis-SAGE | CardioGuard |
|---|---|---|
| XGBoost | Primary model | Alternative model |
| Random Forest | Alternative model | Primary model |
| Logistic Regression | Baseline model | Baseline model |
| qSOFA | Clinical comparator | Not applicable |
| PCE | Not applicable | Clinical comparator |

### Model Selection

**XGBoost:** Selected as the primary Sepsis-SAGE model because it can represent nonlinear interactions among physiological and laboratory measurements.

**Random Forest:** Selected as the primary CardioGuard model because it can represent nonlinear relationships among cardiovascular risk factors without imposing a linear functional form.

**Logistic Regression:** Provides an interpretable statistical baseline for comparison with the tree-based models.

The primary models were pre-specified and were not reselected based on hold-out performance.

### Evaluation Metrics

Layer A evaluates:

- Area Under the Receiver Operating Characteristic Curve (AUROC)
- Area Under the Precision-Recall Curve (AUPRC)
- Brier score
- Sensitivity
- Specificity
- Precision
- Negative predictive value
- F1-score
- Balanced accuracy

Layer B evaluates:

- Human-review routing rate
- Data verification failure rate
- Observation routing rate
- Model-tool failure rate
- Audit-record generation rate
- Escalation reason codes
- Direct-versus-agent predictive fidelity
- Human-in-the-loop decisions
- Verification-order ablation

Subgroup evaluations are performed by hospital, age group and comorbidity burden.

## 4. System Architecture

Both tracks share one clinical decision support lifecycle and one implemented five-agent architecture.

![Two Tracks, One Lifecycle](docs/figures/00_dual_project_overview.png)

### 4.1 Five-Agent Workflow

```mermaid
flowchart TD
    A[Raw canonical patient record] --> B[1. Data Verification]
    B --> C[2. Preprocessing]
    C --> D[3. Risk Scoring]
    D --> E[4. Escalation]
    E --> F[5. Explanation and Audit]
    F --> G[Recorded recommendation and route]
    G --> H[Human review when indicated]
    G --> I[Observation or clinician notification]
    H --> J[Approve / Modify / Deny]
    J --> K[Record clinician override]
```

### 4.2 Agent Responsibilities

| Agent | Responsibility |
|---|---|
| Data Verification | Checks raw patient records for missing required information and stale clinical observations before imputation. |
| Preprocessing | Prepares canonical input for inference, retains missingness information and computes relevant comparator inputs. |
| Risk Scoring | Loads the locked machine learning model, generates predicted probabilities and obtains clinical comparator results. |
| Escalation | Applies condition-specific policies using verification results, model probabilities, clinical comparator findings and model-tool availability. |
| Explanation and Audit | Generates recorded decision reasons, SHAP explanations when enabled, plain-language summaries and structured JSONL audit records. |

The official agent ordering performs verification before preprocessing and imputation.

This ensures that missing clinical measurements can be detected and recorded before they are replaced by imputed values.

Five of the eight proposed agents were implemented and evaluated. The following remain future work:

- Diagnosis Support Agent
- Treatment and Medication Safety Agent
- Validation and Quality Control Agent

The `fast_audit` evaluation mode skips per-row SHAP calculations. Full teaching examples demonstrate the explanation functionality.

### 4.3 Sepsis-SAGE Pipeline

![Sepsis-SAGE Visual Pipeline](docs/figures/08_sepsis_sage_visual_pipeline.png)

Sepsis-SAGE evaluates acute physiological information and incorporates qSOFA, predicted sepsis risk, missing measurements and observation freshness into its escalation policy.

### 4.4 CardioGuard Pipeline

![CardioGuard Visual Pipeline](docs/figures/09_cardioguard_visual_pipeline.png)

CardioGuard evaluates cardiovascular risk factors and incorporates PCE, model-comparator disagreement and visit freshness into its escalation policy.

The reference pipeline diagrams may include intended extensions beyond the five executed agents.

Policy thresholds and data paths are centralized in [`config/config.yaml`](config/config.yaml).

## 5. Installation and Reproduction

All commands should be executed from the repository root containing `src/`, `scripts/`, `tests/` and `requirements.txt`.

The project uses Python and a local virtual environment. Python 3.11 is a suggested environment for a fresh installation.

Use the same dependency versions and data settings as the original run if exact numerical replication is required.

### 5.1 Environment Setup

#### Windows PowerShell

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip

python -m pip install -r requirements.txt

python -m pip install -e .

if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

#### macOS / Linux

```bash
python3 -m venv .venv

source .venv/bin/activate

python -m pip install --upgrade pip

python -m pip install -r requirements.txt

python -m pip install -e .

[ -f .env ] || cp .env.example .env
```

The local/mock workflow does not require a paid LLM API key.

Editable installation makes the local `src` package importable when invoking scripts directly.

### 5.2 Regenerate the Machine Learning Models

**Important: Run Week 6 before running pytest.**

The trained model artifacts and canonical database are generated locally rather than assumed to be committed to the repository.

```bash
python scripts/week6_run.py
```

This generates the canonical cohort, fits the machine learning models and saves the primary model artifacts.

Expected generated files:

```text
artifacts/
├── cdss_week6.sqlite
└── models/
    ├── sepsis_sage_primary.joblib
    ├── cardioguard_primary.joblib
    ├── sepsis_sage_metrics.json
    └── cardioguard_metrics.json
```

### 5.3 Run Automated Tests

After regenerating the model artifacts, run:

```bash
python -m pytest -q
```

To execute the Week 8 agent tests independently:

```bash
python -m pytest tests/test_week8_agents.py -q
```

The tests evaluate implemented workflow behavior and specification requirements. Passing these tests does not establish clinical validity.

### 5.4 Run the Complete Evaluation Pipeline

```bash
# Week 6: Generate canonical data and train models
python scripts/week6_run.py

# Run automated tests after model generation
python -m pytest -q

# Week 8: Data verification and model-tool execution
python -m scripts.week8_run

# Week 9: Five-agent workflow and decision logs
python -m scripts.week9_run

# Week 10: Predictive and agentic evaluation
python -m scripts.week10_evaluate

# Week 11: Human-in-the-loop evaluation
python -m scripts.week11_run

# Week 12: Verification-order ablation
python -m scripts.week12_ablation
```

For an already-trained submission run, do not rerun Week 6 merely to refresh Week 10–12. Doing so can regenerate the cohort and overwrite the locked model artifacts.

Preserve the original SQLite database and trained models together.

For the saved-cohort consistency evaluation, `src/eval/evaluate.py` must retrieve the saved canonical cohort rather than regenerate it.

The latest paper instead reports the 24-event CardioGuard agentic cohort. Preserve the exact code, configuration, data and locked artifacts for that run to reproduce its reported numbers; the reproduction commands do not by themselves guarantee identical cohorts.

Rebuilding the project on another machine may produce different numerical results if UCI availability, configuration settings or dependency versions differ.

### 5.5 Generate SHAP Explanations

```bash
python -m scripts.week6_show_shap
```

This displays patient-level feature contributions and corresponding plain-language explanations for the trained primary models.

### 5.6 Generate Evaluation Figures

```bash
python -m scripts.week10_draw_figures

python -m scripts.week11_draw_figures
```

### 5.7 Launch the Human-in-the-Loop Dashboard

```bash
python -m src.dashboard.app
```

Open the local Gradio URL displayed in the terminal to inspect the human-review queue and exercise the Approve, Modify and Deny workflow.

The dashboard is a teaching interface and is not connected to a production EHR.

### 5.8 View Evaluation Results

On Windows PowerShell:

```powershell
Get-Content docs\results\week10_evaluation.json

Get-Content docs\results\week11_hitl.json

Get-Content docs\results\week12_ablation.json
```

To open the Week 10 results in VS Code:

```powershell
code docs\results\week10_evaluation.json
```

### 5.9 Generated Evaluation Files

| Output | Description |
|---|---|
| [Week 8 Decision Logs](docs/results/week8_decision_log_example.json) | Data verification and model-tool examples |
| [Week 9 Agent Metrics](docs/results/week9_agent_metrics.json) | Scripted workflow performance |
| [Week 9 Decision Logs](docs/results/week9_decision_log_example.json) | Escalation, explanations and audit examples |
| [Week 10 Evaluation](docs/results/week10_evaluation.json) | Layer A, Layer B and subgroup performance |
| [Week 11 HITL Results](docs/results/week11_hitl.json) | Scripted clinician override evaluation |
| [Week 12 Ablation](docs/results/week12_ablation.json) | Verification ordering and model-only comparison |

## 6. Research Questions and Hypotheses

The project evaluates three primary hypotheses.

| Hypothesis | Research Question |
|---|---|
| H1 — Verification ordering | Does verification before imputation improve the detection and recording of incomplete clinical information? |
| H2 — Agentic augmentation | Can the agentic workflow add verification, escalation and audit capabilities without changing the underlying model predictions? |
| H3 — Acute versus chronic escalation | Do acute and chronic clinical settings exhibit different verification and escalation patterns despite sharing the same agentic architecture? |

Additional considerations include:

- Clinical data missingness and reliability.
- Model-comparator disagreement.
- Explainability and traceability.
- Human oversight and clinician workload.
- Open-source versus enterprise deployment.
- Clinical validation and regulatory lifecycle requirements.

See [Research Goals and Hypotheses](docs/hypotheses_and_research_goals.md).

## 7. Key Findings

The following values are taken from the latest paper Results and Discussion.

Layer A and Layer B are reported separately because the CardioGuard outcome distributions differ. Each evaluation uses 113 records per track.

### 7.1 Layer A — Predictive Performance

#### Sepsis-SAGE (35 Positive Events)

| Model | AUROC | AUPRC | Brier Score | Sensitivity | Specificity |
|---|---:|---:|---:|---:|---:|
| XGBoost (Primary) | **0.6059** | **0.4678** | 0.2230 | **0.3714** | 0.7692 |
| Logistic Regression | 0.5220 | 0.3334 | 0.2271 | 0.3429 | 0.7179 |
| Random Forest | 0.5579 | 0.4167 | **0.2132** | **0.3714** | 0.7179 |
| qSOFA | 0.5604 | 0.3683 | 0.2488 | 0.1429 | **0.9615** |

XGBoost achieved the highest AUROC and AUPRC among the evaluated Sepsis-SAGE approaches.

Random Forest achieved the lowest Brier score, while Random Forest and XGBoost shared the highest sensitivity of 37.14%.

At the pre-specified probability threshold of 0.35, XGBoost identified 13 of the 35 positive cases, compared with five identified by qSOFA.

XGBoost produced 18 false positives compared with three from qSOFA. Overall discriminatory performance remained limited.

#### CardioGuard (28 Positive Events)

| Model | AUROC | AUPRC | Brier Score | Sensitivity | Specificity |
|---|---:|---:|---:|---:|---:|
| Random Forest (Primary) | 0.5382 | 0.2828 | **0.1931** | 0.0000 | **0.9882** |
| Logistic Regression | 0.4962 | 0.2524 | 0.2114 | 0.0714 | 0.8824 |
| XGBoost | **0.5718** | **0.3160** | 0.2058 | 0.1429 | 0.8824 |
| PCE | 0.5143 | 0.2768 | 0.2139 | **0.5714** | 0.5059 |

Random Forest achieved the lowest Brier score and highest specificity, while XGBoost achieved the highest AUROC and AUPRC.

At the pre-specified threshold of 0.50, Random Forest did not identify any of the 28 positive cases.

In comparison, PCE identified 16 positive cases at the configured threshold of 0.075.

These findings demonstrate the limitations of relying exclusively on machine learning classification thresholds and motivate the inclusion of clinical comparators in the escalation workflow.

The qSOFA score was normalized to score/3 for probability-like metrics. Neither that normalization nor the PCE Brier score against synthetic labels establishes clinical calibration.

### 7.2 Threshold-dependent Classification Performance

| Metric | Sepsis XGBoost | qSOFA | Cardio Random Forest | PCE |
|---|---:|---:|---:|---:|
| Decision threshold | 0.35 | ≥ 2 | 0.50 | ≥ 0.075 |
| True positives | 13 | 5 | 0 | 16 |
| True negatives | 60 | 75 | 84 | 43 |
| False positives | 18 | 3 | 1 | 42 |
| False negatives | 22 | 30 | 28 | 12 |
| Accuracy | 0.6460 | 0.7080 | 0.7434 | 0.5221 |
| Precision (PPV) | 0.4194 | 0.6250 | 0.0000 | 0.2759 |
| NPV | 0.7317 | 0.7143 | 0.7500 | 0.7818 |
| F1-score | 0.3939 | 0.2326 | 0.0000 | 0.3721 |
| Balanced accuracy | 0.5703 | 0.5522 | 0.4941 | 0.5387 |

The Random Forest model achieved higher overall accuracy than PCE but lower balanced accuracy because it failed to identify positive cases at its pre-specified threshold.

This illustrates why accuracy alone provides an incomplete evaluation of clinical prediction models.

### 7.3 Layer B — Agentic Performance

| Metric | Sepsis-SAGE | CardioGuard |
|---|---:|---:|
| Evaluated records | 113 | 113 |
| Positive events | 35 | 24 |
| Direct model AUROC | 0.6059 | 0.6877 |
| Agent-mediated AUROC | 0.6059 | 0.6877 |
| AUROC difference | 0.000000 | 0.000000 |
| Maximum probability difference | 0.000000 | 0.000000 |
| Human-review cases | 66 | 62 |
| Human-review rate | 58.41% | 54.87% |
| Observation cases | 47 | 33 |
| Observation rate | 41.59% | 29.20% |
| Clinician notification cases | 0 | 18 |
| Clinician notification rate | 0.00% | 15.93% |
| Verification failures | 6 | 10 |
| Verification failure rate | 5.31% | 8.85% |
| Model-tool failures | 0 | 0 |
| Audit records written | 113 | 113 |
| Audit-record generation rate | 100% | 100% |
| Separate QC agent | Not evaluated | Not evaluated |

The direct and agent-mediated AUROCs and probabilities were identical within each Layer B cohort.

The additional contribution of the agentic layer was verification, condition-specific escalation, human-review routing, explanation and structured audit logging rather than an improvement in predictive discrimination.

The CardioGuard Layer A AUROC (0.5382) and Layer B direct AUROC (0.6877) refer to different cohorts and must not be interpreted as a performance gain from agents.

Audit-record generation does not independently establish audit-field completeness or clinical correctness.

The separate quality-control agent was not executed.

### 7.4 Acute Versus Chronic Escalation

| Rank | Sepsis-SAGE Reason | Count | CardioGuard Reason | Count |
|---|---|---:|---|---:|
| 1 | High predicted sepsis risk | 31 | High PCE risk | 57 |
| 2 | Ambiguous sepsis risk | 30 | Comparator disagreement | 57 |
| 3 | qSOFA ≥ 2 | 8 | Intermediate PCE risk | 21 |
| 4 | Verification failed | 6 | Verification failed | 10 |

Reason codes are not mutually exclusive.

Sepsis-SAGE escalation was dominated by predicted risk and acute physiology, while CardioGuard escalation was dominated by clinical comparator results and model-comparator disagreement.

CardioGuard also had an additional clinician-notification route.

The chronic track recorded more verification failures, while the acute track recorded a slightly higher human-review rate.

These findings provide descriptive evidence that the shared architecture exhibits different escalation patterns across the two clinical settings. They do not establish equivalent clinical workload or comparative clinical safety.

### 7.5 Subgroup Analysis

Predictive and agentic performance were evaluated across hospital, age and comorbidity subgroups.

#### Sepsis-SAGE

| Subgroup | N | Events | AUROC | Human Review (%) | Verification Failure (%) |
|---|---:|---:|---:|---:|---:|
| **Hospital** | | | | | |
| Hospital A | 35 | 11 | 0.708 | 51.43 | 0.00 |
| Hospital B | 42 | 17 | 0.664 | 57.14 | 11.90 |
| Hospital C | 36 | 7 | 0.473 | 66.67 | 2.78 |
| **Age group** | | | | | |
| Under 50 | 14 | 2 | 0.750 | 35.71 | 7.14 |
| 50–64 | 45 | 13 | 0.627 | 68.89 | 0.00 |
| 65–74 | 32 | 12 | 0.613 | 59.38 | 9.38 |
| 75 and above | 22 | 8 | 0.536 | 50.00 | 9.09 |
| **Comorbidity burden** | | | | | |
| No comorbidities | 20 | 6 | 0.643 | 50.00 | 5.00 |
| One comorbidity | 24 | 5 | 0.842 | 66.67 | 0.00 |
| Two or more | 69 | 24 | 0.571 | 57.97 | 7.25 |
| **Overall** | **113** | **35** | **0.606** | **58.41** | **5.31** |

Hospital A achieved the highest hospital-level AUROC of 0.708, followed by Hospital B (0.664) and Hospital C (0.473).

Verification failures were concentrated in Hospital B, while Hospital C had the highest human-review rate.

The highest age-group AUROC was observed among patients younger than 50 years, although this subgroup contained only two positive events.

Patients with one comorbidity achieved an AUROC of 0.842.

#### Sepsis-SAGE Lactate Missingness

| Hospital | Total Records | Missing Lactate | Missingness (%) | Hold-out Verification Failure (%) |
|---|---:|---:|---:|---:|
| Hospital A | 161 | 5 | 3.11 | 0.00 |
| Hospital B | 146 | 17 | 11.64 | 11.90 |
| Hospital C | 143 | 11 | 7.69 | 2.78 |
| **Overall** | **450** | **33** | **7.33** | **5.31** |

Lactate missingness was measured across the full synthetic sepsis cohort of 450 records, whereas verification failures were calculated using the hold-out cohort of 113 records.

Hospital B had the highest lactate missingness rate of 11.64%.

Five of the six Sepsis-SAGE verification failures occurred at Hospital B.

The concentration of missingness and verification failures at the same synthetic hospital illustrates a potential data-quality mechanism but does not independently establish causality.

#### CardioGuard (Layer B Cohort)

| Subgroup | N | Events | AUROC | Human Review (%) | Verification Failure (%) |
|---|---:|---:|---:|---:|---:|
| **Hospital** | | | | | |
| Hospital A | 35 | 9 | 0.825 | 51.43 | 11.43 |
| Hospital B | 44 | 8 | 0.649 | 59.09 | 6.82 |
| Hospital C | 34 | 7 | 0.556 | 52.94 | 8.82 |
| **Age group** | | | | | |
| Under 50 | 17 | 2 | 0.100 | 17.65 | 11.76 |
| 50–64 | 76 | 16 | 0.697 | 53.95 | 5.26 |
| 65–74 | 16 | 5 | 0.745 | 87.50 | 25.00 |
| 75 and above | 4 | 1 | 0.667 | 100.00 | 0.00 |
| **Comorbidity burden** | | | | | |
| No comorbidities | 39 | 8 | 0.690 | 38.46 | 5.13 |
| One comorbidity | 53 | 7 | 0.637 | 54.72 | 15.09 |
| Two or more | 21 | 9 | 0.611 | 85.71 | 0.00 |
| **Overall** | **113** | **24** | **0.688** | **54.87** | **8.85** |

Hospital A achieved the highest AUROC of 0.825 and the highest hospital-level verification failure rate of 11.43%.

Hospital B had the highest human-review rate of 59.09%.

Human-review rates increased across age groups, from 17.65% among patients younger than 50 years to 87.50% among patients aged 65–74 years.

The subgroup aged 75 years and above contained only four patients and one positive event, limiting the reliability of its observed AUROC and review rate.

Human-review rates also increased with comorbidity burden, from 38.46% among patients without comorbidities to 85.71% among patients with two or more comorbidities.

The subgroup findings are descriptive because of the synthetic hospital identifiers, small sample sizes and limited positive event counts.

They should not be interpreted as evidence of real-world institutional or demographic disparities.

### 7.6 Verification-Order Ablation (H1)

The Week 12 ablation compared two agent orderings:

```text
Official ordering:
Data Verification → Imputation → Risk Scoring

Swapped ordering:
Imputation → Data Verification → Risk Scoring
```

#### Missing-Lactate Teaching Vignette

| Outcome | Official Ordering | Swapped Ordering | Model Alone |
|---|---|---|---|
| Missing lactate detected | Yes | No | N/A |
| Verification passed | No | Yes | N/A |
| Predicted probability | 0.6079 | 0.5978 | 0.6079 |
| Model tool successful | Yes | Yes | Yes |
| Human-review route | Yes | Yes | N/A |
| Verification failure recorded | Yes | No | N/A |
| High-risk reason recorded | Yes | Yes | N/A |
| qSOFA ≥ 2 reason recorded | Yes | Yes | N/A |
| Audit record generated | Yes | Yes | N/A |
| Automatic clinical action | No | No | No |

Performing imputation before verification concealed the missing lactate measurement.

Although both configurations routed the patient for human review, only the official ordering retained the original data-quality concern.

The standalone model produced a probability of 0.6079 but did not provide a verification failure flag or escalation route.

#### Hold-out Ablation Results

| Metric (60 Records per Track) | Official Ordering | Swapped Ordering |
|---|---:|---:|
| Sepsis-SAGE verification failures | 3 (5.00%) | 0 (0.00%) |
| Sepsis-SAGE human-review cases | 34 (56.67%) | 33 (55.00%) |
| CardioGuard verification failures | 5 (8.33%) | 5 (8.33%) |

Stale vital signs and outdated clinical visits remained detectable under both orderings because the relevant freshness fields were not replaced by the imputation operation.

These results support H1 under the tested conditions.

See [Week 12 Ablation Results](docs/results/week12_ablation.json).

### 7.7 Predictive Fidelity (H2)

The direct and agent-mediated predictions were identical within each clinical track during the reported Layer B evaluation.

| Track | Direct AUROC | Agent AUROC | Maximum Probability Difference |
|---|---:|---:|---:|
| Sepsis-SAGE | 0.6059 | 0.6059 | 0.000000 |
| CardioGuard | 0.6877 | 0.6877 | 0.000000 |

The agent layer preserved predictive performance while adding:

- Explicit verification of raw clinical information.
- Condition-specific escalation.
- Human-review routing.
- Handling of unavailable model tools.
- Recorded decision reasons.
- Explainability.
- Structured audit logging.

A stale-vitals vignette was routed for human review despite a low predicted probability of 0.1231.

An unavailable-model vignette also triggered human review without inventing a model probability.

These findings support the workflow augmentation and predictive fidelity components of H2.

They do not establish that the agentic architecture improves patient outcomes.

#### CardioGuard Visit-Staleness Vignette

A 70-year-old teaching patient had a most recent clinical visit that occurred 500 days earlier, exceeding the pre-specified freshness threshold of 365 days.

| Outcome | Result |
|---|---|
| Days since last visit | 500 |
| Visit freshness threshold | 365 |
| Missing required fields | None |
| Stale visit detected | Yes |
| Verification passed | No |
| Random Forest probability | 0.3060 |
| Random Forest threshold | 0.50 |
| PCE risk estimate | 0.1396 |
| PCE threshold | 0.075 |
| Comparator disagreement | Yes |
| Final route | Human review |
| Audit record generated | Yes |
| Automatic clinical action | No |

The patient was routed for human review because of verification failure, high PCE risk and comparator disagreement.

Reversing the order of verification and imputation did not change the verification status, predicted probability or routing decision.

Unlike the missing-lactate Sepsis-SAGE vignette, visit staleness was not concealed by imputation because the visit-age field was not replaced.

### 7.8 Acute Versus Chronic Differences (H3)

The comparative results demonstrate different verification and escalation signatures across the two clinical tracks.

| Characteristic | Sepsis-SAGE | CardioGuard |
|---|---|---|
| Clinical setting | Acute ICU care | Chronic cardiovascular risk assessment |
| Vital-sign freshness | 4 hours | Not applicable |
| Laboratory freshness | 24 hours | Not applicable |
| Visit freshness | Not applicable | 365 days |
| Main escalation triggers | High and ambiguous model risk, qSOFA | High PCE risk and comparator disagreement |
| Human-review rate | 58.41% | 54.87% |
| Verification failure rate | 5.31% | 8.85% |
| Highest hospital verification failure rate | Hospital B | Hospital A |
| Observation cases | 47 | 33 |
| Clinician notification cases | 0 | 18 |
| Audit-record generation | 100% | 100% |
| Automatic clinical actions | None | None |

These findings provide descriptive support for H3 under the evaluated synthetic conditions.

The higher verification failure rate in CardioGuard does not necessarily indicate poorer clinical data quality because the two tracks use different verification requirements and synthetic patient records.

### 7.9 Scripted Agent and HITL Evaluation

The earlier Week 9 evaluation examined seven scripted teaching cases.

| Metric | Result |
|---|---:|
| Teaching cases | 7 |
| Task completion rate | 100% |
| Tool-call correctness | 100% |
| Escalation policy agreement | 100% |
| Flagged hallucination rate | 0% |

Policy agreement measures whether the routes match the recorded escalation reasons.

These scripted results are not equivalent to clinical validation, clinician agreement or improved predictive performance.

The latest paper reports the following human-in-the-loop actions across seven scripted teaching cases.

| Clinician Action | Count |
|---|---:|
| Approve | 2 |
| Modify | 2 |
| Deny | 3 |
| **Total** | **7** |

These results demonstrate the clinician override workflow but do not represent actual clinician chart reviews.

### 7.10 Runtime and Computational Cost

The median local execution time was **65.7 milliseconds across 126 runs**.

| Metric | Result |
|---|---|
| Median execution time | 65.7 ms |
| Number of timed executions | 126 |
| Workflow | Sequential Python agents |
| LLM implementation | Mock LLM |
| External LLM API calls | None |
| Token costs | Not measured |
| Cloud service costs | Not measured |
| Hospital-scale performance | Not evaluated |

The measured execution time cannot be directly compared with agentic systems that rely on multiple external LLM calls.

The project did not measure production EHR latency, token costs, cloud service charges or performance under hospital-scale workloads.

The reported latency is not a production clinical response-time benchmark.

See:

- [Week 10 Evaluation](docs/results/week10_evaluation.json)
- [Week 11 HITL Results](docs/results/week11_hitl.json)
- [Week 12 Ablation Results](docs/results/week12_ablation.json)

Ensure the committed results correspond to the experimental run reported in the paper.

## 8. Model Explainability

The project incorporates patient-level SHAP explanations to describe the contribution of individual features to the fitted model predictions.

The explanation workflow also generates plain-language summaries containing the model probability, clinical comparator and relevant decision reasons.

### 8.1 Sepsis-SAGE Example

A synthetic hold-out patient with ID 189 and a positive sepsis outcome received an XGBoost probability of 0.8470, while the qSOFA score was one.

| Characteristic | Result |
|---|---|
| Patient ID | 189 |
| Actual synthetic outcome | Positive |
| XGBoost probability | 0.8470 |
| Model threshold | 0.35 |
| qSOFA score | 1 |
| qSOFA threshold | 2 |
| Model-comparator disagreement | Yes |

The eight largest reported positive feature contributions were:

| Feature | Patient Value | Contribution |
|---|---:|---:|
| Systolic blood pressure | 113.019 | +0.7583 |
| Respiratory rate | 22.885 | +0.4392 |
| Mean arterial pressure | 90.044 | +0.3674 |
| Age | 72.330 | +0.2917 |
| Heart rate | 70.236 | +0.2900 |
| Creatinine | 0.558 | +0.2450 |
| Temperature | 37.109 | +0.1608 |
| Platelets | 185.499 | +0.0342 |

Systolic blood pressure had the largest positive contribution, followed by respiratory rate, mean arterial pressure, age and heart rate.

Some feature contributions aligned with clinical risk indicators, while others were less readily interpreted from the patient measurements alone.

The explanation illustrates the behavior of the fitted model and its disagreement with the clinical comparator.

#### Plain-language Explanation

> sepsis_sage: model probability 0.847. Comparator=1.0. sbp=113.02 raised the score (+0.758). resp_rate=22.88 raised the score (+0.439). map=90.04 raised the score (+0.367). age=72.33 raised the score (+0.292). heart_rate=70.24 raised the score (+0.290). This describes the fitted model, not a diagnosis. Teaching prototype.

### 8.2 CardioGuard Example

In the earlier Week 9 teaching log, a 62-year-old teaching patient received a Random Forest probability of 0.4228 and a PCE estimate of 0.3291.

This example is retained separately from the latest paper results.

The patient was routed for human review because of high PCE risk and comparator disagreement.

| Feature | Patient Value | SHAP Contribution |
|---|---:|---:|
| Age | 62.00 | +0.101 |
| Systolic blood pressure | 148.00 | +0.035 |
| HbA1c | 7.10 | +0.031 |
| HDL cholesterol | 42.00 | -0.014 |
| Diabetes | 1.00 | +0.011 |

Feature contributions describe the fitted model and should not be interpreted as causal relationships or clinical diagnoses.

## 9. Human-in-the-Loop

The human-in-the-loop workflow is implemented using a local Gradio dashboard.

Cases routed for human review can receive one of three clinician decisions:

| Decision | Description |
|---|---|
| Approve | Accept the proposed recommendation for the teaching workflow. |
| Modify | Modify permitted recommendation fields and record a reason. |
| Deny | Reject the recommendation and record a reason. |

```mermaid
flowchart TD
    A[Agentic recommendation] --> B{Human review required?}
    B -->|Yes| C[Gradio review interface]
    B -->|No| D[Record configured route]
    C --> E[Approve]
    C --> F[Modify]
    C --> G[Deny]
    E --> H[Audit clinician decision]
    F --> H
    G --> H
    D --> I[No automatic clinical action]
    H --> I
```

Clinician decisions and overrides are recorded for traceability.

The human-in-the-loop evaluation recorded two Approve, two Modify and three Deny decisions across seven scripted teaching cases.

The evaluated clinician actions are scripted teaching interactions, not evidence of real-world clinician agreement or improved patient outcomes.

Throughout the evaluated workflows:

- `auto_acted = False`
- `ehr_write = False`
- `order_placed = False`

Additional documentation:

- [HITL Clinician Workflow](docs/guides/hitl_clinician_workflow.md)
- [Week 11 HITL Evaluation](docs/results/week11_hitl.json)

## 10. Open-source Versus Enterprise Deployment

The implemented prototype uses open-source Python libraries, configurable agent logic, local data storage, a Gradio dashboard and structured JSONL audit logs.

Open-source tools provided control over the predictive models, escalation policies and audit records without requiring paid external LLM API calls.

The enterprise comparison considers:

- Implementation and maintenance costs.
- HIPAA and Business Associate Agreement (BAA) requirements.
- Clinical interoperability.
- Security and access controls.
- Monitoring and observability.
- Model and policy change control.
- Integration with existing clinical workflows.
- Vendor lock-in.
- Scalability and infrastructure requirements.

Enterprise platforms such as Microsoft Azure, AWS and Google Cloud could provide additional services for security, monitoring and EHR integration.

However, these services may introduce additional costs and dependence on specific vendors.

No enterprise agent platform or production EHR integration was implemented or validated as part of this prototype.

Both open-source and enterprise approaches would require appropriate data protection, integration testing and clinical validation before deployment.

See the [Enterprise vs. Open-source Memo](docs/enterprise_vs_opensource_memo.md).

## 11. Repository Structure

```text
STUDENT_cdss_agentic_ai_project/
│
├── config/
│   └── config.yaml
│
├── src/
│   ├── data/
│   ├── models/
│   ├── agents/
│   ├── eval/
│   ├── dashboard/
│   └── utils/
│
├── scripts/
│   ├── week6_run.py
│   ├── week6_show_shap.py
│   ├── week8_run.py
│   ├── week9_run.py
│   ├── week10_evaluate.py
│   ├── week10_draw_figures.py
│   ├── week11_run.py
│   ├── week11_draw_figures.py
│   └── week12_ablation.py
│
├── notebooks/
│
├── tests/
│
├── datasets/
│   └── README.md
│
├── artifacts/
│   ├── models/
│   ├── logs/
│   └── cdss_week6.sqlite
│
├── docs/
│   ├── paper/
│   ├── presentation/
│   ├── figures/
│   ├── results/
│   ├── guides/
│   └── enterprise_vs_opensource_memo.md
│
├── requirements.txt
├── .env.example
└── README.md
```

| Directory | Purpose |
|---|---|
| `config/` | Model, data and escalation policy configuration |
| `src/data/` | Data generation, canonical cohorts and data access |
| `src/models/` | Model training, clinical comparators and explainability |
| `src/agents/` | Five-agent clinical decision support workflow |
| `src/eval/` | Predictive evaluation, agentic evaluation and ablation |
| `src/dashboard/` | Human-in-the-loop interface |
| `scripts/` | Executable training and evaluation workflows |
| `notebooks/` | Interactive development and analysis |
| `tests/` | Automated tests |
| `datasets/` | Dataset instructions and local data |
| `artifacts/` | Generated models, database and audit logs |
| `docs/` | Research paper, figures, results, memo and presentation |

Generated artifacts may not be committed to the repository and should be regenerated using the reproduction instructions.

## 12. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core implementation |
| pandas | Data manipulation and preprocessing |
| NumPy | Numerical computation |
| scikit-learn | Machine learning, preprocessing and evaluation |
| XGBoost | Sepsis-SAGE primary predictive model |
| SHAP | Patient-level model explainability |
| Joblib | Model serialization and loading |
| SQLite | Canonical data and model metrics storage |
| PostgreSQL | MIMIC-IV data-access infrastructure |
| Gradio | Human-in-the-loop interface |
| YAML | Configuration and policy management |
| JSON / JSONL | Evaluation results and audit records |
| Matplotlib | Evaluation figures |
| pytest | Automated testing |
| Git and GitHub | Version control and project documentation |

## 13. Limitations and Clinical Non-use

The project has the following limitations:

- Model development and evaluation primarily used synthetic patient records.
- Synthetic outcomes are not clinically adjudicated Sepsis-3 or observed 10-year ASCVD outcomes.
- Both primary models demonstrated limited discriminatory performance in the baseline evaluation.
- CardioGuard baseline and agentic results are from different cohorts, containing 28 and 24 positive events, respectively.
- Training-data independence for the regenerated CardioGuard evaluation is not established by the available results.
- Small subgroup sample sizes limit the reliability of subgroup comparisons.
- The original training implementation did not preserve complete train/test manifests.
- Only five of the eight proposed agents were implemented and evaluated.
- Diagnosis Support, Treatment and Medication Safety, and Validation and Quality Control remain future work.
- Major medication-interaction detection was not evaluated.
- The effect of a six-hour time-series model on escalation routing was not established by the reported snapshot experiments.
- Scripted clinician decisions do not establish real-world clinician agreement.
- Audit-record generation does not independently establish audit completeness or clinical correctness.
- External LLM token costs, cloud service charges and hospital-scale performance were not measured.
- No prospective or multi-site clinical validation was performed.
- No production EHR integration, BAA or regulatory clearance is claimed.

Although MIMIC-IV 3.1 was obtained and loaded into PostgreSQL, only selected ICU records were used for workflow testing rather than full clinical model validation.

A production implementation would require validated clinical endpoints, independent clinical evaluation, security and privacy controls, governance, interoperability testing, documentation and ongoing lifecycle monitoring.

This repository is strictly an educational research prototype.

It must not be used to diagnose patients, prescribe medications, place clinical orders or replace professional clinical judgment.

## 14. Conclusion

This project demonstrates the technical feasibility of applying a shared agentic clinical decision support architecture across acute and chronic clinical settings.

The agentic workflow preserved the predictions of the underlying locked machine learning models while adding data verification, condition-specific escalation, human-review routing, explainability and audit logging.

The verification-order ablation demonstrated that performing imputation before verification could conceal incomplete clinical information, supporting H1 under the tested conditions.

The identical direct and agent-mediated predictions within each Layer B cohort support H2 as predictive fidelity and workflow augmentation rather than an improvement in predictive discrimination.

The comparative evaluation also identified different escalation patterns between Sepsis-SAGE and CardioGuard, providing descriptive support for H3 and illustrating the importance of adapting clinical decision support policies to the characteristics of each clinical setting.

The findings support further investigation of agentic clinical decision support as a mechanism for augmenting clinical workflows rather than replacing clinical judgment or improving predictive performance by itself.

## References and Documentation

- [Comparative Research Paper](docs/paper/Comparison%20of%20Sepsis_SAGE_vs_CardioGuard_Paper.md)
- [Research Goals and Hypotheses](docs/hypotheses_and_research_goals.md)
- [Course Project Guide](SAT5141_Agentic_AI_CDS_Semester_Project.md)
- [Literature Analysis](SAT5141_Literature_Analysis_AgenticAI_Project.md)
- [Enterprise vs. Open-source Memo](docs/enterprise_vs_opensource_memo.md)
- [Evaluation Results](docs/results/)
- [Architecture Figures](docs/figures/)

## License

MIT — see [LICENSE](LICENSE).

Academic work remains the responsibility of the project authors.
