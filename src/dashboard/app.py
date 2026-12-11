"""Gradio human-in-the-loop dashboard.

Clinician actions: Approve | Modify | Deny.
Each action appends event=clinician_override to the audit JSONL.
auto_acted stays False. No EHR write-back. No medication order.

See docs/guides/hitl_clinician_workflow.md.
"""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd

from src.agents.graph import AgentPipeline
from src.data.week8_samples import TEACHING_SAMPLES
from src.utils.config import load_config, resolve_path
from src.utils.logging_utils import append_jsonl

CLINICIAN_ACTIONS = ("approve", "modify", "deny")

# Fields a clinician may edit under Modify. Source vitals stay immutable.
# Restrict modifications to notes and follow-up requests to preserve
# the original clinical measurements used for risk assessment.
MODIFY_ALLOWED_KEYS = (
    "risk_band_note",
    "discussion_points",
    "request_additional_labs_note",
)


def record_clinician_action(
    cfg: Dict[str, Any],
    patient_id: str,
    action: str,
    notes: str,
    last_state: dict,
    modify_diff: Optional[Dict[str, Any]] = None,
) -> str:
    """Append one clinician_override row. Never sets auto_acted True."""
    action = (action or "").strip().lower()
    if action not in CLINICIAN_ACTIONS:
        raise ValueError(f"action must be one of {CLINICIAN_ACTIONS}")
    # Require an explanation for Modify and Deny actions to preserve
    # the rationale for reviewer decisions in the audit record.
    note_text = (notes or "").strip()
    if action in ("modify", "deny") and not note_text:
        raise ValueError(f"{action} requires a clinician note")
    if action == "modify":
        diff = {k: v for k, v in dict(modify_diff or {}).items() if k in MODIFY_ALLOWED_KEYS}
        if not diff and not note_text:
            raise ValueError("modify requires a note or at least one allowed field change")
    else:
        diff = {}

    patient = dict(last_state.get("patient") or {})
    escalation = dict(last_state.get("escalation") or {})
    risk = dict(last_state.get("risk") or {})
    verification = dict(last_state.get("verification") or {})

    # Record the reviewer decision and the preceding risk assessment.
    # The prototype logs decisions without executing clinical actions,
    # placing medication orders, or writing changes to an EHR.
    record = {
        "event": "clinician_override",
        "patient_id": patient_id or patient.get("patient_id"),
        "track": last_state.get("track") or patient.get("track"),
        "source": patient.get("source"),
        "clinician_action": action,
        "notes": note_text,
        "route_before": escalation.get("route"),
        "reasons_before": list(escalation.get("reasons") or []),
        "verification_ok": verification.get("ok"),
        "tool_ok": risk.get("tool_ok"),
        "probability": risk.get("probability") if risk.get("tool_ok") else None,
        "auto_acted": False,
        "ehr_write": False,
        "order_placed": False,
    }
    if action == "modify":
        record["diff"] = diff
        # Snapshot of source clinical measurements for audit traceability.
        # Modify actions cannot change these measurements through the interface.
        record["source_vitals_immutable"] = {
            key: patient.get(key)
            for key in (
                "heart_rate", "resp_rate", "sbp", "map", "temperature",
                "wbc", "lactate", "creatinine", "platelets",
                "total_chol", "hdl",
            )
            if key in patient
        }

    path = resolve_path(cfg, "audit_log")
    append_jsonl(path, record)
    return str(path)


def run_case(cfg: Dict[str, Any], patient: Dict[str, Any]) -> Dict[str, Any]:
    """Run the Week 9 five-node path for one row. Used by Gradio and the batch script."""
    pipe = AgentPipeline(cfg)
    return pipe.run(dict(patient))


def case_needs_human(state: Dict[str, Any]) -> bool:
    route = (state.get("escalation") or {}).get("route")
    return route == "human_review"


def format_case_panel(state: Dict[str, Any]) -> str:
    """Markdown panel for the Gradio screen."""
    patient = state.get("patient") or {}
    verification = state.get("verification") or {}
    risk = state.get("risk") or {}
    escalation = state.get("escalation") or {}
    explanation = state.get("explanation") or {}
    track = state.get("track") or patient.get("track")
    probability = risk.get("probability") if risk.get("tool_ok") else None
    if track == "sepsis_sage":
        comparator = risk.get("qsofa")
        comparator_name = "qSOFA"
    else:
        comparator = risk.get("pce")
        comparator_name = "PCE"

    # Present verification status separately from the predicted risk.
    # Missing or stale data remain visible even when a model returns a score.
    missing = verification.get("missing_fields") or []
    stale = verification.get("stale_fields") or []
    chips = []
    if verification.get("ok") is False:
        chips.append("verification: FAIL")
    else:
        chips.append("verification: OK")
    if missing:
        chips.append("missing: " + ", ".join(str(x) for x in missing))
    if stale:
        chips.append("stale: " + ", ".join(str(x) for x in stale))

    lines = [
        f"### Case `{patient.get('patient_id')}`",
        f"- **Track:** `{track}`",
        f"- **Hospital / source:** `{patient.get('hospital') or patient.get('source')}`",
        f"- **Verification:** {'; '.join(chips)}",
        f"- **Model probability:** "
        + (f"{float(probability):.3f}" if probability is not None else "none (tool did not return a score)"),
        f"- **Comparator ({comparator_name}):** `{comparator}`",
        f"- **Route:** `{escalation.get('route')}`",
        f"- **Reasons:** {', '.join(escalation.get('reasons') or ['none'])}",
        f"- **auto_acted:** `{escalation.get('auto_acted')}` (must stay false)",
        "",
        "**Plain-language explanation**",
        explanation.get("plain_language") or "(none)",
        "",
        "_Support language only. No order. No EHR write._",
    ]
    return "\n".join(lines)


def sample_choices() -> List[str]:
    return [row["patient_id"] for row in TEACHING_SAMPLES]


def sample_by_id(patient_id: str) -> Dict[str, Any]:
    for row in TEACHING_SAMPLES:
        if row["patient_id"] == patient_id:
            return dict(row)
    raise KeyError(f"unknown teaching sample: {patient_id}")


def _parse_modify_fields(
    risk_band_note: str,
    discussion_points: str,
    request_additional_labs_note: str,
) -> Dict[str, str]:
    diff: Dict[str, str] = {}
    if (risk_band_note or "").strip():
        diff["risk_band_note"] = risk_band_note.strip()
    if (discussion_points or "").strip():
        diff["discussion_points"] = discussion_points.strip()
    if (request_additional_labs_note or "").strip():
        diff["request_additional_labs_note"] = request_additional_labs_note.strip()
    return diff


def launch_dashboard(
    patients: Optional[pd.DataFrame] = None,
    cfg: Optional[Dict[str, Any]] = None,
    bundles: Optional[Dict[str, Any]] = None,
    share: bool = False,
):
    """Open the Gradio HITL screen. `patients` and `bundles` are unused; teaching rows drive the demo."""
    del patients, bundles
    try:
        import gradio as gr
    except ImportError as exc:  # pragma: no cover - install path
        raise ImportError(
            "gradio is required for the Week 11 dashboard. "
            "Run: pip install 'gradio>=4.44.0'"
        ) from exc

    cfg = cfg or load_config()
    # Session holds the last AgentPipeline state so Approve/Modify/Deny share one case.
    session: Dict[str, Any] = {"state": None}

    def _load_and_run(patient_id: str) -> Tuple[str, str, str]:
        state = run_case(cfg, sample_by_id(patient_id))
        session["state"] = state
        # Highlight cases routed for human review while allowing reviewer
        # actions on other teaching cases for demonstration purposes.
        # All actions are recorded; none automatically execute clinical care.
        needs = "human_review — choose Approve, Modify, or Deny" if case_needs_human(state) else (
            f"route is `{(state.get('escalation') or {}).get('route')}` — "
            "override is still allowed; the three buttons still append to the audit log"
        )
        return format_case_panel(state), needs, ""

    def _act(
        action: str,
        notes: str,
        risk_band_note: str,
        discussion_points: str,
        request_additional_labs_note: str,
    ) -> str:
        state = session.get("state")
        if not state:
            return "Run a case first."
        patient_id = (state.get("patient") or {}).get("patient_id")
        diff = _parse_modify_fields(risk_band_note, discussion_points, request_additional_labs_note)
        try:
            path = record_clinician_action(
                cfg,
                patient_id=str(patient_id),
                action=action,
                notes=notes,
                last_state=state,
                modify_diff=diff if action == "modify" else None,
            )
        except ValueError as exc:
            return f"Not recorded: {exc}"
        return (
            f"Recorded `{action}` for `{patient_id}`.\n"
            f"event=clinician_override · auto_acted=false · ehr_write=false\n"
            f"Appended to `{path}`"
        )

    with gr.Blocks(title="SAT5141 Week 11 — HITL") as demo:
        gr.Markdown(
            "# Week 11 human review\n"
            "Recommendation and verification stay on screen. "
            "**Approve**, **Modify**, and **Deny** append `clinician_override` to the same audit log. "
            "`auto_acted` stays false. No EHR write. No order."
        )
        with gr.Row():
            patient_dd = gr.Dropdown(choices=sample_choices(), value=sample_choices()[0], label="Teaching case")
            run_btn = gr.Button("Run case", variant="primary")
        panel = gr.Markdown("Select a case and click **Run case**.")
        status = gr.Markdown("")
        notes = gr.Textbox(label="Clinician notes (required for Modify and Deny)", lines=3)
        with gr.Accordion("Modify fields (allowed keys only)", open=False):
            risk_band_note = gr.Textbox(label="risk_band_note")
            discussion_points = gr.Textbox(label="discussion_points", lines=2)
            labs_note = gr.Textbox(label="request_additional_labs_note")
        with gr.Row():
            approve_btn = gr.Button("Approve")
            modify_btn = gr.Button("Modify")
            deny_btn = gr.Button("Deny")
        result = gr.Markdown("")

        run_btn.click(_load_and_run, inputs=[patient_dd], outputs=[panel, status, result])
        approve_btn.click(
            lambda n, a, b, c: _act("approve", n, a, b, c),
            inputs=[notes, risk_band_note, discussion_points, labs_note],
            outputs=[result],
        )
        modify_btn.click(
            lambda n, a, b, c: _act("modify", n, a, b, c),
            inputs=[notes, risk_band_note, discussion_points, labs_note],
            outputs=[result],
        )
        deny_btn.click(
            lambda n, a, b, c: _act("deny", n, a, b, c),
            inputs=[notes, risk_band_note, discussion_points, labs_note],
            outputs=[result],
        )

    return demo.launch(share=share)


def count_overrides(audit_path) -> Dict[str, Any]:
    """Count Approve / Modify / Deny rows in an audit JSONL (Layer B HITL rates)."""
    from pathlib import Path

    path = Path(audit_path)
    counts = {"approve": 0, "modify": 0, "deny": 0, "n_overrides": 0, "rows": []}
    if not path.is_file():
        return counts
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            if row.get("event") != "clinician_override":
                continue
            action = row.get("clinician_action")
            if action in counts:
                counts[action] += 1
            counts["n_overrides"] += 1
            counts["rows"].append(row)
    n = counts["n_overrides"] or 1
    counts["approve_rate"] = counts["approve"] / n
    counts["modify_rate"] = counts["modify"] / n
    counts["deny_rate"] = counts["deny"] / n
    return counts


if __name__ == "__main__":
    launch_dashboard()
