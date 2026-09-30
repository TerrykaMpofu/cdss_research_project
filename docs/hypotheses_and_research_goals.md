# Hypotheses and research goals

This project is not “train a model and report AUROC.” It is a **two-track research comparison** of agentic CDS: acute sepsis-style deterioration versus chronic cardiovascular risk, plus a **policy comparison** of open-source versus enterprise agent platforms.

Write your answers in the comparison paper (`docs/paper/Comparison of Sepsis_SAGE_vs_CardioGuard_Paper.md`). Each hypothesis below names **what evidence would support or refute it**.

---

## Research goals (what “done” means scientifically)

1. **Build one architecture, two care settings.** Same observe → verify → score → escalate → record loop on Sepsis-SAGE and CardioGuard.
2. **Show that verification is a safety control**, not a preprocessing convenience.
3. **Evaluate two layers:** (A) discrimination/calibration of learners vs clinical comparators; (B) routing, refusal, and audit completeness of agents.
4. **Put a human on the loop** with Approve / Modify / Deny, and log the override.
5. **Discuss feasibility honestly:** Colab + synthetic/demo data is not SaMD; FDA 2025 draft and Cherecheș 2026 are required framing.
6. **Compare open-source agents to enterprise platforms** on cost, HIPAA/BAA, customizability, lock-in, and integration — without implementing those clouds.

---

## Primary hypotheses

### H1 — Trust-check (verify before impute)

**Statement.** If Data Verification inspects the *raw* row before imputation, incomplete or stale cases will be flagged and routed to `human_review`. If imputation runs first, Verification will under-report missingness and Escalation will under-route.

**How you test it.** Ablation: run the same incomplete vignette (null lactate/WBC, labs 72 h old) on (a) official `NODE_ORDER` and (b) a swapped order. Compare `verification.ok` and `escalation.route`.

**Falsifier.** Both orders produce identical routes and `verification.ok=True` after imputation.

### H2 — Agent layer ≠ model layer

**Statement.** Adding agents will not reliably improve hold-out AUROC versus the same learner called as a script. The agent layer *will* change **human-review rate**, **verification-fail rate**, and **audit completeness**.

**How you test it.** Layer A metrics on the same split with and without the graph. Layer B metrics from `evaluate_agents()`. Liu 2026 is the citation for “modest accuracy, real orchestration cost.”

**Falsifier.** You only report AUROC and claim agents “outperformed XGBoost.”

### H3 — Acute vs chronic escalation signatures

**Statement.** Sepsis-SAGE will escalate more often for **hours-scale staleness and physiologic extremes**. CardioGuard will escalate more often for **visit age > 365 days, missing lipids, and major drug interactions**.

**How you test it.** Same evaluation harness, stratified by `track` and `hospital_id`. Report human-review *reasons* (not only rates).

**Falsifier.** Reason codes are indistinguishable after you control for missingness.

### H4 — Comparator disagreement is clinically useful

**Statement.** Cases with large |ML − qSOFA| (sepsis) or |ML − PCE| (cardio) are enriched for human-review and for clinician **Modify** actions in a small HITL exercise.

**How you test it.** Define disagreement bands; tabulate route and (if you run teammates as “clinicians”) override type.

**Falsifier.** Disagreement is random with respect to route.

### H5 — Completeness can proxy access

**Statement.** Following Obermeyer 2019, Hospital_B’s higher missingness will look like “lower risk” to a model that treats missing as imputed-normal, unless Verification blocks trust.

**How you test it.** Subgroup AUROC and mean predicted risk by hospital *before* and *after* verify-before-impute. Discuss, do not over-claim racism in synthetic data — the point is the **mechanism**.

### H6 — Open-source vs enterprise is a deployment question, not an accuracy question

**Statement.** LangGraph + Gradio + mock/OpenAI can demonstrate the pattern on Colab. It cannot satisfy hospital BAA, EHR write-back, or change-control. Enterprise agent platforms trade customizability for compliance and lock-in.

**How you test it.** The one-page memo plus a table (cost, BAA, FHIR, lock-in, student accessibility). No cloud implementation.

---

## Secondary questions (pick at least two for the discussion)

- S1. Does a 6-hour vital window model change sepsis escalation compared with snapshot features only?
- S2. Does dual ACEI+ARB detection change CardioGuard human-review rate more than the 7.5% PCE band?
- S3. Does mock vs live LLM change *routing*? (Routing should be independent of prose.)
- S4. What is the token/latency cost of explanation on 60 cases (Liu 2026 honesty)?
- S5. If you lower `sepsis_high_risk` from 0.35 to 0.20, what happens to sensitivity vs alert burden?

---

## Success criteria (put these in the comparison paper)

| Criterion | Minimum bar |
|---|---|
| Incomplete-data vignette | Routes to `human_review`; `auto_acted=False` |
| Audit | One JSONL object per infer; override events recorded |
| Layer A | AUROC/AUPRC/Brier + comparator on the **same** hold-out |
| Layer B | human-review, verification-fail, QC-fail, pipeline-error rates for **both** tracks |
| HITL | Three actions demonstrated: Approve, Modify, Deny |
| Writing | ≥7 peer-reviewed sources; limitations + non-use statement |
| Comparison | Acute vs chronic table **and** open-source vs enterprise memo |

---

## Problem sentences (you may adapt)

**Sepsis-SAGE.** Among adult ICU-style encounters, can an agentic pipeline verify vitals and labs, estimate deterioration risk relative to qSOFA, and route incomplete or high-risk cases to a clinician with an auditable rationale?

**CardioGuard.** Among synthetic outpatient adults with hypertension and/or diabetes, can the same agent pattern estimate ASCVD-style risk against the Pooled Cohort Equations, flag major medication conflicts, and withhold auto-action when data are stale?
