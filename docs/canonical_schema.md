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

Answer (SUHA): **Challenge — MIMIC-IV laboratory freshness**

I already started building a Sepsis-SAGE cohort using the MIMIC-IV demo dataset in my `CDSS_Sepsis_with_config_file.ipynb` notebook. I used `icustays` as the base table and joined it with `patients` using `subject_id`. I also used `hadm_id` to identify hospital admissions associated with the configured sepsis ICD-10 codes. After selecting adult ICU stays, I extracted vital signs from `chartevents` by joining on `stay_id` and selecting measurements within the first four hours of ICU admission.

For `last_lab_hours_ago`, I would use the `labevents` table, which I already loaded into the notebook. The main join keys would be `subject_id` and `hadm_id`, connecting the laboratory results to the same patient and hospital admission in my cohort. I would then use the laboratory timestamps to find the most recent relevant result available before the prediction time and calculate how many hours old it was. I already identified the laboratory item IDs for lactate, white blood cells, creatinine, and platelets, but I have not yet completed the laboratory extraction or freshness calculation because I stopped when we started the weekly repositories guidance.