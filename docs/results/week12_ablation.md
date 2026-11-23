# Week 12 ablation results

Official order verifies the raw row. Swapped order imputes numeric fields first. Missing lactate is the H1 vignette where the swap hides the gap. Stale visit/vitals ages are not filled by the swap defaults, so freshness failures still fire.

## Stress vignettes (official vs swapped)

| patient_id | track | official ok | official route | swapped ok | swapped route | swap hides gap |
|---|---|---|---|---|---|---|
| `TEACH_S_COMPLETE` | sepsis_sage | True | `human_review` | True | `human_review` | False |
| `TEACH_S_MISSING_LACTATE` | sepsis_sage | False | `human_review` | True | `human_review` | True |
| `TEACH_S_STALE_VITALS` | sepsis_sage | False | `human_review` | False | `human_review` | False |
| `TEACH_C_COMPLETE` | cardioguard | True | `human_review` | True | `human_review` | False |
| `TEACH_C_STALE_VISIT` | cardioguard | False | `human_review` | False | `human_review` | False |
| `TEACH_S_MISSING_MODEL` | sepsis_sage | True | `human_review` | True | `human_review` | False |

## Hold-out order rates (≤60 rows / track)

| track | n | official verify-fail | swapped verify-fail | drop | official human-review | swapped human-review |
|---|---|---|---|---|---|---|
| `sepsis_sage` | 60 | 0.050 | 0.000 | 0.050 | 0.567 | 0.550 |
| `cardioguard` | 60 | 0.083 | 0.083 | 0.000 | 0.550 | 0.550 |

**Time-to-recommendation (median):** 0.0657 s (n=126)

## Limitations

Teaching prototype. Not a device submission. No BAA. No EHR write-back. Synthetic hold-out and teaching vignettes are not multi-site prospective validation (Cherecheș 2026; FDA AI/SaMD lifecycle draft).
