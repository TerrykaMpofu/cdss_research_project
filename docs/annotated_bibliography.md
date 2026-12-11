# Annotated Bibliography — Sepsis-SAGE and CardioGuard

This working bibliography follows the reference order in *Evaluating Agentic Clinical Decision Support for Acute and Chronic Conditions: Sepsis vs. Cardiovascular Disease*. Each annotation identifies the source's objective or question, approach, principal contribution, and **its actual use in or relevance to the manuscript**. The work described in the paper uses synthetic training and holdout cohorts (450 records per track), a five-agent sequential workflow, deterministic escalation, and scripted human-in-the-loop demonstrations; it does not establish clinical validation. Entries [1]–[16] appear in the manuscript's current reference list; the two supplemental sources at the end were specifically suggested in the course instructions but are **not currently cited in the manuscript**.

## Sources in the manuscript's reference list

### [1] Sutton et al. (2020) — Clinical decision support systems

**Citation:** Sutton, R. T., Pincock, D., Baumgart, D. C., Sadowski, D. C., Fedorak, R. N., & Kroeker, K. I. (2020). An overview of clinical decision support systems: Benefits, risks, and strategies for success. *npj Digital Medicine, 3*, 17. https://doi.org/10.1038/s41746-020-0221-y

This review examines how clinical decision support systems can improve care and what prevents their effective adoption. It synthesizes benefits and implementation challenges, including alert fatigue, workflow fit, and inappropriate reliance on automated recommendations. The review shows why the success of a CDSS cannot be judged solely from the accuracy of its predictions. **In our Introduction, we use Sutton et al. to establish these broader clinical and operational concerns and motivate a workflow that keeps escalation and final decisions under human control.**

### [2] Singer et al. (2016) — Sepsis-3 and qSOFA

**Citation:** Singer, M., Deutschman, C. S., Seymour, C. W., Shankar-Hari, M., Annane, D., Bauer, M., et al. (2016). The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3). *JAMA, 315*(8), 801–810. https://doi.org/10.1001/jama.2016.0287

This international consensus paper addresses how sepsis and septic shock should be defined using clinical evidence and organ-dysfunction criteria. It establishes the Sepsis-3 framework and describes qSOFA as a simple bedside indicator of increased risk in patients with suspected infection. qSOFA is not itself a definitive sepsis diagnosis and should not be confused with the synthetic outcome labels used in our experiments. **We cite this work to define the acute-care problem and justify qSOFA ≥ 2 as the clinical comparator alongside Sepsis-SAGE's XGBoost model.**

### [3] Zhou et al. (2026) — Septic-shock prediction and SHAP

**Citation:** Zhou, H., Li, F., & Liu, X. (2026). Early prediction of septic shock in ICU patients using machine learning: Development, external validation, and explainability with SHAP. *International Journal of Medical Informatics, 206*, 106169. https://doi.org/10.1016/j.ijmedinf.2025.106169

This study investigates whether machine-learning methods can predict progression to septic shock from ICU clinical data. The authors compare multiple algorithms, report external validation, and use SHAP to interpret influential variables. Their work demonstrates the value of examining both predictive performance and feature-level explanations, while addressing a different outcome from our synthetic sepsis-risk task. **We cite it in the Introduction and Methodology to support the choice of an XGBoost-based sepsis baseline, the treatment of missing measurements as an important design issue, and the broader rationale for explainable predictions.**

### [4] Henry et al. (2022) — TREWS and clinician adoption

**Citation:** Henry, K. E., Adams, R., Parent, C., Soleimani, H., Sridharan, A., Johnson, L., et al. (2022). Factors driving provider adoption of the TREWS machine learning-based early warning system and its effects on sepsis treatment timing. *Nature Medicine, 28*(7), 1447–1454. https://doi.org/10.1038/s41591-022-01895-z

This study examines provider engagement with a machine-learning sepsis early-warning system in clinical practice. It analyzes adoption and the relationship between clinician interaction with alerts and sepsis treatment timing. The findings illustrate that effective alert handling and clinical workflow integration matter alongside model discrimination. **We use the study in the Introduction to motivate human review and auditable escalation, while recognizing that our seven scripted HITL cases cannot demonstrate the real clinical impact measured in TREWS.**

### [5] Wong et al. (2022) — ASCVD risk assessment

**Citation:** Wong, N. D., Budoff, M. J., Ferdinand, K., Graham, I. M., Michos, E. D., Reddy, T., Shapiro, M. D., & Toth, P. P. (2022). Atherosclerotic cardiovascular disease risk assessment: An American Society for Preventive Cardiology clinical practice statement. *American Journal of Preventive Cardiology, 10*, 100335. https://doi.org/10.1016/j.ajpc.2022.100335

This clinical practice statement discusses approaches to evaluating cardiovascular risk for preventive care. It reviews established risk factors, risk estimators, and the role of risk assessment in individualized clinical discussions. Its central relevance is that chronic prevention concerns longer-term risk rather than urgent deterioration within hours. **We cite it in the Introduction to establish CardioGuard's chronic-care setting and explain why its verification windows and escalation context differ from those of Sepsis-SAGE.**

### [6] Goff et al. (2014) — Pooled Cohort Equations

**Citation:** Goff, D. C., Jr., Lloyd-Jones, D. M., Bennett, G., Coady, S., D'Agostino, R. B., Sr., Gibbons, R., et al. (2014). 2013 ACC/AHA guideline on the assessment of cardiovascular risk. *Circulation, 129*(25 Suppl. 2), S49–S73. https://doi.org/10.1161/01.cir.0000437741.48606.98

This guideline addresses the estimation of cardiovascular risk in primary-prevention populations. It introduces the Pooled Cohort Equations for estimating ten-year ASCVD risk from established patient characteristics and clinical measurements. The PCE estimate represents a different risk construct from the binary outcome probability produced by our random forest, so disagreement requires interpretation rather than automatic selection of one score. **We use Goff et al. to define CardioGuard's clinical comparator, support the 7.5% risk threshold used for risk discussion, and examine ML–PCE disagreement as an escalation reason.**

### [7] Ward et al. (2020) — Machine learning versus ASCVD risk equations

**Citation:** Ward, A., Sarraju, A., Chung, S., Li, J., Harrington, R., Heidenreich, P., et al. (2020). Machine learning and atherosclerotic cardiovascular disease risk prediction in a multi-ethnic population. *npj Digital Medicine, 3*, 125. https://doi.org/10.1038/s41746-020-00331-1

This study asks whether EHR-based machine learning can predict ASCVD risk across a diverse population in comparison with established clinical risk assessment. The authors evaluate several machine-learning approaches, including tree-based methods, and consider patients for whom standard risk equations may be difficult to apply. The study supports evaluating model discrimination while accounting for population characteristics and missing information. **We cite Ward et al. to justify CardioGuard's random-forest baseline and its comparison with PCE, not to claim that our synthetically trained model matches the study's clinical performance.**

### [8] Janosi et al. (1989) — UCI Heart Disease dataset

**Citation:** Janosi, A., Steinbrunn, W., Pfisterer, M., & Detrano, R. (1989). *Heart Disease* [Data set]. UCI Machine Learning Repository. https://doi.org/10.24432/C52P4X

This repository provides a widely used dataset of patient characteristics and cardiac-related measurements for machine-learning research. It is a data resource rather than a peer-reviewed study reporting clinical effectiveness. In our project, summary characteristics of the Cleveland heart-disease data helped shape the generation of synthetic CardioGuard records, but the original UCI patient rows were not used as the CardioGuard evaluation cohort. **We cite the repository in the Introduction and Methodology to document the provenance of the statistical information used in synthetic cohort design.**

### [9] Collaço et al. (2026) — Agentic AI in healthcare

**Citation:** Collaço, B. G., Haider, S. A., Prabha, S., Gomez-Cabello, C. A., Genovese, A., Wood, N. G., et al. (2026). The role of agentic artificial intelligence in healthcare: A scoping review. *npj Digital Medicine, 9*, 345. https://doi.org/10.1038/s41746-026-02517-5

This scoping review asks how agentic AI is defined and what evidence exists for its use in healthcare. The authors systematically search the literature and identify a small number of studies meeting criteria involving autonomy, goal-directed activity, or coordinated agent behavior. They report promising applications but limited prospective clinical validation, underscoring the need for safety and oversight. **We use this review in Related Work to distinguish agentic orchestration from standalone prediction and to motivate verification, policy-constrained escalation, auditability, and human review in our shared five-agent workflow.**

### [10] Kehkashan et al. (2026) — Evaluating agentic systems

**Citation:** Kehkashan, T., Abdullah, M., Al-Shamayleh, A. S., Ivković, N., Ismail, N. A., Ahmad, S. S. S., et al. (2026). From benchmarks to deployment: A comprehensive review of agentic AI evaluation. *Artificial Intelligence Review, 59*, 167. https://doi.org/10.1007/s10462-026-11571-0

This review asks whether prevailing agent benchmarks measure the properties needed for trustworthy deployment. It analyzes major agent benchmarks and identifies gaps involving safety, cost, intermediate reasoning quality, and workflow integration. The authors argue that successful task completion alone does not establish agent reliability. **We cite it in Related Work to justify the manuscript's two-layer evaluation: Layer A reports predictive metrics, whereas Layer B examines verification failures, routing, pipeline errors, human-review burden, and audit completeness.**

### [11] Johnson et al. (2023) — MIMIC-IV database

**Citation:** Johnson, A. E. W., Bulgarelli, L., Shen, L., Gayles, A., Shammout, A., Horng, S., et al. (2023). MIMIC-IV, a freely accessible electronic health record dataset. *Scientific Data, 10*, 1. https://doi.org/10.1038/s41597-022-01899-x

This paper describes the organization, creation, and research uses of the MIMIC-IV electronic health record database. It presents hospital and ICU records with diagnoses, observations, laboratory measurements, and other clinical information, while explaining the dataset's de-identification and data-quality context. The underlying data are observational and require careful temporal and completeness checks before use in decision-support research. **We use this paper in Related Work to motivate PostgreSQL-based data handling and patient-level verification; in the actual study, MIMIC-IV supported limited exploratory and workflow testing, not the training or reported holdout evaluation of the Sepsis-SAGE model.**

### [12] Obermeyer et al. (2019) — Algorithmic bias and outcome proxies

**Citation:** Obermeyer, Z., Powers, B., Vogeli, C., & Mullainathan, S. (2019). Dissecting racial bias in an algorithm used to manage the health of populations. *Science, 366*(6464), 447–453. https://doi.org/10.1126/science.aax2342

This study investigates racial bias in a population-health algorithm used to identify patients for additional care. The authors show that using healthcare expenditure as a proxy for health need can underestimate the needs of Black patients because spending does not reflect disease burden equally across groups. The finding demonstrates that problematic targets and unequal access can produce bias even when conventional model metrics appear favorable. **We cite this work to motivate subgroup analyses and differential-missingness checks across simulated hospitals, while explicitly avoiding claims that our synthetic-cohort results establish real-world algorithmic fairness.**

### [13] Cherecheș (2026) — Validation gap for autonomous clinical AI

**Citation:** Cherecheș, R. (2026). Autonomous clinical artificial intelligence and the validation gap: Structural risks and regulatory priorities for European health systems. *European Journal of Public Health, 36*(4), ckag068. https://doi.org/10.1093/eurpub/ckag068

This perspective examines the gap between increasingly autonomous clinical AI capabilities and the evidence needed to justify real-world use. It discusses risks related to clinical validation, accountability, and regulation as AI systems take on broader workflow responsibilities. Its central argument is that technical capability does not, by itself, demonstrate safety or readiness for clinical deployment. **We cite this perspective in Related Work to contextualize the limitations of our synthetic, non-clinical prototype and the need for independent validation, oversight, and stronger governance before any prospective use.**

### [14] Johnson et al. (2024) — MIMIC-IV version 3.1

**Citation:** Johnson, A., Bulgarelli, L., Pollard, T., Gow, B., Moody, B., Horng, S., et al. (2024). *MIMIC-IV* (Version 3.1) [Data set]. PhysioNet. https://doi.org/10.13026/kpb9-mt58

This citation identifies the specific released version of MIMIC-IV used for the project's database work. It is a dataset release record, not a separate peer-reviewed evaluation study. Versioning matters because database contents, tables, and reproducibility depend on which release is accessed. **We cite this resource in Methodology to document that MIMIC-IV 3.1 was obtained and explored for ICU sample cases and workflow testing; these records were not the synthetic holdout observations used to report model AUROC.**

### [15] Liu et al. (2026) — Medical LLM-agent benchmarking

**Citation:** Liu, Y., Carrero, Z. I., Jiang, X., Ferber, D., Wölflein, G., Zhang, L., et al. (2026). Benchmarking large language model-based agent systems for clinical decision tasks. *npj Digital Medicine, 9*, 259. https://doi.org/10.1038/s41746-026-02443-6

This benchmark study evaluates LLM-based agent systems on several clinical decision and reasoning tasks. It finds that agentic workflows can provide only modest performance improvements while substantially increasing token consumption and latency, with persistent concerns about hallucinations. These findings caution against assuming that more autonomous or more complex agents produce better clinical decisions. **For our paper, the study supports the design choice to keep verification, risk scoring, and routing deterministic while using a mock LLM for explanation; it also provides relevant context for discussing computational cost and the limitations of our prototype.**

### [16] U.S. Food and Drug Administration (2025) — AI-enabled device software draft guidance

**Citation:** U.S. Food and Drug Administration. (2025, January). *Artificial intelligence-enabled device software functions: Lifecycle management and marketing submission recommendations* (Draft guidance for industry and FDA staff; Docket No. FDA-2024-D-4488). https://www.fda.gov/

This FDA draft guidance discusses lifecycle considerations for AI-enabled medical-device software, including risk management, transparency, validation, and performance monitoring. It is a regulatory guidance document, not a peer-reviewed article or a finding that our system qualifies as a regulated device. The guidance illustrates why clinical AI governance extends beyond fitting a predictive model and reporting its AUROC. **Our Related Work uses the FDA's 2025 draft as context for documenting configuration, audit trails, limited autonomy, and the need for validation; the prototype itself was neither submitted for regulatory review nor assessed for SaMD compliance.**

## Additional sources identified in the professor's starter bibliography

*The following sources appear in the provided literature notes and BibTeX file but are not in the current manuscript reference list. Their annotations document potential relevance; they should not be described as papers already cited in the manuscript unless the manuscript is revised.*

### [Supplement A] Kolbinger and Kather (2026) — Agentic AI in high-stakes clinical decisions

**Citation:** Kolbinger, F. R., & Kather, J. N. (2026). Agentic AI for interdisciplinary clinical decision support in high-stakes care. *JHEP Reports: Innovation in Hepatology, 8*(7), 101871. https://doi.org/10.1016/j.jhepr.2026.101871

This article considers the opportunities and risks of specialized AI agents participating in complex, interdisciplinary clinical decision-making. Using a high-stakes care scenario, it discusses how agent coordination may assist decision processes while raising questions about fairness, responsibility, and prospective validation. Its relevance lies in the need to distinguish technical task performance from safe clinical adoption. **If added to our Related Work, we would use it to support the role-separated architecture and human oversight, while clarifying that our implemented five-agent pipeline does not autonomously conduct multidisciplinary clinical deliberations.**

### [Supplement B] Acharya et al. (2025) — General agentic AI architecture survey

**Citation:** Acharya, D. B., Kuppan, K., & Divya, B. (2025). Agentic AI: Autonomous intelligence for complex goals—A comprehensive survey. *IEEE Access, 13*, 18912–18936. https://doi.org/10.1109/ACCESS.2025.3532853

This survey reviews the concepts and architectural techniques used to build goal-oriented agentic AI systems. It organizes topics such as planning, tool use, memory, coordination, autonomy, and human–AI collaboration across application domains. As a broad technical survey, it does not independently validate the clinical safety of any particular CDS implementation. **If cited in the manuscript, it would provide architectural background for separating verification, preprocessing, scoring, escalation, and audit responsibilities; our actual implementation uses sequential Python orchestration rather than a deployed autonomous LangGraph system.**

## Coverage and limitations

The manuscript's reference list contains thirteen journal articles, one dataset repository record, one dataset release, and the FDA regulatory guidance—check the types against the final version before submission. The two supplemental academic articles above correspond to sources explicitly requested in the course's bibliography starter, but they have not been incorporated into the manuscript's current reference list. The bibliography distinguishes sources supporting implemented functionality from those motivating limitations, regulation, or future work. When the manuscript is finalized, the annotations and reference numbering should be checked against the final PDF and `references.bib`.
