# Diagnosis, procedure, and medication codes (syllabus)

Fill this table from `src/utils/codes.py` once you implement it. Teaching list — not a licensed terminology server.

| Track | ICD-10 (examples) | Procedures / CPT | RxNorm examples | Source note |
|---|---|---|---|---|
| Sepsis-SAGE | A41.x, R65.20, R65.21 | Ventilation / airway / central line (ICD-10-PCS) | norepinephrine, vancomycin | Map from full MIMIC-IV diagnoses/pharmacy |
| CardioGuard | I10, E11.x, I25.x | 80061 lipid panel, 83036 A1c | simvastatin, lisinopril, metformin | Interaction table is incomplete by design |



### Challenge — Additional Procedure and Medication Codes

**Challenge.** Add one more sepsis procedure and one more cardio drug your group actually uses in a vignette. Cite where the code came from.


For Sepsis-SAGE, I suggest using endotracheal intubation (ICD-10-PCS: 0BH17EZ) as an additional procedure. This code is already included in config/config.yaml, but it is not currently used in our teaching cases.

For CardioGuard, I suggest using losartan, an angiotensin II receptor blocker (ARB), in our medication-safety vignette to demonstrate the potential interaction between an ARB and an ACE inhibitor, such as lisinopril. Losartan is already mentioned in our project and implementation guides, but I could not confirm its use in the current teaching cases.

Code sources: ICD-10-PCS (CMS) for the sepsis procedure and RxNorm (U.S. National Library of Medicine) for losartan. The medication's RxCUI should be verified before including a numeric code.