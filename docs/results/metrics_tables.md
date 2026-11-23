# Results tables (paste numbers after you evaluate)


## Layer A — models

Week 6 baseline evaluation using the seed-42 synthetic dataset.
Results are from our local execution, not the instructor's reference run.
These metrics do not represent independent clinical validation using full MIMIC-IV.

| Track | Model | AUROC | AUPRC | Brier | Sens | Spec | Comparator | Comparator AUROC-or-rule |
|---|---|---|---|---|---|---|---|---|
| Sepsis-SAGE | XGBoost (Primary) | 0.606 | 0.468 | 0.223 | 0.371 | 0.769 | qSOFA ≥ 2 | AUROC 0.560 |
| Sepsis-SAGE | Logistic Regression | 0.522 | 0.333 | 0.227 | 0.343 | 0.718 | qSOFA ≥ 2 | AUROC 0.560 |
| Sepsis-SAGE | Random Forest | 0.558 | 0.417 | 0.213 | 0.371 | 0.718 | qSOFA ≥ 2 | AUROC 0.560 |
| CardioGuard | Random Forest (Primary) | 0.538 | 0.283 | 0.193 | 0.000 | 0.988 | PCE ≥ 0.075 | AUROC 0.514 |
| CardioGuard | Logistic Regression | 0.496 | 0.252 | 0.211 | 0.071 | 0.882 | PCE ≥ 0.075 | AUROC 0.514 |
| CardioGuard | XGBoost | 0.572 | 0.316 | 0.206 | 0.143 | 0.882 | PCE ≥ 0.075 | AUROC 0.514 |




## Layer B — agents

Week 9 evaluation using seven teaching cases (five Sepsis-SAGE and
two CardioGuard). These cases were designed to test agent behavior,
not to estimate performance in a representative clinical population.

| Track | N | human_review_rate | verification_fail_rate | qc_fail_rate | pipeline_error_rate | audit_complete_rate |
|---|---:|---:|---:|---|---|---:|
| Sepsis-SAGE | 5 | 0.800 | 0.400 | N/A | N/A | 1.000 |
| CardioGuard | 2 | 1.000 | 0.500 | N/A | N/A | 1.000 |

N/A indicates that the corresponding metric was not evaluated
in the Week 9 five-agent workflow.

Additional model-tool failure results:
- Sepsis-SAGE: 1/5 (0.200)
- CardioGuard: 0/2 (0.000)

The Sepsis-SAGE tool failure is an intentionally constructed
missing-model test case, not an unexpected system failure.



## Week 10 — Hold-out Evaluation

Week 10 compares direct model predictions with predictions returned
through the agent pipeline using the same saved Week 6 models.

The evaluation uses a seed-42 synthetic hold-out cohort of
113 patients per clinical track. No model retraining was performed.

### Layer A — Direct vs. Agent Model Performance

| Track | N | Events | Week 6 AUROC | Direct AUROC | Agent AUROC | AUROC Gap |
|---|---:|---:|---:|---:|---:|---:|
| Sepsis-SAGE | 113 | 35 | 0.606 | 0.606 | 0.606 | 0.000 |
| CardioGuard | 113 | 24 | 0.538 | 0.688 | 0.688 | 0.000 |

Direct and agent probabilities were identical for both tracks,
with a maximum probability difference of zero.

Week 6 and Week 10 use different evaluation cohorts. Changes
in AUROC between these evaluations should not be interpreted
as an improvement caused by the agent pipeline.

### Layer B — Agent Workflow Performance

| Track | N | Human Review Rate | Verification Failure Rate | Pipeline Error Rate | Audit Completion Rate |
|---|---:|---:|---:|---:|---:|
| Sepsis-SAGE | 113 | 0.584 | 0.053 | 0.000 | 1.000 |
| CardioGuard | 113 | 0.549 | 0.088 | 0.000 | 1.000 |

Validation/QC was not executed in Week 10, so clinical
QC performance was not evaluated.

### Hospital-Level Missingness

| Hospital | N | Lactate Missingness Rate |
|---|---:|---:|
| Hospital_A | 161 | 0.031 |
| Hospital_B | 146 | 0.116 |
| Hospital_C | 143 | 0.077 |

These rates describe the full synthetic Sepsis-SAGE cohort
before the hold-out split.


### Week 10 — Escalation Route Distribution

| Track | N | Human Review | Clinician Notify | Observe |
|---|---:|---:|---:|---:|
| Sepsis-SAGE | 113 | 66 (58.4%) | 0 (0.0%) | 47 (41.6%) |
| CardioGuard | 113 | 62 (54.9%) | 18 (15.9%) | 33 (29.2%) |

All 226 synthetic hold-out patients received an escalation route.
The route categories are mutually exclusive, and their counts
sum to 113 for each track.


## HITL (Week 11) — clinician_override on the teaching script

Results were generated using `python scripts/week11_run.py` and
saved in `docs/results/week11_hitl.json`.

The HITL evaluation includes seven scripted teaching cases.
These actions demonstrate the Approve / Modify / Deny workflow
and do not represent actual clinician chart reviews.

| Action | Count | Rate | Notes |
|---|---:|---:|---|
| Approve | 2 | 28.6% | Optional note |
| Modify | 2 | 28.6% | Note required; allowed fields only |
| Deny | 3 | 42.9% | Note required |
| **Total** | **7** | **100%** | Scripted teaching actions |

Six of the seven teaching cases were routed to `human_review`.
The remaining case (`TEACH_S_QUIET`) was routed to `observe`,
but the teaching script still recorded an Approve action.

### Batch human-review rates

The batch evaluation measured the proportion of cases routed to
`human_review` among 60 synthetic hold-out patients per track.
No clinician actions were performed during this batch evaluation.

| Track | N | Human-review cases | Human-review rate |
|---|---:|---:|---:|
| Sepsis-SAGE | 60 | 34 | 56.7% |
| CardioGuard | 60 | 33 | 55.0% |

### Interactive Gradio verification

The `TEACH_S_MISSING_LACTATE` case was tested through the Gradio
dashboard. Although the model returned a probability of 0.608,
data verification failed because the original lactate measurement
was missing.

The case was routed to `human_review`. A Modify action was
recorded with a clinician note requesting a repeat lactate
measurement. The audit record preserved the original missing
measurement and stored the modification separately.

For all recorded actions:
- `auto_acted` remains false.
- No EHR write-back occurs.
- No medication orders are placed.

These results demonstrate workflow execution and audit logging,
not clinical effectiveness or diagnostic accuracy.

See `docs/figures/23_week11_override_counts.png`.

## H1 ablation-week12 (Suha's results)

## Week 12 — H1 Ablation and Stress Testing

Week 12 compared the official verification-before-imputation pipeline with a swapped imputation-before-verification pipeline. The evaluation used 60 synthetic hold-out records per track and separate teaching vignettes. Results were generated using `python scripts/week12_ablation.py` and saved in `docs/results/week12_ablation.json`.

### H1: Verification order

| Track | N | Official verification failures | Swapped verification failures | Official human review | Swapped human review |
|---|---:|---:|---:|---:|---:|
| Sepsis-SAGE | 60 | 3 (5.0%) | 0 (0.0%) | 34 (56.7%) | 33 (55.0%) |
| CardioGuard | 60 | 5 (8.3%) | 5 (8.3%) | 33 (55.0%) | 33 (55.0%) |

For Sepsis-SAGE, imputation before verification concealed three missing-data failures. Human review decreased by one case. The lower verification-failure rate does not indicate improved data quality; it reflects information lost before verification.

For CardioGuard, verification failures remained unchanged. The swapped imputation did not change the recorded age of the last clinical visit, so visit-freshness failures remained detectable.

### Missing-lactate stress test

| Execution order | verification.ok | Missing lactate detected |
|---|---|---|
| Official (verify before impute) | False | Yes |
| Swapped (impute before verify) | True | No |


Although the missing-lactate vignette changed from `verification.ok=False` to `verification.ok=True` under the swapped order, the escalation route remained `human_review` in both executions. This indicates that other escalation criteria continued to trigger human review despite the missing-data verification failure being concealed. Therefore, the vignette demonstrates a loss of verification accuracy, but not a change in the final escalation route.

### Time-to-recommendation and safety

| Measure | Result |
|---|---|
| Median execution time | 0.0657 seconds (65.7 ms) |
| Number of timed runs | 126 |
| Automatic clinical actions | None |
| EHR write-back | None |
| Medication orders | None |

The timing represents local pipeline execution under the experimental configuration, not clinical deployment performance. The experiments used synthetic hold-out data and teaching cases and do not establish improved clinical outcomes.

See `docs/figures/27_week12_order_ablation.png` and `docs/figures/28_week12_stress_verification.png`.



## Measure Frequency and Cost (Syllabus)

| Track | Measure | Assessment frequency | Cost / burden |
|---|---|---|---|
| Sepsis-SAGE | Vital signs, lactate, other laboratory results, and qSOFA | Frequent monitoring during suspected sepsis or clinical deterioration. Serial lactate measurements may be needed depending on the patient's condition (SSC, 2026). | Repeated laboratory tests, bedside monitoring, nursing workload, and potential delays while obtaining results. |
| CardioGuard | Blood pressure, lipid profile, cardiovascular risk factors, and PCE | Periodic assessment during preventive care and follow-up visits. Risk should be reassessed when relevant clinical information changes (ACC/AHA, 2019). | Blood tests, outpatient visits, patient time, and follow-up workload. Generally less time-sensitive than acute sepsis monitoring. |

The two tracks have different monitoring requirements because Sepsis-SAGE supports acute clinical decisions, while CardioGuard evaluates longer-term cardiovascular risk. In our implementation, Sepsis-SAGE requires vital signs within 4 hours and labs within 24 hours, whereas CardioGuard uses a 365-day visit-freshness window. These are project-defined verification thresholds, not universal clinical measurement schedules.

