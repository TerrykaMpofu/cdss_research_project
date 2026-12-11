
# Week 6 — Reference SHAP Explanations

The following SHAP examples were provided with the original seed-42 reference run in `notebooks/02_model_training.ipynb`. They document the reference models and should not be interpreted as explanations generated from the models trained in our subsequent experiments. SHAP values describe model behavior rather than clinical diagnoses. Patient-specific explanations must be regenerated when the trained models or evaluation cohort changes.

## Sepsis-SAGE — hold-out row 134, XGBoost

| Item | Value |
|---|---|
| Label `sepsis_flag` | 1 |
| Model probability | 0.781 |
| Positive call at 0.35 | Yes |
| qSOFA | 0 (rule does not fire) |
| SHAP scale | Log-odds. The explainer’s expected value on this fit was −0.959. |

Largest contributions (log-odds):

| Feature | Value on the row | SHAP |
|---|---|---|
| Lactate | 2.55 mmol/L | +0.747 |
| Mean arterial pressure | 116 mm Hg | +0.684 |
| Creatinine | 1.72 mg/dL | +0.325 |
| Heart rate | 115 / min | +0.222 |
| Age | 35 years | +0.209 |

**Plain language.** The model gave this row a high sepsis probability even though qSOFA was 0. The largest upward push was a lactate of 2.55 mmol/L. Creatinine 1.72 mg/dL and a heart rate of about 115 also pushed the score up. Mean arterial pressure of 116 mm Hg pushed the score up as well, and that direction is not a bedside story of shock. The explanation is an account of this model. A clinician still needs to see the row, because the published rule and the model disagree.

**Rationale.** Week 6’s explainability topic is a first SHAP pass, ahead of the Week 9 Explanation & Audit Agent. One row is enough to show three things the agent will later have to preserve: the probability, the comparator, and a feature list a person can argue with. A feature whose sign you cannot defend belongs in the narrative as a question, not as a smoothed clinical claim. Tree SHAP here is on the log-odds scale; do not read +0.747 as “74.7 percentage points.”

## CardioGuard — hold-out row 28, random forest

| Item | Value |
|---|---|
| Label `ascvd_event` | 0 |
| Model probability | 0.466 |
| Positive call at 0.50 | No |
| PCE 10-year risk | 0.198 (19.8%), which is above the 0.075 cut |
| SHAP scale | Probability-class contribution from the forest explainer |

Largest contributions:

| Feature | Value on the row | SHAP |
|---|---|---|
| A1c | 7.28% | +0.089 |
| HDL cholesterol | 25 mg/dL | +0.070 |
| Total cholesterol | 306 mg/dL | +0.054 |
| Diabetes | Yes | +0.035 |
| Age | 45 years | −0.030 |

Other facts on the same row, for the sentence a clinician would read: male, White equation for PCE, treated blood pressure, SBP about 125 mm Hg, nonsmoker.

**Plain language.** This 45-year-old adult has diabetes, an A1c of 7.3%, HDL of 25 mg/dL, and total cholesterol of 306 mg/dL. Those features raised the forest’s probability. Age 45 pulled it down. The probability stayed under 0.50, so the pre-specified model call is negative. The Pooled Cohort Equations put 10-year risk at 19.8%, above the 7.5% cut used to consider a statin. The synthetic label is negative. Report both numbers. They are not the same decision.

**Rationale.** Low HDL and high total cholesterol pushing risk up, and younger age pushing it down, match the direction of the PCE inputs. That is the explainability check for this track: the story should be readable next to Goff 2014. The useful finding is the disagreement (model under 0.50, PCE over 7.5%, label negative), which is what the escalation agent is for. It is not evidence that the forest should replace the equation.
