#!/usr/bin/env python
"""Week 11: run teaching cases, record scripted clinician overrides, write HITL rates.

    python scripts/week11_run.py

Does not open Gradio. Use `python -m src.dashboard.app` for the screen.
Batch mode answers the HITL guide challenge: count how many rows open human review
without clicking sixty times.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.agents.graph import WEEK9_NODES, AgentPipeline
from src.dashboard.app import case_needs_human, count_overrides, record_clinician_action, run_case
from src.data.week8_samples import TEACHING_SAMPLES
from src.eval.evaluate import cohort, holdout_frame
from src.utils.config import load_config, resolve_path

# Scripted demo actions for the seven teaching rows (including quiet observe).
# Modify and Deny always carry a note. Approve may be empty.
SCRIPT_ACTIONS = {
    "TEACH_S_COMPLETE": ("approve", "Agree with human review hold; continue bedside assessment."),
    "TEACH_S_MISSING_LACTATE": (
        "modify",
        "Hold for lactate redraw before any pathway language.",
        {"request_additional_labs_note": "Redraw lactate; do not treat imputed score as complete."},
    ),
    "TEACH_S_STALE_VITALS": ("deny", "Vitals older than 4 hours; support output not trusted for this pass."),
    "TEACH_C_COMPLETE": (
        "modify",
        "PCE high and model below 0.50; discuss statin shared decision, no order.",
        {"risk_band_note": "PCE-led intermediate/high discussion", "discussion_points": "Compare PCE 0.329 with model."},
    ),
    "TEACH_C_STALE_VISIT": ("deny", "Visit older than 365 days; refresh lipids and BP before using the score."),
    "TEACH_S_QUIET": ("approve", "Observe route accepted; no escalation."),
}


def _public(state: dict, override: dict | None) -> dict:
    patient = state["patient"]
    escalation = state.get("escalation") or {}
    return {
        "patient_id": patient.get("patient_id"),
        "track": state.get("track"),
        "nodes": list(WEEK9_NODES),
        "verification_ok": (state.get("verification") or {}).get("ok"),
        "route": escalation.get("route"),
        "reasons": escalation.get("reasons"),
        "auto_acted": escalation.get("auto_acted"),
        "needs_human": case_needs_human(state),
        "override": override,
    }


def _scripted_override(cfg, state: dict) -> dict | None:
    patient_id = (state.get("patient") or {}).get("patient_id")
    if patient_id == "TEACH_S_MISSING_MODEL":
        path = record_clinician_action(
            cfg,
            patient_id=patient_id,
            action="deny",
            notes="Missing joblib; no invented percent; deny support output.",
            last_state=state,
        )
        return {"clinician_action": "deny", "path": path}
    plan = SCRIPT_ACTIONS.get(patient_id)
    if not plan:
        return None
    action, notes = plan[0], plan[1]
    diff = plan[2] if len(plan) > 2 else None
    path = record_clinician_action(
        cfg,
        patient_id=patient_id,
        action=action,
        notes=notes,
        last_state=state,
        modify_diff=diff,
    )
    return {"clinician_action": action, "path": path, "diff": diff}


def batch_holdout_human_rate(cfg, limit: int = 60) -> dict:
    """Run up to `limit` hold-out rows per track; count human_review without Gradio clicks."""
    patients = cohort(cfg)
    out = {}
    for track, target in (("sepsis_sage", "sepsis_flag"), ("cardioguard", "ascvd_event")):
        frame = holdout_frame(patients, track, target, cfg).head(limit)
        pipe = AgentPipeline(cfg)
        n = 0
        human = 0
        for _, row in frame.iterrows():
            state = pipe.run(row.to_dict(), fast_audit=True)
            n += 1
            if case_needs_human(state):
                human += 1
        out[track] = {
            "n": n,
            "human_review_opened": human,
            "human_review_rate": human / n if n else None,
            "note": "Batch modal rate from route==human_review. No clinician clicks in this count.",
        }
    return out


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    cfg = load_config()
    # Dedicated Week 11 audit path so teaching overrides do not mix with Week 9/10 eval logs.
    cfg = dict(cfg)
    cfg["paths"] = dict(cfg["paths"])
    cfg["paths"]["audit_log"] = "artifacts/logs/week11_decision_audit.jsonl"
    cfg["paths"]["human_review_queue"] = "artifacts/logs/week11_human_review_queue.jsonl"
    for key in ("audit_log", "human_review_queue"):
        path = resolve_path(cfg, key)
        if path.is_file():
            path.unlink()

    rows = list(TEACHING_SAMPLES)
    broken = dict(cfg)
    broken["paths"] = dict(cfg["paths"])
    broken["paths"]["models_dir"] = str(root / "artifacts" / "models_missing_on_purpose")
    missing = dict(TEACHING_SAMPLES[0])
    missing["patient_id"] = "TEACH_S_MISSING_MODEL"

    public = []
    jobs = [(cfg, row) for row in rows]
    jobs.append((broken, missing))
    for run_cfg, patient in jobs:
        state = run_case(run_cfg, patient)
        override = _scripted_override(run_cfg, state)
        public.append(_public(state, override))

    batch = batch_holdout_human_rate(cfg, limit=60)
    overrides = count_overrides(resolve_path(cfg, "audit_log"))
    report = {
        "n_teaching": len(public),
        "teaching_cases": public,
        "hitl_overrides": {
            "n_overrides": overrides["n_overrides"],
            "approve": overrides["approve"],
            "modify": overrides["modify"],
            "deny": overrides["deny"],
            "approve_rate": overrides.get("approve_rate"),
            "modify_rate": overrides.get("modify_rate"),
            "deny_rate": overrides.get("deny_rate"),
        },
        "batch_human_review": batch,
        "safety": {
            "auto_acted_always_false": all(row["auto_acted"] is False for row in public),
            "ehr_write": False,
            "order_placed": False,
            "llm_cannot_press_approve": True,
        },
        "note": (
            "HITL rates are counts of clinician_override rows on the teaching script, "
            "not a chart review. Batch rates are route==human_review on a 60-row hold-out cap."
        ),
    }

    out_json = root / "docs" / "results" / "week11_hitl.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(report, indent=2, default=str) + "\n", encoding="utf-8")

    example = root / "docs" / "results" / "week11_override_example.json"
    example.write_text(
        json.dumps(
            {
                "teaching_cases": public,
                "sample_override_rows": overrides.get("rows") or [],
            },
            indent=2,
            default=str,
        )
        + "\n",
        encoding="utf-8",
    )

    print(f"wrote {out_json}")
    print(
        f"overrides approve={overrides['approve']} modify={overrides['modify']} "
        f"deny={overrides['deny']} n={overrides['n_overrides']}"
    )
    for track, block in batch.items():
        print(
            f"{track} batch human_review {block['human_review_opened']}/{block['n']} "
            f"= {block['human_review_rate']:.3f}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
