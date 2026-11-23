# Progress Report — Week 12 (Group 1 reference)

**Project.** Comparing Agentic Clinical Decision Support for Sepsis and ASCVD Risk  
**Week.** 12 — Order ablation, stress test, limitations  
**Tracks.** Sepsis-SAGE (acute ICU) and CardioGuard (chronic ASCVD)

---

## 1. Architecture this week

![Strip](../figures/31_week11_12_13_architecture_strip.png)

![Week 11 → 12](../figures/26_week11_to_week12_architecture.png)

![Order](../figures/27_week12_order_ablation.png)

---

## 2. What was built

| Deliverable | Path | Status |
|---|---|---|
| Swapped-order pipeline | `src/agents/graph.py` | Implemented and tested |
| `ablation_summary()` | `src/eval/evaluate.py` | Implemented |
| Ablation results | `docs/results/week12_ablation.json` and `.md` | Generated |
| Figures 26-31 | `docs/figures/` | Generated and reviewed |
| Automated tests | `tests/test_week12_ablation.py` | 5 passed |
| Week 10 regression tests | `tests/test_week10_evaluation.py` | 3 passed |
| Results notebook | `notebooks/week12_ablation.ipynb` | Executed successfully |

The Week 12 implementation used the existing locked Week 6 models without retraining.

---

## 3. Key finding (H1)

On `TEACH_S_MISSING_LACTATE`, official order keeps `verification.ok=false` and routes to `human_review`. Impute-then-verify fills lactate and can flip verification to true. That is the trust gap the course measures. Stale vitals/visits still fail under both orders because age fields are not rewritten.


**Suha's Findings**

Week 12 compared the official verification-before-imputation pipeline with a swapped imputation-before-verification pipeline using 60 synthetic hold-out records per track.

| Track | Official verification failures | Swapped verification failures | Official human review | Swapped human review |
|---|---|---|---|---|
| Sepsis-SAGE | 3/60 (5.0%) | 0/60 (0.0%) | 34/60 (56.7%) | 33/60 (55.0%) |
| CardioGuard | 5/60 (8.3%) | 5/60 (8.3%) | 33/60 (55.0%) | 33/60 (55.0%) |

For Sepsis-SAGE, three verification failures detected in the official pipeline were no longer detected after imputation was performed first. In the `TEACH_S_MISSING_LACTATE` case, `verification.ok` changed from `False` to `True`, but the patient remained routed to `human_review` under both orders because other escalation criteria still applied.

CardioGuard's verification-failure rate remained unchanged because imputation did not modify the visit-freshness information.

These findings support H1 by showing that verifying raw data before imputation preserves important information about missing measurements.

![Week 12 verification results](../figures/28_week12_stress_verification.png)


---

## 4. Limitations (pointer)

Teaching prototype. No BAA. No EHR write-back. Not multi-site prospective validation. Cite Cherecheș (2026) and FDA AI/SaMD lifecycle draft. Full paragraph in the working session / paper section.

**Suha's addition** 

Our implementation remains a teaching prototype evaluated using synthetic data and scripted cases. We have not conducted prospective clinical validation, and the system does not have an operational hospital EHR integration or business associate agreement for clinical deployment. These limitations should be considered alongside the clinical validation concerns discussed by Cherecheș (2026) and the FDA's AI-enabled medical device lifecycle guidance.

The Treatment and Validation/QC Agents remain unimplemented. Therefore, dual-drug-blockade detection has not been demonstrated, and an actual `qc_fail_rate` has not been measured.

---

## 5. Hand-off to Week 13

![Week 12 → 13](../figures/30_week12_to_week13.png)

Week 13 drafts the PowerPoint, README, and rehearsal from these files. Do not invent new AUROCs.

**Suha's Addition**

I guess we also need to determine whether there will be enough time to implement and test the Treatment Agent for dual drug blockade and the Validation/QC Agent for measuring `qc_fail_rate`. These features remain outstanding and may need to be prioritized against the final submission requirements.
---

## 6. Machine notes (Suha's)

| Item | Value |
|---|---|
| OS | Windows 11 VM |
| Development environment | VS Code, PowerShell |
| Python | 3.9.13 (`.venv`) |
| Git branch | `suha-cdss-work` |
| Week 12 JSON generated | Yes |
| Hold-out size | 60 per track |
| Median time-to-recommendation | 0.0657 seconds |
| Timed runs | 126 |
| Automated tests | 8 passed (5 Week 12, 3 Week 10) |
| Automatic clinical actions | None |
| EHR write-back | None |
| PostgreSQL | Previously configured locally; not required for this synthetic Week 12 evaluation |