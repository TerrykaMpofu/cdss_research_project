# Week 9 working session — escalation and audit

**What this week is.** SAT5141 Week 9: implement the Escalation Agent and the Explanation/Audit Agent on top of Agent v1. The meeting topic is evaluation of agentic systems: task completion, tool-call correctness, escalation agreement with policy, and hallucination.

**What this week is not.** A new model fit, a Gradio screen, or an order. `auto_acted` stays false. Diagnosis, treatment, and QC stay unwired. The dashboard is Week 11.

**MIMIC-IV.** Same credentialed 3.1 extract as Week 8, in `datasets/mimic-iv` (gitignored). Postgres is still one local database per laptop. Week 9 does not reload `chartevents`. Sample stays with empty vitals still fail verification, and escalation now sends those rows to `human_review`.

**Done when you leave.** `python scripts/week9_run.py` prints a route for every teaching row, the metrics file shows task completion 1.0 and hallucination rate 0.0 on that log, and `tests/test_week9_agents.py` passes.

```bash
cd Week_9_Student_Agentic_AI_Project
python3.9 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/week6_run.py
python scripts/week8_mimic_samples.py
python scripts/week9_run.py
python -m pytest tests/test_week9_agents.py tests/test_week8_agents.py -q
```

Windows PowerShell:

```powershell
py -3.9 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/week6_run.py
python scripts/week8_mimic_samples.py
python scripts/week9_run.py
python -m pytest tests/test_week9_agents.py tests/test_week8_agents.py -q
```

Then open `notebooks/week9_four_agents.ipynb` in VS Code and run all cells.

---

## Where Week 9 sits

```mermaid
flowchart LR
  W8[Week 8 score and verification] --> E[Escalation]
  E --> A[Explanation and audit]
  A --> M[Week 9 metrics]
  M -.-> W10[Week 10 subgroup harness]
```

![Week 9 pipeline](../figures/15_week9_pipeline.png)

| Step | Reads | Writes |
|---|---|---|
| Data Verification | raw row | `verification` |
| Preprocessing | verification | `imputed_fields`, qSOFA |
| Risk Scoring | Week 6 joblib | `probability`, `tool_ok`, PCE on the cardio track |
| Escalation | verification, risk, and treatment or QC if present | `route`, `reasons`, `auto_acted` false |
| Explanation / audit | the route already chosen | plain language, JSONL audit row |

---

## Step 1 — Keep the Week 8 prefix

**Summary.** Escalation refuses to run if `verification` or `risk` is missing. Explanation refuses to run if `escalation` is missing. The node list is `WEEK9_NODES` in `src/agents/graph.py`.

**You should see** the first three names unchanged from Week 8:

```text
data_verification → preprocessing → risk_scoring → escalation → explanation_audit
```

---

## Step 2 — Run the teaching rows

```bash
python scripts/week9_run.py
```

**You should see** routes like these. Probabilities come from the Week 6 joblib. The route codes do not.

| Patient | Route | Reasons on the reference run |
|---|---|---|
| `TEACH_S_COMPLETE` | `human_review` | ambiguous band 0.20–0.35, and qSOFA ≥ 2 |
| `TEACH_S_MISSING_LACTATE` | `human_review` | verification failed, model ≥ 0.35, qSOFA ≥ 2 |
| `TEACH_S_STALE_VITALS` | `human_review` | verification failed (vitals older than 4 hours) |
| `TEACH_C_COMPLETE` | `human_review` | PCE 0.329 ≥ 0.075, and the model cut 0.50 disagrees with that PCE call |
| `TEACH_C_STALE_VISIT` | `human_review` | visit older than 365 days, plus the same PCE reasons |
| `TEACH_S_QUIET` | `observe` | fresh complete vitals, qSOFA 0, probability under 0.20 |
| `TEACH_S_MISSING_MODEL` | `human_review` | joblib missing, so no probability is invented |

![Routes](../figures/16_week9_routes.png)

A score with `verification.ok` false still goes to a human. That is the missing-lactate case from Week 8, now with a route.

Cardio escalation uses the Pooled Cohort probability against 0.075, and the random-forest probability against 0.50. Those cuts are different scales. `comparator_disagreement` records when one is high and the other is not. The reference cardio rows are high on PCE and under 0.50 on the forest.

---

## Step 3 — The four agent metrics

`docs/results/week9_agent_metrics.json` on the seven teaching rows:

| Metric | Reference value | What it counts |
|---|---|---|
| Task completion | 1.0 | A route and an audit row exist |
| Tool-call correctness | 1.0 | Joblib returns a probability when the file is present, and a null probability when it is missing |
| Escalation policy agreement | 1.0 | `route` matches the reason list under `config.yaml` |
| Hallucination rate | 0.0 | The paragraph names the same route and does not invent a percent when the tool failed |

Policy agreement is not a chart review and it is not an AUROC. Week 10 compares these routes with the Week 6 hold-out metrics.

---

## Step 4 — Tool failure and a sentence that must not steer

**Summary.** `TEACH_S_MISSING_MODEL` points Risk Scoring at an empty directory. `tool_ok` is false, `probability` is null, the route is `human_review`, and the paragraph does not contain a percent sign.

A second check lives in `contradicts()`: prose that drops the route, or that says the system auto-acted, is marked `hallucination: true`. The mock line repeats the route. It does not choose it. Routing stays in `EscalationAgent`.

```bash
python -m pytest tests/test_week9_agents.py -q
```

**You should see** 6 passed.

---

## Step 5 — What is still later

`run_sequential` still raises. Diagnosis, treatment, and validation/QC are in `NODE_ORDER` and are not called. Escalation will honor a major interaction or a QC failure if some earlier step has already written `treatment` or `qc`. Week 9 does not build those steps. Gradio Approve / Modify / Deny is Week 11.

The audit file for a real session is `artifacts/logs/decision_audit.jsonl` (gitignored). The teaching copy with no MIMIC identifiers is `docs/results/week9_decision_log_example.json`. Human-review rows also append to `artifacts/logs/human_review_queue.jsonl`.

---

## File map

| File | Role |
|---|---|
| `src/agents/escalation.py` | YAML thresholds, qSOFA, PCE, tool failure |
| `src/agents/explanation_audit.py` | Plain language, SHAP when the tool worked, JSONL audit |
| `src/agents/graph.py` | `WEEK9_NODES` |
| `scripts/week9_run.py` | Decision log and the four rates |
| `scripts/week9_draw_figures.py` | Figures 15 and 16 |
| `notebooks/week9_four_agents.ipynb` | The Week 9 notebook |
| `tests/test_week9_agents.py` | Order, stale visit, missing tool, interaction hook |
| `docs/Week9_Workplan_Group1.md` | Checklist |

---

## Challenge questions (Suha's Answers added to the Challenge log)

Answer in `docs/results/challenge_log.md`.

**W9.1** `TEACH_S_MISSING_LACTATE` has a probability and `verification.ok` false. Why is the route `human_review` rather than `observe`?

**W9.2** The cardio model cut is 0.50 and the PCE cut is 0.075. Why are both numbers in the reason list for `TEACH_C_COMPLETE`?

**W9.3** The mock line repeats the route. What would a hallucination look like in `explanation.hallucination`, and why must the mock be forbidden from setting `escalation.route`?

**W9.4** Task completion on this log is 1.0. Why is that not evidence that the agents raised AUROC?
