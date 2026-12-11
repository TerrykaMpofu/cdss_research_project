# Progress Report 1 — Week 7

**Course:** SAT5141 — Clinical Decision Support and AI Modeling  
**Project:** Agentic AI for Clinical Decision Support  
**Research Tracks:** Sepsis-SAGE and CardioGuard  

---

## 1. Week 6 Baseline and Previous Work

During Week 6, the project established a non-agentic machine learning baseline for two clinical decision support applications.

**Sepsis-SAGE** focuses on acute sepsis risk assessment among hospitalized and intensive care patients. Its primary baseline model is XGBoost, with qSOFA used as a clinical comparator.

**CardioGuard** focuses on long-term cardiovascular risk assessment. Its primary baseline model is Random Forest, with the Pooled Cohort Equations (PCE) used as a comparator.

The Week 6 pipeline incorporated MIMIC-IV Demo records, UCI Cleveland Heart Disease summary statistics, and synthetic patient records. Baseline models and evaluation artifacts were retained for subsequent integration with the agent architecture.

The original Week 6 project files, trained models, and SQLite database were preserved during Week 7.

**Week 6 model performance:** [Insert actual AUROC, sensitivity, specificity, and comparator values from the original Week 6 results.]

These baseline results must not be interpreted as performance on full MIMIC-IV, because the models have not been retrained or evaluated on that full database during Week 7.

## 2. Week 7 Database Integration

The main technical objective was to establish a local PostgreSQL environment using full MIMIC-IV and prepare a shared database architecture for Sepsis-SAGE and CardioGuard.

### 2.1 PostgreSQL Installation and Data Import

PostgreSQL 16 was installed on the local Windows computer. A database named `mimiciv` and an application role named `mimic` were created.

The full MIMIC-IV clinical dataset was imported using the official MIT-LCP PostgreSQL loader.

Database creation, data loading, constraint creation, indexing, and validation completed successfully.

The PostgreSQL loader reported:

- `create`: completed
- `load`: completed
- `constraint`: completed
- `index`: completed
- `validate`: completed
- Final status: `MIMIC-IV build complete`

All 28 validation checks passed.

### 2.2 Verified MIMIC-IV Record Counts

| Database Table | Records | Validation |
|---|---:|---|
| `mimiciv_hosp.patients` | 364,627 | PASSED |
| `mimiciv_hosp.admissions` | 546,028 | PASSED |
| `mimiciv_icu.icustays` | 94,458 | PASSED |
| `mimiciv_hosp.diagnoses_icd` | 6,364,488 | PASSED |
| `mimiciv_hosp.labevents` | 158,374,764 | PASSED |
| `mimiciv_icu.chartevents` | 432,997,491 | PASSED |

The database contains substantial clinical information, including hospital admissions, laboratory measurements, diagnoses, and ICU observations.

**Dataset release:** [Confirm exact MIMIC-IV version from source metadata. The observed counts correspond to the newer MIMIC-IV releases.]

### 2.3 CDSS Database Integration

The PostgreSQL architecture separates the original MIMIC-IV clinical tables from the project-specific CDSS data.

The following objects are defined for the CDSS layer:

| Database Object | Purpose | Verified Count |
|---|---|---|
| `cdss.v_mimic_adult_icu` | Adult ICU view for Sepsis-SAGE | 94458 |
| `cdss.patients` | Synthetic CardioGuard cohort | 450 |
| `cdss.uci_moments` | UCI Cleveland summary statistics | 4 |

The CardioGuard cohort is designed to use synthetic patients shaped by UCI summary statistics rather than inserting original UCI patient records.

The CDSS tables and adult ICU view are managed through `src/data/postgres_store.py`.

## 3. PostgreSQL Schema Architecture

The project uses a single local PostgreSQL database with separate schemas:

- `mimiciv_hosp`: Hospital admissions, patients, diagnoses, and laboratory records.
- `mimiciv_icu`: Intensive care stays, chart events, and related observations.
- `cdss`: Project-specific synthetic records, UCI summary statistics, and the adult ICU view.

Sepsis-SAGE uses the clinical information stored in the MIMIC-IV schemas, while CardioGuard uses the synthetic cardiovascular cohort stored in the CDSS schema.

The database architecture allows the projects to share database infrastructure while maintaining separate patient populations.

![PostgreSQL database architecture](../figures/11_postgres_mimic_iv.png)

The full clinical tables remain in PostgreSQL, outside the project's Git repository. Connection credentials are stored separately in `.env`.

## 4. Eight-Agent Architecture Design

Week 7 also introduced a shared eight-agent architecture for Sepsis-SAGE and CardioGuard.

The architecture is defined in `src/agents/architecture.py`, while `src/agents/graph.py` provides the orchestration interface.

Both projects follow the same agent sequence:

```text
Data Verification
       ↓
Preprocessing
       ↓
Risk Scoring
       ↓
Diagnosis Support
       ↓
Treatment and Medication Safety
       ↓
Validation / Quality Control
       ↓
Escalation
       ↓
Explanation and Audit
```

### 4.1 Agent Responsibilities

| Order | Agent | Reads | Writes |
|---|---|---|---|
| 1 | Data Verification | patient | verification |
| 2 | Preprocessing | patient, verification | preprocessing |
| 3 | Risk Scoring | patient, preprocessing | risk |
| 4 | Diagnosis Support | patient, risk | diagnosis |
| 5 | Treatment Safety | patient | treatment |
| 6 | Validation / QC | patient, risk | qc |
| 7 | Escalation | verification, risk, treatment, qc | escalation |
| 8 | Explanation and Audit | verification, risk, escalation, qc | explanation, audit |

The four primary syllabus roles are Data Verification, Risk Scoring, Escalation, and Explanation/Audit. Four supporting roles provide preprocessing, diagnosis support, treatment safety, and quality control.

### 4.2 Clinical Safety and Human Oversight

Data Verification precedes Preprocessing so that missing or stale measurements are identified before imputation.

Risk Scoring will eventually use the trained Week 6 models without retraining them during routine patient assessment.

Escalation is designed to route concerning or incomplete cases for human clinical review. The architecture does not autonomously diagnose, prescribe medication, or perform clinical actions.

The final Explanation and Audit Agent is designed to create an interpretable decision explanation and an auditable record of the assessment.

![Eight-agent message flow](../figures/12_week7_agent_message_flow.png)

### 4.3 Agent Implementation Status

The architecture and orchestration interface are designed, but actual agent execution is intentionally deferred to Week 8.

The `AgentPipeline.run()` method raises `NotImplementedError`, reflecting the planned implementation schedule.

**Architecture tests:** [Record actual pytest results.]

## 5. Open-Source and Enterprise Agent Comparison

The project follows a local, open-source development approach using Python, PostgreSQL, and previously trained machine learning models.

Enterprise agent platforms such as Microsoft Copilot Studio, Amazon Bedrock Agents, and Google Vertex AI Agent Builder provide alternative orchestration and integration capabilities.

The future comparison will consider implementation complexity, cost, portability, auditability, and data governance.

For Week 7, no enterprise agents were deployed, and no credentialed MIMIC-IV patient records were transmitted to external AI services.

The full enterprise-versus-open-source evaluation remains a later project deliverable.

## 6. Challenges, Limitations, and Incomplete Work

### Challenges

The full MIMIC-IV database required significant storage and processing resources. Importing and indexing large tables, particularly `chartevents`, was computationally intensive.

The loading process was interrupted during index creation and later resumed successfully using the official loader's progress-tracking mechanism. Previously completed loading stages were retained.

The final database validation passed all 28 checks.

### Current Limitations

- The eight agents have not yet been implemented for runtime execution.
- The baseline models have not been retrained or evaluated on full MIMIC-IV.
- The adult ICU view is not yet a fully labeled sepsis prediction cohort.
- The clinical decision support dashboard and clinician approval workflow are not yet implemented.
- The exact dataset release and remaining CDSS row counts require final confirmation.

These limitations are consistent with the Week 7 focus on database integration and architecture design.

