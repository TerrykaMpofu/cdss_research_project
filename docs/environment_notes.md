## Week 7 — PostgreSQL Environment

**Date:** October 22, 2026  
**Project:** Sepsis-SAGE and CardioGuard  
**Execution environment:** Local Windows laptop

### Software and Environment

| Component | Configuration |
|---|---|
| Operating system | Windows 11 Home |
| Python version | 3.13.9 |
| PostgreSQL version | 16.15 |
| Development environment | VS Code |
| Python environment | Existing `.venv` |
| Database host | localhost |
| Database port | 5432 |
| Database name | mimiciv |
| Database user | mimic |
| Hospital schema | mimiciv_hosp |
| ICU schema | mimiciv_icu |
| CDSS schema | cdss |
| MIMIC-IV dataset release | v3.1, released - October 2024 |
| Connection credentials | Stored locally in `.env` |

### MIMIC-IV Database Validation

The full MIMIC-IV dataset was successfully imported using the official MIT-LCP PostgreSQL loader.

| Database Table | Verified Records |
|---|---:|
| mimiciv_hosp.patients | 364,627 |
| mimiciv_hosp.admissions | 546,028 |
| mimiciv_icu.icustays | 94,458 |
| mimiciv_hosp.labevents | 158,458,768 (estimate) |
| mimiciv_icu.chartevents | 432,934,304 (estimate) |

**Database loading:** Completed successfully.

**Validation results:** All 28 tables passed.

**Database indexes:** Created successfully.

**Optional derived concepts:** Not built (`MIMIC_MAKE_CONCEPTS=false`).

### CDSS Database Results

| Database Object | Record Count |
|---|---|
| cdss.v_mimic_adult_icu | 94458 |
| cdss.patients | 450 |
| cdss.uci_moments | 4 |

The CDSS schema stores synthetic cardiovascular patient records and UCI Cleveland summary statistics. The adult ICU view references full MIMIC-IV clinical records.

### Development Decisions

The original Week 6 files, SQLite database, and trained machine learning models were preserved.

PostgreSQL was introduced as the shared database for both CDSS research tracks.

Sepsis-SAGE uses full MIMIC-IV clinical information, while CardioGuard uses synthetic cardiovascular records shaped by UCI summary statistics.

Agent execution and model retraining were not performed during Week 7.

### Reproducibility Notes

The MIT-LCP loader was interrupted during index creation and successfully resumed without reloading previously completed database stages.

The credentialed MIMIC-IV files and PostgreSQL database are stored locally, outside the project's Git repository.

Private credentials, clinical records, and database exports must not be committed to public repositories.

The Week 7 architecture can be verified by running:

`python -m pytest tests/test_week7_architecture.py -v`
