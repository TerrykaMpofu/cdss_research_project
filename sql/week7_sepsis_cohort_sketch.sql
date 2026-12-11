-- Week 7 mapping sketch. This is the join order for a later extract.
-- It is not the extract. Do not run the commented chartevents block in class
-- until you have a stay_id list of a few dozen rows.

-- Identity: one ICU stay is the sepsis row.
-- subject_id  patients  -> admissions, diagnoses_icd, labevents, prescriptions
-- hadm_id     admissions -> icustays, diagnoses_icd
-- stay_id     icustays   -> chartevents

-- Sepsis-related ICD-10 on the hospital admission (codes stored without dots).
SELECT d.subject_id, d.hadm_id, d.icd_code, d.icd_version
FROM mimiciv_hosp.diagnoses_icd d
WHERE d.icd_version = 10
  AND (
    replace(d.icd_code, '.', '') LIKE 'A41%'
    OR replace(d.icd_code, '.', '') LIKE 'R652%'
  )
LIMIT 20;

-- Lab itemids for the canonical row (one value, not the whole table):
--   lactate 50813, WBC 51300/51301, creatinine 50912, platelets 51265
-- Chart itemids (MetaVision, confirm in mimiciv_icu.d_items):
--   heart rate 220045, respiratory rate 220210,
--   SBP 220050 or 220179, MAP 220052, SpO2 220277
