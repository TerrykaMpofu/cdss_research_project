## Week 7 — Technical Challenge Questions

### W7.1 — Why is SQLite no longer the primary project database?

**Question:** Why is a SQLite file the wrong thing to describe as this project's database once full MIMIC-IV is loaded on the laptop?

**Answer:**

During Week 6, SQLite was appropriate for developing and testing the initial CDSS pipeline using a relatively small dataset. However, Week 7 requires full MIMIC-IV, which was successfully imported into PostgreSQL. Maintaining SQLite as a second primary database would introduce unnecessary duplication and data management complexity.

PostgreSQL allows Sepsis-SAGE and CardioGuard to share one database connection while keeping their clinical populations in separate schemas and tables. It also supports relational queries, indexing, and efficient management of large clinical datasets.

SQLite remains preserved as a Week 6 development artifact, while PostgreSQL serves as the Week 7 database.

### W7.2 — Why are the two patient populations stored separately?

**Question:** Why are `cdss.patients` and `cdss.v_mimic_adult_icu` not the same table?

**Answer:**

Sepsis-SAGE and CardioGuard study different clinical populations and outcomes.

Sepsis-SAGE focuses on hospitalized ICU patients and acute deterioration. Its data comes from full MIMIC-IV, where patient, admission, and ICU-stay information can be connected using `subject_id`, `hadm_id`, and `stay_id`.

CardioGuard focuses on long-term cardiovascular risk and uses synthetic patients shaped by UCI Cleveland summary statistics.

Combining both populations into one patient table would mix incompatible clinical settings, observation periods, and prediction targets.

Using separate database objects preserves the meaning and provenance of each dataset while allowing the projects to share PostgreSQL infrastructure.

### W7.3 — Why shouldn't UCI patient rows be inserted into CardioGuard?

**Question:** What target would you be training on if you inserted the Cleveland Heart Disease records directly into `cdss.patients`?

**Answer:**

The UCI Cleveland Heart Disease dataset contains an outcome indicating angiographically determined coronary disease status.

This is not equivalent to CardioGuard's intended outcome of a future cardiovascular event over a defined prediction period.

Using the Cleveland outcome as an ASCVD event label would create a mismatch between the clinical meaning of the target and the purpose of the model.

For this reason, CardioGuard uses selected UCI summary statistics to shape its synthetic patient population rather than treating the original Cleveland records as longitudinal cardiovascular outcomes.

### W7.4 — What must stay out of the public repository?

**Question:** Which three types of information must not be uploaded to a public GitHub repository?

**Answer:**

First, database passwords and other private credentials must remain in the local `.env` file.

Second, credentialed MIMIC-IV files, individual clinical records, and database exports must not be placed in the public repository.

Third, outputs that expose row-level clinical information or patient identifiers must not be published.

The repository should contain the application code, configuration templates without secrets, architecture definitions, tests, and approved aggregate results.

This separation allows the project to remain reproducible while respecting the PhysioNet Data Use Agreement and protecting sensitive information.