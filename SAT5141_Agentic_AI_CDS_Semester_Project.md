# SAT5141 — Clinical Decision Support & AI Modeling

## Fall '26 Semester Research Project for On-Campus Students

## Agentic AI for Clinical Decision Support

### Weeks 3–14 Tentative Project Guide

## 1. Why This Project Design

Agentic AI is one of the fastest-moving frontiers in healthcare AI. Recent scoping reviews confirm that agentic systems can plan multi-step workflows, call tools, orchestrate specialist sub-agents, and generate auditable reasoning traces, but most published systems remain exploratory, under-validated, and lack standardized evaluation. This project puts students in the position to build, test, and critically evaluate a real agentic clinical decision support (CDS) pipeline, directly satisfying the course's requirement to implement an AI model for a targeted population health measure, justified by literature, tested against real or realistic clinical data, and analyzed for accuracy.

One to two groups will build **complementary but distinct** agentic CDS systems that share one underlying architecture pattern (data verification → risk modeling → escalation → auditable explanation) applied to two tentative different care settings: 1) acute inpatient deterioration versus 2) chronic outpatient cardiovascular risk. This lets both groups learn the same core agentic AI skills while producing genuinely different research contributions, and it sets up a natural comparative discussion in the final weeks about how agentic AI behaves differently across acute versus chronic care contexts.

## 2. Grounding Literature (to be assigned across the semester)

All items below are real, currently indexed publications or guidance documents. Each group must still independently locate and cite at least 7 peer-reviewed primary sources per the syllabus requirement; the list below is a **starter set** distributed across the weekly topics, not a substitute for the group's own literature review.

### Agentic AI in healthcare — foundations and limits

- Collaço, B. G. et al. (2026). The role of agentic artificial intelligence in healthcare: a scoping review. *npj Digital Medicine*. [nature.com/articles/s41746-026-02517-5](http://nature.com/articles/s41746-026-02517-5)
- Kolbinger, F. R. et al. (2026). Agentic AI for interdisciplinary clinical decision support in high-stakes settings. *PMC*. [pmc.ncbi.nlm.nih.gov/articles/PMC13366225](http://pmc.ncbi.nlm.nih.gov/articles/PMC13366225)
- Acharya, D. B., Kuppan, K., & Divya, B. (2025). Agentic AI: autonomous intelligence for complex goals — a comprehensive survey. *IEEE Access*, 13, 18912–18936. [ieeexplore.ieee.org/abstract/document/10849561](http://ieeexplore.ieee.org/abstract/document/10849561)

### Agentic AI evaluation and benchmarking

- Kehkashan, T. et al. (2026). A comprehensive review of agentic AI evaluation. *Artificial Intelligence Review*. [link.springer.com/article/10.1007/s10462-026-11571-0](http://link.springer.com/article/10.1007/s10462-026-11571-0)
- Liu, Y. et al. (2026). Benchmarking large language model-based agent systems in medicine (AgentClinic, MedAgentsBench). *npj Digital Medicine*. [nature.com/articles/s41746-026-02443-6](http://nature.com/articles/s41746-026-02443-6)

### Data infrastructure

- Johnson, A. E. W. et al. (2023). MIMIC-IV, a freely accessible electronic health record dataset. *Scientific Data*. [nature.com/articles/s41597-022-01899-x](http://nature.com/articles/s41597-022-01899-x)
- Bennett, A. M. et al. (2023). MIMIC-IV on FHIR: converting a decade of in-patient data into an exchangeable, interoperable format. *JAMIA*. [pubmed.ncbi.nlm.nih.gov/36688534](http://pubmed.ncbi.nlm.nih.gov/36688534)
- Synthetic EHR generation using open-source generative models (EMR-WGAN) with MIMIC-IV. *JMIR AI* (2024). [ai.jmir.org/2024/1/e52615](http://ai.jmir.org/2024/1/e52615)

### Clinical measures underlying each track

- Singer, M. et al. (2016). The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3). *JAMA*. (Sepsis-SAGE track) [pubmed.ncbi.nlm.nih.gov/26903338](http://pubmed.ncbi.nlm.nih.gov/26903338)
- Goff, D. C. et al. (2014). ACC/AHA Pooled Cohort Risk Equations for ASCVD. *Circulation*. [ahajournals.org/doi/10.1161/01.cir.0000437741.48606.98](http://ahajournals.org/doi/10.1161/01.cir.0000437741.48606.98)

### Safety, bias, and regulation — required critical-appraisal readings for both projects

- Obermeyer, Z. et al. (2019). Dissecting racial bias in an algorithm used to manage the health of populations. *Science*. [science.org/doi/10.1126/science.aax2342](http://science.org/doi/10.1126/science.aax2342)
- U.S. FDA (2025). Artificial Intelligence-Enabled Device Software Functions: Lifecycle Management and Marketing Submission Recommendations. [fda.gov](http://fda.gov/regulatory-information/search-fda-guidance-documents/artificial-intelligence-enabled-device-software-functions-lifecycle-management-and-marketing)
- Cherecheș, R. et al. (2026). Autonomous clinical artificial intelligence and the validation gap. [academic.oup.com/eurpub/article/36/4/ckag068/8712084](http://academic.oup.com/eurpub/article/36/4/ckag068/8712084)

### Agent framework references

- LangChain/LangGraph, CrewAI, and Microsoft AutoGen framework comparisons for stateful, multi-agent orchestration.

## 3. Tooling Stack (100% Open Source, Google Colab-Compatible)

| Layer | Tool | Notes |
|---|---|---|
| Notebook environment | Google Colab (free tier) | No local install needed |
| Agent orchestration | **LangGraph** (primary) or **CrewAI** (alternative) | Both are MIT-licensed, pip-installable, and designed for stateful multi-agent workflows |
| LLM backend | Open-weight model via Hugging Face transformers (e.g., a small instruction-tuned model) OR a free-tier hosted API key (student's choice) | Avoids cost; document rate limits |
| ML modeling | scikit-learn, xgboost, lightgbm | For the baseline and agent-invoked risk models |
| Data source (Sepsis-SAGE) | MIMIC-IV Clinical Database Demo (100 de-identified ICU patients, open access, no credentialing required) | Available via PhysioNet Open Data / AWS Open Data Registry |
| Data source (CardioGuard) | Synthea synthetic patient generator output (pre-generated CSV/FHIR bundle samples, open source) | No PHI; fully synthetic, no credentialing required |
| Explainability | shap | For required "algorithm justification" and clinical explanation agent |
| Human-in-the-loop demo | gradio (runs inline in Colab) | Lightweight dashboard, no deployment needed |
| Version control | GitHub (per-student repo) | Required final submission location |

**Enterprise agentic AI (learn, do not implement):** Microsoft Copilot Studio / Azure AI Foundry Agent Service, AWS Bedrock Agents, Google Vertex AI Agent Builder, and OpenAI's enterprise Agents/Assistants platform. Each group will produce a one-page comparison memo (Week 11) contrasting these with their open-source build on cost, HIPAA/BAA compliance, customizability, and vendor lock-in. Add ROI parameters and accessibility with integrations of other applications and platforms.

## 4. Project 1 — "Sepsis-SAGE": Agentic Early-Warning CDS for ICU Deterioration

**Population:** Adult ICU patients, MIMIC-IV Clinical Database Demo cohort (100–500 de-identified patients).

**Clinical measure:** Early sepsis risk/deterioration flag, informed by Sepsis-3 criteria (SOFA score components) and qSOFA, using vitals (heart rate, respiratory rate, temperature, blood pressure) and labs (WBC, lactate, creatinine, platelets).

**Codes to extract and report (per syllabus requirement):** ICD-10 diagnosis codes for sepsis/septic shock (A41.x, R65.2x), relevant procedure codes (e.g., central line placement, mechanical ventilation), and medication codes for vasopressors/antibiotics (RxNorm).

**Baseline algorithm:** Gradient boosted trees (XGBoost) or logistic regression predicting deterioration within a defined time window, benchmarked against qSOFA threshold rule.

**Agent architecture (implement as 4 cooperating agents in LangGraph/CrewAI):**

1. **Data Verification Agent** — checks completeness/timeliness of vitals and labs before proceeding (models the "identity/provenance" trust-check pattern seen in current agentic CDS literature).
2. **Risk Scoring Agent** — calls the trained ML model as a tool and returns a probability/score.
3. **Escalation Agent** — applies threshold/policy logic; routes high-risk, ambiguous, or incomplete cases to a "human review" queue rather than auto-acting.
4. **Explanation & Audit Agent** — generates a SHAP-based plain-language rationale and writes a structured decision log entry (mirrors the "observe → verify → escalate → record" pattern common to agentic trust architectures).

**Severity/risk adjustment:** Stratify performance by age band and comorbidity count; discuss limitations given the 100-patient demo sample size.

## 5. Project 2 — Agentic Chronic-Disease CDS for Cardiovascular Risk & Medication Safety

**Population:** Synthetic outpatient adults aged 40–75 with hypertension/diabetes comorbidity risk factors, generated via Synthea (fully synthetic, no PHI, no credentialing required).

**Clinical measure:** 10-year ASCVD risk stratification plus a medication-safety check (drug-drug interaction / contraindication flagging) for patients on multiple cardiovascular medications.

**Codes to extract and report (per syllabus requirement):** ICD-10 diagnosis codes (I10 hypertension, E11.x type 2 diabetes, I25.x ischemic heart disease), CPT procedure codes (lipid panel, A1C test), and RxNorm medication codes (statins, ACE inhibitors, metformin).

**Baseline algorithm:** Logistic regression or random forest risk score benchmarked against the ACC/AHA Pooled Cohort Risk Equations as the clinical reference standard (locate and cite the original 2014 Circulation paper).

**Agent architecture (same 4-role pattern as Project 1, but applied to chronic care):**

1. **Data Verification Agent** — checks for missing labs (lipid panel, A1C) and stale data (e.g., no visit in 12+ months) before scoring.
2. **Risk Scoring Agent** — calls the trained ASCVD-style model as a tool.
3. **Medication Safety Agent** (unique to this track) — a rule-based tool-calling agent that checks the patient's medication list against a small open drug-interaction reference table.
4. **Escalation & Audit Agent** — routes high-risk or drug-interaction cases to human review, logs rationale.

**Severity/risk adjustment:** Stratify by comorbidity burden (diabetes + hypertension vs. hypertension alone) and by number of concurrent medications (polypharmacy risk).

**Why this pairs well with Group 1:** Same four-role agent pattern, same evaluation framework, same milestone structure — but applied to acute/inpatient/time-series data versus chronic/outpatient/longitudinal data, using a different open dataset strategy (credential-free MIMIC-IV demo vs. fully synthetic Synthea data). This lets the class compare, in Week 14, how agentic CDS behaves differently across care settings and data realism levels.

## 6. Week-by-Week Plan (Weeks 3–14)

| Week | Core Activity (both projects) | Deliverable Due | Additional Agentic AI Topic |
|---|---|---|---|
| 3 | Finalize population/measure choice; begin literature search; set up GitHub repo and Colab workspace | Milestone: Research Proposal – Title & Abstract | Landscape of agentic AI in healthcare: definitions, autonomy levels, current maturity |
| 4 | Deepen literature review toward 7+ peer-reviewed sources; finalize data source access (MIMIC-IV demo or Synthea); document diagnosis/procedure/drug codes | Annotated bibliography draft + confirmed dataset | Healthcare data infrastructure: MIMIC-IV, MIMIC-IV on FHIR, Synthea, synthetic EHR generation |
| 5 | Set up Colab environment; install LangGraph/CrewAI; build data ingestion + cohort summary notebook | Working Colab notebook: cohort loaded, basic descriptive stats | Agentic architecture patterns: ReAct, planner-executor, tool-calling, observe-verify-escalate-record loop |
| 6 | Build and validate the baseline (non-agentic) ML model for the clinical measure; compute AUROC/sensitivity/specificity | Baseline model notebook + metrics table | Explainability and regulatory expectations for CDS models; SHAP overview; intro to FDA AI/SaMD draft guidance |
| 7 | Design the 4-agent architecture (roles, tools, message flow); draft architecture diagram | Milestone: Progress Report 1 | Multi-agent orchestration patterns; preview of enterprise agent platforms (Copilot Studio, Bedrock Agents, Vertex Agent Builder) — comparison only, not implementation |
| 8 | Implement Agent v1: Data Verification Agent + Risk Scoring Agent wired to baseline model; run on sample patients | Working agent notebook v1 with logged decisions | Tool-calling reliability and failure modes in agentic systems |
| 9 | Implement Escalation Agent + Explanation/Audit Agent; build structured decision log | Full 4-agent pipeline notebook | Evaluation metrics for agentic systems: task completion rate, tool-call correctness, escalation accuracy, hallucination rate |
| 10 | Build evaluation harness comparing agentic pipeline vs. baseline model; run subgroup/severity-adjustment analysis | Evaluation notebook + subgroup analysis writeup | Bias and fairness in clinical algorithms — required critical reading and in-class discussion of Obermeyer et al. (2019) |
| 11 | Human-in-the-loop dashboard (Gradio) showing agent recommendation + override option; enterprise vs. open-source comparison memo | Milestone: Progress Report 2 + 1-page enterprise-platform comparison memo | Deep dive: enterprise agentic AI in healthcare (cost, HIPAA/BAA, compliance, lock-in) |
| 12 | Full pipeline integration test; ablation study (agentic vs. non-agentic); stress test with edge/incomplete-data cases | Final results notebook: comparison tables, charts, ablation results | Limitations of agentic AI in healthcare: validation gaps, automation bias, liability, regulatory uncertainty (Cherecheș et al.; FDA lifecycle guidance) |
| 13 | Assemble final PowerPoint per required outline; draft README.md; clean/comment all code; rehearse recorded presentation | Draft PPT + draft README.md + rough narrated run-through | Presenting mixed technical/clinical work; preparing for peer Q&A discussion norms |
| 14 | Finalize and submit everything to each group member's individual GitHub repository; post/answer Canvas Q&A discussion for at least 2 other groups | Final Submission: PPT, README.md, working code + resources, 8–10 min recorded presentation, on GitHub | Synthesis discussion: comparing Sepsis-SAGE (acute/time-series) vs. CardioGuard (chronic/longitudinal) agentic CDS behavior |

## 7. Mapping to Syllabus Grading Criteria

| Syllabus Requirement | Where It's Satisfied in This Plan |
|---|---|
| Literature review, min. 7 peer-reviewed articles | Weeks 3–4 annotated bibliography, refined through Progress Reports 1 & 2 |
| Justification of population and measurement | Weeks 3–6: literature-driven population/measure selection, codes documented |
| Frequency/cost data, diagnosis/procedure/drug codes | Week 4 deliverable; carried into final README.md |
| Algorithm choice and justification, alternatives considered | Week 6 baseline model + Week 7 architecture design; discussed in final PPT |
| Strengths/weaknesses of data | Week 4 (dataset selection) and Week 10 (subgroup/bias analysis) |
| Severity/risk adjustment | Week 10 subgroup analysis for both tracks |
| Findings, recommendations, feasibility discussion | Week 12 final results + Week 13–14 final deliverables |
| Working, organized, commented code | Weeks 5, 6, 8, 9, 12 notebooks; final cleanup Week 13 |
| Model accuracy and relevance to population | Weeks 6, 9, 10, 12 evaluation notebooks |
| GitHub submission (PPT, README.md, code, video) | Week 14 final submission |

## 8. Final GitHub Repository Checklist (Week 14)

Each student's individual GitHub repository must contain:

- README.md with project abstract, population/measure justification, codes used, algorithm rationale, findings, and recommendations
- Final PowerPoint (per the required Research Presentation Outline Template)
- All working Colab notebooks (data ingestion, baseline model, agent pipeline, evaluation, dashboard demo)
- Recorded 8–10 minute presentation video
- Enterprise vs. open-source agentic AI comparison memo (1 page)
- Reference list (7+ peer-reviewed sources minimum)
