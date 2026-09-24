"""Specification tests — they fail until you implement the architecture.

These are *behavioral contracts*, not a hidden solution. Read the docstring
on each test before you write production code.
"""

from __future__ import annotations

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_helper_files_from_last_week_are_present():
    for name in (
        "README_cdss_ai_agentic.md",
        "CDSS_Project_Guide.md",
        "IMPLEMENTATION_GUIDE.md",
        "START_HERE.md",
        "config/config.yaml",
    ):
        assert (ROOT / name).is_file(), name


def test_node_order_verify_before_impute():
    """H1: verification must precede preprocessing."""
    from src.agents.graph import NODE_ORDER

    assert NODE_ORDER, "Fill NODE_ORDER in src/agents/graph.py"
    assert NODE_ORDER[0] == "data_verification"
    assert NODE_ORDER[1] == "preprocessing"
    assert "escalation" in NODE_ORDER
    assert "explanation_audit" in NODE_ORDER
    assert NODE_ORDER.index("data_verification") < NODE_ORDER.index("preprocessing")


def test_clinician_actions_are_approve_modify_deny():
    from src.dashboard.app import CLINICIAN_ACTIONS

    assert tuple(CLINICIAN_ACTIONS) == ("approve", "modify", "deny")


def test_qsofa_points_three_criteria():
    """Write qsofa_points before generating 900 patients."""
    from src.data.preprocess import qsofa_points

    row = {"resp_rate": 24, "sbp": 95, "gcs_altered": 1}
    try:
        score = qsofa_points(row)
    except NotImplementedError:
        pytest.fail("Implement qsofa_points — expected 3 for RR24 / SBP95 / altered")
    assert score == 3


def test_incomplete_vignette_routes_to_human():
    """Trust-check: missing lactate/WBC + 72h labs must not look 'complete'."""
    pytest.importorskip("pandas")
    from src.agents.graph import AgentPipeline, NODE_ORDER
    from src.utils.config import load_config

    if not NODE_ORDER:
        pytest.fail("Fill NODE_ORDER and implement AgentPipeline.run")

    cfg = load_config()
    patient = {
        "patient_id": "P_INCOMPLETE",
        "track": "sepsis_sage",
        "hospital_id": "Hospital_B",
        "source": "synthetic",
        "heart_rate": 110,
        "resp_rate": 24,
        "temperature": 38.2,
        "sbp": 96,
        "wbc": None,
        "lactate": None,
        "creatinine": 1.4,
        "platelets": 180,
        "last_lab_hours_ago": 72,
        "last_vital_hours_ago": 1,
    }
    try:
        state = AgentPipeline(cfg).run(patient, orchestrator="sequential")
    except (NotImplementedError, SystemExit):
        pytest.fail("Implement AgentPipeline.run — incomplete labs must reach Escalation")
    assert state.get("verification", {}).get("ok") is False
    assert (state.get("escalation") or {}).get("route") == "human_review"
    assert (state.get("escalation") or {}).get("auto_acted") is False


def test_record_clinician_action_rejects_unknown_verbs():
    from src.dashboard.app import record_clinician_action
    from src.utils.config import load_config

    with pytest.raises(ValueError):
        record_clinician_action(load_config(), "P0001", "agree", "", {})
