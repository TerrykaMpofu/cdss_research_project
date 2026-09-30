# Canonical patient schema (no data rows shipped)

Every source you add — full MIMIC-IV, synthetic, UCI, Synthea — must map onto these columns so agents do not branch on source except to read `source` / `hospital_id`.

| Group | Columns | Consumed by |
|---|---|---|
| Identity / provenance | `patient_id`, `hospital_id`, `source`, `track` | Data Verification |
| Demographics | `age`, `sex`, `sex_male`, `race`, `race_aa` | Cardio model + PCE |
| Vitals | `heart_rate`, `resp_rate`, `temperature`, `sbp`, `map`, `spo2`, `gcs_altered` | Sepsis model, qSOFA |
| Labs | `wbc`, `lactate`, `creatinine`, `platelets`, `total_chol`, `hdl`, `a1c` | Both tracks |
| Freshness | `last_lab_hours_ago`, `last_vital_hours_ago`, `last_visit_days_ago` | Verification |
| Codes | `diagnoses_icd10`, `procedures`, `medication_names` | Diagnosis, med safety |
| Labels | `sepsis_flag`, `ascvd_event` | Training only |
| Cardio extras | `bp_treated`, `diabetes`, `smoker`, `comorbidity_count` | PCE / RF |

Hourly ICU vitals (Sepsis-SAGE): `patient_id`, `hour`, plus the vital columns above → `datasets/processed/vitals_timeseries.csv` after you build the cohort.

**Challenge.** Before you write a generator, pick one MIMIC-IV table and write the join keys you will use to fill `last_lab_hours_ago`.
