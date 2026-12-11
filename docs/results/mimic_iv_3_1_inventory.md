# MIMIC-IV 3.1 inventory (Week 8)

Counted from `datasets/mimic-iv` on the reference laptop. These are table sizes, not a model score. The files are gitignored. A clone does not receive them.

| Object | Rows |
|---|---|
| `hosp/patients.csv.gz` | 364,627 |
| `hosp/admissions.csv.gz` | 546,028 |
| `icu/icustays.csv.gz` | 94,458 |
| ICU stays with `anchor_age` ≥ 18 | 94,458 |
| `hosp/diagnoses_icd.csv.gz` | 6,364,488 |
| Adult ICU admissions with a sepsis ICD (A40, A41, R65.2, or the ICD-9 equivalents 038, 995.91, 995.92, 785.52) | 14,122 |

Version on disk: **3.1** (PhysioNet file dates in August 2025). `config/config.yaml` records `mimic_iv_version: "3.1"`.

Week 8 does not train a new model on `chartevents`. Agent v1 scores the Week 6 joblib. Sample MIMIC rows used in the notebook have demographics and a sepsis-ICD flag only. Their vitals are empty, so Data Verification fails them. That is the intended tool-and-freshness demonstration until a later extract joins the chart.

![MIMIC-IV 3.1 inventory](../figures/14_mimic_iv_3_1_inventory.png)
