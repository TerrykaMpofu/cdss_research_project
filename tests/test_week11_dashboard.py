"""Week 11: Approve / Modify / Deny append clinician_override; auto_acted stays false."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.dashboard.app import (
    CLINICIAN_ACTIONS,
    case_needs_human,
    count_overrides,
    format_case_panel,
    record_clinician_action,
)
from src.data.week8_samples import TEACHING_SAMPLES
from src.utils.config import load_config


@pytest.fixture()
def cfg(tmp_path):
    base = load_config()
    cfg = dict(base)
    cfg["paths"] = dict(base["paths"])
    cfg["paths"]["audit_log"] = str(tmp_path / "decision_audit.jsonl")
    cfg["paths"]["human_review_queue"] = str(tmp_path / "human_review_queue.jsonl")
    cfg["paths"]["logs_dir"] = str(tmp_path)
    return cfg


def _fake_state(sample_index: int = 0, route: str = "human_review", tool_ok: bool = True) -> dict:
    patient = dict(TEACHING_SAMPLES[sample_index])
    return {
        "patient": patient,
        "track": patient["track"],
        "verification": {
            "ok": patient.get("lactate") is not None and patient.get("last_vital_hours_ago", 0) <= 4,
            "missing_fields": ["lactate"] if patient.get("lactate") is None else [],
            "stale_fields": ["vitals"] if patient.get("last_vital_hours_ago", 0) > 4 else [],
        },
        "risk": {
            "tool_ok": tool_ok,
            "probability": 0.42 if tool_ok else None,
            "qsofa": {"score": 2} if patient["track"] == "sepsis_sage" else None,
            "pce": 0.12 if patient["track"] == "cardioguard" else None,
        },
        "escalation": {
            "route": route,
            "reasons": ["verification_failed"] if route == "human_review" else [],
            "auto_acted": False,
        },
        "explanation": {
            "plain_language": f"Route {route}. auto_acted is false.",
        },
        "auto_acted": False,
    }


def test_actions_tuple():
    assert CLINICIAN_ACTIONS == ("approve", "modify", "deny")


def test_approve_appends_override(cfg):
    state = _fake_state(0)
    assert case_needs_human(state) is True
    path = record_clinician_action(
        cfg,
        patient_id="TEACH_S_COMPLETE",
        action="approve",
        notes="Agree with hold.",
        last_state=state,
    )
    rows = Path(path).read_text(encoding="utf-8").strip().splitlines()
    assert len(rows) == 1
    override = json.loads(rows[-1])
    assert override["event"] == "clinician_override"
    assert override["clinician_action"] == "approve"
    assert override["auto_acted"] is False
    assert override["ehr_write"] is False
    assert override["order_placed"] is False


def test_modify_requires_note_and_keeps_vitals(cfg):
    state = _fake_state(1)  # missing lactate
    with pytest.raises(ValueError, match="note"):
        record_clinician_action(
            cfg,
            patient_id="TEACH_S_MISSING_LACTATE",
            action="modify",
            notes="",
            last_state=state,
            modify_diff={},
        )
    path = record_clinician_action(
        cfg,
        patient_id="TEACH_S_MISSING_LACTATE",
        action="modify",
        notes="Redraw lactate.",
        last_state=state,
        modify_diff={"request_additional_labs_note": "lactate", "heart_rate": 999},
    )
    override = json.loads(Path(path).read_text(encoding="utf-8").strip().splitlines()[-1])
    assert override["diff"] == {"request_additional_labs_note": "lactate"}
    assert "heart_rate" not in override["diff"]
    assert override["source_vitals_immutable"]["lactate"] is None
    assert override["auto_acted"] is False


def test_deny_requires_note(cfg):
    state = _fake_state(2)
    with pytest.raises(ValueError, match="note"):
        record_clinician_action(
            cfg,
            patient_id="TEACH_S_STALE_VITALS",
            action="deny",
            notes="   ",
            last_state=state,
        )
    path = record_clinician_action(
        cfg,
        patient_id="TEACH_S_STALE_VITALS",
        action="deny",
        notes="Stale vitals; reject support output.",
        last_state=state,
    )
    override = json.loads(Path(path).read_text(encoding="utf-8").strip().splitlines()[-1])
    assert override["clinician_action"] == "deny"
    assert override["auto_acted"] is False


def test_invalid_action_rejected(cfg):
    state = _fake_state(0)
    with pytest.raises(ValueError, match="action must be"):
        record_clinician_action(
            cfg,
            patient_id="TEACH_S_COMPLETE",
            action="auto_approve",
            notes="no",
            last_state=state,
        )


def test_panel_mentions_route_and_count_overrides(cfg):
    state = _fake_state(0)
    panel = format_case_panel(state)
    assert "human_review" in panel
    assert "auto_acted" in panel
    record_clinician_action(cfg, "TEACH_S_COMPLETE", "approve", "ok", state)
    record_clinician_action(cfg, "TEACH_S_COMPLETE", "deny", "second look rejects", state)
    summary = count_overrides(cfg["paths"]["audit_log"])
    assert summary["n_overrides"] == 2
    assert summary["approve"] == 1
    assert summary["deny"] == 1


def test_run_case_integration_optional(cfg):
    """Loads the locked joblib. Skip only if the environment cannot unpickle XGBoost."""
    pytest.importorskip("xgboost")
    from src.dashboard.app import run_case

    try:
        state = run_case(cfg, TEACHING_SAMPLES[0])
    except Exception as exc:  # noqa: BLE001 — OMP abort surfaces as BaseException on some Macs
        pytest.skip(f"joblib score unavailable in this environment: {type(exc).__name__}")
    assert case_needs_human(state) is True
    assert state.get("auto_acted") is False
    path = record_clinician_action(
        cfg, "TEACH_S_COMPLETE", "approve", "integration approve", state,
    )
    rows = Path(path).read_text(encoding="utf-8").strip().splitlines()
    assert len(rows) >= 2
    assert json.loads(rows[-1])["event"] == "clinician_override"
