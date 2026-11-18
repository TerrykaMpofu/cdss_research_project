# Week 6 Work Plan — Group 1

**Course:** SAT5141, Clinical Decision Support & AI Modeling  
**Project:** Agentic AI for Clinical Decision Support  
**Group:** Suha Khalil, Sandra Igboabuchukwu, Terence Mpofu  
**Use:** Covered in the group meeting at the start of Week 6. Complete the checklist on your own before the Thursday meeting of Week 6.

This plan is more specific than the one-line Week 6 row in `SAT5141_Agentic_AI_CDS_Semester_Project.md`. That row is still the contract. This page tells you which files to touch, what “done” looks like, and which proposal revisions to land while you build.

---

## 1. Where the proposal stands

The Title and Abstract assignment is complete. Use the comments below as revisions inside the comparison paper, not as a second proposal.

| Criterion | Score | What to carry forward |
|---|---|---|
| Tentative title | 4.7 / 5 | Clear comparative, agentic-CDS focus. The title is 16 words. Shorten it to 15 words or fewer. |
| Abstract | 10 / 10 | Keep the two tasks, the two populations, the shared agent functions, and clinician oversight. |
| Identified datasets | 6 / 7 | MIMIC-IV is the right sepsis source. Name the UCI data that will shape the synthetic ASCVD cohort. |
| References | 3 / 3 | Keep the four papers. Add Singer 2016 (Sepsis-3) and Goff 2014 (PCE) when you justify the comparators. |
| **Total** | **23.7 / 25** | |

**Working title (10 words).** *Comparing Agentic Clinical Decision Support for Sepsis and ASCVD Risk.*  
Put that line in `docs/paper/Comparison of Sepsis_SAGE_vs_CardioGuard_Paper.md` under **Title**. The first sentence of the introduction still needs the two settings the shorter title no longer carries: hospitalized adults (sepsis) and primary-prevention adults (ASCVD).

**One sentence that defines the evaluation.** Paste this into §3.7 and revise it in your own words if you can defend the change:

> In this project, agentic CDS is a shared pipeline that checks completeness and freshness, calls a locked baseline model, applies a written escalation policy, and writes an audit record a clinician can approve, modify, or deny. The model’s AUROC is a separate result from the agent’s routing and audit behavior.

That sentence is what the abstract comment asked you to make explicit: what the agents are being evaluated to do beyond prediction.

---

## 2. What Week 6 is in the semester plan

From the Weeks 3–14 guide:

| | Week 6 |
|---|---|
| Core activity | Build and validate the **baseline (non-agentic)** model for each clinical measure. Compute AUROC, sensitivity, and specificity. |
| Deliverable | **Baseline model notebook + metrics table** |
| Topic for the meeting | Explainability and regulatory expectations for CDS models; a first look at SHAP; the FDA 2025 AI-enabled device software guidance (overview, not a regulatory submission). |

Week 6 produces the number later weeks compare agents against. Hypothesis H2 in `docs/hypotheses_and_research_goals.md` says the agents may not raise AUROC. They are expected to change human-review rate, verification-fail rate, and audit completeness. You cannot make that comparison until this week’s model exists and its metrics are written down.

**This week’s code stops at a trained model, a clinical comparator, and a filled Layer A table.** Agent notebooks (`03_agent_orchestration.ipynb`), the Gradio dashboard, and the enterprise memo stay on the Week 8–11 list.

---

## 3. Close the open on-ramp, then build the model

Weeks 4 and 5 asked for a confirmed dataset, a start on the annotated bibliography, a running environment, and a cohort notebook with descriptive statistics. If any of that is still open, finish it before you interpret an AUROC. If it is already done, mark it and move to §5.

| If this is still open | Finish this | File |
|---|---|---|
| Environment not recorded | Python version, laptop vs Colab, whether XGBoost imports | `notebooks/00_colab_setup.ipynb`, `docs/environment_notes.md` |
| No cohort on disk | One table of N, label prevalence, and missingness for **both** tracks | `notebooks/01_data_exploration.ipynb` |
| UCI not named | One paragraph: which UCI table shapes which synthetic ASCVD fields | Paper §3.2 and `docs/annotated_bibliography.md` is optional; the data sentence is required |
| Bibliography still a link list | Full citations for the four submitted papers, plus Singer 2016 and Goff 2014, each with one sentence on how *this* pipeline uses it | `docs/annotated_bibliography.md` |
| Roles unnamed | Who owns sepsis, who owns cardio, who owns the metrics table and §3.4 | Paper **Authors and repository** |

**Data rule for this week.** Do not wait on PhysioNet to start training.

- **Sepsis-SAGE.** Preferred source is MIMIC-IV (credentialed), mapped to `docs/canonical_schema.md`. If the DUA download is not on disk yet, train on the synthetic fallback (`data.allow_synthetic_fallback: true` in `config/config.yaml`), write that fact in `docs/environment_notes.md`, and swap in MIMIC-IV when access is real. Report N after inclusion criteria either way.
- **CardioGuard.** Training rows are synthetic outpatient adults (Synthea or the generator behind `src/data/synthetic.py`). The reason, the figure, and the moment table are below and in paper §3.2.

### Why UCI shapes CardioGuard, and why the patients are synthetic

CardioGuard needs a primary-prevention cohort the Pooled Cohort Equations can score: age, sex, race, total cholesterol, HDL, systolic pressure, treated blood pressure, diabetes, and smoking, plus a visit date, a medication list, and hospital-level missingness. This course does not have a credentialed longitudinal primary-care extract. MIMIC-IV covers hospitalized ICU patients, which is the sepsis track. A real outpatient extract would be protected health information and does not belong in the group repository. Synthea, or `src/data/synthetic.py`, is the assigned chronic-track source because it can carry those fields with no PHI and no data-use agreement.

The processed UCI Cleveland file is 303 people referred for coronary angiography. Ages 40–75 leave 286 patients. About 68% are male, and 47% already have angiographic disease (`num` > 0). The usable columns are age, sex, resting systolic pressure (`trestbps`), and serum cholesterol (`chol`). Fasting blood sugar is only a yes/no flag. Those rows cannot be the CardioGuard patients. Training on them would ask who, among people already sent for catheterization, has angiographic coronary disease. The PCE was not built for that sample or that label, and HDL, smoking, race, treated blood pressure, and A1c are missing. The file is one small cross-sectional table, not a multi-hospital outpatient record.

Cleveland is still the public anchor for the four overlapping measurements. A generator with no external anchor can print any cholesterol or blood pressure. The file supplies mean, spread, and sex mix. The 286 rows stay out of `patients_canonical.csv`. The ASCVD label is drawn for the synthetic cohort and is not copied from `num`. Using the same rows both to set the moments and as training rows would make the hold-out AUROC depend on the distribution that built the synthetic people.

![UCI Cleveland margins compared with the CardioGuard synthetic cohort](figures/10_uci_shapes_cardioguard.png)

*Figure. UCI shapes CardioGuard by margins, not by rows. Teal bars are the processed Cleveland file, ages 40–75 (n = 286). The navy outline is the seed-42 synthetic cohort (n = 800). Dashed lines are UCI means. Dotted lines are synthetic means.*

*Table. Moments from UCI Cleveland (ages 40–75) compared with the seed-42 CardioGuard synthetic cohort. The file contributes these summaries. Its rows are not the training patients.*

| Field | UCI column | Canonical column | UCI, age 40–75 (n = 286) | Synthetic reference (n = 800) | What the figure shows |
|---|---|---|---|---|---|
| Age | `age` | `age` | Mean 55.2, SD 8.0 | Mean 57.2, SD 9.9, uniform on 40–75 | Same window. Cleveland is bell-shaped. The reference draw is flat across the band. |
| Sex | `sex` (1 = male) | `sex_male` | 68% male | 45% male | Cleveland is a referral cohort. The reference draw is closer to an even primary-prevention mix. |
| Systolic BP | `trestbps` | `sbp` | Mean 132.1, SD 17.8 | Mean 130.1, SD 16.0 | The one margin the reference generator nearly matched. |
| Cholesterol | `chol` | `total_chol` | Mean 248.1, SD 52.0 | Mean 206.5, SD 37.8 | Not locked to Cleveland. The reference center is about 42 mg/dL lower. |
| Glucose | `fbs` > 120 mg/dL | not A1c | 16% | not applied | A flag, not a lab value. It does not shape `a1c`. |
| Disease label | `num` > 0 | `ascvd_event` | 47% | prevalence 0.212, from a noisy risk draw | Not copied. Different outcome, referred sample. |

The reference generator followed the age window and landed close on systolic pressure. It did not pass Cleveland’s cholesterol mean or sex mix into the draw. The next edit in `src/data/uci.py` is to pass those two moments in and still leave the 286 rows out. Full write-up: paper §3.2.

---

## 4. Files you will use, and their place in the full project

The repository is a starter. Several of the Python files below still raise `NotImplementedError`. Week 6 is when the **model** path becomes real. The agent files stay stubs.

| File | What you do with it this week | What it is for in the whole project |
|---|---|---|
| `config/config.yaml` | Read `models.sepsis` and `models.cardio`. Keep the split seed (`random_seed: 42`) and `test_size: 0.25`. Do not hard-code thresholds in a notebook. | Policy panel for both tracks through Week 14: features, primary algorithm, escalation cutoffs, freshness windows. |
| `docs/canonical_schema.md` | Every training row uses these columns, including `track`, `sepsis_flag`, and `ascvd_event`. | The contract that lets one agent pipeline run on acute and chronic rows later. |
| `docs/guides/datasets_and_mimic_iv.md` | Follow the MIMIC access steps and the UCI-as-calibration note. | Dataset provenance, DUA limits, and the frequency/cost table the paper must contain. |
| `docs/guides/data_cleaning_and_training.md` | Training order, qSOFA points, and the “AUROC must not be 1.0 on synthetic data” check. | Cleaning rules the verification agent will rely on in Week 8. |
| `docs/guides/evaluation_acute_vs_chronic.md` | Implement **Layer A** only. | Layer B (agent rates) is the Week 9–10 harness. Defining those rates now keeps the paper honest. |
| `src/data/uci.py` | `load_uci_summaries`: means or quantiles used to shape synthetic ASCVD fields. | Stops CardioGuard from being an unanchored random table. |
| `src/data/synthetic.py` and/or a Synthea export | Build the cardio cohort and, if needed, the sepsis fallback cohort. | Offline data for training now and for missingness stress tests later. |
| `src/data/mimic.py` | Map MIMIC tables onto the canonical columns when the files are local. | Full sepsis cohort. Do not commit raw MIMIC files. |
| `src/models/baseline.py` | `build_estimator` returns an unfitted logistic regression, random forest, XGBoost, or sklearn gradient-boosting fallback. | The learners the Risk Scoring Agent will call as a tool in Week 8. |
| `src/models/train.py` | `train_all` fits sepsis rows and cardio rows separately and writes `artifacts/models/<track>_primary.joblib` plus a metrics JSON. | Single training entry point for the notebook and, later, the pipeline script. |
| `src/models/pce.py` | `pce_risk` returns a probability in (0, 1) and a caveat when race is outside the Black/White derivation groups. Clip age to 40–79. | Clinical reference standard for CardioGuard. Cite Goff 2014. |
| qSOFA (in preprocessing or the notebook) | +1 if respiratory rate ≥ 22, +1 if SBP ≤ 100, +1 if altered mentation. Comparator is **qSOFA ≥ 2**. | Clinical reference standard for Sepsis-SAGE. Cite Singer 2016. |
| `src/models/shap_explain.py` | One explanation for a single hold-out row of each primary model: top features and a plain-language sentence. | Week 9 Explanation & Audit Agent. A working sketch this week is the head start. |
| `notebooks/02_model_training.ipynb` | **The Week 6 deliverable notebook.** Fit, score, and compare. Save figures next to the notebook output. | Reproducible baseline the final README and the presentation will cite. |
| `docs/results/metrics_tables.md` | Fill the **Layer A** table for both tracks. Leave Layer B blank and labeled “Week 9–10.” | The results table that moves into the paper and the slides. |
| `docs/paper/...Paper.md` §3.4 | Algorithm, alternative considered, comparator, split, and one limitation. | Methods section graders will look for under “algorithm choice and justification.” |
| `docs/figures/07_train_validate_test_evaluate.png` | Use it as the picture of train → validate → test → evaluate. Do not redraw the architecture this week. | Shared figure for the paper’s model section. |
| `docs/results/challenge_log.md` | Short written answers to the thinking questions in §7. | Evidence that you checked the result, not only that a cell ran. |

**Primary models already chosen in config.** Sepsis-SAGE primary is XGBoost (gradient-boosting fallback if XGBoost aborts; record `CDSS_SKIP_XGBOOST` in the environment notes). CardioGuard primary is random forest. Train logistic regression as well on both tracks so “an alternative was considered” is a row in the table, not only a sentence.

---

## 5. Work to finish before Thursday of Week 6

Suggested pace after the meeting that introduces this plan. Trade tasks across the three owners; write the names in the paper.

### A. Same day as the meeting — lock the writing that the grade already asked for

1. Replace the title in the paper with a title of ≤ 15 words. The working title above is acceptable.
2. Add the agentic-CDS definition sentence to §3.7.
3. Add the UCI sentence to §3.2: which dataset, which fields it shapes, and that those rows are not training rows.
4. Assign owners: sepsis baseline, cardio baseline and UCI calibration, shared metrics table and §3.4.

### B. Next working session — cohort both tracks can train on

5. Run `notebooks/00_colab_setup.ipynb` and fill `docs/environment_notes.md`.
6. Produce `datasets/processed/patients_canonical.csv` (and `vitals_timeseries.csv` only if the sepsis owner is using hourly vitals). One row schema for both tracks. `track` is `sepsis_sage` or `cardioguard`.
7. In `notebooks/01_data_exploration.ipynb`, report for each track: N, positive-label count and percent, percent missing for each model feature in `config.yaml`, and age range. Cardio inclusion for the PCE comparison is adults 40–75 (config and Goff both constrain this; document anyone you exclude).
8. Write the hand calculation for qSOFA before coding it: respiratory rate 24, SBP 95, altered mentation present → score 3. Put the three-line check in the notebook or in `challenge_log.md`.

### C. Middle of the week — baseline models

9. Implement `build_estimator` and `train_all`, or an equivalent notebook path that still writes the joblib and metrics JSON files named above.
10. Fit **separately** on `track == sepsis_sage` and `track == cardioguard`. Stratified 75/25 split, seed 42. Median-impute inside the training pipeline. Scale features for logistic regression only.
11. Hold-out metrics for each primary model and for logistic regression: AUROC, sensitivity, specificity, at a threshold you declare **before** looking at the test set. Also record AUPRC and Brier if you can compute them in the same cell; the results table already has those columns.
12. Sepsis comparator: sensitivity and specificity of qSOFA ≥ 2 on the **same** hold-out index. Cardio comparator: `pce_risk` probability on the same hold-out index, plus how you will treat race values the 2014 equations do not cover.
13. If sepsis AUROC on synthetic data is 1.00, stop and change the generator (overlap the classes, or stop building the label from the identical feature cutoffs). A perfect score is a data bug until you show it is not.

### D. The day before the Thursday meeting — the thing we will look at

14. Fill Layer A of `docs/results/metrics_tables.md`. Both tracks. Comparator column filled. N filled.
15. Draft paper §3.4 in a short page: features used, primary algorithm, alternative and why it is the comparison model rather than the primary, clinical comparator and citation, split, and the single-center or synthetic limitation.
16. Save one SHAP bar (or a listed top-5 if SHAP will not import) for one hold-out sepsis row and one hold-out cardio row. Two or three sentences of plain language each. This is the Week 6 explainability topic and the start of `shap_explain.py`.
17. Read the FDA 2025 AI-enabled device software guidance overview in `SAT5141_Literature_Analysis_AgenticAI_Project.md` (item 12). Write five sentences in the paper under §2.5 or §3.8: this prototype is a locked teaching model, thresholds live in YAML, and a Colab notebook is not a device submission.
18. In §3.7, pre-specify the five agent-level outcomes in the table below. **Do not compute them this week.** Pre-specifying them is the “slightly ahead” item and the direct response to the abstract comment.

| Agent-level outcome | Numerator / denominator | Where it will live later |
|---|---|---|
| Completeness-check accuracy | Hand-labeled incomplete vignettes the verifier flags / vignettes you labeled | Week 8 verification tests |
| Escalation rate | Cases routed to human review / cases run | `human_review_queue.jsonl`, Week 9 |
| Time-to-recommendation | Median seconds from row in to audit row out | Week 12 stress test |
| Agreement with the clinical rule | Cases where model-positive and qSOFA ≥ 2 (or PCE above your stated cut) match / hold-out N | Can be sketched from this week’s scores; report the rate with the agent route in Week 10 |
| Audit-record completeness | Audit rows that contain the required keys / cases run | `decision_audit.jsonl`, Week 9 |

19. Answer the thinking questions in §7 inside `docs/results/challenge_log.md`. A half page total is enough.

### Bring to the Thursday meeting of Week 6

- `notebooks/02_model_training.ipynb` runs from a clean kernel and prints both tracks’ metrics.
- `artifacts/models/sepsis_sage_primary.joblib` and `artifacts/models/cardioguard_primary.joblib` (or a written blocker if one track could not be fit, with the error and the next step).
- Layer A of `docs/results/metrics_tables.md` filled.
- Paper title, §3.2 UCI sentence, §3.4 draft, and the five pre-specified agent outcomes.
- `docs/environment_notes.md` filled, including synthetic-fallback vs MIMIC-IV.

---

## 6. How the three of you can split the week

| Owner | Owns | Hands to the others |
|---|---|---|
| Sepsis baseline | MIMIC or synthetic-fallback cohort, qSOFA, XGBoost (or GBM fallback), logistic regression, one SHAP row | Hold-out index, metrics dict, joblib path |
| Cardio baseline | UCI summaries, synthetic (or Synthea) cohort, random forest, logistic regression, `pce_risk`, one SHAP row | Same |
| Shared results | Canonical CSV column check, `metrics_tables.md`, paper §3.2 and §3.4, environment notes, the five outcome definitions, challenge log | One table both owners paste numbers into |

Use one shared CSV and one seed. Two privately split notebooks that cannot be lined up by `patient_id` will not support the Week 10 comparison.

---

## 7. Thinking questions

Write short answers in `docs/results/challenge_log.md`. The first four should be answerable from this week’s data. The last four are for the architecture and evaluation weeks; a preliminary answer now will keep Week 7 from restarting the design.

### Answer from this week’s work

1. **Label leakage.** If `sepsis_flag` is derived from lactate, SBP, and respiratory rate, and those same fields are model features, what part of the AUROC is the model rediscovering the labeling rule? What will you change, or what limitation sentence will you print?
2. **Operating point.** qSOFA ≥ 2 is a rule. XGBoost outputs a probability. What probability will you call “positive,” where is that number stored, and why was it chosen before you saw the test AUROC?
3. **Impute too early.** Hospital_B is specified at about 12% missingness. If you median-impute and then count missing labs, what completeness rate will you publish, and which later agent loses the ability to send that row to a human?
4. **UCI role.** The proposal named Synthea and did not name UCI. If UCI means are copied into the generator and the same UCI rows are appended as training examples, which reported metric stops being trustworthy?

### Keep in view for Weeks 7–12

5. **H2.** Which of the five agent-level outcomes can improve while hold-out AUROC stays flat? What sentence will you not write in the final paper if that is the result?
6. **PCE caveat.** For a race value outside the Black/White derivation samples, does CardioGuard treat `pce_risk`’s caveat as a reason for human review, or only as a footnote under the score?
7. **Change control.** The FDA draft guidance is about lifecycle management of AI-enabled software. Name one object in this repository that is already your change-control surface, and one hospital requirement a Colab prototype cannot meet.
8. **Acute vs chronic.** Name one freshness rule that must differ between Sepsis-SAGE and CardioGuard, and one output field (`route`, audit keys, `auto_acted`) that must stay identical so the Week 14 comparison is fair.

---

## 8. Week 6 deliverable, in one checklist

Draft answers and the rationale for each item are already in the student repository. Read the rationale before you change a number. If you retrain on MIMIC-IV, replace the reference-run metrics and keep the same definitions.

- [x] Title in the paper is ≤ 15 words and still names a comparison of sepsis and ASCVD. — `docs/paper/Comparison of Sepsis_SAGE_vs_CardioGuard_Paper.md`, Title.
- [x] §3.2 states MIMIC-IV (or documented synthetic fallback) for sepsis, and synthetic ASCVD data shaped by UCI, with UCI excluded from training rows. — same paper, §3.2.
- [x] §3.7 defines agentic CDS beyond prediction and lists the five agent-level outcomes with numerator and denominator. — same paper, §3.7.
- [x] `notebooks/02_model_training.ipynb` trains both tracks and prints AUROC, sensitivity, and specificity. Fitting code: `notebooks/week6_reference_run.py`.
- [x] Each track has a primary model, logistic regression as the recorded alternative, and a clinical comparator (qSOFA ≥ 2 or PCE) on the same hold-out split. — paper §3.4.
- [x] Layer A of `docs/results/metrics_tables.md` is filled. Layer B is explicitly deferred.
- [x] One SHAP (or top-feature) explanation exists for one row on each track. — `docs/results/shap_week6.md`.
- [x] Five sentences situate the prototype against the FDA 2025 guidance: locked model, YAML thresholds, not a device submission. — paper §3.8.
- [x] `docs/results/challenge_log.md` has answers to questions 1–4.
