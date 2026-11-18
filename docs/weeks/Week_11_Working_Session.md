# Week 11 working session — human review and the enterprise memo

**What this week is.** SAT5141 Week 11: put a clinician in front of the Week 10 decision record. Build the Gradio screen with **Approve**, **Modify**, and **Deny**. Each action appends `event=clinician_override` to the same audit log. Write the one-page enterprise memo. Deliverable context: Progress Report 2.

**What this week is not.** A refit of the Week 6 model. An order ablation (`ablation_summary` still raises). A cloud agent on Copilot Studio, Bedrock, Vertex, or OpenAI. `auto_acted` stays false. Diagnosis, treatment, and validation/QC stay unwired.

**Data.** Teaching samples drive the Gradio demo. The batch human-review rate uses the same seed-42 synthetic hold-out as Week 10 (capped at 60 rows per track so you do not click sixty times). MIMIC-IV 3.1 remains the credentialed extract in `datasets/mimic-iv` and the local Postgres load from Week 7. Week 11 does not reload `chartevents`.

![Architecture strip Week 10 → 11 → 12](../figures/25_week10_11_12_architecture_strip.png)

*Read left to right. Week 10 measured the score and the route. Week 11 adds the human action. Week 12 will break verify-before-impute on purpose.*

---

## From Week 10

Week 10 left a table a person can sit in front of: Layer A gap 0, Layer B routes with denominators, subgroup slices. No button yet wrote Approve / Modify / Deny onto the audit log.

![Week 10 to Week 11 architecture](../figures/21_week10_to_week11_architecture.png)

*Figure. Same audit JSONL. Gradio and the memo are new. The joblib is not.*

The shorter handoff figure from Week 10 remains available as `docs/figures/20_week10_to_week11.png`.

---

## Step 1 — Confirm the Week 10 record still exists

**Summary.** You do not recompute Week 10 unless your own repo is missing the JSON. The reference kit already has `docs/results/week10_evaluation.json`.

```bash
python scripts/week10_evaluate.py   # optional refresh
python -m pytest tests/test_week10_evaluation.py -q
```

**You should see** Layer A gap 0 and human-review rates with denominator 113.

---

## Step 2 — Read the HITL contract

**Summary.** `docs/guides/hitl_clinician_workflow.md` is the screen contract. Three buttons. Notes required on Modify and Deny. Source vitals immutable. LLM must not press Approve.

![HITL architecture](../figures/22_week11_hitl_architecture.png)

*Figure. Run case → screen → clinician → `clinician_override` on the audit log.*

---

## Step 3 — Implement `record_clinician_action`

**File.** `src/dashboard/app.py`

**Behavior.**

- `action` ∈ {`approve`, `modify`, `deny`}
- Append `event=clinician_override` via `append_jsonl`
- `auto_acted=false`, `ehr_write=false`, `order_placed=false`
- Modify may store only `risk_band_note`, `discussion_points`, `request_additional_labs_note`
- Modify and Deny raise if the note is empty

The reference file is complete. Copy it into your own repo if you are stuck.

---

## Step 4 — Build the Gradio screen

**Summary.** `launch_dashboard()` opens Blocks with a teaching-case dropdown, **Run case**, the markdown panel, notes, Modify fields, and the three buttons.

```bash
python -m src.dashboard.app
```

Or from Python:

```python
from src.dashboard.app import launch_dashboard
launch_dashboard()
```

**You should see** the local Gradio URL. Run `TEACH_S_MISSING_LACTATE`. Verification fails, a probability may still appear, route is `human_review`. Deny or Modify with a note. Open `artifacts/logs/decision_audit.jsonl` (or the Week 11 path if you redirected it) and find `clinician_override`.

---

## Step 5 — Batch mode without sixty clicks

**Summary.** `scripts/week11_run.py` runs the teaching scripted overrides and counts `route==human_review` on up to 60 hold-out rows per track.

```bash
python scripts/week11_run.py
python scripts/week11_draw_figures.py
```

**You should see** `docs/results/week11_hitl.json` and figures 21–25. Figure 23 is the override bar chart.

![Override counts](../figures/23_week11_override_counts.png)

---

## Step 6 — Tests

```bash
python -m pytest tests/test_week11_dashboard.py tests/test_week9_agents.py tests/test_week10_evaluation.py -q
```

**You should see** the Week 11 tests pass: approve appends, modify strips illegal keys and keeps immutable vitals, deny requires a note, invalid actions raise.

---

## Step 7 — Enterprise memo

**File.** `docs/enterprise_vs_opensource_memo.md`

Rewrite or adopt the reference one-pager. Axes: cost, HIPAA/BAA, customizability, vendor lock-in, path to another application. State clearly: no BAA, no EHR write-back, clouds compared on paper only.

---

## Step 8 — Progress Report 2 and notebook

Open `notebooks/week11_hitl.ipynb`. Read the saved JSON. Do not refit. Fill `docs/weeks/Week_11_Progress_Report_2.md` with your group’s machine notes and the memo pointer.

---

## What Week 12 receives

![Week 11 to Week 12](../figures/24_week11_to_week12.png)

*Figure. Week 12 fills `ablation_summary`, runs official order versus impute-then-verify, and stresses the incomplete Week 8 vignettes. It does not add Gradio features.*

---

## Challenge questions ( Suha's Answers added to the Challenge log)

**W11.1** Why must Modify and Deny require a note while Approve may be empty in the reference script?

**W11.2** A teammate wants the LLM to click Approve when the paragraph looks confident. Which two safety rules stop that?

**W11.3** Week 10 human-review was ~0.62 on 113 sepsis rows. The Week 11 batch rate on 60 rows is a sample of the same policy. Why is that rate not “clinical accuracy”?

**W11.4** Name the deployment blocker that remains even if every Gradio click is logged: BAA, EHR write-back, or both?

**W11.5** What does Week 12 still have to prove that Week 11 cannot prove?
