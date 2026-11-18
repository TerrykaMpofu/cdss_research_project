-- Week 7 inventory. Run against the Postgres database that holds full MIMIC-IV.
-- Replace mimiciv_hosp / mimiciv_icu if your load used different schema names.
-- Do not SELECT * from chartevents or labevents.

-- 1. Schemas that should exist after a standard MIT-LCP build
SELECT nspname
FROM pg_namespace
WHERE nspname IN ('mimiciv_hosp', 'mimiciv_icu', 'mimiciv_derived')
ORDER BY 1;

-- 2. Exact counts on the small identity tables
SELECT 'patients' AS tbl, COUNT(*) AS n FROM mimiciv_hosp.patients
UNION ALL
SELECT 'admissions', COUNT(*) FROM mimiciv_hosp.admissions
UNION ALL
SELECT 'icustays', COUNT(*) FROM mimiciv_icu.icustays;

-- 3. Adult ICU stays (the Sepsis-SAGE population frame). Age in MIMIC-IV is
-- anchor_age on patients. This does not pull chart or lab rows.
SELECT COUNT(*) AS adult_icu_stays
FROM mimiciv_icu.icustays s
JOIN mimiciv_hosp.patients p ON p.subject_id = s.subject_id
WHERE p.anchor_age >= 18;

-- 4. Planner estimate for the large tables. reltuples is updated by ANALYZE.
SELECT n.nspname, c.relname, c.reltuples::bigint AS estimate
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname IN ('mimiciv_hosp', 'mimiciv_icu')
  AND c.relname IN ('labevents', 'chartevents')
ORDER BY 1, 2;
