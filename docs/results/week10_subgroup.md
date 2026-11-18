# Week 10 Subgroup Note

The label in this table is the synthetic flag from seed 42. It is not the 14,122 adult ICU admissions that carry a sepsis billing code in MIMIC-IV 3.1, and it is not a Sepsis-3 onset time.

## What stayed the same

On 113 hold-out patients per track, the probability returned by the agent matched `predict_proba()` from the saved Week 6 model exactly.

- Sepsis-SAGE: direct AUROC = 0.606, agent AUROC = 0.606.
- CardioGuard: direct AUROC = 0.688, agent AUROC = 0.688.

The AUROC gap was zero for both tracks, and the maximum difference between direct and agent probabilities was also zero.

Our original Week 6 AUROCs were **0.606 for Sepsis-SAGE XGBoost** and **0.538 for CardioGuard Random Forest**. These values came from our own Week 6 execution, not the instructor's reference results.

Week 10 used a different synthetic hold-out cohort and did not retrain either model. Therefore, the difference between CardioGuard's Week 6 and Week 10 AUROCs does not indicate an improvement caused by the agents.

## What changed

| Track | N | Human review | Verification failed | Audit written | Clinician notify | Observe |
|---|---:|---:|---:|---:|---:|---:|
| Sepsis-SAGE | 113 | 0.584 | 0.053 | 1.000 | 0.000 | 0.416 |
| CardioGuard | 113 | 0.549 | 0.088 | 1.000 | 0.159 | 0.292 |

For Sepsis-SAGE, the most frequent escalation reasons were:

- `sepsis_high_risk`: 31 cases.
- `sepsis_ambiguous`: 30 cases.
- `qsofa_at_least_2`: 8 cases.
- `verification_failed`: 6 cases.

For CardioGuard, the reasons were:

- `pce_high_risk`: 57 cases.
- `comparator_disagreement`: 57 cases.
- `pce_intermediate`: 21 cases.
- `verification_failed`: 10 cases.

Reason counts can overlap because one patient may trigger more than one escalation criterion.

A PCE value in the intermediate band can result in `clinician_notify` when no other condition requires human review. In our evaluation, 18 CardioGuard patients received this route.

The system did not automatically perform clinical actions. The Validation/QC agent was not executed, so `qc_fail_rate = 0` should not be interpreted as successful clinical quality control.

## Hospital missingness

Raw Sepsis-SAGE lactate missingness before the hold-out split:

| Hospital | Rows | Lactate missingness |
|---|---:|---:|
| Hospital_A | 161 | 0.031 |
| Hospital_B | 146 | 0.116 |
| Hospital_C | 143 | 0.077 |

The Sepsis-SAGE hold-out verification-failure rates were:

| Hospital | Hold-out patients | Verification-failure rate |
|---|---:|---:|
| Hospital_A | 35 | 0.000 |
| Hospital_B | 42 | 0.119 |
| Hospital_C | 36 | 0.028 |

Hospital_B has the highest lactate missingness, consistent with the configured missingness rate of approximately 12% in `config.yaml`.

The original missing information must be checked before preprocessing. Otherwise, imputation could hide missing measurements and make an incomplete patient record appear complete.

A model can still produce a probability after imputation, but that does not mean the original data passed verification.

Obermeyer et al. (2019) demonstrated how the choice of a healthcare algorithm's target can produce systematic differences in outcomes. Our synthetic hospital missingness experiment illustrates a different potential source of unequal system behavior: differences in the availability of clinical measurements.

We should not interpret Hospital_B's higher missingness as evidence of racial differences or worse clinical outcomes. Those conclusions are not supported by our synthetic data.

## Age and comorbidity subgroups

Additional subgroup results are saved under `subgroups` in `docs/results/week10_evaluation.json`.

Some subgroups contain very few patients or positive outcomes. For example, CardioGuard's `75_plus` subgroup has only four patients and one positive outcome.

Although AUROC can be calculated for this group, the sample is too small to support reliable conclusions about model discrimination.

Therefore, subgroup results should be considered exploratory, and sample sizes and positive-event counts should be reported alongside performance metrics.

## Interpretation

Our Week 10 results show that the agent pipeline preserved the predictions of the original machine learning models while adding data verification, escalation decisions, and audit documentation.

The subgroup analysis also identified differences in model discrimination and escalation rates across synthetic hospitals, age groups, and comorbidity categories.

However, these results come from synthetic data, not a clinically validated MIMIC-IV Sepsis-3 cohort. They demonstrate prototype behavior but do not establish clinical effectiveness or generalizability.
