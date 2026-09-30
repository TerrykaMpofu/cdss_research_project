# Data cleaning and model training

**Figures:** `04_data_intake.png`, `07_train_validate_test_evaluate.png`, stations 1–3 and 7–8 on `08` / `09`.

---

## 1. Canonical schema (both tracks)

Every source maps onto the same columns. Agents must not branch on “MIMIC vs synthetic” except to read `source` / `hospital_id`.

See `docs/canonical_schema.md` (columns only — no rows are shipped).

| Group | Columns | Who consumes them |
|---|---|---|
| Identity | `patient_id`, `hospital_id`, `source`, `track` | Verification (provenance) |
| Demographics | `age`, `sex`, `sex_male`, `race`, `race_aa` | Cardio model + PCE |
| Vitals | `heart_rate`, `resp_rate`, `temperature`, `sbp`, `map`, `spo2`, `gcs_altered` | Sepsis model, qSOFA |
| Labs | `wbc`, `lactate`, `creatinine`, `platelets`, `total_chol`, `hdl`, `a1c` | Both |
| Freshness | `last_lab_hours_ago`, `last_vital_hours_ago`, `last_visit_days_ago` | Verification |
| Codes | `diagnoses_icd10`, `procedures`, `medication_names` | Diagnosis context, drug safety |
| Labels | `sepsis_flag`, `ascvd_event` | Training only |

Hourly vitals: `vitals_timeseries.csv` keyed by `patient_id`, `hour`.

---

## 2. Cleaning rules (after verification is recorded)

1. Do **not** drop incomplete rows before Escalation has seen them.
2. Impute for *scoring* only. Record every filled field.
3. qSOFA: +1 RR ≥ 22, +1 SBP ≤ 100, +1 altered mentation.
4. SOFA-lite is a teaching proxy — say so in the comparison paper.
5. Clip or flag physiologic impossibilities in QC, not silently in the imputer.

**Challenge.** Write `qsofa_points(row)` and a test *before* you generate 900 synthetic patients.

---

## 3. Training

`src/models/train.train_all(patients, timeseries, cfg)` should:

1. Fit Sepsis-SAGE on `track == sepsis_sage`.
2. Fit CardioGuard on `track == cardioguard`.
3. Optional 6-hour window model if timeseries exist.

Write `artifacts/models/<track>_primary.joblib` and `<track>_metrics.json`.

Split: stratified 75/25, seed from YAML. Median impute all models; scale only LR and MLP.

**Challenge.** If XGBoost aborts (macOS exit 134), what fallback did you choose, and did you document `CDSS_SKIP_XGBOOST=1`?

---

## 4. What “good” looks like on *this* data

- Synthetic sepsis AUROC should be strong but **not** 1.0.
- Cardio AUROC can be modest; discuss calibration vs PCE, do not claim a new equation.
- Full MIMIC-IV is still single-center; it is not a multi-site prospective trial.
