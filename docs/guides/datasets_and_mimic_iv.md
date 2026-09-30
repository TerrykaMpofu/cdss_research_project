# Adding datasets — including full MIMIC-IV

Last week’s helper files describe a **demo** path (open, ~100 patients, no credentialing). **This student repository expects you to obtain and map full MIMIC-IV** for Sepsis-SAGE, and to add the other sources yourselves. No patient files are shipped.

![Data intake](../figures/04_data_intake.png)

---

## 1. Full MIMIC-IV (Sepsis-SAGE)

1. Create a [PhysioNet](https://physionet.org/) account.
2. Complete the required **CITI** human-subjects training (PhysioNet lists the exact modules).
3. Sign the MIMIC-IV **Data Use Agreement**.
4. Download the version you will cite (document it: e.g. MIMIC-IV v2.2 / v3.x) to `datasets/mimic-iv/` **on your machine**.
5. Implement `src/data/mimic.py` to map hosp/icu tables onto [`docs/canonical_schema.md`](../canonical_schema.md).
6. In the comparison paper: N after inclusion criteria, date range, ICD/RxNorm extraction, and **limitations of a single-center EHR**.

**Do not** push raw MIMIC-IV to a public GitHub repo unless your DUA and the instructor explicitly allow it (they usually do not). Record the obtain-steps in `docs/environment_notes.md`.

**Challenge.** Which MIMIC tables supply (a) vitals, (b) labs, (c) ICD diagnoses, (d) medications? Write the four names before you code the mapper.

---

## 2. Other sources you add

| Source | Typical role | You implement |
|---|---|---|
| Synthetic multi-hospital EHR | Offline demo, missingness stress-test | `src/data/synthetic.py` |
| UCI Heart / Pima / others | Calibrate distributions; optional extra analysis | `src/data/uci.py` |
| Synthea (syllabus option) | Chronic outpatient bundle | loader you add under `src/data/` |
| Drug-interaction CSV | Treatment + Escalation | you create `datasets/reference/drug_interactions.csv` and cite it |

UCI is **not** automatically a training set. If you train on UCI rows, say how you avoided leaking those means into synthetic labels.

---

## 3. Provenance tool (required)

Implement `src/data/provenance.py` so Verification can answer:

- Where did this row come from (`source`, hospital, MIMIC `subject_id` / `hadm_id` if applicable)?
- When were labs/vitals last observed?
- Is `patient_id` stable across joins?

**Challenge.** If a MIMIC join drops `hadm_id`, should `verification.ok` be false? Why?

---

## 4. Frequency and cost of the measure (syllabus)

Your paper must state, with citations:

| Track | Measure | How often it is assessed in real care | Cost / burden you will cite |
|---|---|---|---|
| Sepsis-SAGE | Early sepsis / deterioration flag | e.g. continuous ICU monitoring vs qSOFA at bedside | bundle time, cultures, excess LOS literature |
| CardioGuard | 10-year ASCVD + med safety | e.g. annual visit / lipid panel / A1c cadence | statin discussion, panel CPT cost |

Put the filled table in [`docs/paper/Comparison of Sepsis_SAGE_vs_CardioGuard_Paper.md`](../paper/Comparison%20of%20Sepsis_SAGE_vs_CardioGuard_Paper.md) (§ methodology) and in `docs/results/metrics_tables.md` under “Measure frequency and cost.”

---

## 5. Config keys

`config/config.yaml` → `paths.mimic_dir` should point at **your** full MIMIC-IV folder (default `datasets/mimic-iv`). Set `data.use_full_mimic: true`. Keep a `data.allow_synthetic_fallback` flag so Colab still runs if PhysioNet is unreachable.
