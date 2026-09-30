# Datasets — you add these (nothing is shipped)

This starter **does not include patient-level data**. Your group obtains, maps, and documents every source. Last week’s helper guides mention a MIMIC-IV *demo*; **this student project uses full MIMIC-IV** (credentialed PhysioNet access) plus the other sources below.

## What you must add

| Source | Who adds it | Suggested local path | Notes |
|---|---|---|---|
| **MIMIC-IV (full)** | Sepsis-SAGE | `datasets/mimic-iv/` | Requires PhysioNet account, CITI training, and a Data Use Agreement. **Do not commit** the raw files if the DUA forbids redistribution (typical). Document the version and how a teammate obtains it. |
| Multi-hospital synthetic EHR | Both tracks (offline / stress-test missingness) | generated into `datasets/processed/` | You write `src/data/synthetic.py`. No PHI. |
| UCI medical tables | Calibration and/or Cardio exploration | `datasets/raw/uci/` | Heart (Cleveland), Pima diabetes; justify any use as *training rows* vs calibration. |
| Synthea (optional, syllabus) | CardioGuard alternative / supplement | `datasets/raw/synthea/` | Fully synthetic outpatient adults. |
| Drug-interaction reference | CardioGuard Treatment agent | `datasets/reference/drug_interactions.csv` | You create a teaching subset; cite the source. |
| Canonical cohort | Pipeline output | `datasets/processed/patients_canonical.csv` | Built by your `build_cohort()`. |

Column contract (no example rows shipped): [`docs/canonical_schema.md`](../docs/canonical_schema.md).

Acquisition and credentialing steps: [`docs/guides/datasets_and_mimic_iv.md`](../docs/guides/datasets_and_mimic_iv.md).

## Git hygiene

`.gitignore` excludes `datasets/**` except this README. Put a short “how we got the data” note in `docs/environment_notes.md` so graders can reproduce without you pushing restricted files.
