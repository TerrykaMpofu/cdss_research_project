


# **Please check the README.md of this folder** 


# Comparison of Sepsis-SAGE vs CardioGuard

**One course paper.** Evaluate both tracks in the same write-up and compare agentic AI for an **acute** condition (ICU sepsis / Sepsis-3) versus a **chronic** condition (cardiovascular risk and medication safety).

> Teaching prototype — not for clinical use. Fill every heading. Draft as you build (see `STUDENT_BUILD_GUIDE.md`).

**Figures to cite:** `00` (shared lifecycle), `02`/`05`/`08` (Sepsis-SAGE), `03`/`06`/`09` (CardioGuard), `04` (data), `07` (train / test / evaluate).

---

## Title

<!-- One line. Name both populations and the comparison (acute vs chronic agentic CDS). -->

## Authors and repository

<!-- Names, roles (data / models / agents / HITL / writing), GitHub URL -->

## Abstract (150–200 words; rewrite after results)

<!-- Problem, method (verify → score → escalate → record), one Layer A number per track, one Layer B comparison finding, limitation. -->

## 1. Introduction and problem statement

This paper reports **one architecture** run on **two care settings** and asks how agentic CDS behaves when the condition is acute versus chronic.

**Sepsis-SAGE (acute).** Among adult ICU-style encounters, can an agentic pipeline verify vitals and labs, estimate deterioration risk relative to qSOFA, and route incomplete or high-risk cases to a clinician with an auditable rationale?

**CardioGuard (chronic).** Among outpatient-style adults with hypertension and/or diabetes, can the same agent pattern estimate ASCVD-style risk against the Pooled Cohort Equations, flag major medication conflicts, and withhold auto-action when data are stale?

**Comparison question.** What differs in verification, escalation reasons, and human-review burden when the same observe → verify → score → escalate → record loop is applied to hours-scale ICU data versus months-scale chronic-care data?

**Hypothesis IDs you will test:** H1, H2, H3 <!-- add H4–H6 if you claim them; see docs/hypotheses_and_research_goals.md -->

## 2. Related work

### 2.1 Agentic AI in healthcare
<!-- Collaço 2026; Kolbinger 2026; Acharya 2025 -->

### 2.2 Evaluation of agents
<!-- Kehkashan 2026; Liu 2026 -->

### 2.3 Data infrastructure
<!-- Johnson 2023; Bennett 2023; synthetic EHR 2024 -->

### 2.4 Clinical measures (both tracks)
<!-- Singer 2016 (Sepsis-3) **and** Goff 2014 (PCE) -->

### 2.5 Bias and regulation
<!-- Obermeyer 2019; FDA 2025; Cherecheș 2026 -->

**Gap sentence:** <!-- what this two-track, one-paper comparison shows that those papers do not -->

## 3. Methodology

### 3.1 Environment and tools
<!-- Figure 01. Python, Colab/VS Code, LangGraph vs sequential. -->

### 3.2 Data sources and cohort
<!-- Figure 04. Full MIMIC-IV N + inclusion; synthetic/UCI/Synthea; codes; **frequency and cost of the measure** (syllabus) for *both* tracks. -->

### 3.3 Preprocessing and verification
<!-- Verify before impute. YAML thresholds: hours-scale (sepsis) vs visit-age (cardio). -->

### 3.4 Baseline models and comparators
<!-- Figure 07. Sepsis: XGBoost vs qSOFA ≥ 2. Cardio: RF vs Goff 2014 PCE. Alternatives considered. -->

### 3.5 Agent architecture
<!-- Figures 02/03 and 05/06. Same NODE_ORDER on both tracks. Tools each agent calls. -->

### 3.6 LLM configuration
<!-- mock default; which live backend if any; why routing is not LLM-selected -->

### 3.7 Evaluation design
<!-- Layer A vs B for **each** track; then the acute-vs-chronic table; subgroups; HITL Approve/Modify/Deny; H1 ablation -->

### 3.8 Ethics / non-use
<!-- Full MIMIC-IV: DUA/CITI; do not post raw files. Synthetic/UCI/Synthea: no PHI. Not SaMD. Frequency/cost of each measure: table. -->

## 4. Findings — Sepsis-SAGE (acute)

<!-- Required: metrics vs qSOFA; subgroup; routing rates; one incomplete case; one SHAP/plain-language excerpt. -->

Insert Layer A / Layer B rows for Sepsis-SAGE from `docs/results/metrics_tables.md`.

## 5. Findings — CardioGuard (chronic)

<!-- Required: metrics vs PCE; one major interaction vignette; visit-staleness routing; SHAP/plain-language excerpt. -->

Insert Layer A / Layer B rows for CardioGuard from `docs/results/metrics_tables.md`.

## 6. Findings — acute vs chronic agentic comparison

This is the required synthesis section. Do not stop at two separate result blocks.

| Metric | Sepsis-SAGE (acute) | CardioGuard (chronic) | Interpretation |
|---|---|---|---|
| human_review_rate | | | |
| verification_fail_rate | | | |
| qc_fail_rate | | | |
| Top 3 reason codes | | | |
| Comparator disagreement rate | | | |
| HITL Approve / Modify / Deny (subset) | | | |

Ask explicitly:

1. Are reason codes different (hours-scale staleness and physiology vs 365-day visit age and drugs)?
2. Does Hospital_B missingness inflate verification failures on one track more than the other?
3. Does dual-blockade change CardioGuard more than the 7.5% PCE band?
4. Does the 6-hour vital model change Sepsis-SAGE routes (S1)?
5. What stayed **identical** (verify-before-impute, `auto_acted=False`, audit JSONL)?

**You must not claim** “agents beat XGBoost.” **You may claim** “agents verified, escalated, and recorded; learner AUROC is reported separately for each track.”


## section 6 reference:

The comparison between Sepsis-SAGE and CardioGuard evaluates how the same agentic CDSS workflow behaves in two different clinical settings: acute sepsis detection and chronic cardiovascular risk assessment. The Week 10 evaluation used synthetic hold-out data with 113 cases per track. The Week 11 human-in-the-loop (HITL) evaluation used seven scripted teaching cases to demonstrate clinician actions.


| Metric | Sepsis-SAGE (acute) | CardioGuard (chronic) | Interpretation |
|---|---|---|---|
| human_review_rate | 58.4% (66/113) | 54.9% (62/113) | Sepsis-SAGE routed more cases to human review, mainly due to acute risk thresholds and qSOFA. CardioGuard used PCE risk categories and model disagreement. |
| verification_fail_rate | 5.3% (6/113) | 8.8% (10/113) | CardioGuard had more verification failures in the synthetic hold-out. Verification failures indicate incomplete or unacceptable input data, not necessarily incorrect predictions. |
| qc_fail_rate | N/A — not evaluated | N/A — not evaluated | Validation/QC was defined in the planned architecture but was not executed in the current pipeline. |
| Top 3 reason codes | `sepsis_high_risk` (31), `sepsis_ambiguous` (30), `qsofa_at_least_2` (8) | `pce_high_risk` (57), `comparator_disagreement` (57), `pce_intermediate` (21) | Sepsis-SAGE mainly escalated based on acute predicted risk and physiological indicators, while CardioGuard focused on PCE risk and disagreement with the ML model. Reason codes can overlap. |
| Comparator disagreement rate | Not separately calculated (XGBoost vs. qSOFA) | 50.4% (57/113) | CardioGuard explicitly measured ML–PCE disagreement. The equivalent ML–qSOFA rate for Sepsis-SAGE remains to be calculated.|
| HITL Approve / Modify / Deny (subset) | 2 / 1 / 2 (n=5) | 0 / 1 / 1 (n=2) | All seven scripted clinician actions were recorded in Week 11. These demonstrate HITL functionality rather than actual clinician behavior. |


The results show different escalation patterns between acute and chronic care. Sepsis-SAGE had a higher human-review rate (58.41%) than CardioGuard (54.9%), while CardioGuard had more verification failures (8.8% versus 5.3%). Sepsis-SAGE emphasized recent vital signs, laboratory freshness, predicted risk, and qSOFA, whereas CardioGuard considered a 365-day visit window, PCE risk, and model disagreement. Hospital_B had higher lactate missingness (11.6%), which increased verification failures in the acute track, although a direct hospital-level comparison with CardioGuard was not performed. Both tracks followed verify-before-impute, kept `auto_acted=False`, and recorded decisions in JSONL audit logs. The Week 11 HITL demonstrations confirmed that clinician actions were documented without automatic clinical interventions.

The dual-blockade medication interaction check is specified in the project guides but has not yet been implemented in the Treatment Agent. Therefore, its effect on CardioGuard escalation relative to the 7.5% PCE threshold could not be evaluated.

The `qc_fail_rate` was hard-coded to 0.0 as a placeholder because the Validation/QC agent had not yet been implemented or executed through Week 11. Therefore, this value does not represent an actual QC failure rate.

Therefore, these findings support the agents' verification, escalation, and auditing capabilities, not improved predictive AUROC or clinical effectiveness.


### Week 12 - H1 Ablation and Stress Testing

Week 12 evaluated whether changing the agent execution order affects data verification and escalation. We compared the official verify-before-impute pipeline with a swapped impute-before-verify pipeline using 60 synthetic hold-out records per track.

| Metric | Sepsis-SAGE (acute) | CardioGuard (chronic) |
|---|---|---|
| Verification failures (official) | 5.0% (3/60) | 8.3% (5/60) |
| Verification failures (swapped) | 0.0% (0/60) | 8.3% (5/60) |
| Human review (official) | 56.7% (34/60) | 55.0% (33/60) |
| Human review (swapped) | 55.0% (33/60) | 55.0% (33/60) |

For Sepsis-SAGE, three verification failures were no longer detected when imputation occurred before verification. In the missing-lactate teaching case, `verification.ok` changed from `False` to `True`, although the case remained in `human_review` under both orders. CardioGuard's verification failures remained unchanged because imputation did not modify visit-freshness information.

These results support H1 by showing that premature imputation can hide missing clinical measurements. The median pipeline execution time was 65.7 ms across 126 timed runs. These findings demonstrate workflow behavior using synthetic data, not improved clinical outcomes.


## 7. Discussion

- What agents added that a baseline script did not (H2)
- Acute vs chronic escalation signatures (H3)
- Cost/latency honesty (Liu 2026)
- Missingness as access (Obermeyer 2019)
- Open-source vs enterprise (pointer to `docs/enterprise_vs_opensource_memo.md` — do not duplicate the whole memo)
- Feasibility / FDA lifecycle / validation gap

## 8. Conclusion and future work

<!-- 1 paragraph: both populations, shared method, one comparison finding, not for clinical use. Then 3 specific future items. -->

## References

<!-- AMA or APA. ≥7 peer-reviewed. Include both Singer 2016 and Goff 2014 if you report both tracks. FDA draft is extra. -->
