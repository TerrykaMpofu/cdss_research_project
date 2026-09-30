# Configure, train, and test agents — acute vs chronic

**Figures:** `02_sepsis_sage_sequence.png`, `03_cardioguard_sequence.png`, `05_sepsis_sage_agents.png`, `06_cardioguard_agents.png`.

The **same four-role pattern** is the assignment. Differences are policy, features, and extra tools — not a second architecture.

---

## 1. Shared graph

```text
START → data_verification → preprocessing → risk_scoring → diagnosis
      → treatment → validation_qc → escalation → explanation_audit → END
```

Implement `NODE_ORDER` in `src/agents/graph.py`. Sequential first.

---

## 2. Track-specific configuration (YAML, not if/else sprawl)

| Policy | Sepsis-SAGE | CardioGuard |
|---|---|---|
| Required labs | WBC, lactate, creatinine, platelets | total_chol, hdl |
| Freshness | labs 24 h / vitals 4 h | visit 365 d |
| Comparator | qSOFA ≥ 2 | PCE 10-year |
| High-risk | P ≥ 0.35 | ≥ 7.5% |
| Extra tool | 6-hour vitals (optional) | drug-interaction table |

**Challenge.** Can you add a new required lab by editing YAML only?

---

## 3. How to “train” agents

Agents are not gradient-trained. You **configure** them (YAML), **unit-test** each `run()`, then **integration-test** the graph.

Suggested vignettes (put in `tests/`):

| Vignette | Expected route |
|---|---|
| Complete low-risk sepsis | informational / observe (your defined name) |
| Null lactate + 72 h labs | `human_review` |
| qSOFA 3 + high P | `human_review` |
| lisinopril + losartan | `human_review` (major) |
| Cardio visit 400 days ago | `human_review` |
| HR 9 or lactate 80 | `human_review` via QC |

---

## 4. Acute vs chronic comparison table (fill in Week 12)

| Metric | Sepsis-SAGE | CardioGuard | Interpretation |
|---|---|---|---|
| human_review_rate | | | |
| verification_fail_rate | | | |
| qc_fail_rate | | | |
| Top 3 reason codes | | | |
| Comparator disagreement rate | | | |

Paste the filled table into the comparison paper’s discussion (`docs/paper/Comparison of Sepsis_SAGE_vs_CardioGuard_Paper.md`, section 6).
