# Human-in-the-loop — alerts, GUI, Approve / Modify / Deny

The Escalation Agent **never auto-acts**. When the automated graph finds a discrepancy or an alert that needs a clinical decision, it writes a queue record and the GUI waits for a person.


**Week 11 implementation.** The Gradio dashboard and
`record_clinician_action()` are implemented in
`src/dashboard/app.py`. The interface allows clinicians
to Approve, Modify, or Deny a recommendation and records
each action in the audit log.

![GUI station](../figures/08_sepsis_sage_visual_pipeline.png)
![Week 11 HITL architecture](../figures/22_week11_hitl_architecture.png)

---

## 1. What must open a human-review case

Read thresholds from `config/config.yaml` (do not copy numbers into Python).

**Shared**

- `verification.ok` is false (incomplete, stale, or missing provenance)
- `qc` flags (impossible vitals, illegal probability)
- Major drug-interaction hit
- Agent exception (pipeline error) — fail closed

**Sepsis-SAGE**

- Probability ≥ `agents.escalation.sepsis_high_risk` (config default 0.35)
- Probability inside `sepsis_ambiguous` (default 0.20–0.35)

**CardioGuard**

- Risk ≥ `cardio_high_risk` (default 7.5% 10-year band)
- Intermediate notify band (default 5%) as your group defines in YAML
- Last visit older than `max_visit_age_days`

Append one object to `artifacts/logs/human_review_queue.jsonl` with at least:

```json
{
  "event": "human_review",
  "patient_id": "P0001",
  "track": "sepsis_sage",
  "reasons": ["stale_labs", "missing_lactate"],
  "probability": 0.41,
  "auto_acted": false
}
```

---

## 2. GUI contract (Gradio recommended)

Minimum screen:

1. Patient id + track + hospital
2. Verification chips (missing / stale)
3. Risk: ML probability **and** comparator (qSOFA or PCE)
4. Suggested support category + treatment *language* (no order)
5. Why-this-alert list (`escalation.reasons`)
6. Plain-language / LLM rationale
7. Three buttons: **Approve** · **Modify** · **Deny**
8. Notes text box
9. Optional chat bound to this case

### Approve

Clinician agrees with the support recommendation. Log `clinician_action=approve`. Still **no** EHR write, **no** medication order. `auto_acted` remains false.

### Modify

Clinician edits allowed fields only, for example:

- risk band they will use at the bedside
- recommended discussion points
- request additional labs (as a **note**, not an order)

Log `clinician_action=modify` plus a `diff` of changed keys. Raw vitals from the source row stay immutable in the audit copy.

### Deny

Clinician rejects the support output (wrong context, unsafe suggestion, data not trusted). Log `clinician_action=deny` and the reason. The case stays in a “closed-denied” state for evaluation (count false alerts vs true holds).

All three append `event=clinician_override` to `artifacts/logs/decision_audit.jsonl`.

---

## 3. Automation loop (what you must wire)

```text
scheduler or "Run case" button
        │
        ▼
AgentPipeline.run(patient)
        │
        ├── route == observe / informational only
        │     → show result; no modal required
        └── route == human_review
              → queue JSONL
              → GUI modal / highlighted panel
              → wait for Approve | Modify | Deny
              → audit JSONL
```

**Challenge.** Implement a batch mode: run 60 patients, count how many opened the modal, and report the rate in Layer B. Do not click 60 times by hand.

---

## 4. What you must not do

- Do not set `auto_acted=True` “to look more agentic.”
- Do not let the LLM press Approve.
- Do not hide the comparator when it disagrees with the model.
- Do not treat Deny as deleting the audit row.

---

## 5. Challenge questions

**H-1.** A teammate is the clinician. Give them three cases: (a) missing lactate, (b) ACEI+ARB, (c) high PCE / modest ML. Which action did they choose, and did the GUI force a note on Deny/Modify?

**H-2.** If Gradio will not run in your environment, what alternative UI still satisfies the three-action contract?

**H-3.** How will you compute “override rate” without claiming clinical validity?
