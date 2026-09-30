# Diagnosis, procedure, and medication codes (syllabus)

Fill this table from `src/utils/codes.py` once you implement it. Teaching list — not a licensed terminology server.

| Track | ICD-10 (examples) | Procedures / CPT | RxNorm examples | Source note |
|---|---|---|---|---|
| Sepsis-SAGE | A41.x, R65.20, R65.21 | Ventilation / airway / central line (ICD-10-PCS) | norepinephrine, vancomycin | Map from full MIMIC-IV diagnoses/pharmacy |
| CardioGuard | I10, E11.x, I25.x | 80061 lipid panel, 83036 A1c | simvastatin, lisinopril, metformin | Interaction table is incomplete by design |

**Challenge.** Add one more sepsis procedure and one more cardio drug your group actually uses in a vignette. Cite where the code came from.
