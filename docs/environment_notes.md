## Week 7 — PostgreSQL Environment

<<<<<<< HEAD
## Week 6 — Baseline Model Training (November 3, 2026)

Week 6 was successfully executed on our Windows 11 remote VM using the Week 6 repository and the existing Python virtual environment from Week 7. The training pipeline generated the Sepsis-SAGE and CardioGuard baseline models, evaluation metrics, and SHAP explanations.

### Environment and configuration

| Item | Value |
|---|---|
| OS | Windows 11 remote VM, accessed through Remote Desktop |
| Python version | Python 3.9.13 (Week 7 `.venv`) |
| Execution platform | VS Code with PowerShell terminal |
| Repository | `Week_6_STUDENT_cdss_agentic_ai_project-main` |
| Execution date | November 3, 2026 |
| Training command | `python -m src.main --mode train` |
| Random seed | 42 |
| Full MIMIC-IV | Disabled (`use_full_mimic: false`) |
| MIMIC-IV demo | Enabled (`use_mimic_demo: true`); 100 demo records loaded |
| Synthetic dataset | 900 patients: 450 Sepsis-SAGE and 450 CardioGuard |
| Model training data | Synthetic patients; MIMIC-IV demo records were not used for model fitting |
| LLM provider | Not used in Week 6 |
| XGBoost abort? | No. XGBoost completed successfully |
| Gradio launched? | No. Dashboard development is scheduled for Week 11 |
| Run ID | `week6_20261103T221529Z` |

### Model evaluation results

The following results were obtained from our own Week 6 execution, using synthetic training cohorts and stratified hold-out evaluation.

| Track | Model | AUROC | AUPRC | Brier | Sensitivity | Specificity |
|---|---|---:|---:|---:|---:|---:|
| Sepsis-SAGE | XGBoost (primary) | 0.606 | 0.468 | 0.223 | 0.371 | 0.769 |
| Sepsis-SAGE | Logistic Regression | 0.522 | 0.333 | 0.227 | 0.343 | 0.718 |
| Sepsis-SAGE | Random Forest | 0.558 | 0.417 | 0.213 | 0.371 | 0.718 |
| Sepsis-SAGE | qSOFA >= 2 (comparator) | 0.560 | — | — | 0.143 | 0.962 |
| CardioGuard | Random Forest (primary) | 0.538 | 0.283 | 0.193 | 0.000 | 0.988 |
| CardioGuard | Logistic Regression | 0.496 | 0.252 | 0.211 | 0.071 | 0.882 |
| CardioGuard | XGBoost | 0.572 | 0.316 | 0.206 | 0.143 | 0.882 |
| CardioGuard | PCE >= 0.075 (comparator) | 0.514 | — | — | 0.571 | 0.506 |

The Sepsis-SAGE hold-out set contained 113 observations with 35 positive events, while the CardioGuard hold-out set contained 113 observations with 28 positive events.

### SHAP explanations

SHAP explanations were successfully generated for both primary models.

- **Sepsis-SAGE:** The example patient received a predicted probability of 0.847. The main positive SHAP contributors included systolic blood pressure, respiratory rate, mean arterial pressure, age, and heart rate.
- **CardioGuard:** The example patient received a predicted probability of 0.510. The main positive SHAP contributors included age, HDL cholesterol, total cholesterol, and systolic blood pressure.

These explanations describe the behavior of the trained models and should not be interpreted as clinical diagnoses.

### Saved artifacts

The following four files were generated and verified in `artifacts/models/`:

| File | Size (bytes) |
|---|---:|
| `sepsis_sage_primary.joblib` | 219,461 |
| `cardioguard_primary.joblib` | 865,209 |
| `sepsis_sage_metrics.json` | 632 |
| `cardioguard_metrics.json` | 622 |

### Additional notes

- Both tracks completed model training, evaluation, and SHAP explanation generation without reported errors.
- The PCE vignette and qSOFA calculation checks completed successfully.
- The Sepsis-SAGE XGBoost AUROC (0.606) differed slightly from our partner's earlier run (0.596). The alternative model results were consistent.
- CardioGuard's primary Random Forest model had sensitivity of 0.000 on the hold-out set, highlighting a limitation that needs further investigation.
- Week 6 evaluated predictive models only. Agent-level performance metrics will be developed in later weeks.
- These results are based on synthetic patient data and should not be interpreted as validated clinical performance on the full MIMIC-IV dataset.



## Week 7 Postgres (fill on your laptop)

Each student fills this table for the laptop that ran the load. Leave the counts blank in any copy you push. `python scripts/week7_postgres_inspect.py` and `python scripts/week7_load_postgres.py` print them. Do not commit `artifacts/postgres_inventory.md`.

| Item | Value |
|---|---|
| OS (Windows, Linux, or macOS, plus version) | Windows 11 |
| Postgres host | `localhost` on the remote Windows 11 VM |
| Database / user | `mimiciv` / `mimic` |
| MIMIC-IV version you loaded | 3.1 |
| `patients` count | 364627 |
| `icustays` count | 94458 |
| Adult ICU stays (`cdss.v_mimic_adult_icu`) | 94458|
| `cdss.patients` | 450 with the default YAML, after `week7_load_postgres.py` |
| `mimiciv_derived` built? | Yes - MIT -LCP derived concepts built successfully including sepsis3, sofa, suspicion_of_infection, and vasoactive_agent, mimiciv_derived.sepsis3 contained 41,296 rows|
| Password location | `.env` only |


### Cleveland Statistics Used for Synthetic CardioGuard Generation

| Feature | Value |
|---|---:|
| Mean age | 54.4389 years |
| Male proportion | 0.679868 (67.99%) |
| Mean resting systolic blood pressure | 131.6898 mmHg |
| Mean total cholesterol | 246.6931 mg/dL |


| Derived data | Value |
|---|---|
| `mimiciv_derived` built? | Yes |
| `mimiciv_derived.sepsis3` records | 41,296 |
| Unique Sepsis-3 patients | 31,911 |
| ICU stays not in Sepsis-3 | 53,162 |


**Challenge.** If a teammate cannot reproduce your AUROC, which three facts from this page would you send first?
Answer :
1. Python version and execution environment.
2. Dataset version, cohort source, and patient counts.
3. Model configuration and random seed (including seed 42 for synthetic data)



## Week 8 — Agent v1 Implementation and Testing (November 3, 2026)

Week 8 was completed in the consolidated `cdss_research_project` repository. We integrated the Data Verification, Preprocessing, and Risk Scoring agents and tested them using teaching patients and three sample records extracted from MIMIC-IV 3.1.

### Environment and configuration

| Item | Value |
|---|---|
| OS | Windows 11 remote VM |
| Python version | 3.9.13 |
| Execution platform | VS Code, PowerShell, and Jupyter notebook |
| Python environment | Week 7 `.venv`, reused for Week 8 |
| Jupyter kernel | `cdss-week8` — CDSS Python 3.9 (Week 8) |
| Main repository | `cdss_research_project` |
| MIMIC-IV version | 3.1 |
| MIMIC-IV source | Local CSV files at `C:\MIMIC-IV\MIMIC-IV` |
| PostgreSQL | Existing local `mimiciv` database; connection verified previously |
| Model artifacts | Week 6 Sepsis-SAGE XGBoost and CardioGuard Random Forest |
| Model retraining | Not performed in Week 8 |
| LLM provider | Not used in the Week 8 three-agent workflow |
| Automatic clinical action | Disabled (`auto_acted=False`) |

### Agent implementation

Three agents were integrated and executed in sequence:

1. **Data Verification:** Checks missing patient measurements and outdated clinical information.
2. **Preprocessing:** Prepares model inputs and records any imputed fields.
3. **Risk Scoring:** Loads the previously trained Week 6 models and generates risk probabilities.

The workflow uses `AgentPipeline` in `src/agents/graph.py`. Escalation and Explanation/Audit are not implemented as part of this Week 8 execution.

### MIMIC-IV sample preparation

We modified `scripts/week8_mimic_samples.py` to read existing MIMIC-IV 3.1 CSV files directly from `C:\MIMIC-IV\MIMIC-IV`, avoiding duplication of the full dataset.

The script successfully generated three adult ICU sample records and saved them to `artifacts/week8_mimic_samples.json`.

The samples included demographic and admission-related information. Vital signs and laboratory measurements were intentionally left missing to test the Data Verification agent. Original MIMIC-IV `subject_id` values were not included in the generated sample output.

### Agent execution results

The command `python scripts/week8_run.py` successfully processed five teaching patients and three MIMIC-IV sample records.

| Patient | Verification | Tool success | Risk probability |
|---|---|---|---:|
| TEACH_S_COMPLETE | Passed | True | 0.3722 |
| TEACH_S_MISSING_LACTATE | Failed | True | 0.6079 |
| TEACH_S_STALE_VITALS | Failed | True | 0.1231 |
| TEACH_C_COMPLETE | Passed | True | 0.4228 |
| TEACH_C_STALE_VISIT | Failed | True | 0.3060 |
| MIMIC_SAMPLE_1 | Failed | True | 0.3601 |
| MIMIC_SAMPLE_2 | Failed | True | 0.3304 |
| MIMIC_SAMPLE_3 | Failed | True | 0.4596 |

The missing-lactate teaching case retained `verify=False` and recorded `imputed=['lactate']`, even though the model produced a prediction.

All three MIMIC-IV sample records failed verification because their required clinical measurements were missing. Their probabilities represent demonstration outputs and should not be considered clinically actionable.

### Automated testing

Executed:

`python -m pytest tests/test_week8_agents.py -v`

**Results: 4 passed, 0 failed (4.14 seconds).**

The tests verified:

- Missing lactate is recorded before model execution.
- Outdated vital signs cause verification failure.
- The Week 8 pipeline stops after Risk Scoring.
- A missing model produces a tool failure without inventing a probability.

### Intentional model-tool failure

The Week 8 notebook also tested an intentionally unavailable model directory.

Observed results:

| Field | Result |
|---|---|
| `tool_ok` | `False` |
| `probability` | `None` |
| `error` | Model tool missing |
| `auto_acted` | `False` |

This demonstrated that the Risk Scoring agent can report model-tool failures without generating a fabricated risk probability or automatically initiating clinical action.

### Notebook execution

The `notebooks/week8_agent_v1.ipynb` notebook was executed using the registered `cdss-week8` Jupyter kernel with Python 3.9.13.

The notebook demonstrated the Week 8 agent workflow and intentional model-tool failure.

### Generated outputs

| File | Purpose |
|---|---|
| `artifacts/week8_mimic_samples.json` | Three MIMIC-IV sample records |
| `artifacts/logs/week8_decisions.jsonl` | Agent execution decision logs |
| `docs/results/week8_decision_log_example.json` | Example decision record |
| `notebooks/week8_agent_v1.ipynb` | Week 8 notebook and execution results |

### Limitations and next steps

- Week 8 evaluates agent functionality and tool-calling reliability, not clinical predictive performance on full MIMIC-IV data.
- The MIMIC-IV sample records do not contain actual extracted vital signs or laboratory measurements.
- Model probabilities were generated using Week 6 models trained on synthetic patient data.
- Failed verification does not necessarily prevent the model from returning a probability; verification status must remain visible for downstream safety decisions.
- Escalation, human-review routing, and Explanation/Audit remain future implementation work.
- Week 9 will extend the workflow with additional agents and evaluate their behavior.


## Week 9 — Escalation and Explanation/Audit Agents

### Environment and Integration

Week 9 was integrated into the original `cdss_research_project` repository, building on the completed Week 6–8 work.

- **Environment:** Windows 11, Python 3.9.13, using the existing Week 7 virtual environment.
- **Models:** Reused the trained Week 6 Sepsis-SAGE and CardioGuard models without retraining.
- **Agents:** Added Escalation and Explanation/Audit to the existing Data Verification, Preprocessing, and Risk Scoring pipeline.
- **Execution sequence:** Data Verification → Preprocessing → Risk Scoring → Escalation → Explanation/Audit.
- **Clinical actions:** `auto_acted=False`. Diagnosis, Treatment, and Validation/QC remain unwired.

### MIMIC-IV Sample Generation

The Week 8 sample-generation script was retained, using the local MIMIC-IV 3.1 CSV files at `C:\MIMIC-IV\MIMIC-IV`.

The script generated three adult ICU sample records. Their vitals and laboratory values were intentionally left missing, as specified in the instructor's implementation. All three samples failed verification and were routed to `human_review`.

The original instructor script was verified to use CSV files rather than PostgreSQL. No PostgreSQL extraction changes were required for Week 9.

### Week 9 Execution

Executed:

`python scripts/week9_run.py`

The pipeline processed 10 records: six standard teaching samples, three MIMIC-IV samples, and one deliberately missing-model case.

Results:

- `TEACH_S_COMPLETE`: `human_review`
- `TEACH_S_MISSING_LACTATE`: `human_review`
- `TEACH_S_STALE_VITALS`: `human_review`
- `TEACH_C_COMPLETE`: `human_review`
- `TEACH_C_STALE_VISIT`: `human_review`
- `TEACH_S_QUIET`: `observe`
- `MIMIC_SAMPLE_1–3`: `human_review`
- `TEACH_S_MISSING_MODEL`: `human_review`, `tool_ok=False`

The Week 9 version of `src/data/week8_samples.py` was integrated to include the missing `TEACH_S_QUIET` case.

### Agent Evaluation Metrics

The metrics were calculated using seven teaching cases, excluding the three MIMIC-IV samples.

| Metric | Result |
|---|---|
| Task completion rate | 1.0 |
| Tool-call correctness | 1.0 |
| Escalation policy agreement | 1.0 |
| Hallucination rate | 0.0 |

The results match the instructor's reference expectations. These metrics evaluate agent execution and consistency with the configured escalation policy. They do not measure clinical effectiveness or improvements in AUROC.

Generated files:

- `docs/results/week9_agent_metrics.json`
- `docs/results/week9_decision_log_example.json`
- `artifacts/logs/week9_decisions.jsonl`
- `artifacts/logs/decision_audit.jsonl`
- `artifacts/logs/human_review_queue.jsonl`

### Automated Tests

Executed:

`python -m pytest tests/test_week9_agents.py tests/test_week8_agents.py -v`

Results:

- Week 9: 6 tests passed.
- Week 8: 2 tests passed, 2 tests failed.

The two older Week 8 tests expect `AgentPipeline.run()` to stop after Risk Scoring and return the Week 8-specific state structure. The Week 9 implementation intentionally extends the default pipeline through Escalation and Explanation/Audit.

The failures were attributed to the change in pipeline execution behavior rather than missing agent implementations. The instructor's Week 9 implementation was retained without modification.

### Week 9 Notebook

Executed `notebooks/week9_four_agents.ipynb` using the existing Python 3.9 virtual environment.

All five code cells executed successfully. The notebook demonstrated the five-agent sequence, the `observe` route for the quiet case, human-review routing, safe handling of a missing model, and successful explanation and audit generation.

No automatic clinical actions were performed.

### Remaining Scope

Week 9 implementation and execution requirements are complete. Diagnosis, Treatment, Validation/QC, clinical effectiveness evaluation, and the dashboard remain outside the Week 9 scope.


---

## Week 12 - Ablation and Stress Testing (November 22, 2026)

### Environment and Execution

Week 12 was executed on the Windows 11 VM using VS Code and the existing Python 3.9.13 virtual environment (`.venv`). The implementation was integrated into the original `cdss_research_project` repository.

The experiment used the existing locked Week 6 models without retraining. Evaluation was performed using synthetic hold-out data and teaching vignettes.

### Automated Tests

Executed:

- `python -m pytest tests/test_week12_ablation.py -q` ..... 5 passed.
- `python -m pytest tests/test_week10_evaluation.py -q` ..... 3 passed.

All eight tests passed.

### H1 Ablation Results

Executed:

`python scripts/week12_ablation.py`

The experiment compared the official verification-before-imputation pipeline with the swapped imputation-before-verification pipeline.

| Track | N | Official verification failures | Swapped verification failures | Official human review | Swapped human review |
|---|---:|---:|---:|---:|---:|
| Sepsis-SAGE | 60 | 3 (5.0%) | 0 (0.0%) | 34 (56.7%) | 33 (55.0%) |
| CardioGuard | 60 | 5 (8.3%) | 5 (8.3%) | 33 (55.0%) | 33 (55.0%) |

In the `TEACH_S_MISSING_LACTATE` case, verification failed under the official order but passed under the swapped order because the missing measurement was imputed before verification. The escalation route remained `human_review` in both cases.

The results demonstrate that changing the execution order can conceal missing-data problems, even when other escalation criteria still trigger human review.

### Execution Time and Safety

The median time-to-recommendation was approximately 0.0657 seconds (65.7 ms), based on 126 timed runs.

Safety checks confirmed:

- `auto_acted=False`
- No EHR write-back
- No medication orders

The results demonstrate prototype workflow behavior, not clinical effectiveness or deployment performance.

### Generated Results and Figures

Results:

- `docs/results/week12_ablation.json`
- `docs/results/week12_ablation.md`

Figures:

- `docs/figures/26_week11_to_week12_architecture.png`
- `docs/figures/27_week12_order_ablation.png`
- `docs/figures/28_week12_stress_verification.png`
- `docs/figures/29_week12_agentic_vs_model.png`
- `docs/figures/30_week12_to_week13.png`
- `docs/figures/31_week11_12_13_architecture_strip.png`

The Week 12 notebook (`notebooks/week12_ablation.ipynb`) was executed using the existing virtual environment and displayed the generated evaluation results and figures.

### Remaining Scope

The Treatment Agent and Validation/QC Agent remain unimplemented. Therefore, an actual `qc_fail_rate` has not been measured. The Week 12 experiment does not establish clinical validity or improved predictive performance.
=======
**Date:** October 22, 2026  
**Project:** Sepsis-SAGE and CardioGuard  
**Execution environment:** Local Windows laptop

### Software and Environment

| Component | Configuration |
|---|---|
| Operating system | Windows 11 Home |
| Python version | 3.13.9 |
| PostgreSQL version | 16.15 |
| Development environment | VS Code |
| Python environment | Existing `.venv` |
| Database host | localhost |
| Database port | 5432 |
| Database name | mimiciv |
| Database user | mimic |
| Hospital schema | mimiciv_hosp |
| ICU schema | mimiciv_icu |
| CDSS schema | cdss |
| MIMIC-IV dataset release | v3.1, released - October 2024 |
| Connection credentials | Stored locally in `.env` |

### MIMIC-IV Database Validation

The full MIMIC-IV dataset was successfully imported using the official MIT-LCP PostgreSQL loader.

| Database Table | Verified Records |
|---|---:|
| mimiciv_hosp.patients | 364,627 |
| mimiciv_hosp.admissions | 546,028 |
| mimiciv_icu.icustays | 94,458 |
| mimiciv_hosp.labevents | 158,458,768 (estimate) |
| mimiciv_icu.chartevents | 432,934,304 (estimate) |

**Database loading:** Completed successfully.

**Validation results:** All 28 tables passed.

**Database indexes:** Created successfully.

**Optional derived concepts:** Not built (`MIMIC_MAKE_CONCEPTS=false`).

### CDSS Database Results

| Database Object | Record Count |
|---|---|
| cdss.v_mimic_adult_icu | 94458 |
| cdss.patients | 450 |
| cdss.uci_moments | 4 |

The CDSS schema stores synthetic cardiovascular patient records and UCI Cleveland summary statistics. The adult ICU view references full MIMIC-IV clinical records.

### Development Decisions

The original Week 6 files, SQLite database, and trained machine learning models were preserved.

PostgreSQL was introduced as the shared database for both CDSS research tracks.

Sepsis-SAGE uses full MIMIC-IV clinical information, while CardioGuard uses synthetic cardiovascular records shaped by UCI summary statistics.

Agent execution and model retraining were not performed during Week 7.

### Reproducibility Notes

The MIT-LCP loader was interrupted during index creation and successfully resumed without reloading previously completed database stages.

The credentialed MIMIC-IV files and PostgreSQL database are stored locally, outside the project's Git repository.

Private credentials, clinical records, and database exports must not be committed to public repositories.

The Week 7 architecture can be verified by running:

`python -m pytest tests/test_week7_architecture.py -v`
>>>>>>> origin/main
