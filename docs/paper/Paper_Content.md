## Authors and repository

**Authors:** Suha Y. Khalil<sup>1</sup>, Sandra Igboabuchukwu<sup>1</sup>, Terence Mpofu<sup>1</sup>, Guy Hembroff<sup>1,\*</sup>

<sup>1</sup>Department of Data Science  
Michigan Technological University  
Houghton, MI 49931  

* **Email:** `{sykhalil, soigboab, ttmpofu, hembroff}@mtu.edu`
* **GitHub Profiles:** [sykhalil](https://github.com) · [Sandra-Oluchi](https://github.com) · [TerrykaMpofu](https://github.com) · [ghembroff99](https://github.com)
* **Project Repository:** <https://github.com>
* <sup>\*</sup>**Corresponding Author:** Guy Hembroff (hembroff@mtu.edu)


# Abstract

Sepsis and atherosclerotic cardiovascular disease (ASCVD) present distinct clinical decision-support challenges across acute and chronic care. While machine learning (ML) can support clinical risk prediction, prediction alone does not address data quality, clinical escalation, and human oversight. This study evaluates a shared agentic clinical decision support system (CDSS) across two applications: Sepsis-SAGE for acute sepsis risk and CardioGuard for chronic ASCVD risk. The framework integrates five agents responsible for data verification, preprocessing, risk scoring, escalation, and explanation and auditing. XGBoost and Random Forest were used as the primary prediction models for Sepsis-SAGE and CardioGuard, respectively, with qSOFA and the Pooled Cohort Equations (PCE) serving as clinical comparators. Both models were trained and evaluated using synthetic patient data. PostgreSQL was used for patient data management, while MIMIC-IV 3.1 was explored and used to extract sample ICU records for testing the agent workflow, rather than training the prediction models. Agentic evaluation involved 113 synthetic hold-out cases per application. Sepsis-SAGE and CardioGuard had human review rates of 58.41\% and 54.87\%, respectively, and verification failure rates of 5.31\% and 8.85\%. An ablation experiment showed that imputation before verification concealed missing measurements in Sepsis-SAGE, while CardioGuard's visit-staleness detection remained unaffected. The agentic pipelines preserved the underlying models' predictions, with identical direct and agent AUROC values of 0.6059 for Sepsis-SAGE and 0.6877 for CardioGuard. Both applications generated audit records for all evaluated cases without taking automatic clinical actions. These findings demonstrate how agentic orchestration can extend risk prediction through data verification, escalation, and auditable workflows while maintaining human oversight. However, evaluation using synthetic data does not establish clinical effectiveness or readiness for deployment.


# Introduction

Clinical Decision Support Systems (CDSS) play an essential role in
healthcare by helping clinicians interpret patient information and make
informed clinical decisions. The growing global adoption of electronic
health records (EHRs) has facilitated integrating CDSS into clinical
workflows. Despite their potential benefits in patient safety and
clinical management, CDSS are not without limitations, including alert
fatigue, excessive reliance on automated recommendations, and
uncertainties regarding patient outcomes [@sutton2020overview]

The present study explores a hybrid agentic clinical decision support
framework that combines trained machine learning models with established
clinical assessment methods and rule-based mechanisms across two
contrasting conditions: sepsis in acute care and atherosclerotic
cardiovascular disease (ASCVD) in chronic preventive care.

Sepsis is a life-threatening condition characterized by organ
dysfunction resulting from a dysregulated host response to infection.
Its heterogeneous clinical presentation and dynamic progression make
early recognition challenging. While SOFA assesses organ dysfunction,
qSOFA provides rapid bedside assessment of patients at risk of poor
outcomes [@Singer2016].

In contrast to the acute nature of sepsis, ASCVD risk assessment focuses
on the cumulative burden of cardiovascular risk factors and
individualized preventive management [@Wong2022]. While the Pooled
Cohort Equations provide an established approach to cardiovascular risk
estimation [@Goff_2013_ACC_AHA_Guideline], machine learning offers an
alternative approach using electronic health records [@Ward2020].
CardioGuard builds on these approaches by employing a random forest
model alongside the PCE, using a synthetic cardiovascular dataset
informed by statistical characteristics of the Cleveland heart disease
dataset [@UCI_heart_disease_45].

Against this background, this study evaluates a shared agentic clinical
decision support (CDS) architecture through Sepsis-SAGE and CardioGuard,
representing acute ICU and chronic outpatient care, respectively. The
architecture integrates verification, preprocessing, risk scoring,
escalation, and auditing to extend workflow capabilities beyond
standalone risk prediction while preserving clinician autonomy.

Three hypotheses guide this study: (H1) verification before imputation
improves the detection of missing clinical data; (H2) agentic clinical
decision support enhances data verification, escalation, and
auditability without necessarily improving predictive performance; and
(H3) acute and chronic conditions require different verification and
escalation strategies despite sharing a common agentic architecture.

# Related Work & Literature Review

[@Collaco2026] distinguished traditional AI, which is primarily
reactive, from generative AI, which produces new content, and agentic
AI, which enables autonomous, goal-directed behaviour. This distinction
suggests that standalone machine learning predictions may be
insufficient for broader clinical decision support. Integrating data
verification, risk scoring, policy-based escalation, and human review
extends prediction into a goal-directed workflow while maintaining
constrained autonomy.

However, increased autonomy does not guarantee clinical reliability or
safety. [@Collaco2026] emphasized high-quality and diverse data, bias
assessment, explainability, and human oversight, while identifying
temporal adaptability as a research gap. These concerns motivate the
evaluation of data verification, agent sequencing, subgroup performance,
and condition-specific escalation across acute sepsis and chronic ASCVD,
given their contrasting clinical timelines. The study focuses on
temporal data verification rather than continuous learning or dynamic
clinical goal redefinition

[@Kehkashan2026] through a review of 15 agent benchmarks, identified an
emphasis on task completion over intermediate decision quality, safety,
computational efficiency, and workflow integration. Unlike traditional
machine learning, which primarily evaluates predictive performance,
agentic systems require multidimensional assessment of sequential
decision-making, tool utilization, and adherence to safety constraints.

Although the review focused on software development, these limitations
are relevant to clinical decision support, where the decision-making
process is as important as the outcome. For instance, imputation before
verification may conceal missing clinical information despite producing
an appropriate final escalation decision.

These considerations inform the two-layer evaluation adopted in this
study, distinguishing model discrimination and calibration from
agent-level verification, tool correctness, escalation, and audit
completeness. The contrasting clinical timelines and data freshness
requirements of Sepsis-SAGE and CardioGuard necessitate
condition-specific evaluation, complemented by human review and override
mechanisms. However, evaluation within controlled clinical scenarios
remains insufficient to establish real-world clinical effectiveness or
deployment readiness

[@Johnson2023] highlighted the irregular and noisy nature of routinely
collected clinical data, which are primarily generated for patient care
rather than research. MIMIC-IV addresses these challenges through a
relational database structure, standardized clinical coding,
reproducible data transformations, and integrity checks, informing the
PostgreSQL infrastructure adopted in this study. However, structural
database integrity does not guarantee the completeness or temporal
relevance of patient records, emphasizing the need for verification
before risk prediction.

Similarly, synthetic electronic health record evaluation emphasizes
fidelity, utility, and privacy. Although CardioGuard's synthetic dataset
incorporates statistical characteristics of the Cleveland heart disease
dataset, statistical similarity does not establish predictive validity
or adequately represent longitudinal disease progression. Nevertheless,
synthetic data provide a controlled and reproducible environment for
evaluating verification, missing data handling, escalation, and
adherence to safety policies across acute sepsis and chronic ASCVD,
while limiting conclusions regarding clinical validity and
generalizability.

[@Singer2016] (2016) established the Sepsis-3 definitions and introduced
qSOFA as a bedside assessment tool for identifying patients with
suspected infection at increased risk of poor outcomes. In contrast,
Goff et al. (2014) developed the Pooled Cohort Equations (PCE) to
estimate ten-year ASCVD risk. These measures reflect the contrasting
temporal and decision-making requirements of acute and chronic care.

This study incorporates qSOFA and PCE alongside machine learning
predictions. However, discrepancies may arise because these methods
capture different clinical outcomes and risk constructs. Rather than
treating either assessment as definitive, the agentic architecture
integrates both into condition-specific escalation policies, enabling
complementary clinical decision support while preserving clinician
autonomy.

[@Obermeyer2019] (2019) demonstrated that inappropriate proxy variables
can introduce algorithmic bias despite satisfactory predictive
performance. In clinical decision support, differences in healthcare
access and data availability may influence predictions and
recommendations, motivating subgroup analysis and assessment of
differential missingness across simulated hospital populations.
Furthermore, imputation before verification may conceal these
differences, compromising the transparency of risk assessment.

The FDA (2025) draft guidance emphasizes lifecycle risk management, data
representativeness, transparency, and performance monitoring, while
Cherecheș highlighted the validation gap between technological
capabilities and clinical safety. These considerations inform the
incorporation of constrained autonomy, policy-based escalation,
auditing, and human review within Sepsis-SAGE and CardioGuard.

Although these mechanisms support controlled evaluation of agent
behaviour and adherence to safety policies, synthetic data and simulated
scenarios limit conclusions regarding clinical effectiveness, fairness,
and regulatory readiness. Prospective clinical validation remains
necessary before real-world implementation.

Although existing literature has examined clinical risk prediction,
agentic AI evaluation, data quality, algorithmic bias, and regulatory
considerations, the reviewed studies do not directly establish how a
shared agentic clinical decision support architecture performs across
acute and chronic conditions with contrasting temporal requirements.

Sepsis requires early recognition and timely intervention due to its
dynamic progression, whereas ASCVD risk assessment focuses on long-term
risk estimation and individualized preventive management. These
differences influence data verification, freshness requirements,
missing-data handling, risk interpretation, and clinical escalation.

To address this gap, the study compares Sepsis-SAGE and CardioGuard,
examining how verification before imputation influences missing data
detection, whether agentic orchestration enhances workflow capabilities
beyond standalone risk prediction, and how condition-specific
requirements affect escalation reasons and human review rates. This
comparison distinguishes predictive performance from agent-level
capabilities within a shared architecture.

# Methodology

We developed both applications using Python, with PostgreSQL to store
and manage patient data. The agents were connected through a sequential
Python workflow, and Gradio was used to build an interface for reviewing
the system's recommendations.

## Data Sources and Validation

Synthetic patient data was generated for both purposes. A total of 900
patients data was generated, split into 450 for Sepsis-SAGE amd 450 for
CardioGuard. The records were randomly distributed across 3 synthetic
hospitals, Hospital A, Hospital B, and Hospital C. Sepsis-SAGE included
ICU-style data, such as vital signs and laboratory measurements, while
CardioGuard included patient characteristics and cardiovascular risk
factors.

The synthetic outcome labels were generated using predefined
relationships between patient characteristics and disease risk, with
random variation added to both datasets. A fixed random seed of 42 for
reproducibility. For CardioGuard, statistical information from the UCI
Cleveland Heart Disease dataset[@UCI_heart_disease_45] was used to help
shape the characteristics of our synthetic patients. MIMIC-IV
3.1[@PhysioNet-mimiciv-3.1] for Sepsis-SAGE, was used to explore real
ICU data and extract sample patient cases to test the agent workflow.
These records were limited to this purpose and were not used for model
training. Access to MIMIC-IV was obtained through PhysioNet after
completing the required training and meeting its data use requirements.

The generator used predefined ranges for several clinical measurements
and introduced different rates of missing lactate measurements across
the three hospitals. The goal was to compare how the agent workflow
behaves in acute and chronic care, rather than develop clinically
validated prediction models. The synthetic datasets were not clinically
validated, so our findings are limited to the behavior of the research
prototype.

## Agent Architecture and LLM Configuration

A shared agentic architecture comprising eight agents was designed for
both Sepsis-SAGE and CardioGuard, as shown in
Figure. [1](#Eight_agents){reference-type="ref"
reference="Eight_agents"}. For this study, Of these eight agents, five
were implemented and evaluated in the present study: Data Verification,
Preprocessing, Risk Scoring, Escalation, and Explanation and Audit. The
agents run in a sequential process, where each one performs its assigned
task and passes the results to the next. While both applications share
this same workflow, each of them uses different prediction models and
clinical rules. The remaining three agents, Diagnosis Support, Treatment
and Medication Safety, and Validation and Quality Control, are planned
for future work.

<figure id="Eight_agents" data-latex-placement="b!">
<img src="./Figures/8_agents.png" />
<figcaption>Proposed eight-agent architecture shared by Sepsis-SAGE and
CardioGuard. Five agents were implemented in this study.</figcaption>
</figure>

The system uses a mock large language model (LLM) backend without
relying on an external AI service. Its mock backend provides a
plain-language explanation of the recommendation, but it does not
determine the escalation route or make clinical decisions. The
Escalation Agent selects the route based on the rules defined in
config.yaml.

## Preprocessing and Verification

Patient data is not guaranteed to be complete. To address this, we
designed the workflow to check patient data and verify it before
handling the missing values or do any risk scoring. The Data
Verification Agent examines the original records for missing or outdated
measurements, while the Preprocessing Agent identifies missing model
features and records them for later review. This \"verify before
impute\" approach helps prevent the system from failing to recognize
that some measurements were never collected.

Both prediction models use median imputation, with the median values
calculated from the training data only. For Sepsis-SAGE, we also
calculate the quick Sequential Organ Failure Assessment (qSOFA) score
from the original measurements before imputation.

Each application has different requirements for data freshness. In
Sepsis-SAGE, vital signs older than four hours and laboratory results
older than 24 hours are considered outdated. CardioGuard allows a longer
window of 365 days for outpatient visits. We defined these limits in the
YAML configuration file to match the different clinical settings.

## Baseline Models and Comparators

For Sepsis-SAGE application, XGboost model was selected to estimate
sepsis risk using patient vital signs and laboratory measurements,
following its application in previous sepsis prediction research
[@ZHOU2026106169_early_pred_Septic_Schock]. We used the previously
mentioned qSOFA score as the clinical comparator [@Singer2016]. The
qSOFA score ranges from 0 to 3, with one point assigned for each of the
following: respiratory rate $\geq 22$ breaths/min, systolic blood
pressure $\leq 100$ mmHg, and altered mental status. A qSofa score of 2
or higher is used as the threshold for identifying patients at increased
risk of poor outcomes. The XGBoost risk threshold was set at 0.35 for
escalation.

On the other hand, CardioGuard uses a Random Forest model to estimate
cardiovascular risk based on patient characteristics and clinical
measurements, an approach also investigated in previous cardiovascular
risk prediction research [@Ward2020]. The Pooled Cohort Equations (PCE)
were selected as the clinical comparator to estimate 10-year ASCVD risk
[@Goff_2013_ACC_AHA_Guideline], with a threshold of 7.5% used to
identify patients requiring further risk discussion. The Random Forest
classification threshold to calculate the model's sensitivity and
specificity during evaluation was set at 0.50.

Both models were trained using synthetic patient data. Each dataset was
divided into 75% training and 25% testing, with stratification to
maintain similar outcome distributions. We also evaluated alternative
models, including logistic regression, and compared their performance
using AUROC, AUPRC, sensitivity, specificity, and the Brier score.

## Evaluation Design and Human Review

While working on evaluating the outcome of our two applications, we
covered three different hypotheses (H1, H2, and H3), that are elucidated
in the following paragraphs.

Each application was evaluated at two levels. The First is layer A, in
which we measured the performance of the prediction models against their
clinical comparators. In this layer we focused on usual evaluation
metrics such as AUROC, AUPRC, sensitivity, specificity, and the Brier
score. The seconed was called Layer B . This layer focuses on the agent
workflow, including data verification, escalation decisions,
human-review rates, and audit records. This allows us to examine what
the agents add beyond standalone risk prediction (H2).

We started with evaluating the agent workflow using 113 synthetic
hold-out cases per application. We then compared our two applications,
Sepsis-SAGE and CardioGuard, using the same agent-level measures to
examine how verification requirements, escalation reasons, and
human-review burden differ between acute and chronic care (H3).

To investigate the effect of agent execution order (H1), we ran an
experiment that compares the original verify-before-impute workflow with
a modified impute-before-verify workflow. Both were tested using the
same 60 synthetic hold-out cases per application, allowing us to examine
changes in verification results and escalation decisions.

For human-in-the-loop (HITL) testing, a Gradio dashboard was developed
to displays risk assessments, verification results, and escalation
reasons. Once the escalation agent sends a case to human review,
reviewers can Approve, Modify, or Deny a recommendation, with each
action recorded in the audit log. We tested these functions was tested
using scripted teaching cases rather than actual clinical users.

The system was developed as a research prototype and was not deployed in
a clinical environment. No automated treatment decisions or EHR orders
were performed. The workflow was designed to keep final clinical
decisions under human control.

# Results and Discussion

## Results

### Sepsis-SAGE (Acute)

#### Predictive Performance

We evaluated Sepsis-SAGE using a synthetic hold out cohort of 113
patients. Thirty-five patients had a positive sepsis outcome. We then
compared three machine learning models; XGBoost, Logistic Regression,
and Random Forest, with the clinical comparator qSOFA.

Table [1](#tab:sepsis_model_performance){reference-type="ref"
reference="tab:sepsis_model_performance"} shows the performance metrics
of the three machine learning models against the clinical comparator,
qSOFA. The primary model, XGBoost, had the highest AUROC and AUPRC, of
0.606 and 0.468, respectively. While the corresponding values were 0.558
and 0.417 for Random Forest, 0.522 and 0.333 for Logistic Regression,
and 0.560 and 0.368 for the clinical comparator. Despite ranking first
on these metrics, XGBoost showed limited ability to distinguish between
patients with and without sepsis. Random Forest had the lowest Brier
Score of 0.2132, while Random Forest and XGBoost shared the highest
sensitivity of 37.14%. qSOFA had the highest specificity of 96.15%.

:::: threeparttable
::: {#tab:sepsis_model_performance}
  **Model**                **AUROC**    **AUPRC**    **Brier**   **Sensitivity**   **Specificity**
  --------------------- ------------ ------------ ------------ ----------------- -----------------
  XGBoost (Primary)       **0.6059**   **0.4678**       0.2230        **0.3714**            0.7692
  Logistic Regression         0.5220       0.3334       0.2271            0.3429            0.7179
  Random Forest               0.5579       0.4167   **0.2132**        **0.3714**            0.7179
  qSOFA                       0.5604       0.3683       0.2488            0.1429        **0.9615**

  : Predictive performance of Sepsis-SAGE models and the clinical
  comparator on the hold-out cohort ($N=113$, 35 positive events).
:::
::::

#### Comparison with qSOFA

At the pre-specified probability threshold of 0.35, XGBoost had a
sensitivity of 37.14% and a specificity of 76.9%. At a qSOFA threshold
of at least 2 points, sensitivity was 14.3% and specificity was 96.15%.
Of the 35 positive cases, XGBoost was able to identify 13 of them while
qSOFA identified 5. XGBoost also produced more false positives, 18,
versus 3 from qSOFA.

::::: threeparttable
::: {#tab:sepsis_classification}
  **Metric**            **XGBoost**   **qSOFA**
  -------------------- ------------- ------------
  Decision threshold       0.35        $\geq 2$
  True positives          **13**          5
  True negatives            60          **75**
  False positives           18          **3**
  False negatives         **22**          30
  Accuracy                0.6460      **0.7080**
  Precision (PPV)         0.4194      **0.6250**
  NPV                   **0.7317**      0.7143
  F1-score              **0.3939**      0.2326
  Balanced accuracy     **0.5703**      0.5522

  : Threshold-dependent classification performance of XGBoost and qSOFA
  on the Sepsis-SAGE hold-out cohort.
:::

::: tablenotes
Both approaches were evaluated on the same synthetic hold-out cohort
($N=113$, 35 positive events).
:::
:::::

#### Subgroup Analysis

Table [3](#tab:sepsis_subgroup){reference-type="ref"
reference="tab:sepsis_subgroup"} shows predictive and agentic
performance by hospital, age and comorbidity subgroup. AU-ROC was
highest at Hospital A (0.708), followed by Hospital B (0.664), while
Hospital C's AU-ROC of 0.473 demonstrated near-chance discrimination.
Verification failures were most frequent at Hospital B, with a
verification failure rate of 11.9%, compared to Hospital C's 2.78% and
no recorded failures in Hospital A.

Across age groups, AU-ROC was 0.750 for patients younger than 50 years,
and 0.536 among those aged 75 years or older. The highest review rate
was in the 50--64 age group (68.89%). AU-ROC also differed by
comorbidity burden: it was 0.842 among patients with one comorbidity,
compared with 0.643 among those with no comorbidities and 0.571 for
those with two or more. Overall, the subgroup results varied across
hospitals, age groups and comorbidity levels. Because some groups
included few patients and positive events, the differences should be
treated as descriptive rather than conclusive.

::::: threeparttable
::: {#tab:sepsis_subgroup}
  ----------------- --------- ------------ ----------- ----------- ----------
  **Subgroup**          **N**   **Events**   **AUROC**             
  **Review (%)**                                                   
  **Failure (%)**                                                  
                                                                   
  Hospital A               35           11       0.708       51.43       0.00
  Hospital B               42           17       0.664       57.14      11.90
  Hospital C               36            7       0.473       66.67       2.78
                                                                   
  Under 50                 14            2       0.750       35.71       7.14
  --64                     45           13       0.627       68.89       0.00
  --74                     32           12       0.613       59.38       9.38
  and above                22            8       0.536       50.00       9.09
                                                                   
  None                     20            6       0.643       50.00       5.00
  One                      24            5       0.842       66.67       0.00
  Two or more              69           24       0.571       57.97       7.25
  **Overall**         **113**       **35**   **0.606**   **58.41**   **5.31**
  ----------------- --------- ------------ ----------- ----------- ----------

  : Subgroup analysis of Sepsis-SAGE predictive and agentic performance.
:::

::: tablenotes
Subgroup results are descriptive and were obtained using the primary
XGBoost model on the synthetic hold-out cohort. Small subgroup event
counts limit the reliability of subgroup comparisons.
:::
:::::

The same hospital-level pattern was evident in lactate data: missingness
was highest at Hospital B, with a missingness percentage of 11.64%,
compared with Hospital C's 7.69% and Hospital A's 3.11%
(Table [4](#tab:sepsis_missingness){reference-type="ref"
reference="tab:sepsis_missingness"}). Five of the six verification
failures also occurred at Hospital B. These results show that both
lactate missingness and verification failures were concentrated there,
though they do not establish a relationship between the two.

::::: threeparttable
::: {#tab:sepsis_missingness}
  ----------------- --------- -------- ---------- ----------
  **Hospital**          **N**                     
  **Lactate**                                     
  **(%)**                                         
  **Failure (%)**                                 
  Hospital A              161        5       3.11       0.00
  Hospital B              146       17      11.64      11.90
  Hospital C              143       11       7.69       2.78
  **Overall**         **450**   **33**   **7.33**   **5.31**
  ----------------- --------- -------- ---------- ----------

  : Hospital-level lactate missingness and verification failures in
  Sepsis-SAGE.
:::

::: tablenotes
Lactate missingness was measured across the full synthetic cohort
($N=450$), whereas verification failure rates were calculated on the
hold-out cohort ($N=113$).
:::
:::::

#### Agentic Verification and Escalation

Table [5](#tab:sepsis_agent_performance){reference-type="ref"
reference="tab:sepsis_agent_performance"} shows the routing and
verification results for Sepsis-SAGE. Of the 113 cases, 66 were routed
for human review, while 47 remained under observation. Verification
failed in 6 cases. The most frequently recorded escalation reasons were
high predicted sepsis risk, with 31 cases, ambiguous sepsis risk, with
30 cases, and a qSOFA $\geq 2$, with 8 cases.

These categories indicate that the escalation policy incorporated
predicted risk, risk ambiguity, clinical comparator results, and data
verification requirements. A complete audit record was generated for all
113 cases, and no pipeline errors were recorded. The direct XGBoost
model and the agentic pipeline had identical AUROC values (0.6059), with
no difference in predicted probabilities. Thus, the agentic workflow did
not change the model's predictions in this evaluation. It added data
verification checks, escalation and human review routing, and structured
audit records.

::::: threeparttable
::: {#tab:sepsis_agent_performance}
  **Metric**                 **Count**   **Rate (%)**
  ------------------------ ----------- --------------
  Human review                      66          58.41
  Observe                           47          41.59
  Verification failures              6           5.31
  Pipeline errors                    0           0.00
  Complete audit records           113         100.00
                                       
  Ambiguous sepsis risk             30          26.55
  High sepsis risk                  31          27.43
  qSOFA $\geq 2$                     8           7.08
  Verification failed                6           5.31

  : Agentic verification, escalation, and audit performance of
  Sepsis-SAGE ($N=113$).
:::

::: tablenotes
Reason codes are not mutually exclusive. All percentages use the
evaluated cohort of 113 cases as the denominator.
:::
:::::

#### Incomplete patient vignette

An ablation experiment examined whether the order of agent operations
affected the detection of incomplete patient information. As shown in
Table [6](#tab:sepsis_incomplete_case){reference-type="ref"
reference="tab:sepsis_incomplete_case"}, the official sequence checked
the record before imputation, identified the missing lactate
measurement, and recorded a verification failure. When imputation
preceded verification, the missing value was not detected, and the
record passed the verification check.

The predicted probabilities were 0.6079 under the official ordering and
0.5978 under the swapped ordering. Both configurations routed the
patient for human review in response to elevated predicted risk and a
qSOFA score of $\geq 2$. However, the verification failure flag was
retained only under the official ordering. The standalone model produced
a probability of 0.6079 but did not identify the verification failure or
provide an escalation route. In a separate vignette, stale vital signs
prompted human review even though the predicted probability was 0.1231.
Human review was also triggered when the model tool was unavailable,
rather than allowing the system to take an automatic clinical action.

::::: threeparttable
::: {#tab:sepsis_incomplete_case}
  -------------------------------- -------- -------- --------
  **Outcome**                                        
  **Order**                                          
  **Order**                                          
  **Alone**                                          
  Missing lactate detected           Yes       No      N/A
  Verification passed                 No      Yes      N/A
  Predicted probability             0.6079   0.5978   0.6079
  Model tool successful              Yes      Yes      Yes
  Human-review route                 Yes      Yes      N/A
  Verification failure recorded      Yes       No      N/A
  High-risk reason recorded          Yes      Yes      N/A
  qSOFA $\geq 2$ reason recorded     Yes      Yes      N/A
  Audit record generated             Yes      Yes      N/A
  Automatic action                    No       No       No
  -------------------------------- -------- -------- --------

  : Verification and routing outcomes for the Sepsis-SAGE
  missing-lactate teaching vignette.
:::

::: tablenotes
Official order: verify before imputation. Swapped order: impute before
verification. N/A indicates functionality not provided by the standalone
model.
:::
:::::

Among the 60 hold-out records, the official ordering identified three
verification failures (5.00%), while the swapped ordering identified
none. The human-review rate was also lower when imputation preceded
verification, decreasing from 56.67% to 55.00%. Thus, these results
support our first hypothesis: the order of agent operations affected
whether incomplete clinical information was detected and recorded.

#### Model Explainability

A patient-level explanation was generated for patient 189, whose
synthetic sepsis outcome was positive. XGBoost assigned a sepsis
probability of 0.8470, which is above the pre-specified threshold of
0.35. The patient's qSOFA score was 1, below the qSOFA threshold of 2.

Table [7](#tab:sepsis_shap){reference-type="ref"
reference="tab:sepsis_shap"} lists the eight largest reported feature
contributions. Systolic blood pressure had the largest positive
contribution of 0.7583, followed by respiratory rate with 0.4392, mean
arterial pressure with 0.3674, age with 0.2917, and heart rate with a
positive contribution of 0.2900. Some feature contributions aligned with
clinical risk indicators, while others were less readily interpreted.
Systolic blood pressure (113.02 mmHg) and heart rate (70.24 beats per
minute), for example, both contributed positively to the prediction,
although these values do not by themselves explain the model's response.
The contributions reflect how the fitted model used these features; they
should not be interpreted as evidence of causal relationships.

::::: threeparttable
::: {#tab:sepsis_shap}
  **Feature**                 **Patient Value**   **Contribution (+)**
  ------------------------- ------------------- ----------------------
  Systolic blood pressure               113.019                 0.7583
  Respiratory rate                       22.885                 0.4392
  Mean arterial pressure                 90.044                 0.3674
  Age                                    72.330                 0.2917
  Heart rate                             70.236                 0.2900
  Creatinine                              0.558                 0.2450
  Temperature                            37.109                 0.1608
  Platelets                             185.499                 0.0342

  : Patient-level feature contributions for Sepsis-SAGE patient 189.
:::

::: tablenotes
Actual synthetic outcome = 1; XGBoost probability = 0.8470; qSOFA = 1.

Only the eight largest reported feature contributions are presented.
:::
:::::

The explanation module generated the following plain-language excerpt:

> *"sepsis_sage: model probability 0.847. Comparator=1.0. sbp=113.02
> raised the score (+0.758). resp_rate=22.88 raised the score (+0.439).
> map=90.04 raised the score (+0.367). age=72.33 raised the score
> (+0.292). heart_rate=70.24 raised the score (+0.290). This describes
> the fitted model, not a diagnosis. Teaching prototype."*

The explanation exposed the disagreement between the primary model and
the clinical comparator, while providing information that could support
clinician assessment of the recommendation.

### CardioGuard (Chronic)

#### Predictive Performance

CardioGuard was evaluated on a synthetic hold-out cohort of 113
patients. Twenty-eight patients, approximately 24.78% of the cohort, had
a positive ASCVD outcome. Three machine learning models, Random Forest,
Logistic Regression, and XGBoost, were compared with the Pooled Cohort
Equations (PCE).

Table [8](#tab:cardio_model_performance){reference-type="ref"
reference="tab:cardio_model_performance"} presents the predictive
performance of the three machine learning models and the PCE clinical
comparator. XGBoost achieved the highest AUROC and AUPRC, at 0.5718 and
0.3160, respectively. The primary Random Forest model achieved an AUROC
of 0.5382 and an AUPRC of 0.2828, while Logistic Regression achieved
0.4962 and 0.2524, respectively.

Random Forest had the lowest Brier score of 0.1931 and the highest
specificity of 98.82%. However, its sensitivity was 0.00% at the
pre-specified classification threshold of 0.50, indicating that it did
not identify any of the 28 positive cases. XGBoost achieved a
sensitivity of 14.29%, while PCE had the highest sensitivity of 57.14%.

::: {#tab:cardio_model_performance}
  **Model**                  **AUROC**   **AUPRC**   **Brier**   **Sens.**   **Spec.**
  ------------------------- ----------- ----------- ----------- ----------- -----------
  Random Forest (Primary)     0.5382      0.2828      0.1931      0.0000      0.9882
  Logistic Regression         0.4962      0.2524      0.2114      0.0714      0.8824
  XGBoost                     0.5718      0.3160      0.2058      0.1429      0.8824
  PCE                         0.5143      0.2768      0.2139      0.5714      0.5059

  : Predictive performance of CardioGuard models and the clinical
  comparator on the hold-out cohort ($N=113$, 28 positive events).
:::

Classification thresholds were 0.50 for the machine learning models and
0.075 for PCE.

#### Comparison with PCE

At the pre-specified threshold of 0.50, Random Forest had a sensitivity
of 0.00% and a specificity of 98.82%. At a PCE threshold of 0.075,
sensitivity was 57.14% and specificity was 50.59%. As shown in
Table [9](#tab:cardio_classification){reference-type="ref"
reference="tab:cardio_classification"}, Random Forest identified none of
the 28 positive ASCVD cases, while PCE identified 16. PCE also produced
more false positives compared with Random Forest. Random Forest had
higher overall accuracy, but its balanced accuracy of 0.4941 was lower
than PCE's 0.5387. This difference reflects the models' contrasting
performance across positive and negative cases and shows why accuracy
alone provides an incomplete comparison at these thresholds.

::::: threeparttable
::: {#tab:cardio_classification}
  **Metric**            **Random Forest**     **PCE**
  -------------------- ------------------- --------------
  Decision threshold          0.50          $\geq 0.075$
  True positives                0                16
  True negatives               84                43
  False positives               1                42
  False negatives              28                12
  Accuracy                   0.7434            0.5221
  Precision (PPV)            0.0000            0.2759
  NPV                        0.7500            0.7818
  F1-score                   0.0000            0.3721
  Balanced accuracy          0.4941            0.5387

  : Threshold-dependent classification performance of Random Forest and
  PCE on the CardioGuard hold-out cohort.
:::

::: tablenotes
Both approaches were evaluated on the same synthetic hold-out cohort
($N=113$, 28 positive events).
:::
:::::

#### Subgroup Analysis

Table [\[tab:cardio_subgroup\]](#tab:cardio_subgroup){reference-type="ref"
reference="tab:cardio_subgroup"} shows predictive and agentic
performance by hospital, age, and comorbidity. Hospital A had the
highest AUROC of 0.825, followed by Hospital B with an AUROC of 0.649
and Hospital C with 0.556. Hospital B had the highest human review rate
of 59.09%, while Hospital A had the highest verification failure rate of
11.43%.

Among age groups, patients aged between 65 and 74 years had the highest
AUROC of 0.745, while those aged below 50 had an AUROC of 0.100. Human
review rates rose from 17.65% in the under 50 age group to 87.50% among
patients aged 65 to 74 years. Patients aged 75 years and above had an
AUROC of 0.667, but this group included only four patients and one
positive event, limiting the reliability of this estimate.

Human review rates were higher among patients with greater comorbidity
burden: 38.46% for those without any comorbidities and 85.71% for those
with two or more. Predictive performance, verification failures, and
human review rates differed across subgroups.

:::: threeparttable
::: tablenotes
Subgroup results are descriptive and were obtained using the primary
Random Forest model on the synthetic hold-out cohort used for agentic
evaluation. Small subgroup event counts limit the reliability of
subgroup comparisons.
:::
::::

#### Agentic Verification and Escalation

Table [10](#tab:cardio_agent_performance){reference-type="ref"
reference="tab:cardio_agent_performance"} shows CardioGuard's routing
and verification results. Of the 113 cases, 62 were routed for human
review, 33 for observation, and 18 for clinician notification.
Verification failed in 10 cases.

The most common recorded reason codes were high PCE risk, with 57 cases,
comparator disagreement, with 57 cases, and intermediate PCE risk, with
21 cases. Verification failure was recorded as an escalation reason in
10 cases. Thus, escalation could reflect comparator results,
disagreement between the model and comparator, or verification
requirements, not only the model's predicted probability.

Audit records were generated for all 113 cases, and no pipeline errors
were recorded. The standalone Random Forest model and the agentic
pipeline had the same AUROC of 0.6877, with no difference in predicted
probabilities. Thus, the agentic workflow preserved the underlying model
predictions while adding explicit verification, escalation, human review
routing, and structured audit functionality.

::::: threeparttable
::: {#tab:cardio_agent_performance}
+-------------------------+-----------+--------------+
| **Metric**              | **Count** | **Rate (%)** |
+:========================+==========:+=============:+
| Human review            | 62        | 54.87        |
+-------------------------+-----------+--------------+
| Observe                 | 33        | 29.20        |
+-------------------------+-----------+--------------+
| Clinician notification  | 18        | 15.93        |
+-------------------------+-----------+--------------+
| Verification failures   | 10        | 8.85         |
+-------------------------+-----------+--------------+
| Pipeline errors         | 0         | 0.00         |
+-------------------------+-----------+--------------+
| Audit records written   | 113       | 100.00       |
+-------------------------+-----------+--------------+
| **Recorded reason codes**                          |
+-------------------------+-----------+--------------+
| High PCE risk           | 57        | 50.44        |
+-------------------------+-----------+--------------+
| Comparator disagreement | 57        | 50.44        |
+-------------------------+-----------+--------------+
| Intermediate PCE risk   | 21        | 18.58        |
+-------------------------+-----------+--------------+
| Verification failed     | 10        | 8.85         |
+-------------------------+-----------+--------------+

: Agentic verification, routing, and audit performance of CardioGuard
($N=113$).
:::

::: tablenotes
Reason codes are not mutually exclusive. All percentages use the
evaluated cohort of 113 cases as the denominator.

Human review, observation, and clinician notification are mutually
exclusive routing outcomes. Audit-record generation does not establish
the completeness or clinical correctness of the records.
:::
:::::

#### Visit-staleness vignette

A teaching vignette was used to assess whether CardioGuard could
identify outdated clinical information. The vignette described a
70-year-old patient whose most recent visit was 500 days ago, beyond the
365-day freshness threshold.

The verification agent identified the outdated visit and flagged
verification as failed
(Table [11](#tab:cardio_stale_visit){reference-type="ref"
reference="tab:cardio_stale_visit"}). The Random Forest model's
predicted probability was 0.3060, below its 0.50 threshold. By contrast,
the PCE risk estimate was 0.1396, above its 0.075 threshold.

The case was sent for human review because verification failed, PCE risk
was high, and the model and comparator disagreed. The system generated
an audit record but took no automatic clinical action.

Reversing the order of verification and imputation did not affect the
verification results, predicted probability, or routing decision. In the
Sepsis-SAGE vignette, imputation concealed a missing lactate value;
here, it did not mask the stale visit because the visit-age field was
not imputed. This contrast reflects the different data-quality issues
considered in the acute and chronic tasks.

::::: threeparttable
::: {#tab:cardio_stale_visit}
  **Outcome**                     **Result**
  --------------------------- --------------
  Days since last visit                  500
  Visit freshness threshold              365
  Missing required fields               None
  Stale visit detected                   Yes
  Verification passed                     No
  Random Forest probability           0.3060
  Random Forest threshold               0.50
  PCE risk estimate                   0.1396
  PCE threshold                        0.075
  Comparator disagreement                Yes
  Final route                   Human review
  Audit record generated                 Yes
  Automatic action                        No

  : Verification and routing outcomes for the CardioGuard
  visit-staleness teaching vignette.
:::

::: tablenotes
The case represents a synthetic teaching vignette rather than an
observed clinical outcome.
:::
:::::

### Acute vs Chronic Agentic Comparison

Table [\[tab:metric_comparison\]](#tab:metric_comparison){reference-type="ref"
reference="tab:metric_comparison"} compares the agentic performance of
Sepsis-SAGE and CardioGuard. Both tracks were evaluated using separate
synthetic hold-out cohorts of 113 patients each. Sepsis-SAGE had a human
review rate of 58.41%, compared with 54.87% for CardioGuard.
Verification failed in 5.31% of Sepsis-SAGE cases and 8.85% of
CardioGuard cases. Both tracks generated audit records for all evaluated
cases, with no pipeline errors.

The two tracks had different verification requirements and reasons for
escalation. Sepsis-SAGE required vital signs to be no older than 4 hours
and laboratory results no older than 24 hours, while CardioGuard used a
365-day visit freshness threshold. The most common reasons for
escalation in Sepsis-SAGE were high and ambiguous model risk. In
CardioGuard, high PCE risk and disagreement between the model and
comparator were the most common reasons. Hospital B had the highest
lactate missingness in the Sepsis-SAGE synthetic cohort, at 11.6%, and
11.9% of its hold-out cases failed verification. However, CardioGuard
had a higher overall verification failure rate of 8.85%, compared with
5.31% for Sepsis-SAGE. This does not necessarily indicate poorer data
quality in CardioGuard, since the two tracks used different verification
requirements and synthetic patient records.

The verification-order experiments also showed why verification should
be performed before imputation. When imputation was performed first,
Sepsis-SAGE verification failures decreased from 3 to 0 among 60
evaluated cases because missing measurements were concealed. In
CardioGuard, verification failures remained at 5 out of 60 cases under
both execution orders. The CardioGuard visit-staleness vignette also
remained flagged because the visit-age field was not imputed.

The human-in-the-loop demonstration recorded two Approve, two Modify,
and three Deny actions across seven scripted teaching cases spanning
both tracks. These results demonstrated the clinician override workflow
but did not represent actual clinician chart reviews. Examples of these
actions are provided in
Appendix [\[sec:hitl_appendix\]](#sec:hitl_appendix){reference-type="ref"
reference="sec:hitl_appendix"}.

Despite these differences, both tracks followed the same
verification-before-imputation workflow, provided escalation decisions,
and generated structured JSONL audit records without taking automatic
clinical actions. The standalone models and agentic pipelines had
identical AUROC values of 0.6059 for Sepsis-SAGE and 0.6877 for
CardioGuard on their respective evaluation cohorts. Thus, the agents
added verification, escalation, and audit functionality, but did not
improve the underlying models' predictive performance.

::: table*
  **Metric**                   **Sepsis-SAGE (acute)**                                         **CardioGuard (chronic)**                                                      **Interpretation**
  ---------------------------- --------------------------------------------------------------- ------------------------------------------------------------------------------ ---------------------------------------------------------------------------------------------------------------------------------------
  Human review rate            \% (66/113)                                                     \% (62/113)                                                                    Similar review rates, despite different escalation criteria.
  Verification failure rate    \% (6/113)                                                      \% (10/113)                                                                    CardioGuard had more verification failures in its evaluated cohort.
  Data freshness requirement   Vitals: 4 h; labs: 24 h                                         Last clinical visit: 365 days                                                  Acute monitoring requires more recent measurements.
  Top three reason codes       High model risk (31); ambiguous risk (30); qSOFA $\geq 2$ (8)   High PCE risk (57); comparator disagreement (57); intermediate PCE risk (21)   Acute escalation emphasizes model risk and physiology; chronic escalation emphasizes cardiovascular risk and comparator disagreement.
  Escalation routes            Human review: 66; observe: 47                                   Human review: 62; clinician notify: 18; observe: 33                            CardioGuard includes an additional clinician notification route.
  Audit completion rate        \% (113/113)                                                    \% (113/113)                                                                   Both workflows generated an audit record for every evaluated case.
  Direct / agent AUROC         / 0.6059                                                        / 0.6877                                                                       Agentic processing preserved the underlying model predictions.
  Automatic clinical actions   None                                                            None                                                                           Both tracks retained human oversight.
:::

## Discussion

The results demonstrated that the agentic workflow provided additional
capabilities beyond those of standalone machine learning models,
supporting H2. In both Sepsis-SAGE and CardioGuard, the models produced
the same predicted probabilities and AUROC values with and without the
agents. This means that the agents did not improve the predictive
performance of the models. However, they added data verification,
escalation decisions, human review routing, explanations, and audit
records. For example, in the missing-lactate experiment, the model was
able to generate a probability even though an important measurement was
missing. The Data Verification Agent identified this problem before
imputation. When we reversed the order and performed imputation first,
the missing measurement was no longer detected. This shows why
evaluating the agent workflow requires more than looking at the
prediction accuracy alone.

Differences were also observed between the acute and chronic
applications (H3). Sepsis-SAGE focused on recent vital signs and
laboratory results, while CardioGuard considered cardiovascular risk
factors and the age of the last clinical visit. Both applications had
similar human review rates, but the reasons for escalation were
different. In Sepsis-SAGE, high and ambiguous sepsis risk were the most
common reasons, while CardioGuard was mainly affected by high PCE risk
and disagreement between the Random Forest model and the clinical
comparator. These results show that the same agent architecture can be
used for different clinical conditions by changing the verification
requirements and escalation rules. However, similar review rates do not
mean that the workload would be the same in actual clinical practice,
since acute and chronic care have different levels of urgency.

Another issue examined was the availability of clinical measurements. In
the synthetic Sepsis-SAGE data, hospital B had the highest lactate
missingness rate of 11.64%, and five of the six verification failures
occurred at this hospital. This is important because patients with
incomplete records may be treated differently by an automated system.
Obermeyer et al. [@Obermeyer2019] showed that healthcare algorithms can
produce biased results when the variables used do not accurately
represent patients' healthcare needs. Although their study focused on
healthcare costs rather than missing laboratory measurements, a similar
concern applies to our project. Differences in access to testing or the
availability of patient information could influence verification results
and escalation decisions. However, our experiment used synthetic
hospitals, so we cannot conclude that these differences represent actual
healthcare disparities or clinical bias.

The computational cost and response time of agentic systems must also be
considered. Liu et al. [@liu_cost] reported that LLM-based agent systems
required more tokens and longer response times compared with standalone
LLMs. In our implementation, the median execution time was 65.7 ms
across 126 local runs. However, the agents were connected through a
sequential Python workflow, and a mock LLM was used rather than an
external LLM service. Therefore, our measured execution time cannot be
directly compared with systems that rely on multiple LLM calls.Token
costs, cloud service charges, and performance under hospital-scale
workloads were also not evaluated. These factors would need to be
evaluated before determining whether the system would be cost-effective
in a real clinical environment.

For this project, we used open-source tools such as Python, PostgreSQL,
and Gradio. This allowed us to develop the agent workflow and control
the prediction models, escalation rules, and audit records without
paying for additional software licenses or LLM API calls. Enterprise
platforms, such as Microsoft Azure, AWS, and Google Cloud, could provide
additional services for security, monitoring, and EHR integration.
However, these services may also introduce additional costs and
dependence on specific vendors. Our current system does not have
production EHR integration or hospital-level security controls.
Therefore, moving to an enterprise platform would not automatically make
the system ready for clinical use. Both approaches would still require
proper data protection, integration testing, and clinical validation.

Finally, there are several limitations to consider before interpreting
our findings as evidence of clinical effectiveness. Both prediction
models were trained and evaluated using synthetic patient data. Although
MIMIC-IV 3.1 was obtained and loaded into PostgreSQL, only selected ICU
records were used to test the agentic workflow, and the models were not
validated on a full clinical cohort. The human-in-the-loop interface was
also tested using scripted teaching cases rather than through evaluation
with actual clinicians. In addition, only five of the eight proposed
agents were implemented, while Diagnosis Support, Treatment and
Medication Safety, and Validation and Quality Control remain future
work. The FDA's guidance on AI-enabled medical
software[@fda_ai_software_2025] emphasizes the importance of risk
management, validation, documentation, and monitoring throughout the
system's lifecycle. Chereches[@Cherecheș] (2026) also discussed the gap
between developing autonomous clinical AI systems and demonstrating that
they can be used safely in healthcare. Although our prototype
successfully performed verification, escalation, and auditing, these
results do not prove that it improves clinical outcomes. Further testing
with real clinical data and healthcare professionals would be necessary
before considering deployment in a hospital.

# Conclusion and Future Work

In this study, we developed and evaluated a shared agentic clinical
decision support framework for acute sepsis risk in hospitalized adults
and chronic ASCVD risk in primary prevention adults. Using the same
five-agent architecture, both applications combined machine learning
predictions with data verification, escalation, human review, and
auditing. Our results showed that the architecture could support
different clinical requirements while maintaining consistent workflow
functions. The verification-order experiments also demonstrated the
importance of checking original patient information before imputation.
Although the agentic workflow did not improve the underlying models'
predictive performance, it provided additional functions beyond
standalone risk prediction. Since the evaluation relied mainly on
synthetic data and scripted clinical scenarios, the system remains a
research prototype and is not intended for clinical use.

Future work will focus on three areas. First, we plan to validate
Sepsis-SAGE using clinically defined sepsis outcomes from MIMIC-IV and
CardioGuard using real longitudinal cardiovascular records. Second, we
plan to implement and evaluate the remaining three agents: Diagnosis
Support, Treatment and Medication Safety, and Validation and Quality
Control. Third, we plan to improve EHR interoperability through FHIR and
evaluate the complete workflow with healthcare professionals, including
its reliability, computational costs, and performance under realistic
clinical conditions.

# Acknowledgment {#acknowledgment .unnumbered}

The authors would like to acknowledge the Biomedical Data Science (BDS)
Lab at Michigan Technological University, directed by Prof. Guy
Hembroff, for providing access to the virtual machines and computational
resources used in this research.

The authors also acknowledge the use of OpenAI's ChatGPT for language
refinement and rephrasing during the preparation of this manuscript. The
authors reviewed and take responsibility for the final content.
