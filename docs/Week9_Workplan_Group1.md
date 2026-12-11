# Week 9 Work Plan — Group 1

**Course:** SAT5141, Clinical Decision Support & AI Modeling  
**Project:** Agentic AI for Clinical Decision Support  
**Group:** Suha Khalil, Sandra Igboabuchukwu, Terence Mpofu  
**Use:** Start-of-week plan. Each person runs the four-agent path on their own laptop. MIMIC-IV **3.1** stays the sepsis extract. This repository is the reference for the notebook, the decision log, and the four agent metrics.

The semester row for Week 9 is: implement the Escalation Agent and the Explanation/Audit Agent, and build a structured decision log. Deliverable: a full four-agent pipeline notebook. Topic: task completion, tool-call correctness, escalation accuracy, and hallucination rate.

---

## 1. What Week 8 already fixed

Week 8 scores a patient and records whether the raw row was complete. Week 9 reads that state and chooses a route. It does not refit the Week 6 joblib.

| Week 8 decision | Week 9 use |
|---|---|
| Verification before the model tool | A failed verification forces `human_review` even when a probability exists |
| Missing joblib leaves `probability` null | Escalation adds `tool_failed` and does not treat the gap as 0 |
| `auto_acted` false | Still false on `human_review`, `clinician_notify`, and `observe` |
| MIMIC samples have empty vitals | Those rows now route to `human_review` because verification fails |

---

## 2. The path this week

![Week 9 pipeline](figures/15_week9_pipeline.png)

*Figure. Five boxes. Verification, preprocessing, and the Week 6 score are Week 8. Escalation applies the YAML policy. The audit row copies that route into plain language. Diagnosis, treatment, and QC stay unwired.*

```text
data_verification → preprocessing → risk_scoring → escalation → explanation_audit
```

| Node | Writes | Tool |
|---|---|---|
| Escalation | `route`, `reasons`, `auto_acted` false | `config.yaml` cuts: sepsis 0.35 and the 0.20–0.35 band, qSOFA ≥ 2, PCE 0.075, cardio model 0.50 |
| Explanation and audit | `plain_language`, `hallucination`, one JSON object | SHAP when the joblib loaded. A mock line may repeat the route. |

---

## 3. What the reference log did

![Week 9 routes](figures/16_week9_routes.png)

*Figure. Seven teaching rows. Six go to human review. `TEACH_S_QUIET` is the one `observe`. No row on this log lands on `clinician_notify`, because both cardio examples have PCE above 0.075 (0.329 and 0.140) rather than between 0.05 and 0.075.*

| Metric | Value on this log |
|---|---|
| Task completion | 1.0 |
| Tool-call correctness | 1.0 |
| Escalation policy agreement | 1.0 |
| Hallucination rate | 0.0 |

Policy agreement means the route matches the reason codes. It is not a chart review. The Week 6 AUROC numbers stay the discrimination result until Week 10.

Postgres is unchanged: database `mimiciv` on `localhost`, schema `cdss` for the synthetic CardioGuard rows, MIMIC-IV 3.1 in `mimiciv_hosp` and `mimiciv_icu` after `docs/postgres/MIMIC_IV_Postgres.md`. Do not commit the CSVs or `.env`.

---

## 4. Files

| File | This week | Later |
|---|---|---|
| `notebooks/week9_four_agents.ipynb` | Run all cells in VS Code | The pipeline notebook you submit |
| `scripts/week9_run.py` | Prints one route per sample and writes the metrics | Same function the notebook calls |
| `src/agents/escalation.py` | Policy route | Week 10 counts the routes |
| `src/agents/explanation_audit.py` | Paragraph plus JSONL | Week 11 appends Approve / Modify / Deny to the same log |
| `src/agents/graph.py` | `WEEK9_NODES` | `run_sequential` still raises for diagnosis, treatment, and QC |
| `docs/results/week9_decision_log_example.json` | Teaching-row log in git | Full log, including MIMIC sample ids of the form `MIMIC_SAMPLE_*`, stays in `artifacts/` |
| `docs/results/week9_agent_metrics.json` | The four rates | Week 10 puts them beside AUROC |
| `tests/test_week9_agents.py` | Six tests | Keep them passing if you edit the route |
| `artifacts/models/*_primary.joblib` | Produced by `python scripts/week6_run.py` | Gitignored. Rebuild on each laptop. |

---

## 5. Work to finish

### A. On your laptop

1. Create the venv and install `requirements.txt`. Windows: `py -3.9 -m venv .venv` then `.\.venv\Scripts\Activate.ps1`. macOS or Linux: `python3.9 -m venv .venv` then `source .venv/bin/activate`.
2. `python scripts/week6_run.py` so both joblibs exist.
3. Confirm `datasets/mimic-iv` is the credentialed 3.1 extract if you want the three MIMIC sample rows. Teaching rows run without it.

### B. The four agents

4. Read `WEEK9_NODES` in `src/agents/graph.py`.
5. `python scripts/week9_run.py`
6. Open `notebooks/week9_four_agents.ipynb` and run all cells.
7. `python -m pytest tests/test_week9_agents.py -q` shows 6 passed.

### C. Be able to explain the log

8. For `TEACH_S_MISSING_LACTATE`, say why a probability and a failed verification both appear, and why the route is `human_review`.
9. For `TEACH_C_COMPLETE`, say which number is the PCE cut and which number is the model cut.
10. For `TEACH_S_QUIET`, say why the route is `observe`.
11. For `TEACH_S_MISSING_MODEL`, say why the paragraph has no percent sign.
12. Point at `hallucination_rate` and say what would make it rise.

---

## 6. How the three of you split the writing

Each person still runs the notebook on their own laptop.

| Owner | Drafts | Still runs |
|---|---|---|
| Sepsis | The qSOFA and ambiguous-band sentences | `week9_run.py` |
| Cardio | The PCE 0.075 versus model 0.50 sentence, including `comparator_disagreement` | The same command |
| Shared | The four-metric paragraph and the hallucination sentence | The pytest |

---

## 7. Thinking questions

**W9.1** Why does `TEACH_S_MISSING_LACTATE` go to `human_review` when the model still returned a probability?

**W9.2** Why do `TEACH_C_COMPLETE` reasons name both PCE and a disagreement with the 0.50 model cut?

**W9.3** What would set `explanation.hallucination` true, and why must the mock sentence be forbidden from setting `escalation.route`?

**W9.4** Why is task completion 1.0 not evidence that the agents raised AUROC?

Reference answers belong in `docs/results/challenge_log.md` after you have run the notebook.

---

## 8. Checklist

### In this reference kit

- [x] `EscalationAgent.run` and `ExplanationAuditAgent.run`
- [x] `AgentPipeline.run` walks `WEEK9_NODES` and leaves `auto_acted` false
- [x] Teaching log and `docs/results/week9_agent_metrics.json`
- [x] Figures 15 and 16
- [x] Notebook `notebooks/week9_four_agents.ipynb`
- [x] Tests in `tests/test_week9_agents.py`
- [x] MIMIC-IV 3.1 files remain the local extract; git ignores them

### On your laptop

- [ ] Both Week 6 joblibs exist under `artifacts/models/`
- [ ] `python scripts/week9_run.py` printed a route for `TEACH_S_QUIET` and for `TEACH_S_MISSING_MODEL`
- [ ] The notebook ran in VS Code
- [ ] You can point to a log line where verification failed and the route is `human_review`
- [ ] You can point to the one `observe` row
- [ ] You can say what the four rates count
