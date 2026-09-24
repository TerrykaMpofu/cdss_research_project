# Literature Analysis: Agentic AI for Clinical Decision Support (SAT5141)

## Grounding Literature Review

### Sepsis-SAGE (Project 1) vs. CardioGuard (Project 2)

## SECTION 1 — Agentic AI in Healthcare: Foundations and Limits

### 1. Collaço, B.G. et al. (2026) — Scoping review of agentic AI in healthcare

**Citation & Link:** Collaço, B.G. et al. (2026). The role of agentic artificial intelligence in healthcare: a scoping review. *npj Digital Medicine*. [nature.com/articles/s41746-026-02517-5](https://www.nature.com/articles/s41746-026-02517-5)

**Summary:** A PRISMA-ScR scoping review across five databases that identified only **seven eligible studies** meeting a strict definition of "agentic AI" (autonomous operation, goal-directed behavior, action initiation, and, in some cases, multi-agent collaboration) spanning emergency medicine, oncology, radiology, and rehabilitation. Reported outcomes included high accuracy in cancer diagnosis, treatment planning, alert generation, patient coaching, and workflow optimization, but only **one study involved an actual clinical trial with patients**; the rest were retrospective or simulation-based.

**Novelty:** The paper's central contribution is conceptual, not empirical: it proposes a formal distinction between "AI agents" (narrow, single-task tool-callers) and true "Agentic AI" (systems exhibiting autonomy, planning, and multi-agent orchestration), a distinction the field had been using inconsistently. It is also one of the first systematic (PRISMA-ScR-compliant) reviews to quantify just how few rigorously evaluated agentic systems exist in healthcare (7 out of an initial multi-hundred search yield).

**Potential Gaps:** The eligible-study pool is extremely small (n=7), which limits generalizability of any claims about accuracy or safety; risk-of-bias tools used (ROBINS-I, Cochrane RoB) were designed for trials, not for agentic-system evaluation, so they may under-capture agent-specific failure modes (tool-call errors, planning drift); and the review does not propose a standardized evaluation framework, it only calls for one, leaving an operational gap that this course's project must fill in practice.

**Use in Project 1/2:** This is the ideal **framing citation for both projects' introductions**. It justifies why Sepsis-SAGE and CardioGuard must be explicit about validation limitations (echoing the review's finding that most agentic systems remain "exploratory, under-validated"), and it supplies the exact agent-property vocabulary (autonomy, goal-direction, multi-agent collaboration, auditable reasoning) that both teams should use when describing their 4-agent architectures in the README and final presentation.

### 2. Kolbinger, F.R. & Kather, J.N. (2026) — Agentic AI for interdisciplinary clinical decision support

**Citation & Link:** Kolbinger, F.R. & Kather, J.N. (2026). Agentic AI for interdisciplinary clinical decision support in high-stakes care. *JHEP Reports* (hosted on PMC). [pmc.ncbi.nlm.nih.gov/articles/PMC13366225](https://pmc.ncbi.nlm.nih.gov/articles/PMC13366225/)

**Summary:** An editorial analyzing a case study (Hasjim et al., *Lancet Digital Health* 2026) that simulated a **multidisciplinary liver-transplant selection committee** using four role-specialized AI agents (hepatologist, surgeon, cardiologist, social worker). Across 8,412 cases, the simulated committee achieved 98.2% accuracy identifying absolute contraindications, 94.9% for 6-month survival benefit, and 92.0% for 1-year survival benefit. The authors highlight that the system also surfaced fairness gaps — lower transplant-recommendation rates for female, multiracial, and Hispanic patients — and use this to discuss the practical, regulatory, and ethical barriers (unstructured EHR data, misfit regulatory pathways, liability) blocking real-world deployment.

**Novelty:** It is one of the first published analyses of a **multi-role agentic committee** (not a single agent) applied to a genuinely multi-stakeholder, value-laden clinical decision — organ allocation — rather than a simple binary diagnostic task. It also pairs high predictive accuracy with an explicit algorithmic-fairness audit (disparate impact, cosine-similarity variable attribution per agent role), modeling a "bias-aware" evaluation approach many agentic AI papers omit.

**Potential Gaps:** The underlying study is retrospective and vignette-based (not prospective), relies on a single LLM/prompting strategy, and uses simplified binary endpoints that ignore patient-reported outcomes. The editorial itself is a commentary, not original research, so its "evidence" is second-hand interpretation of one paper's findings, and it does not propose concrete metrics for evaluating agent-role reasoning quality beyond what Hasjim et al. reported.

**Use in Project 1/2:** This paper is the **direct architectural template for the 4-agent role design** required in both Sepsis-SAGE and CardioGuard. The "role-aligned sub-agents with disparate-impact fairness auditing" pattern maps almost one-to-one onto the syllabus's Data Verification → Risk Scoring → Escalation → Explanation/Audit pipeline, and its bias findings are the strongest justification for why both projects must run subgroup/severity-adjusted fairness analysis (Week 10) rather than reporting only aggregate accuracy.

### 3. Acharya, D.B., Kuppan, K., & Divya, B. (2025) — Comprehensive survey of Agentic AI

**Citation & Link:** Acharya, D.B., Kuppan, K., & Divya, B. (2025). Agentic AI: autonomous intelligence for complex goals — a comprehensive survey. *IEEE Access*, 13, 18912–18936. [ieeexplore.ieee.org/abstract/document/10849561](https://ieeexplore.ieee.org/abstract/document/10849561)

**Summary:** A broad, foundational survey (391+ citations as of writing) covering the conceptual origins, defining characteristics, and core methodologies of agentic AI across domains, not healthcare-specific. It maps out planning/reasoning architectures, tool-use and memory mechanisms, multi-agent coordination patterns, and proposes a high-level framework for "safely and effectively integrating Agentic AI into society."

**Novelty:** Its novelty is breadth and timing: published early in the LLM-agent boom, it is one of the first attempts to unify terminology (agent vs. agentic AI) and consolidate scattered technical patterns (ReAct, planner-executor, tool-calling loops) into a single taxonomy that has since become a standard reference point cited by nearly every subsequent agentic AI paper, including Collaço et al. above.

**Potential Gaps:** Because it is domain-agnostic, it offers no healthcare-specific risk analysis, no regulatory discussion (FDA/EU AI Act), and no empirical benchmarking of its own — it synthesizes existing literature rather than testing agent performance. Its governance framework is high-level and aspirational rather than operational/testable.

**Use in Project 1/2:** Use this as the **technical-vocabulary and architecture-pattern source** for the Week 5 "agentic architecture patterns" module and the Week 7 architecture-diagram deliverable. It is the right citation when justifying *why* a LangGraph/CrewAI four-agent pipeline (rather than a single monolithic model) is an appropriate design choice for both Sepsis-SAGE and CardioGuard.

## SECTION 2 — Agentic AI Evaluation and Benchmarking

### 4. Kehkashan, T. et al. (2026) — Comprehensive review of agentic AI evaluation

**Citation & Link:** Kehkashan, T. et al. (2026). From benchmarks to deployment: a comprehensive review of agentic AI evaluation. *Artificial Intelligence Review*, 59, 167. [link.springer.com/article/10.1007/s10462-026-11571-0](https://link.springer.com/article/10.1007/s10462-026-11571-0)

**Summary:** A systematic (PRISMA-guided) review of **15 major agent benchmarks** (AgentBench, WebArena, SWE-bench, PaperBench, MLGym, BrowserGym, HumanEval, MBPP, GAIA, ToolBench, Terminal-Bench, Mind2Web, ALFWorld, BabyAI, HotPotQA), using software-engineering agents as the primary case study. The central finding: **0 of 15 benchmarks integrate safety or security scoring, 0 of 15 include cost-efficiency metrics, and 13 of 15 rely solely on binary success measures**, meaning benchmark performance is systematically disconnected from real-world deployment viability.

**Novelty:** Rather than describing what benchmarks measure (as prior surveys do), this review is unique in framing **evaluation methodology itself, not model capability, as the primary bottleneck** to reliable agent deployment, and it quantifies this gap directly (e.g., "0/15 benchmarks integrate security"). It introduces a trajectory-level, multi-dimensional evaluation framework (cost, safety, maintainability, reproducibility) as an alternative to today's pass/fail metrics.

**Potential Gaps:** Its analysis is drawn overwhelmingly from software-engineering agent benchmarks; none of the 15 benchmarks reviewed are healthcare-specific, so its conclusions must be extrapolated (carefully) to clinical agentic systems. The proposed multidimensional framework is qualitative/comparative rather than a ready-to-use scoring rubric, meaning both projects will have to have the team operationalize concrete metrics themselves.

**Use in Project 1/2:** This is the **key justification for Week 9's evaluation-metrics module** (task completion rate, tool-call correctness, escalation accuracy, hallucination rate). Both projects should explicitly cite this paper when explaining why their evaluation harness goes beyond simple AUROC/accuracy to include escalation-routing correctness and audit-log completeness, directly addressing the "binary metrics are insufficient" critique for their own agentic pipelines.

### 5. Liu, Y. et al. (2026) — Benchmarking LLM-based agent systems in medicine

**Citation & Link:** Liu, Y. et al. (2026). Benchmarking large language model-based agent systems for clinical decision tasks. *npj Digital Medicine*. [nature.com/articles/s41746-026-02443-6](https://www.nature.com/articles/s41746-026-02443-6)

**Summary:** Empirically benchmarks two agent systems — open-source OpenManus (built on Llama-4) and proprietary Manus — across three benchmark families: **AgentClinic** (stepwise doctor-patient dialog simulation), **MedAgentsBench** (knowledge-intensive medical QA), and Humanity's Last Exam. Results: agent systems achieved **only modest accuracy gains** over baseline LLMs (e.g., 60.3% on AgentClinic MedQA, 28.0% on AgentClinic MIMIC, 30.3% on MedAgentsBench, 8.6% on HLE text), while incurring **>10× token usage and >2× latency**. 89.9% of hallucinations were caught by in-agent safeguards, but hallucinations remained prevalent.

**Novelty:** It is one of the first controlled, head-to-head empirical comparisons of open-source vs. proprietary agent architectures on standardized medical benchmarks, and it explicitly quantifies the **cost/accuracy trade-off** (token usage, latency) that most agentic AI papers ignore, directly operationalizing the critique raised by Kehkashan et al. (above).

**Potential Gaps:** The benchmarks (AgentClinic, MedAgentsBench, HLE) are simulation/QA-style rather than real EHR-integrated decision support, so findings may not transfer directly to a live ICU or outpatient CDS pipeline. The study also does not test agent performance stratified by patient subgroup (age, race, comorbidity), leaving an important fairness gap unaddressed.

**Use in Project 1/2:** Directly informs the **ablation study (Week 12)** for both projects, where the team should benchmark their agentic pipeline against their non-agentic baseline model and report similar cost metrics (added latency/compute per case) alongside accuracy, exactly as Liu et al. do. It's also a strong caution against over-claiming: it supports a realistic, modest framing of expected agentic-pipeline gains over the XGBoost/logistic-regression baselines in both projects.

## SECTION 3 — Data Infrastructure

### 6. Johnson, A.E.W. et al. (2023) — MIMIC-IV

**Citation & Link:** Johnson, A.E.W. et al. (2023). MIMIC-IV, a freely accessible electronic health record dataset. *Scientific Data*, 10, 1. [nature.com/articles/s41597-022-01899-x](https://www.nature.com/articles/s41597-022-01899-x)

**Summary:** Describes the construction of MIMIC-IV, a decade-spanning (2008–2019) deidentified EHR database from Beth Israel Deaconess Medical Center, organized into hosp, icu, and note modules. Details acquisition (BIDMC data warehouse + MetaVision ICU system), transformation into a relational PostgreSQL schema, and HIPAA Safe Harbor deidentification (date-shifting, PHI removal, unique re-assigned IDs). Covers diagnosis/procedure coding (ICD-9/10-CM/PCS), medication administration (eMAR), labs, microbiology, and free-text notes.

**Novelty:** MIMIC-IV's novelty over MIMIC-III is its modular architecture designed explicitly to support **linkage with external data modalities** (e.g., FHIR conversion, imaging, genomics) and its inclusion of electronic medication administration records (eMAR), a granular administration-level data source most public ICU datasets lack.

**Potential Gaps:** Single-site data (BIDMC only) limits generalizability across health systems and populations; one-year mortality censoring limits long-term outcome analyses; and the ICD/coding pipeline, while validated, still has known gaps in seq_num diagnosis-priority ordering that the authors themselves flag as unreliable for research ranking purposes.

**Use in Project 1/2:** This is the **foundational data-source citation for Sepsis-SAGE**, justifying the 100–500 patient MIMIC-IV Clinical Database Demo cohort, and it also underlies CardioGuard indirectly since the EMR-WGAN synthetic-data tutorial (below) uses MIMIC-IV as its training source. Both README files must cite this paper when documenting data provenance and the ICD-10/RxNorm code extraction pipeline required by the syllabus.

### 7. Bennett, A.M. et al. (2023) — MIMIC-IV on FHIR

**Citation & Link:** Bennett, A.M., Ulrich, H., van Damme, P., Wiedekopf, J., & Johnson, A.E.W. (2023). MIMIC-IV on FHIR: converting a decade of in-patient data into an exchangeable, interoperable format. *JAMIA*, 30(4), 718–725. [pubmed.ncbi.nlm.nih.gov/36688534](https://pubmed.ncbi.nlm.nih.gov/36688534/)

**Summary:** Converts the relational MIMIC-IV database into HL7 FHIR R4 format, producing 25 profiles, 2 extensions, 35 ValueSets, and 34 CodeSystems. The demo dataset (100 patients, ~915,000 resources) and full dataset (315,000 patients, ~5.84 million resources) are published on PhysioNet along with a FHIR Implementation Guide.

**Novelty:** This is the **first openly accessible, deidentified critical-care dataset published natively in FHIR**, bridging a major interoperability gap: most public critical-care datasets (MIMIC-III/IV, eICU) exist only in proprietary relational schemas that don't reflect how real-world EHR/HIE systems exchange data.

**Potential Gaps:** The authors acknowledge terminology-mapping and profiling decisions required subjective judgment calls (e.g., how granular to make ValueSets), which may not generalize to other institutions' FHIR implementations; and FHIR conversion introduces its own validation burden (conformance-checking) that is a nontrivial additional step for any downstream agentic pipeline attempting to query it.

**Use in Project 1/2:** Directly relevant to Sepsis-SAGE's **Data Verification Agent**, which is explicitly modeled on the "identity/provenance trust-check pattern" — this paper demonstrates what FHIR-structured provenance and interoperable resource validation actually look like in a real critical-care dataset, giving the team a concrete technical reference for how an agent might verify vitals/labs completeness against a FHIR-compliant source in a live deployment scenario (even though the course itself may use the flat MIMIC-IV demo CSVs).

### 8. Yan, C. et al. (2024) — Synthetic EHR generation with EMR-WGAN on MIMIC-IV

**Citation & Link:** Yan, C. et al. (2024). Generating synthetic electronic health record data using generative adversarial networks: tutorial. *JMIR AI*, 3, e52615. [ai.jmir.org/2024/1/e52615](https://ai.jmir.org/2024/1/e52615)

**Summary:** A step-by-step tutorial demonstrating how to generate structured synthetic EHR data using **EMR-WGAN** (a Wasserstein GAN variant) trained on a 181,294-patient MIMIC-IV cohort (demographics, diagnoses as phecodes, BMI, blood pressure). Covers data preprocessing (outlier removal, missing-value imputation, normalization, low-prevalence concept handling), GAN training pitfalls (mode collapse, unstable convergence), and a full suite of data-quality metrics: dimension-wise distribution, column-wise correlation, latent cluster analysis, medical concept abundance, clinical knowledge violation, prediction performance (TRTR vs. TSTR AUROC), feature importance overlap, and privacy risks (membership/attribute inference).

**Novelty:** Prior EMR-WGAN literature described model architecture but not a **fully reproducible end-to-end pipeline**; this tutorial closes that gap with open-sourced code and a transparent walkthrough, and it notably surfaces a concrete fairness failure — male-specific diagnoses were >10x more likely to be incorrectly assigned to female synthetic records than the reverse — that most synthetic-data papers gloss over.

**Potential Gaps:** The demonstration explicitly does not enforce clinical logical constraints (e.g., sex-specific diagnosis rules) during training, intentionally leaving "clinical knowledge violation" as an observable failure mode rather than solving it; and fairness evaluation across protected subpopulations is explicitly skipped in the demo "due to complexity," leaving a real, acknowledged gap for downstream users to address themselves.

**Use in Project 1/2:** Most relevant to **CardioGuard's use of Synthea** as an alternative synthetic-data strategy — this paper is the natural comparison point when the Week 11 enterprise-vs-open-source and Week 14 synthesis discussions ask teams to reflect on "data realism levels" (Synthea's rule-based simulation vs. GAN-based statistical synthesis). It also gives CardioGuard's Data Verification Agent a template for checking synthetic data for clinical-logic violations (e.g., a male patient flagged with a female-specific ICD-10 code) before scoring.

## SECTION 4 — Clinical Measures Underlying Each Track

### 9. Singer, M. et al. (2016) — Sepsis-3 Definitions

**Citation & Link:** Singer, M. et al. (2016). The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3). *JAMA*, 315(8), 801–810. [pubmed.ncbi.nlm.nih.gov/26903338](https://pubmed.ncbi.nlm.nih.gov/26903338/)

**Summary:** The consensus task-force paper that redefined sepsis as "life-threatening organ dysfunction caused by a dysregulated host response to infection," replacing the older SIRS-based definition. Introduces the SOFA score (≥2-point increase indicating organ dysfunction) as the clinical operationalization criterion, and qSOFA as a bedside screening tool for use outside the ICU.

**Novelty:** Sepsis-3 was the first major update in over a decade to shift sepsis definition away from a purely inflammatory (SIRS) model toward an organ-dysfunction model, directly changing which patients are classified as septic and reshaping subsequent clinical AI risk models built on this framework.

**Potential Gaps:** qSOFA, while simple and bedside-usable, has since been shown in follow-up literature to have lower sensitivity for identifying sepsis than SIRS criteria in some populations, particularly early in presentation — a known limitation the original paper does not fully anticipate, and one your team should note when using qSOFA as a comparator threshold.

**Use in Project 1/2:** This is the **core clinical ground-truth definition for Sepsis-SAGE** — it directly justifies the SOFA/qSOFA-based labeling scheme, the vitals/labs feature set (heart rate, respiratory rate, temperature, blood pressure, WBC, lactate, creatinine, platelets), and the baseline qSOFA-threshold-rule benchmark that the ML risk model must outperform.

### 10. Goff, D.C. et al. (2014) — ACC/AHA Pooled Cohort Risk Equations

**Citation & Link:** Goff, D.C. et al. (2014). 2013 ACC/AHA Guideline on the Assessment of Cardiovascular Risk. *Circulation*, 129(25 Suppl 2), S49–S73. [ahajournals.org/doi/10.1161/01.cir.0000437741.48606.98](https://www.ahajournals.org/doi/10.1161/01.cir.0000437741.48606.98)

**Summary:** Establishes the Pooled Cohort Equations, sex- and race-specific regression models estimating a patient's 10-year risk of atherosclerotic cardiovascular disease (ASCVD) using age, cholesterol, blood pressure, smoking status, and diabetes status. This became the clinical reference standard used to guide statin-therapy initiation decisions in US clinical practice.

**Novelty:** It replaced the older Framingham-based risk models with equations derived from more contemporary, racially diverse cohort data (though still limited to Black and White populations), explicitly separating risk equations by race and sex to improve calibration.

**Potential Gaps:** Numerous validation studies since 2014 have shown the Pooled Cohort Equations tend to **overestimate risk** in some contemporary populations and perform inconsistently outside Black/White demographic categories, since other racial/ethnic groups were not included in derivation cohorts — a calibration and equity gap directly relevant to any CDS system built on it.

**Use in Project 1/2:** This is the **core clinical reference standard for CardioGuard**; it justifies the ASCVD risk-stratification target, the logistic regression/random forest baseline model design, and provides the direct benchmark ("locate and cite the original 2014 Circulation paper," per the syllabus) against which the agentic pipeline's risk-scoring agent must be evaluated.

## SECTION 5 — Safety, Bias, and Regulation (Required for Both Projects)

### 11. Obermeyer, Z. et al. (2019) — Dissecting racial bias in a population-health algorithm

**Citation & Link:** Obermeyer, Z., Powers, B., Vogeli, C., & Mullainathan, S. (2019). Dissecting racial bias in an algorithm used to manage the health of populations. *Science*, 366(6464), 447–453. [science.org/doi/10.1126/science.aax2342](https://www.science.org/doi/10.1126/science.aax2342)

**Summary:** Analyzes a widely used commercial algorithm that predicted patient healthcare needs using **prior healthcare costs as a proxy for health need**. Because Black patients historically incurred lower costs for the same level of illness (due to unequal access, not lower need), the algorithm systematically assigned Black patients lower risk scores than equally sick White patients, reducing their access to extra care resources.

**Novelty:** This is a landmark real-world demonstration (not simulated) that **proxy-variable bias** — using cost as a stand-in for health need — can encode structural racism into an algorithm even without race ever being an input feature, fundamentally reshaping how the field thinks about "fairness through unawareness" being insufficient.

**Potential Gaps:** The analysis is specific to one commercial algorithm and one cost-proxy design choice; it does not offer a general-purpose bias-detection toolkit that transfers automatically to other algorithm types (e.g., agentic LLM-based systems), leaving practitioners to adapt its proxy-variable-scrutiny lesson manually to new architectures.

**Use in Project 1/2:** **Required critical-appraisal reading for both tracks** per the syllabus. For Sepsis-SAGE, it demands scrutiny of whether vitals/labs availability itself is a proxy for care-seeking behavior or access (patients with more frequent labs may simply have better insurance/access, not worse illness). For CardioGuard, it directly parallels the concern that comorbidity documentation and lab completeness (lipid panel, A1C) may vary by socioeconomic access rather than true cardiovascular risk, reinforcing why both teams' Week 10 subgroup/severity-adjustment analysis is mandatory, not optional.

### 12. U.S. FDA (2025) — AI-Enabled Device Software Functions Draft Guidance

**Citation & Link:** U.S. Food and Drug Administration (2025, January 7). Artificial Intelligence-Enabled Device Software Functions: Lifecycle Management and Marketing Submission Recommendations (draft guidance). [fda.gov](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/artificial-intelligence-enabled-device-software-functions-lifecycle-management-and-marketing)

**Summary:** FDA's draft (non-binding) guidance recommending what marketing submissions for AI-enabled medical device software functions should contain across the **total product lifecycle**, including transparency documentation, predetermined change-control plans for updating models post-market, bias/performance-monitoring expectations, and design considerations for models that continue learning after deployment.

**Novelty:** It is one of the first FDA documents to explicitly grapple with **continuously updating/adaptive AI models** (as opposed to "locked" static algorithms), proposing lifecycle-based oversight (predetermined change control plans) rather than one-time premarket clearance — a regulatory model better suited (though still imperfect) for agentic systems that may behave differently across deployments.

**Potential Gaps:** As a *draft* and *advisory* (non-binding) guidance, it carries no legal enforcement mechanism; it was also developed with traditional single-model, single-output AI/SaMD in mind rather than multi-agent orchestrated systems — as later noted by Cherecheș et al. below, it offers no explicit framework for evaluating an autonomous agent that coordinates actions across multiple systems rather than producing one static output.

**Use in Project 1/2:** This is the **regulatory-context citation for Week 6 and Week 12** modules in both projects. It should be cited in each team's "algorithm justification" and "feasibility discussion" sections to demonstrate awareness of what a real-world regulatory submission for their model type would require (bias monitoring, transparency documentation, and change-control planning), even though the actual course deliverable is a Colab prototype rather than an FDA submission.

### 13. Cherecheș, R. (2026) — Autonomous clinical AI and the validation gap

**Citation & Link:** Cherecheș, R. (2026). Autonomous clinical Artificial Intelligence and the validation gap: structural risks and regulatory priorities for European health systems. *European Journal of Public Health*, 36(4), ckag068. [academic.oup.com/eurpub/article/36/4/ckag068/8712084](https://academic.oup.com/eurpub/article/36/4/ckag068/8712084)

**Summary:** A viewpoint essay, prompted by major vendors (Oracle, Amazon, Google, Epic) unveiling autonomous clinical AI agents at HIMSS 2026, arguing that validation science has not kept pace with agentic deployment. Cites a 2025 JAMA Network Open study finding that of 903 FDA-authorized AI medical devices, only about half report clinical performance studies and a quarter report none at all; a separate analysis found only 3.6% of authorization summaries report race/ethnicity data and just 1.6% include RCT evidence. Contrasts the US's non-binding, guidance-based regulatory approach with the EU AI Act's binding high-risk classification and the incoming EU Product Liability Directive (Dec 2026), which extends strict liability to AI/software products.

**Novelty:** It reframes agentic clinical AI not as "a smarter tool" but as **a clinical process that acts** (coordinating across EHRs and scheduling systems, adapting behavior based on outcomes), arguing existing validation frameworks (like FDA's 510(k) substantial-equivalence pathway) were built for static, single-output "devices" and structurally cannot evaluate self-adapting, multi-system agentic behavior. It is also one of the first pieces to connect the incoming EU Product Liability Directive's strict-liability treatment of software directly to agentic AI risk.

**Potential Gaps:** As a viewpoint/opinion piece (not original empirical research), it does not itself propose or test a validation methodology — it calls for one. It is also Europe-centric in its regulatory analysis, leaving US-specific validation-gap solutions largely unaddressed beyond critique. The author also discloses using an AI writing assistant (Claude) for literature search and fluency editing, which is a transparency disclosure worth noting when critically appraising it in class.

**Use in Project 1/2:** This is the **capstone critical-appraisal citation for Week 12 ("Limitations of agentic AI in healthcare")** in both tracks. It directly supports the required class discussion of validation gaps, automation bias, and liability, and gives both teams language for their final feasibility/recommendations sections: neither Sepsis-SAGE nor CardioGuard should be framed as "deployment-ready," but rather as prototypes illustrating exactly the kind of prospective, real-world validation work this paper argues is still missing from the field.

## Cross-Cutting Takeaway

Together, these 13 sources form a coherent evidence chain: foundational agentic AI concepts (1–3) → evaluation critique showing current benchmarks are inadequate (4–5) → the data substrate both projects will build on (6–8) → the clinical ground-truth definitions each track must be validated against (9–10) → and the bias/regulatory literature that both groups must use to justify why their final deliverables emphasize escalation-to-human-review, auditable explanation, and honest acknowledgment of validation limitations (11–13). Every citation maps to a specific weekly deliverable in the syllabus, making this list genuinely load-bearing for the semester project rather than decorative background reading.
