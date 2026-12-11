## Week 7 — Technical Challenge Questions

### W7.1 — Why is SQLite no longer the primary project database?

<<<<<<< HEAD
## Segment 0 - Repository and Submission Skeleton

### Q0.1

**Question:** Who owns which track (Sepsis-SAGE vs CardioGuard) and who owns HITL / evaluation / the comparison paper? Write names.

**Response - November 8, 2026**

Starting in Week 6, development proceeded in parallel across the weekly repositories, without formally assigning individual tasks. 

The paper template, references, and short summaries of most referenced papers were prepared to support the literature review. 
The MIMIC-IV data were also downloaded and made available to the team. 
The individual repository implementation covered both tracks, including baseline models, PostgreSQL integration, agent evaluation, and the Week 11 HITL dashboard. The enterprise versus open-source comparison memo was also completed. 
At the time of this entry, final group responsibilities for the paper and slides remained to be discussed. 

### Q0.2

**Question:** What does “complete” mean on the Week 14 checklist in the syllabus? List the artifacts a grader must find without opening Canvas.

**Response - November 17, 2026**

Based on the project guide, a complete submission should contain the working CDSS implementation, data preparation and model training code, agent orchestration, evaluation results, and supporting documentation. The repository should also include the comparison paper covering both Sepsis-SAGE and CardioGuard (not yet completed at the time of this entry), the presentation slides (not yet completed at the time of this entry), an 8–10-minute presentation video (not yet completed at the time of this entry), and the enterprise versus open-source memo. The submission should also contain notebooks, configuration files, tests, figures, and the challenge log. 
Restricted MIMIC-IV patient-level data and credentials must remain outside GitHub.

## Segment 1 - Environment and Tools

### Q1.1

**Question:** Why do clinical cutoffs live in YAML instead of in `escalation.py`?

**Response - November 16, 2026**

We keep the clinical cutoffs in `config/config.yaml` because it allows us to adjust the escalation rules without changing the Python code of the agents. For example, Sepsis-SAGE has different requirements for vital-sign and laboratory freshness compared with CardioGuard, which focuses on longer-term cardiovascular risk. Keeping these values in YAML also makes the configuration easier to review, document, and reproduce during testing. The Escalation Agent reads these rules and applies them consistently rather than having the values hard-coded inside `escalation.py`.

### Q1.2

**Question:** If `python3` reports 3.7, what breaks, and what command do you use instead?

**Response - November 08, 2026**

Our project requires Python 3.9 or newer, so using Python 3.7 could cause compatibility problems with some of the packages and Python features used in the project. The implementation uses Python 3.9.13 in a virtual environment on the provided Windows 11 virtual machine. Instead of relying on the system's default Python version, the scripts run through the virtual environment using `.\.venv\Scripts\python.exe` as instructed in week 6. This ensures that the project uses the correct Python version and installed dependencies.

### Q1.3

**Question:** What happens if `LLM_PROVIDER=openai` but no key is set? What *should* happen in a teaching prototype?

**Response - November 15, 2026**

If the LLM provider is configured as OpenAI but no API key is available, the system cannot authenticate its requests to the OpenAI API. In our teaching prototype, the system should handle this situation safely rather than crash or generate an unexplained result. It should either fall back to the mock LLM, if that fallback is supported, or clearly report that the selected provider is unavailable. Our project already uses a mock LLM to generate explanations, so we can demonstrate the agent workflow without requiring a live API key. Regardless of which LLM is available, the clinical escalation decisions should remain controlled by the Escalation Agent rather than by the LLM.

## Segment 2 - Getting Data and Proving Provenance

### Q2.1

**Question:** Which columns are *identity / provenance* fields, and which agent must read them **before** any imputation?

**Response - November 8, 2026**

According to our `canonical_schema.md`, the identity and provenance fields are `patient_id`, `hospital_id`, `source`, and `track`. These fields help identify the patient, where the data came from, and whether the record belongs to Sepsis-SAGE or CardioGuard.

The Data Verification Agent should read these fields before preprocessing or imputation. This is important because we need to know the source and completeness of the original patient information before modifying any missing values.

### Q2.2

**Question:** UCI Cleveland Heart and Pima Diabetes: are they training rows, or calibration for the generator? What would leakage look like if you mixed them incorrectly?

**Response - November 12, 2026**

In our project, the UCI Cleveland Heart dataset is used to help understand the distributions of some cardiovascular features and to shape our synthetic CardioGuard data. We do not directly use its patient rows as our model's training population. The Pima Diabetes dataset is another possible reference, but its use in generating the Week 6 training cohort was not confirmed.

Using these datasets incorrectly could introduce leakage or create misleading labels. For example, the Cleveland dataset's heart disease outcome is not the same as a 10-year ASCVD event. If we treated those outcomes as interchangeable, our model could learn from an incorrectly defined target. We should also avoid using information from the evaluation data when adjusting the synthetic generator or training the model.

### Q2.3

**Question:** Hospital_B has 12% missingness by design. If your Verification fail rate is 0%, what probably went wrong?

**Response - November 15, 2026**

If Hospital_B was designed to contain approximately 12% missing data but the Verification Agent reports no failures, the first check should determine whether missing values were imputed before verification. If preprocessing fills all missing values first, the Verification Agent may incorrectly consider the patient records complete.

Another possibility is that the verification rules are not checking the correct fields or the missingness was introduced into a different dataset than the one being evaluated. We should examine the original records and confirm that verification happens before imputation.

In our Week 10 evaluation, we observed verification failures, which supports that our pipeline can identify incomplete or outdated information.

### Q2.4

**Question:** What does the MIMIC-IV DUA forbid you from posting on GitHub, and how will a grader still reproduce your N?

**Response - November 8, 2026**

The MIMIC-IV Data Use Agreement restricts redistribution of the credentialed patient-level dataset. Therefore, we should not upload the original MIMIC-IV CSV files, database dumps, or extracted patient records to a public GitHub repository. We should also keep database passwords and other credentials outside the repository.

To make our work reproducible, we can provide the SQL queries, Python scripts, database version, inclusion criteria, and aggregate cohort counts in our documentation. Another researcher with approved PhysioNet access can obtain MIMIC-IV 3.1 and repeat the same extraction steps once they add their database passwords and other needed credentials.


## Segment 3 - Verifying, Then Cleaning

### Q3.1

**Question:** A row is missing lactate. You impute 1.0 first, then verify. What false story does Verification tell? What does Escalation fail to do?

**Response - November 14, 2026**

If we replace a missing lactate measurement with 1.0 before verification, the Verification Agent may incorrectly report that the patient has a complete laboratory record. This hides the fact that the original lactate value was unavailable.

The Escalation Agent may then fail to send the patient for human review because it no longer sees the missing measurement. This could allow the system to treat an imputed value as if it were an actual clinical observation.

That is why our pipeline runs Data Verification before Preprocessing. We want the missing information to be identified and recorded before any values are filled.

### Q3.2

**Question:** Should an incomplete case be **dropped** or **continued** so Escalation can route it to a human? Why?

**Response - November 14, 2026**

Incomplete cases should generally continue through the agent pipeline while keeping the verification failure recorded. If we drop every patient with missing information, we may exclude patients who actually need clinical attention.

Our Escalation Agent can use verification results to determine whether the patient should be sent for human review. The system can still produce a risk assessment when appropriate, but the clinician should know that some information was missing or outdated.

This is especially important for Sepsis-SAGE because missing laboratory measurements should not automatically mean that a patient is at low risk.

### Q3.3

**Question:** Compute qSOFA by hand: RR 24, SBP 95, `gcs_altered=1`. What score do you expect? Write a unit test **before** you code the function.

**Response - November 9, 2026**

The qSOFA score is calculated using three criteria: respiratory rate of at least 22 breaths/minute, systolic blood pressure of 100 mmHg or lower, and altered mental status. Each criterion contributes one point.

For this patient, RR = 24 gives 1 point, SBP = 95 gives 1 point, and `gcs_altered=1` gives another point. Therefore, the expected qSOFA score is **3 out of 3**.

The following unit test expresses the expected result:

```python
def test_qsofa_all_three_criteria():
    patient = {
        "resp_rate": 24,
        "sbp": 95,
        "gcs_altered": 1,
    }

    assert qsofa_points(patient) == 3
```

This assumes `qsofa_points()` accepts a patient dictionary. The function signature should be checked against the implementation before adding the test to the test suite.


## Segment 4 - Train, Validate, Test Models

### Q4.1

**Question:** If sepsis AUROC is 1.00 on synthetic data, is that success or leakage / separable labels? What did you change?

**Response - November 9, 2026**

An AUROC of 1.00 on synthetic data would require investigating whether the model is simply learning the rule used to create the outcome labels. If the sepsis indicator is generated directly from variables such as lactate, respiratory rate, and blood pressure, and those same variables are used as model features, the prediction task may become artificially easy.

Our synthetic generator includes randomness in the labels, which reduces the likelihood of perfect separation. In the Week 6 execution, the Sepsis-SAGE XGBoost model achieved an AUROC of 0.606 rather than 1.00.

That result should not be interpreted as clinical validation because the labels are still synthetic. We need independently defined Sepsis-3 outcomes from real clinical data to evaluate clinical performance. 
Future evaluation could use a full clinical cohort derived from MIMIC-IV and its derived tables to assess Sepsis-SAGE on real retrospective data from the contributing institution.

### Q4.2

**Question:** After inclusion criteria, what is your full MIMIC-IV N? Why is a single-center EHR still not a multi-site prospective validation?

**Response - November 10, 2026**

The full MIMIC-IV 3.1 dataset was loaded into PostgreSQL. The database contains 364,627 patients and 94,458 ICU stays. However, these are database inventory counts, not the final number of patients eligible for Sepsis-SAGE model evaluation.

An earlier MIMIC-IV demo notebook created a cohort containing 140 adult ICU stays, with 10 cases positive according to ICD-10-based sepsis indicator. The final model-ready cohort has not yet been constructed using the full MIMIC-IV database and independently defined Sepsis-3 outcomes.

Even after creating that cohort, MIMIC-IV would still represent data from a single healthcare institution. Testing on historical records from one institution cannot establish that the model will perform reliably across different hospitals or in prospective clinical practice.

### Q4.3

**Question:** PCE was derived for Black and White adults. What does your code do for other race values, and what caveat do you print?

**Response - November 10, 2026**

Our CardioGuard implementation uses the Pooled Cohort Equations through the pce_risk() function in src/models/pce.py. The function includes separate equations for Black and White men and women, based on the published ACC/AHA coefficients.

For patients belonging to other racial groups, our code is designed to use the White equation as a fallback and set caveat=True. This flag indicates that the risk estimate is being calculated using an equation that was not specifically developed for that population.

The caveat we should report is that the PCE was originally derived for Black and White adults, so its risk estimates may not be equally accurate for patients from other racial groups and should be interpreted with caution.

The function returns the calculated probability, the equation used, and the caveat flag. However, the current implementation relies on race_aa to select the equation, so we should also ensure that race and race_aa are consistent in the patient records.

### Q4.4

**Question:** List one alternative algorithm you considered and why you rejected it (syllabus: alternatives discussed).

**Response - November 10, 2026**

We considered Logistic Regression as an alternative to the primary machine learning models. During Week 6, we evaluated Logistic Regression alongside XGBoost for Sepsis-SAGE and Random Forest for CardioGuard.

For Sepsis-SAGE, XGBoost achieved an AUROC of 0.606, while Logistic Regression achieved 0.522, so we retained XGBoost as the primary model. For CardioGuard, the primary Random Forest model achieved an AUROC of 0.538.

We kept the primary model choices defined in the project configuration to maintain consistency across later weeks. Logistic Regression remained an important baseline for comparison rather than being removed from the evaluation.


## Segment 5 - Configure, Train, and Test Agents

### Q5.1

**Question:** Draw (or paste) the state keys after a full pass. Which key is written by Escalation, and which field must stay `False`?

**Response - November 17, 2026**

Our implemented Week 11 pipeline passes a shared state dictionary through five sequential agents. The main state sections used in the current implementation are:

```text
patient
  |
  v
verification
  |
  v
preprocessing
  |
  v
risk
  |
  v
escalation
  |
  v
explanation / audit
```

The Escalation Agent writes the `escalation` section, including the selected `route` and the reasons supporting that decision.

The `auto_acted` field must always remain `False` because our system is designed to support human decisions and keep humans in the loop, not perform clinical actions automatically.

### Q5.2

**Question:** CardioGuard: when ML probability and PCE disagree by a large amount, what should the clinician see in the GUI?

**Response - November 17, 2026**

When the Random Forest prediction and PCE estimate disagree significantly, the clinician should be able to see both risk estimates and a clear explanation that the two methods produced different results.

The system should not automatically choose one prediction as correct. Instead, the Escalation Agent can identify the disagreement and route the case for human review.

The interface should also show any missing information or verification problems so the clinician can understand the context before making a decision.

The interface was examined using a missing-lactate case; behavior on additional cases remained to be checked. 

### Q5.3

**Question:** Name one agent behavior that is **different** on the acute track vs the chronic track (freshness window, comparator, or med safety). Name one behavior that must stay **identical**.

**Response - November 11, 2026**

One major difference is the freshness requirement. Sepsis-SAGE works with acute ICU measurements, so our configuration requires vital signs within 4 hours and laboratory measurements within 24 hours. CardioGuard focuses on long-term cardiovascular risk, so its verification rules allow a much longer visit window of 365 days.

The clinical comparators are also different. Sepsis-SAGE uses qSOFA, while CardioGuard uses the Pooled Cohort Equations.

However, both tracks should follow the same safety principles. Data Verification must run before imputation, unsafe or uncertain cases must be eligible for human review, and `auto_acted` must remain `False`.

### Q5.4

**Question:** Write a failing test first: null lactate + WBC, labs 72 h old → `verification.ok is False` and `escalation.route == "human_review"`.

**Response - November 11, 2026**

For this scenario, the Data Verification Agent is expected to fail because both lactate and WBC are missing, and the laboratory information is 72 hours old. This exceeds the 24-hour freshness limit configured for Sepsis-SAGE.

The Escalation Agent should then route the patient to `human_review`, even if the model can still generate a probability after preprocessing.

The expected behavior can be expressed as:

```python
assert state["verification"]["ok"] is False
assert state["escalation"]["route"] == "human_review"
assert state["auto_acted"] is False
```

These assertions describe the required outcome. They still need to be placed in a complete test using a constructed patient record if this exact combination has not already been tested.


## Segment 6 - Develop, Configure, and Test LLMs

### Q6.1

**Question:** Why is the JSONL audit row the source of truth when a live LLM can hallucinate?

**Response - November 18, 2026**

The JSONL audit record is the source of truth because it stores structured information about what the system actually did, including verification results, model predictions, escalation decisions, and clinician actions.

An LLM generates text, which may contain mistakes or explanations that do not accurately reflect the underlying decision. Therefore, we should not depend on the LLM's response to determine what happened during an evaluation.

In our implementation, the LLM is responsible for explanations, while the actual routing decisions are controlled by the Escalation Agent. The audit record allows us to examine those decisions independently of the generated text.

### Q6.2

**Question:** What is the difference between “explanation for the log” and “chat with a clinician”? Which module owns each?

**Response - November 12, 2026**

An explanation for the log is a summary of the decision already made by the agent pipeline. It should describe the model result, verification status, escalation route, and reasons without changing those decisions.

Chat with a clinician is different because it involves an interactive conversation where the clinician may ask follow-up questions about the case.

According to our architecture, the Explanation/Audit Agent is responsible for creating the explanation and recording the decision. The `src/agents/conversation.py` module is intended to support clinician conversations. However, our Week 11 implementation mainly demonstrates the explanation and HITL workflow; full multi-turn clinician chat was not verified.

### Q6.3

**Question:** Measure something: empty-key fallback rate, or whether the mock output contains the route string. What number will you report?

**Response - November 18, 2026**

One useful measure is whether the mock LLM explanation correctly includes the escalation route selected by the system. It is important because the explanation should reflect the structured agent decision rather than introduce a different recommendation.

For each test case, the evaluation would compare the route stored in `state["escalation"]["route"]` with the text produced by the mock LLM. The result could be reported as the percentage of cases where the route is correctly represented.

We have successfully run seven Week 11 teaching cases, but the explanation-consistency percentage has not been calculated separately. Therefore, no numerical success rate can be reported.


## Segment 7 - Automate Alerts and the Clinician GUI

### Q7.1

**Question:** List every condition that must open the human-review queue (track-specific + shared).

**Response - November 17, 2026**

Our system routes patients to human review when the available information is incomplete, outdated, or when the risk assessment meets the configured escalation criteria.

For Sepsis-SAGE, this includes failed verification, elevated model risk, and a qSOFA score of at least 2. Missing or outdated measurements are particularly important because the system uses time-sensitive ICU information.

For CardioGuard, the reasons include missing cholesterol measurements, outdated visits, elevated cardiovascular risk, and significant disagreement between the machine learning prediction and PCE. Medication safety concerns are also part of the intended architecture.

Shared safety concerns include unavailable model results and failures that prevent the system from producing a trustworthy recommendation. The exact rules are controlled by our configuration and implemented escalation logic.

### Q7.2

**Question:** If the clinician chooses **Modify**, what fields are they allowed to change, and what must remain immutable in the audit?

**Response - November 17, 2026**

In our Week 11 Gradio dashboard, the clinician can choose Modify and provide notes or suggested changes to the recommendation.

The allowed modification fields include `risk_band_note`, `discussion_points`, and `request_additional_labs_note`. These fields allow the clinician to add explanations or request additional information without directly changing the original clinical measurements.

The Modify action was tested using a Sepsis-SAGE teaching case with missing lactate, with a request for a repeat lactate measurement. The audit record stored the modification along with the original patient information.

The patient's original vital signs and laboratory values must remain unchanged in the audit, and the action must not place orders or write information back to an EHR.

### Q7.3

**Question:** Screenshot one Approve, one Modify, and one Deny. Put paths in `docs/results/`.

**Response - November 18, 2026**

The three clinician actions (Approve, Modify, and Deny) were tested using the Week 11 Gradio HITL dashboard and the TEACH_S_MISSING_LACTATE teaching case. The Modify action requested a repeat lactate measurement; the Deny action included a note requesting further clinical assessment.

All three actions were successfully recorded in artifacts/logs/decision_audit.jsonl as clinician_override events. The system maintained auto_acted=false and ehr_write=false, confirming that the actions did not automatically perform clinical interventions or modify the EHR.

Screenshots saved in docs/results/:

Approve: docs/results/Approve_Action.png
Modify: docs/results/Modify_Action.png
Deny: docs/results/Deny_Action.png

## Segment 8 - Evaluate Acute vs. Chronic Agentic Performance

### Q8.1

**Question:** Why would a *higher* human-review rate on Hospital_B be a feature, not a bug?

**Response - November 15, 2026**

Hospital_B has a higher designed missingness rate than some of the other synthetic hospitals. Therefore, it is reasonable for the Data Verification Agent to identify more incomplete records and for the Escalation Agent to send more cases for human review.

This could be considered a useful safety behavior because the system is recognizing uncertainty instead of treating missing measurements as normal values.

A higher review rate does not automatically mean that the system is clinically better. We would still need to examine whether the alerts are appropriate and whether they create an unnecessary workload for clinicians.

### Q8.2

**Question:** What claim are you **not** allowed to make (“agents beat XGBoost on AUROC”)? What claim can you make instead?

**Response - November 13, 2026**

We cannot claim that adding agents improved the model's AUROC because our Week 10 evaluation used the same saved models for direct predictions and agent-based predictions.

Both paths called the same underlying prediction functions and produced identical probabilities. Therefore, the agents did not change the predictive discrimination measured by AUROC.

What we can say is that the agentic layer adds functionality beyond prediction, including data verification, identifying reasons for escalation, routing cases for human review, and maintaining audit records.

These capabilities should be evaluated using their own measures rather than presenting them as improvements in model AUROC.

### Q8.3

**Question:** Obermeyer 2019: how could missing labs proxy **access** rather than illness in your synthetic hospitals?

**Response - November 18, 2026**

Missing laboratory measurements do not always indicate that a patient is healthier or less seriously ill. They may reflect differences in healthcare resources, clinical workflows, testing practices, or access to care.

For example, if Hospital_B has more missing laboratory results because of its simulated resource limitations, a model may learn patterns associated with the hospital instead of the patient's actual clinical condition.

Obermeyer et al. (2019) showed how using an inappropriate proxy for healthcare need can introduce bias into an algorithm. Although their study examined healthcare costs rather than missing laboratory measurements, the same general concern applies to our project.

That is why we should examine missingness across hospitals and avoid assuming that the availability of a measurement directly represents disease severity.


## Segment 9 - Paper, Slides, Video, Enterprise Memo

### Q9.1

**Question:** Gap sentence: what do Collaço / Kolbinger / Liu *not* show that your two-track verify → escalate → record comparison shows?

**Response - November 17, 2026**

Pending as of Week 13; the referenced papers require further review before this question can be answered.

### Q9.2

**Question:** Name three enterprise platforms and one open-source counterpart. Which axis (cost, BAA, lock-in, FHIR) matters most for a hospital that will not deploy *this* prototype?

**Response - November 17, 2026**

Three enterprise platforms we considered in week 11 are Microsoft Copilot Studio/Azure AI Foundry, AWS Bedrock Agents, and Google Vertex AI Agent Builder. Our open-source counterpart is the Python-based AgentPipeline used in our CDSS project, with Gradio for the clinician interface.

For a hospital evaluating a future clinical system, HIPAA/BAA requirements and EHR/FHIR integration would be more important initial considerations than software licensing costs alone. The hospital must be able to handle clinical information securely and exchange data with its existing systems.

Our current prototype does not have production EHR integration or established hospital-level security controls. Even if we moved to an enterprise platform, that would not automatically make the system clinically validated or ready for deployment. We would still need to evaluate the models on real clinical data, verify the complete workflow, and establish the necessary safety and governance requirements.



## Week 6 thinking questions (due before the Thursday meeting of Week 6)

Answers below use the seed-42 synthetic reference run. If you retrain, rewrite the numbers and keep the reasoning.

### 1. Label leakage

**Answer.** Part of the sepsis AUROC is shared signal. The reference label is a noisy function of lactate, respiratory rate, systolic pressure, white-cell count, and comorbidity, and those fields are also features. The hold-out XGBoost AUROC was 0.655 and logistic regression was 0.722, not 1.00, because a large noise term keeps the classes overlapping. The limitation sentence for the paper is: the synthetic sepsis label reuses clinical features that are also model inputs, so discrimination partly reflects that shared signal, and it is not a Sepsis-3 label from an independent infection time and a SOFA score.

**Rationale.** A perfect AUROC on this generator would mean the label was a hard threshold of the same inputs, and the model would be copying the rule that built the label. Overlap is the check. When MIMIC-IV is used, the label has to come from a Sepsis-3 definition whose infection evidence is not a duplicate of the lactate feature, or the same sentence still applies.


**Question:** If `sepsis_flag` is derived from lactate, SBP, and respiratory rate, and those same fields are model features, what part of the AUROC is the model rediscovering the labeling rule? What will you change, or what limitation sentence will you print?

**Response - November 3, 2026**

In our Week 6 execution, the Sepsis-SAGE XGBoost model achieved an AUROC of 0.606, while Logistic Regression achieved 0.522. The synthetic sepsis labels were generated using some of the same clinical variables included as model inputs, such as lactate, respiratory rate, systolic blood pressure, white blood cell count, and comorbidities. This creates shared information between the features and outcomes, which may make model performance appear better than it would on independently labeled clinical data.

Although randomness in the label generation prevents perfect separation, it does not remove this limitation. Therefore, these results should be considered preliminary, and further evaluation using independently defined Sepsis-3 outcomes from MIMIC-IV is needed to assess clinical performance.


### 2. Operating point

**Answer.** A sepsis row is model-positive when predicted probability is at least 0.35. That cut lives in `config.yaml` as `escalation.sepsis_high_risk` and was fixed before the test fold was scored. qSOFA is positive at 2 or more points; it is not a probability. A CardioGuard row is model-positive at 0.50, also fixed beforehand. PCE is positive at 0.075 because that is the published 10-year cut, on a different scale. On the cardio hold-out, sensitivity at 0.50 was 0.000 for both the forest and logistic regression, while AUROC was 0.590 and 0.643. The probabilities mostly sat below one half.

**Rationale.** Sensitivity depends on a cut. AUROC does not. Choosing the cut that looks best on the test fold (a Youden search after the fact) makes the sensitivity unreproducible. The zero cardio sensitivity is the reason to report AUROC beside sensitivity, not a reason to edit 0.50 after looking.

**Question:** qSOFA ≥ 2 is a rule. XGBoost outputs a probability. What probability will you call “positive,” where is that number stored, and why was it chosen before you saw the test AUROC?

**Response - November 3, 2026**

In our Week 6 evaluation, we used the predefined thresholds in `config.yaml` rather than adjusting them based on the test results. For Sepsis-SAGE, the model's high-risk threshold was 0.35, while qSOFA used a score of 2 or higher. For CardioGuard, the random forest classification threshold was 0.50, while PCE used 0.075 (7.5%) as the risk threshold.

Our Sepsis-SAGE XGBoost model achieved an AUROC of 0.606, with sensitivity of 0.371 and specificity of 0.769. For CardioGuard, the random forest achieved an AUROC of 0.538, but sensitivity was 0.000 and specificity was 0.988 at the selected classification threshold. This means that the random forest did not identify any positive cases at that threshold, even though its AUROC was above 0.50.

These results show why we should report AUROC together with sensitivity and specificity. Changing the threshold after examining the test results could improve the reported sensitivity, but it would introduce bias into the evaluation.


### 3. Impute too early

**Answer.** In the reference cohort, lactate was missing on 11% of Hospital_B rows (31 rows) before imputation. After median imputation inside the training pipeline, the model matrix has no missing lactate, so a completeness rate computed on that matrix would be reported as complete. The Data Verification agent is the one that loses the case: it is specified to read the raw row, and if the raw gap is already filled, `verification.ok` stays true and escalation never routes that row to a human for missingness.

**Rationale.** Hospital_B’s missingness is in the config so the later agent has work to do. Imputing first deletes the evidence. The H1 ablation table in `metrics_tables.md` is blank until Week 8 for this reason, and the 31-row gap is the concrete preview.


**Question:** Hospital_B is specified at about 12% missingness. If you median-impute and then count missing labs, what completeness rate will you publish, and which later agent loses the ability to send that row to a human?

**Response - November 3, 2026**

Data verification should take place before preprocessing because we need to identify missing or outdated clinical measurements before they are modified. If missing values are imputed first, the Data Verification Agent may consider the patient record complete, even though some measurements were originally missing.

We observed this in Week 8 with `TEACH_S_MISSING_LACTATE`, where lactate was missing from the original patient record. The Data Verification Agent correctly reported `verification.ok=False`, while the Preprocessing and Risk Scoring stages could still produce a model probability using imputation. In Week 9, the same patient was routed to `human_review` because verification failed, even though a probability was available.

This demonstrates why the order of the agents matters. Imputation helps the model handle missing data, but it should not remove the evidence of missing clinical information or prevent appropriate escalation.


### 4. UCI role

**Answer.** The proposal named Synthea and did not name UCI. UCI Heart Disease is the calibration source for the synthetic ASCVD generator (age, sex, blood pressure, cholesterol). It is not a set of training rows. If those UCI means are copied into the generator and the same UCI rows are then appended to the training file, the CardioGuard hold-out AUROC and Brier score stop being trustworthy, because the test rows are no longer independent of the distribution that built the labels. The reference run did not append UCI rows. Sepsis metrics would be untouched by that mistake. The broken number is the cardio one.

**Rationale.** This is the dataset comment on the graded proposal (6/7). Calibration and training are different uses of a public table. Leakage here is quieter than a copied label: the generator looks original, and the independence of the test set is what actually failed.


**Question:** The proposal named Synthea and did not name UCI. If UCI means are copied into the generator and the same UCI rows are appended as training examples, which reported metric stops being trustworthy?

**Response - November 3, 2026**

In our CardioGuard project, we used the UCI Cleveland Heart Disease dataset as a reference for generating synthetic patient data, particularly for variables such as age, sex, blood pressure, and cholesterol. We used the statistical characteristics of the dataset to make our synthetic population more realistic, rather than directly including the Cleveland patient records in the training dataset.

The Cleveland dataset also focuses on the presence of coronary artery disease, which is not the same outcome as a future 10-year ASCVD event. Therefore, using its patient records directly would not provide the appropriate labels for our CardioGuard prediction task.

Our Week 6 CardioGuard random forest achieved an AUROC of 0.538 and a Brier score of 0.193 on the synthetic evaluation data. These results should be interpreted as preliminary because the synthetic patient characteristics and outcomes depend on the data-generation process, rather than independently observed clinical outcomes.


## Week 6 - Additional Work Plan Questions

### 5. H2

**Question:** Which of the five agent-level outcomes can improve while hold-out AUROC stays flat? What sentence will you not write in the final paper if that is the result?

**Response - November 3, 2026**

In our CDSS project, the agents may improve several outcomes without necessarily improving the AUROC of the prediction models. These include the accuracy of detecting incomplete patient records, appropriate escalation to human review, time-to-recommendation, agreement with clinical rules, and audit-record completeness.

For example, in Week 9, our agents achieved a task completion rate of 1.0, escalation policy agreement of 1.0, and hallucination rate of 0.0 on seven teaching cases. However, these results do not mean that the predictive performance improved, since the agents used the same models trained in Week 6.

Therefore, we should not claim in our final paper that the agentic system improved model accuracy or AUROC unless a separate evaluation demonstrates that improvement. Instead, we can investigate whether the agents add value through safer routing, better data verification, and more transparent decision-making.



### 6. PCE Caveat

**Question:** For a race value outside the Black/White derivation samples, does CardioGuard treat `pce_risk`’s caveat as a reason for human review, or only as a footnote under the score?

**Response - November 3, 2026**

In our CardioGuard project, the Pooled Cohort Equations (PCE) are used as a clinical comparator for estimating 10-year ASCVD risk. However, the original equations were developed using Black and White populations, which means their estimates may not be equally applicable to patients from other racial groups.

This limitation should be more than just a footnote under the risk score. The system should clearly record the caveat and route the case for human review when the PCE estimate is being used to support a clinical decision. This would allow the clinician to consider the patient's individual risk factors and the limitations of the equation instead of relying only on the calculated probability.

Our Week 9 implementation already supports human review based on verification failures, elevated PCE risk, and disagreement between the PCE and random forest model. However, we still need to verify that the PCE population caveat is explicitly included in the escalation rules before claiming that this particular safeguard has been implemented.



### 7. Change Control

**Question:** The FDA draft guidance is about lifecycle management of AI-enabled software. Name one object in this repository that is already your change-control surface, and one hospital requirement a Colab prototype cannot meet.

**Response - November 3, 2026**

In our CDSS project, `config/config.yaml` is one of the main files we use to control changes in the system. It contains settings such as model selection, risk thresholds, data verification rules, and escalation policies. Keeping these settings in one configuration file makes it easier to track changes and maintain consistency between Sepsis-SAGE and CardioGuard. We also save the trained models as joblib files so that the agents can reuse the same models without retraining them during each execution.

However, our prototype is not ready for deployment in a real hospital. For example, it does not have a validated integration with a hospital's EHR system or the complete security, access control, and clinical oversight processes required for real patient care.

Therefore, although we have started organizing our models and decision rules in a way that supports change control, additional validation, documentation, and regulatory assessment would be necessary before considering clinical use.



### 8. Acute vs Chronic

**Question:** Name one freshness rule that must differ between Sepsis-SAGE and CardioGuard, and one output field (`route`, audit keys, `auto_acted`) that must stay identical so the Week 14 comparison is fair.

**Response - November 3, 2026**

In our project, Sepsis-SAGE and CardioGuard require different data freshness rules because they address acute and chronic conditions. For Sepsis-SAGE, the patient's condition can change rapidly, so our verification rules require vital signs to be no older than 4 hours and laboratory results no older than 24 hours. CardioGuard evaluates long-term ASCVD risk, so it can use a longer time window for clinical measurements, although outdated information should still be identified by the Data Verification Agent.

Despite these differences, both tracks should produce the same output structure, including `route`, `auto_acted`, and the required audit fields. This allows us to compare how the two systems handle verification, escalation, and decision documentation using the same evaluation approach.

In our Week 9 implementation, both tracks used the same five-agent pipeline and generated escalation decisions and audit records. Keeping these outputs consistent is important for the final comparison, even though the clinical rules and prediction models are different.



## Week 6 - Additional Working Session Questions

### W6.1

**Question:** Why can MIMIC-IV demo N ≈ 100 sit in SQLite and still *not* be the model’s external test set?

**Response - November 3, 2026**

In our Week 6 implementation, we used the MIMIC-IV demo dataset along with synthetic patient records to build and test the initial machine learning pipeline. Although the demo contained approximately 100 patients and could be stored in our local SQLite database, this does not automatically make it an external test dataset.

An external test set should be independent of the data used during model development and should have the clinical features and outcome labels needed to evaluate the model. In our initial pipeline, the MIMIC-IV demo records were combined with synthetic data, and some of their vital signs and laboratory measurements were missing. Therefore, we could not treat those records as an independent validation of the model's performance on real clinical data.

Later, in Week 7, we loaded the full MIMIC-IV dataset into PostgreSQL to support further development and evaluation of Sepsis-SAGE. However, loading the full dataset does not itself establish external validation; we would still need a properly defined independent evaluation cohort.


### W6.2

**Question (in other words):** If Hospital_B has missing lactate measurements, why is median imputation not enough to consider those records complete, and how should the CDSS handle this missing information?

**Response - November 3, 2026**

In our project, missing lactate values are important because lactate can provide useful information when evaluating a patient's condition and possible sepsis risk. During preprocessing, the model can use median imputation to handle missing values and still generate a prediction. However, the imputed value is only an estimate and does not mean the patient's lactate was actually measured.

This is why our Data Verification Agent checks the original measurements before preprocessing. In our Week 8 and Week 9 implementation, we tested this using `TEACH_S_MISSING_LACTATE`. Although the model successfully generated a probability, verification remained false because the original lactate measurement was missing. The Escalation Agent then routed the patient to `human_review`.

Therefore, we should record missing measurements and preserve their status even after imputation. Otherwise, the system could treat incomplete patient information as reliable and make inappropriate escalation decisions.


### W6.3

**Question (in other words):** Why do we keep XGBoost and Random Forest as our primary models even when another algorithm achieves better evaluation results?

**Response - November 3, 2026**

In our Week 6 implementation, we selected XGBoost as the primary model for Sepsis-SAGE and Random Forest for CardioGuard, as specified in `config.yaml`. We also evaluated other models, including logistic regression, to compare their performance.

In our training results, Sepsis-SAGE XGBoost achieved an AUROC of 0.606, compared to 0.522 for logistic regression. For CardioGuard, Random Forest achieved an AUROC of 0.538, compared to 0.496 for logistic regression. Although another model may perform better in a different run, changing the primary model based only on the test results would make our evaluation less reliable.

Therefore, we kept the predefined primary models to maintain consistency across the project and allow a fair comparison between the baseline models and the agentic CDSS. Any future decision to replace a primary model should be justified and evaluated using a separate validation process rather than selecting whichever model performed best on the existing test set.



### W6.4

**Question in other words:** How does CardioGuard calculate the PCE risk, and why should it be evaluated separately from the random forest model?

**Response - November 3, 2026**

In our CardioGuard project, the Pooled Cohort Equations (PCE) are used as a clinical comparator to estimate a patient's 10-year risk of developing ASCVD. The calculation uses several patient characteristics, including age, sex, race, total cholesterol, HDL cholesterol, systolic blood pressure, blood pressure treatment, diabetes, and smoking status.

We implemented the PCE calculation through the `pce_risk` function in `src/models/pce.py`, while the random forest model was trained separately using our synthetic CardioGuard dataset. In Week 6, we evaluated both methods on the same hold-out set so we could compare their predictive performance. Our results showed an AUROC of 0.514 for PCE and 0.538 for the random forest model.

The PCE uses established risk equations, while the random forest learns patterns from the training data. Therefore, their probabilities and classification thresholds should not be treated as interchangeable. The PCE also has limitations for populations not represented in its original derivation samples, so these limitations should be documented when interpreting the risk estimate.


## Week 7 thinking questions

Answers match `docs/weeks/Week_7_Working_Session.md`. Postgres counts stay blank until a machine with the DUA database runs `scripts/week7_postgres_inspect.py`.

### W7.1

**Answer.** A SQLite file cannot sit beside `mimiciv_hosp` and still be “the” database. Full MIMIC-IV is already PostgreSQL. UCI moments and the synthetic CardioGuard rows are ordinary tables, so they belong in schema `cdss` on that same server. The public repository then has one architecture: `psycopg2`, one `.env`, schemas `mimiciv_*` and `cdss`. A `.sqlite` file would be a second engine reviewers cannot treat as the source of record.

**Rationale.** Week 6 used SQLite because the credentialed server was not in the lab yet. That reason is gone. `data.use_mimic_demo` is false so a missing server fails instead of silently training on the demo.

**Question: Why PostgreSQL Instead of SQLite?**
**Response - November 3, 2026**

In Week 6, we used SQLite for the initial model development because we were working with smaller datasets. However, in Week 7, we moved to PostgreSQL to support the full MIMIC-IV 3.1 database and keep both clinical tracks in one database system.

We successfully loaded the full MIMIC-IV dataset into PostgreSQL and verified that it contains 364,627 patients, 546,028 hospital admissions, and 94,458 ICU stays. The database also includes the `cdss` schema, which stores our synthetic CardioGuard patients and other project-specific data.

Although SQLite can handle relatively large datasets, PostgreSQL is more suitable for our project because it supports the existing MIMIC-IV schemas, complex SQL queries, indexing, and working with large clinical tables. Keeping both tracks in PostgreSQL also avoids maintaining separate database systems and makes data management more consistent.


### W7.2

**Answer.** `cdss.v_mimic_adult_icu` is a view of adult ICU stays in the full extract: `subject_id`, `hadm_id`, `stay_id`, age, and times. `cdss.patients` is the synthetic outpatient cohort shaped by Cleveland means, with lipids, PCE inputs, and `ascvd_event`. MIMIC-IV does not contain that outpatient panel. Putting both populations in one physical table would mix an ICU stay with a 10-year ASCVD row.

**Rationale.** One database does not mean one table. The shared part is the server and the Python connection. The tracks stay distinguishable by schema object and by `track`.

**Question: Why the Sepsis-SAGE and CardioGuard populations are stored in separate database objects, even though both use the same PostgreSQL database.**

**Response - November 3, 2026**

Although Sepsis-SAGE and CardioGuard share the same PostgreSQL database, they represent two different patient populations and clinical applications. Sepsis-SAGE uses MIMIC-IV data from adult ICU patients to assess acute sepsis risk, while CardioGuard uses synthetic outpatient data to estimate long-term cardiovascular risk.

In our database, `cdss.v_mimic_adult_icu` is a view that identifies adult ICU stays from MIMIC-IV, using identifiers such as `subject_id`, `hadm_id`, and `stay_id`. On the other hand, `cdss.patients` stores synthetic CardioGuard records containing cardiovascular risk factors, including blood pressure, cholesterol, diabetes, and smoking status.

Keeping these populations in separate database objects prevents mixing ICU stays with outpatient records that have different features, outcomes, and prediction timelines. At the same time, using one PostgreSQL database allows both tracks to share the same data infrastructure and agent architecture.


### W7.3

**Answer.** Angiographic coronary disease (`num` in the Cleveland file), not a 10-year ASCVD event. Those rows would also stop being independent of the means that shaped the generator.

**Rationale.** `postgres_store.py` writes means into `uci_moments` and sets `source=synthetic_uci_shaped` on generated rows only.

**Question: Why the original Cleveland Heart Disease patient records should not be inserted into cdss.patients.** 

**Response - November 3, 2026**

The Cleveland Heart Disease dataset focuses on the presence and severity of coronary artery disease, while our CardioGuard project aims to estimate the risk of future ASCVD events. These are different prediction outcomes, so directly inserting the Cleveland patient records into `cdss.patients` would mix two populations with different labels.

In our project, we used statistical characteristics from the Cleveland dataset to help generate synthetic CardioGuard patients, rather than using its original patient records for model training. The synthetic patients are stored in `cdss.patients`, while the Cleveland summary statistics are stored separately in `cdss.uci_moments`.

Using the original Cleveland records for training or evaluation after using their statistics to construct the synthetic population could also compromise the independence of our evaluation. Keeping these datasets separate allows us to maintain a consistent CardioGuard outcome definition and document how the synthetic population was generated.



### W7.4

**Answer.** The password (`.env`), any `pg_dump` or CSV of `mimiciv_*`, and the synthetic-or-MIMIC rows themselves. Rotate the role password if it was committed. `config.yaml` may keep host, database, user, and schema names.

**Rationale.** `.gitignore` excludes `.env` and `*.csv`. It cannot stop someone from committing a dump they created by hand. The code in git is the public artifact. The database stays on the machine that signed the DUA.

**Question:  What information must stay out of the public GitHub repository?**
**Response - November 3, 2026**

In our CDSS project, we need to make sure that sensitive information and restricted data are not uploaded to the public GitHub repository. Three important things that should remain outside GitHub are the PostgreSQL password stored in `.env`, the MIMIC-IV patient data or database exports, and any generated files containing patient-level MIMIC information.

We stored the full MIMIC-IV 3.1 database locally in PostgreSQL and kept the original CSV files outside the main repository. The `.gitignore` file helps prevent certain files, such as `.env` and CSV files, from being committed accidentally. However, we still need to review what we commit because `.gitignore` does not protect files that are already tracked or files that do not match its rules.

The project code and non-sensitive configuration settings can be shared, but access credentials and restricted clinical data must remain protected according to the MIMIC-IV data use agreement.


## Week 7 - Additional Work Plan Questions

### 5. Order

**Question:** What breaks if preprocessing runs before data verification, even when AUROC is unchanged?

**Response - November 3, 2026**

In our CDSS project, Data Verification must run before Preprocessing because it checks whether the original patient data is complete and recent enough to be trusted. If preprocessing runs first, missing values may be filled through imputation, making incomplete records appear complete. As a result, the Data Verification Agent could miss important data quality problems and fail to route patients for human review when needed.

We observed this issue in our Week 8 and Week 9 examples. For `TEACH_S_MISSING_LACTATE`, the model was still able to generate a probability because the missing lactate value was handled through imputation. However, the verification result remained false, and the patient was routed to `human_review` in Week 9.

Even if changing the order does not affect AUROC, it can affect the safety and reliability of the clinical decision support system. Therefore, verification should always examine the original patient data before preprocessing modifies it.


### W7: 6. Platforms

**Question:** Name one thing a Bedrock or Vertex agent would not remove from this project: the DUA, the audit JSON, or the clinician’s approve / modify / deny step.

**Response - November 3, 2026**

Using an enterprise platform such as Amazon Bedrock or Google Vertex AI would not eliminate the need for a Data Use Agreement (DUA), audit records, or clinician oversight. These requirements are related to data protection, accountability, and patient safety, regardless of which platform is used to implement the agents.

For example, even if we moved our CDSS agents to an enterprise platform, we would still need to follow the MIMIC-IV data use restrictions and maintain records of the agents' decisions. We would also need a clinician to review and approve, modify, or deny recommendations before clinical actions are taken.

In our Week 9 implementation, the Escalation Agent routes cases requiring attention to `human_review`, while `auto_acted` remains false. This supports the idea of clinician oversight, although the actual approve/modify/deny workflow has not yet been implemented. Therefore, an enterprise platform could provide additional tools for managing the system, but it would not replace these responsibilities.



## Week 8 thinking questions

Reference answers after `python scripts/week8_run.py`. Replace them with the sentence you can defend from your own log.

### W8.1

**Answer.** Verification looks at the raw row. Lactate is still in `missing` and in `imputed_fields`. The probability is the sklearn pipeline filling that gap at `predict_proba` time. A filled score does not set `verification.ok` to true.


**Question: Why a model can produce a probability even when Data Verification fails because lactate is missing** 

**Response - November 3, 2026**

In our Week 8 implementation, the Data Verification Agent checks the original patient record before any missing values are filled. For the `TEACH_S_MISSING_LACTATE` patient, lactate was missing, so the verification result was `False`, and lactate was recorded as a missing feature.

However, the Preprocessing and Risk Scoring stages could still generate a probability because the trained model pipeline uses imputation to handle missing values. In our execution, this patient received a probability of approximately 0.608, even though the original data failed verification.

This shows that obtaining a model prediction does not necessarily mean the patient data are complete or reliable. In Week 9, the Escalation Agent correctly routed this patient to `human_review`, demonstrating why verification results must be considered alongside the model probability.

### W8.2

**Answer.** `fit` on the patient being scored would change the Week 6 model using the case it was asked to judge. The tool is `joblib.load` and `predict_proba` only.


**Question: Why the Risk Scoring Agent must load the trained Week 6 model rather than retrain it on the patient being evaluated.**


**Response - November 3, 2026**

In our CDSS project, the Risk Scoring Agent uses the models that were already trained and evaluated in Week 6. These models are saved as `.joblib` files and loaded when a patient needs a risk prediction. The agent uses `predict_proba()` to calculate the probability without changing the trained model.

Retraining the model on the patient being evaluated would introduce data leakage and make the results inconsistent with our original Week 6 evaluation. It would also make it difficult to compare predictions across patients because the model could change with every new case.

In Week 8, we verified that the Risk Scoring Agent could load the saved Sepsis-SAGE and CardioGuard models and generate probabilities. Keeping model training separate from risk scoring makes the predictions more reproducible and allows us to evaluate the additional value of the agents without changing the underlying models.




### W8.3

**Answer.** `icu/chartevents` and `hosp/labevents` for that stay, joined on `stay_id` / `hadm_id`, using the itemids in the working session. Those files stay gitignored. The three 
sample rows omit them on purpose, so verification fails.

**Question: Which MIMIC-IV tables and identifiers would be needed to retrieve actual ICU vital signs and laboratory measurements for the three sample patients?**


**Response - November 3, 2026**

In our Week 8 implementation, we generated three adult ICU patient samples from MIMIC-IV 3.1 using the patient, ICU stay, and diagnosis tables. However, the sample-generation script intentionally left vital signs and laboratory measurements missing to test how the Data Verification Agent handles incomplete patient records.

To retrieve actual measurements, we would need `mimiciv_icu.chartevents` for vital signs such as heart rate, respiratory rate, temperature, and blood pressure, and `mimiciv_hosp.labevents` for laboratory measurements such as lactate, white blood cell count, and creatinine. We would use `stay_id` to associate ICU measurements with a specific stay and `hadm_id` to link hospital laboratory results to the corresponding admission. We would also need the appropriate `itemid` values to identify each measurement.

Since we already loaded the full MIMIC-IV database into PostgreSQL, these measurements could be retrieved using SQL queries. This would allow us to generate more complete clinical records for future evaluation, while the three Week 8 samples remain intentionally incomplete for testing verification and escalation behavior.


### W8.4

**Answer.** A missing joblib is a tool failure: `tool_ok` false and `probability` null. A missing lactate or a vital older than 4 hours is a data failure: the probability can still be logged and `verification.ok` is false. Neither case sets `auto_acted`.

**Question: What is the difference between a model-tool failure and a data-verification failure?**


**Response - November 3, 2026**

In our Week 8 implementation, a model-tool failure occurs when the Risk Scoring Agent cannot load or execute the trained model, such as when the `.joblib` file is missing. In this case, `tool_ok=False` and the probability is `None`, because the system should not generate a prediction when the model is unavailable.

A data-verification failure occurs when the patient record contains missing or outdated measurements. For example, `TEACH_S_MISSING_LACTATE` had a missing lactate value, while `TEACH_S_STALE_VITALS` had measurements older than the allowed four-hour window. Both cases failed verification, but the model could still generate probabilities using the available data and preprocessing.

In Week 9, these failures were handled safely by routing the affected patients to `human_review`. This shows that tool availability and data quality are two separate checks, and neither should be ignored simply because the model produces a result.



## Week 9 thinking questions

Reference answers after `python scripts/week9_run.py`.

### W9.1

**Answer.** Verification failed because lactate is missing, and the YAML rule `route_incomplete_to_human` sends that row to `human_review`. The probability is the sklearn pipeline filling the gap at score time. The route does not treat a filled score as a complete row. On the reference run the same row is also above 0.35 and has qSOFA ≥ 2, so those reasons are listed too.


**Question: Why TEACH_S_MISSING_LACTATE is routed to human review even though it has a model probability.** 


**Response - November 3, 2026**

In our Week 9 implementation, `TEACH_S_MISSING_LACTATE` received a model probability of approximately 0.608, but the Data Verification Agent still reported `verification.ok=False` because lactate was missing from the original patient record. Although the model pipeline could handle the missing value through imputation, this did not make the original clinical data complete.

The Escalation Agent considered the failed verification, the model probability above the configured high-risk threshold of 0.35, and the patient's qSOFA score of at least 2. As a result, it recorded `verification_failed`, `sepsis_high_risk`, and `qsofa_at_least_2` as escalation reasons and routed the patient to `human_review`.

This demonstrates why a model prediction alone is not enough to determine whether a patient can be safely observed without additional review. The system must also consider data quality and the configured escalation rules.


### W9.2

**Answer.** PCE 0.329 is above the 0.075 statin-discussion cut, so `pce_high_risk` fires. The random-forest probability on that row is under the 0.50 model cut, so the two calls disagree and `comparator_disagreement` is recorded. The cuts live on different scales. Week 9 does not replace 0.50 with 0.075.

**Question: Why the CardioGuard escalation decision considers both the PCE threshold of 0.075 and the random forest threshold of 0.50.**


**Response - November 3, 2026**

In our Week 9 implementation, CardioGuard uses two different risk assessments: the Pooled Cohort Equations (PCE) and the trained random forest model. The PCE uses a threshold of 0.075 (7.5%) for estimated 10-year ASCVD risk, while the random forest uses a classification threshold of 0.50. These thresholds serve different purposes, so we should not apply the same cutoff to both methods.

For `TEACH_C_COMPLETE`, the PCE probability was approximately 0.329, which is above the 0.075 threshold, while the random forest probability was below 0.50. Therefore, the Escalation Agent recorded both `pce_high_risk` and `comparator_disagreement` and routed the patient to `human_review`.

This comparison is important because the two methods can produce different risk classifications for the same patient. Recording the disagreement allows the system to request clinician review instead of relying on only one prediction.


### W9.3

**Answer.** `hallucination` is true when the paragraph drops the route, claims the system auto-acted, or prints a percent after the model tool failed. The mock line is allowed to repeat `escalation.route`. It is not allowed to assign that field. The route is chosen in `EscalationAgent` from `config.yaml`.


**Question: What constitutes a hallucination in the explanation, and why must the mock explanation never change the Escalation Agent's route?**


**Response - November 3, 2026**

In our Week 9 implementation, a hallucination occurs when the generated explanation contradicts the actual decision or includes information that the system did not produce. For example, if the Escalation Agent selects `human_review`, but the explanation says the patient should be observed, this would be considered a hallucination. Another example is claiming that treatment was automatically initiated when `auto_acted=False`, or reporting a model probability when the prediction tool failed.

The Explanation/Audit Agent should only explain the route already selected by the Escalation Agent. It should not modify `escalation.route` because the routing decision must follow the predefined rules in `config.yaml`, rather than being controlled by generated text.

In our Week 9 execution, all seven teaching cases had `hallucination=False`, and no automatic clinical actions were performed. This demonstrates that the explanations passed the consistency checks implemented in our prototype.


### W9.4

**Answer.** Task completion asks whether every row received a route and an audit record. The reference log is 7 for 7. AUROC is the Week 6 hold-out number for the same learner called as a script. Week 10 is where those two layers are put side by side. A finished audit row does not move the AUROC.


**Question: Why a task completion rate of 1.0 does not demonstrate improved AUROC**


**Response - November 3, 2026**

In our Week 9 evaluation, we achieved a task completion rate of 1.0, meaning that all seven teaching cases successfully received an escalation route and an audit record. This shows that the five-agent pipeline executed the required steps, but it does not mean that the underlying prediction models became more accurate.

AUROC measures how well a model distinguishes between patients with and without the target outcome across different classification thresholds. In our Week 6 evaluation, Sepsis-SAGE XGBoost achieved an AUROC of 0.606, while CardioGuard Random Forest achieved 0.538. These results measure predictive discrimination, which is different from whether the agents successfully complete their assigned tasks.

Since Week 9 reused the same trained models without retraining, the task completion rate of 1.0 does not demonstrate any improvement in AUROC. The additional value of the agents should be evaluated separately through measures such as verification failures, escalation decisions, audit completeness, and comparisons against the baseline models.

## Week 10 Thinking Questions :


### W10.1

**Answer.** The agent loads the same Week 6 joblib and calls `predict_proba`. It does not fit. On this hold-out the largest absolute difference between the direct probability and the agent probability is numerical noise, so the AUROC gap is 0. Layer A was not supposed to move.

**Question: Why did the direct model AUROC and agent AUROC remain identical in Week 10?**

**Response - November 7, 2026**

In Week 10, we used the same saved models from Week 6 without fitting or retraining them. Both the direct evaluation and the Risk Scoring Agent used `predict_proba()` to generate probabilities, which resulted in identical predictions and AUROC values. Although the agents added data verification, escalation decisions, and audit records, they did not change the model predictions or improve the AUROC.

### W10.2

**Answer.** Human review (0.619 sepsis, 0.549 cardio) is the agent layer: thresholds, qSOFA, PCE, and failed verification. Verification failure is the smaller rate (0.053 and 0.088). A median imputer would hide the missing lactate before that flag is written. It would not erase a probability that already sits above 0.35.

**Question: Why was the human-review rate higher than the verification-failure rate in both tracks?

**Response - November 7, 2026**

The human-review rate was higher than the verification-failure rate because the Escalation Agent can send patients to human review for several reasons other than failed data verification. For Sepsis-SAGE, these include high or ambiguous model risk and a qSOFA score of 2 or higher. For CardioGuard, they include high PCE risk and disagreement between the PCE and the random forest model. Therefore, patients can be routed to human review even when their data passes verification.

### W10.3

**Answer.** The YAML missingness is a property of the whole synthetic hospital, measured before the split: Hospital_A 0.031, Hospital_B 0.116, Hospital_C 0.077. The hold-out gives Hospital_A only 35 rows, and that slice happened to contain no missing lactate. Cite the raw rate when you describe the configuration, and cite the hold-out rate as a sample of it.

**Question: Why can the lactate missingness rate for a hospital in the full synthetic cohort differ from the verification-failure rate for that hospital in the Week 10 hold-out?

**Response - November 7, 2026**

The missingness rates can differ because the full synthetic dataset and the hold-out set contain different patients. For example, Hospital_A had about 3% missing lactate measurements in the full dataset, but none of its 35 hold-out patients had missing lactate. This happened because the patients with missing lactate were not included in the hold-out sample. Therefore, the missingness rate in the hold-out does not necessarily represent the missingness rate of the entire hospital dataset.

### W10.4

**Answer.** CardioGuard ages 75 and over are 4 hold-out rows. An AUROC on four rows moves when one label flips. Report the count. Do not treat that AUROC as a severity finding.

**Question: Why should we be careful when interpreting the AUROC of a subgroup containing very few patients?

**Response - November 7, 2026**

The subgroup AUROC is calculated based on a very small number of patients. For example, the CardioGuard 75+ age group has only 4 patients, with only one positive ASCVD outcome. A change in one patient's outcome or predicted risk could significantly affect the AUROC. Therefore, an AUROC based on only 4 patients is much less reliable than one calculated using a much larger dataset, and we should not use it to draw conclusions about model performance in this age group.


## Week 11 thinking questions

### W11.1

**Answer.** Modify and Deny change or reject the support output, so a note is the accountability trail on the audit row. Approve agrees with the existing hold; the reference script allows an empty note on Approve but still writes `clinician_override` with `auto_acted` false.

Question: Why do Modify and Deny require a clinician note, while Approve can be recorded without one?

**Response - November 15, 2026**

In our Week 11 implementation, we require a clinician note for Modify and Deny because these actions either change or reject the recommendation provided by the system. Recording the reason helps us understand why the clinician made that decision and provides documentation that can be reviewed later.

Approve does not require a note because the clinician is accepting the existing recommendation without making changes. However, the approval is still recorded in the audit log.

We tested this using TEACH_S_MISSING_LACTATE, where we selected Modify and added a note requesting a new lactate measurement. The audit record preserved both the clinician's note and the requested modification without changing the original patient measurements.

### W11.2

**Answer.** (1) Only the Gradio buttons call `record_clinician_action`; the mock LLM repeats the route and never sets `clinician_action`. (2) `auto_acted` stays false on every override, so confidence in a paragraph cannot become an autonomous act.

Question: What prevents the LLM from approving a recommendation or taking an automatic clinical action?

**Response - November 15, 2026**

In our project, the LLM is responsible for generating a plain-language explanation of the recommendation, but it does not determine the escalation route or make clinical decisions. The Escalation Agent selects the route based on the rules defined in config.yaml, and the Gradio dashboard provides separate Approve, Modify, and Deny buttons for clinician actions.

The record_clinician_action() function records these actions in the audit log. The LLM does not call this function or select an action on behalf of the clinician.

In our Week 11 execution, all seven teaching cases had auto_acted=False. The audit records also confirmed that no EHR write-back or medication orders were performed. This separation helps keep the final decision under human control rather than allowing the generated explanation to trigger an action.

### W11.3

**Answer.** The batch rate counts how often `route==human_review` under the YAML policy on a hold-out sample. It is not a chart review, not sensitivity, and not AUROC. Clinical accuracy would need labeled clinician judgments this course does not invent.

Question: Why does the batch human-review rate not measure clinical accuracy?

**Response - November 15, 2026**

The batch human-review rate measures how often the Escalation Agent sends a patient to human_review based on the configured verification and risk rules. It does not tell us whether the model's prediction is clinically correct or whether the patient actually needs treatment.

In our Week 11 batch evaluation, Sepsis-SAGE routed 34 out of 60 patients to human review (56.7%), while CardioGuard routed 33 out of 60 (55.0%). These results show how frequently the system requests human involvement, but they do not measure sensitivity, specificity, or diagnostic accuracy.

Since we used synthetic patient records and did not conduct a real clinician chart review, we cannot determine whether each escalation was clinically appropriate. Therefore, the human-review rate should be considered a measure of system behavior rather than clinical effectiveness.

### W11.4

**Answer.** Both. The memo states there is no business associate agreement and no EHR write-back. Logging every Gradio click does not clear those blockers.

Question: Why is audit logging alone not enough to make this prototype ready for hospital deployment?

**Response - November 15, 2026**

Audit logging is important because it allows us to track the system's recommendations, escalation reasons, and clinician actions. In Week 11, we verified that the Gradio dashboard could record a Modify action while preserving the original patient information and keeping auto_acted=False.

However, having an audit log does not mean the system meets all the requirements for use in a hospital. Our prototype does not have a validated EHR integration, clinical deployment controls, or the necessary privacy and security arrangements, including a business associate agreement where required.

In addition, our current model evaluation is based on synthetic data rather than independently validated clinical outcomes. Before considering real clinical use, the system would need more extensive validation, appropriate security measures, regulatory assessment, and integration with clinical workflows.

### W11.5

**Answer.** Week 12 must show whether impute-then-verify hides missingness that the official verify-before-impute order would route to human review. That is `ablation_summary`, which still raises in Week 11.

Question: What should the Week 12 order-ablation experiment demonstrate?

**Response - November 15, 2026**

In Week 12, we will compare the official agent execution order, where Data Verification runs before Preprocessing, with a modified order where preprocessing and imputation happen before verification.

The purpose is to determine whether changing the order causes the system to miss important data-quality problems. For example, in our Week 11 test of TEACH_S_MISSING_LACTATE, the original lactate measurement was missing, so verification failed and the patient was routed to human_review. However, the model could still produce a probability of approximately 0.608 because its preprocessing pipeline handles missing values.

If imputation occurs before verification, the system might treat the filled lactate value as an actual measurement and fail to identify the missing information. The experiment should examine whether this changes the verification result and escalation route, even when the model probability remains similar.

This will help us evaluate whether the order of the agents improves the reliability of the decision-support workflow beyond the prediction model alone.


**Week 12 follow-up for this question - November 22, 2026**

Our Week 12 experiment confirmed that imputation before verification can hide missing clinical measurements. For `TEACH_S_MISSING_LACTATE`, verification changed from `False` under the official order to `True` under the swapped order. However, the patient remained routed to `human_review` in both cases because other escalation criteria still applied.

Across the 60 Sepsis-SAGE hold-out records, verification failures decreased from 3 to 0, while human-review cases decreased from 34 to 33. Therefore, the experiment demonstrated that changing the execution order can affect both verification results and escalation rates, although the missing-lactate teaching case itself did not change routes.


## Week 12 thinking questions

### W12.1

**Question:** Why does missing lactate become `verification.ok=True` under the swap while stale vitals do not?

**Response - November 22, 2026**

In the swapped pipeline, missing numeric values are filled before the Data Verification Agent checks the patient record. For example, a missing lactate measurement is replaced with 1.0, so verification no longer recognizes that the original measurement was missing.

However, the imputation function does not change the timestamps or ages of measurements. Therefore, stale vital signs and outdated visits can still be detected.

Our Week 12 results confirmed this behavior. For the missing-lactate teaching case, verification failed under the official order but passed under the swapped order. The patient still received human review in both cases because other escalation criteria were triggered.

### W12.2

**Question:** Model alone returns a probability with no route. What Layer B behavior would you lose if you shipped only the joblib?

**Response - November 22, 2026**

If we used only the trained ML model, the system would produce a risk probability without verifying whether the patient measurements were complete or recent enough. We would also lose the escalation rules that determine whether a patient needs human review.

The agentic pipeline adds data verification, escalation decisions, explanations, and audit logging. These functions help document why a case was flagged and support clinician review rather than relying only on the predicted probability.

### W12.3

**Question:** Human-review rate falling under the swap is not "better AUROC." What is it measuring?

**Response - November 22, 2026**

The human-review rate measures how often the Escalation Agent routes patients for human review. It reflects the system's verification and escalation behavior, not the predictive accuracy of the ML model.

In our Week 12 experiment, Sepsis-SAGE human review decreased from 34/60 (56.7%) under the official order to 33/60 (55.0%) under the swapped order. At the same time, verification failures decreased from 3/60 to 0/60 because imputation concealed missing measurements.

Therefore, the decrease in human review does not indicate better performance. It shows that changing the order can prevent the system from detecting important data-quality problems.

### W12.4

**Question:** Name two citations that keep this prototype off a device-submission claim.

**Response - November 22, 2026**

Cherecheș et al. (2026) discuss the gap between AI model performance and the validation needed for clinical deployment, including concerns about reliability and automation bias.

The FDA guidance on AI-enabled medical device software emphasizes lifecycle management, validation, monitoring, and appropriate change control.

Our CDSS project remains a teaching prototype because we evaluated the workflow using synthetic data and scripted cases. We have not performed prospective clinical validation, and the system is not integrated into a hospital EHR for clinical use.

### W12.5

**Question:** What does Week 13 still have to produce that Week 12 intentionally leaves as a draft?

**Response - November 22, 2026**

In Week 13, we still need to prepare the final PowerPoint presentation, organize the README for reviewing the repository, complete the notebook documentation, and rehearse our presentation. Week 12 provided the ablation results, stress tests, and figures that we can use for these deliverables.

An outstanding question was whether sufficient time remained to implement and test the Treatment Agent, particularly for detecting dual drug blockade, such as the combination of lisinopril and losartan. The Validation/QC Agent also remained incomplete; its implementation would allow an actual `qc_fail_rate` to be evaluated and reported rather than leaving it as a placeholder. These additions would make the project more complete, but required prioritization against the remaining final deliverables.
=======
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
>>>>>>> origin/main
