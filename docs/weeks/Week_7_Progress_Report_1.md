# Progress Report 1 — Week 7

**Students:** Suha Khalil, Sandra Igboabuchukwu, Terence Mpofu
**Course.** SAT5141, Fall 2026. Group 1 reference kit.
**Projects.** Sepsis-SAGE (acute ICU) and CardioGuard (chronic ASCVD), one architecture.
**Milestone.** Each student installs PostgreSQL on their own laptop, loads full MIMIC-IV, and adds the UCI-shaped CardioGuard cohort in schema `cdss` on that same local database. Design the agent layer. Do not execute agents. Do not retrain Layer A. There is no shared lab server.

**Updated Milestone**: PostgreSQL was initially installed on a local laptop and subsequently configured on a remote Windows 11 virtual machine (VM). The full MIMIC-IV v3.1 dataset was successfully loaded, along with the UCI-shaped synthetic CardioGuard cohort in the cdss schema of the same PostgreSQL database. The eight-agent architecture was reviewed and verified through architecture tests. Agent execution and retraining of Layer A models are reserved for subsequent stages of the project. 



This file is the filled reference for the design. Counts stay blank here because this repo does not contain MIMIC-IV. After your load finishes, replace the blank table with the numbers from your laptop and add your name. The role table must stay identical to `src/agents/architecture.py`. Group members may help each other debug. Each person still records the counts from `localhost`.

---

## 1. What Week 6 left in place


Layer A represents the non-agentic machine learning baseline. In our implementation, both Sepsis-SAGE and CardioGuard were trained and evaluated using synthetic patient cohorts of 450 records per track, with a stratified 75/25 train-test split and random seed 42. The resulting holdout contained 113 cases per track. These results were obtained from synthetic data and do not represent clinical validation using MIMIC-IV.

| Track | Primary model (YAML) | Holdout AUROC | Clinical comparator |
|---|---|---|---|
| Sepsis-SAGE | XGBoost | 0.606 (sensitivity 0.371, specificity 0.769) | qSOFA ≥ 2 (AUROC 0.560) |
| CardioGuard | Random Forest | 0.538 (sensitivity 0.000, specificity 0.988 at the 0.50 threshold) | PCE ≥ 7.5% (AUROC 0.514) |


Logistic Regression was also evaluated as a baseline model. In our evaluation, it achieved an AUROC of 0.522 for Sepsis-SAGE and 0.496 for CardioGuard, compared with 0.606 for XGBoost and 0.538 for Random Forest, respectively. The primary models remained those specified in the YAML configuration, and the classification thresholds were not adjusted based on test-set performance. CardioGuard's sensitivity of 0 at the 0.50 threshold indicates that the Random Forest did not identify any positive cases at that operating point.


Models on disk, after `python scripts/week6_run.py`:

- `artifacts/models/sepsis_sage_primary.joblib`
- `artifacts/models/cardioguard_primary.joblib`


The original Week 6 reference run included two SHAP examples documented in `docs/results/SHAP.md`: Sepsis-SAGE holdout row 134 (probability 0.781, qSOFA 0) and CardioGuard holdout row 28 (probability 0.466, PCE 0.198). These examples describe the reference models and are separate from the SHAP explanations generated during our own evaluation.


---

## 2. Decision this week

Full MIMIC-IV is the Sepsis-SAGE source, in PostgreSQL, not the demo and not a second SQLite file. UCI moments and the synthetic CardioGuard cohort are schema `cdss` in that same database. The code that creates `cdss` is `src/data/postgres_store.py`. The notebook is `notebooks/week7_one_postgres.ipynb`.

| Choice | Decision | Why |
|---|---|---|
| Database | Postgres on **each student’s laptop and the remote VM ** (`localhost`, database `mimiciv`) | Every student loads full MIMIC-IV and runs the Week 7 Python. A shared server would skip that work. |
| Sepsis source | `mimiciv_hosp` / `mimiciv_icu`, viewed as `cdss.v_mimic_adult_icu` | Full extract. `data.use_mimic_demo` is false. |
| CardioGuard | `cdss.patients`, `source=synthetic_uci_shaped` | MIMIC-IV is the wrong population for 10-year ASCVD. UCI rows are not inserted. |
| UCI | `cdss.uci_moments` | Means that shape the generator. |
| Password | `MIMIC_DB_PASSWORD` in `.env` only | The public repo has `.env.example` with an empty password. |
| Agents | Design only | `AgentPipeline.run` still raises `NotImplementedError`. |

Headline counts are filled by the student after `python scripts/week7_postgres_inspect.py`. The reference kit does not invent them.

**Database in Numbers**

| Quantity | Your database (from the notebook) |
|---|---:|
| `mimiciv_hosp.patients` | 364,627 |
| `mimiciv_icu.icustays` | 94,458 |
| `cdss.v_mimic_adult_icu` | 94,458 |
| `cdss.patients` (CardioGuard) | 450 |
| `cdss.uci_moments` | 4 |
---


## 3. Schema picture

![MIMIC-IV in Postgres](../figures/11_postgres_mimic_iv.png)

Join keys the extract will use later:

- `subject_id` — patient (`patients` → admissions, diagnoses, labs, prescriptions)
- `hadm_id` — hospital admission (`admissions` → ICU stays, diagnoses)
- `stay_id` — one ICU stay, which becomes one canonical sepsis row

Lab itemids: lactate 50813, WBC 51300/51301, creatinine 50912, platelets 51265.
Chart itemids to confirm in `d_items`: heart rate 220045, respiratory rate 220210, arterial SBP 220050, noninvasive SBP 220179, MAP 220052, SpO2 220277, temperature 223761 (°F) or 223762 (°C).

The sketch SQL is `sql/week7_sepsis_cohort_sketch.sql`. It limits the ICD-10 probe to 20 rows. It does not scan `chartevents`.

---

## 4. Agent design

One order for both tracks. Navy roles in the figure are the four the syllabus names. Grey roles support them.

![Message flow](../figures/12_week7_agent_message_flow.png)

```text
data_verification → preprocessing → risk_scoring → diagnosis
  → treatment → validation_qc → escalation → explanation_audit
```

| Order | Role | Syllabus | Reads | Writes | Tools |
|---|---|---|---|---|---|
| 1 | Data Verification | yes | patient | verification | YAML freshness and required fields |
| 2 | Preprocessing | no | patient, verification | preprocessing | `qsofa_points` |
| 3 | Risk Scoring | yes | patient, preprocessing | risk | Week 6 joblibs, `pce_risk` |
| 4 | Diagnosis support | no | patient, risk | diagnosis | ICD-10 / CPT / RxNorm in YAML |
| 5 | Treatment and medication safety | no | patient | treatment | `drug_interactions.csv` |
| 6 | Validation / QC | no | patient, risk | qc | Physiologic bounds |
| 7 | Escalation | yes | verification, risk, treatment, qc | escalation | YAML thresholds |
| 8 | Explanation and audit | yes | verification, risk, escalation, qc | explanation, audit | `shap_explain.plain_language` |

Track differences, still one graph:

- **Sepsis.** Vitals fresh within 4 hours, labs within 24 hours. Score the locked XGBoost. Comparator qSOFA ≥ 2. Human review if the row is incomplete, stale, fails QC, or probability ≥ 0.35.
- **Cardio.** Lipids present and last visit within 365 days. Score the locked random forest and attach PCE. Human review if the visit is stale, lipids are missing, a major interaction is present (ACE inhibitor plus ARB is the teaching example), or PCE ≥ 0.075.

Escalation sets `auto_acted` false on every route. Diagnosis support surfaces codes. It does not assign a new diagnosis. Treatment lists drugs already on the row. It does not place an order. The audit JSON is the source of truth; the sentence is a narration of that JSON.

`tests/test_week7_architecture.py` fails if verification is moved after preprocessing, if the syllabus four change, or if audit is not last.

---

## 5. Enterprise preview (comparison only)

The finished one-page memo is Week 11 (`docs/enterprise_vs_opensource_memo.md`). This preview only says what we will compare, and what we will not build.

| Question | Open-source path in this course | Enterprise platforms (not built) |
|---|---|---|
| What runs the graph? | A Python list, `NODE_ORDER`, later LangGraph on a laptop or Colab | Copilot Studio, Amazon Bedrock Agents, Vertex AI Agent Builder, OpenAI Assistants |
| Who holds the chart? | One Postgres database on a machine we control | A vendor tenant. MIMIC-IV still cannot be uploaded just because a BAA exists. |
| HIPAA / BAA | This prototype has none. It is a class project. | The vendor may offer a BAA. A BAA does not make a student notebook a device. |
| Cost | No API bill while `LLM_PROVIDER=mock` | Per-token or per-agent pricing, plus the time to learn that console |
| Lock-in | The graph is a file in git | The graph often lives in the vendor’s studio |
| Audit | JSON we write | Vendor logs plus the JSON we would still have to keep |

Week 7 does not create accounts on those platforms and does not send a row to an API.

---

## 6. What is deliberately not done

- `AgentPipeline.run` and `run_sequential` (Week 8)
- A LangGraph compile, a Crew wrapper, Gradio, or an LLM call
- Retraining XGBoost or the random forest on full MIMIC-IV
- Copying `chartevents` or `labevents` into `datasets/` or into git
- Changing CardioGuard from synthetic patients to UCI rows
- The finished enterprise memo

---

## 7. Next week

Week 8 implements the loop `for name in NODE_ORDER`, starting with Data Verification and Risk Scoring, reading the Week 6 joblib, and refusing to impute a field the verifier has already flagged as missing. The first coded agents read `cdss` and `mimiciv_*` through the same Postgres connection.
