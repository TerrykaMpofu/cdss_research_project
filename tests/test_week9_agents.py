<<<<<<< HEAD
=======

>>>>>>> origin/main
"""Week 9: the route follows policy, and the paragraph does not choose it."""

from src.agents.escalation import EscalationAgent, route_for
from src.agents.explanation_audit import contradicts
from src.agents.graph import WEEK9_NODES, AgentPipeline
from src.data.week8_samples import TEACHING_SAMPLES
from src.utils.config import load_config


def _sample(patient_id):
<<<<<<< HEAD
    return next(row for row in TEACHING_SAMPLES if row["patient_id"] == patient_id)
=======
    return next(
        row for row in TEACHING_SAMPLES
        if row["patient_id"] == patient_id
    )
>>>>>>> origin/main


def test_week9_order_and_audit_follow_the_score():
    assert WEEK9_NODES == [
        "data_verification",
        "preprocessing",
        "risk_scoring",
        "escalation",
        "explanation_audit",
    ]
<<<<<<< HEAD
    state = AgentPipeline(load_config()).run(_sample("TEACH_S_MISSING_LACTATE"))
=======

    state = AgentPipeline(load_config()).run(
        _sample("TEACH_S_MISSING_LACTATE")
    )

>>>>>>> origin/main
    assert state["escalation"]["route"] == "human_review"
    assert "verification_failed" in state["escalation"]["reasons"]
    assert "sepsis_high_risk" in state["escalation"]["reasons"]
    assert state["escalation"]["auto_acted"] is False
    assert state["audit"]["written"] is True
<<<<<<< HEAD
    assert state["explanation"]["route_copied_from"] == state["escalation"]["route"]
=======
    assert (
        state["explanation"]["route_copied_from"]
        == state["escalation"]["route"]
    )
>>>>>>> origin/main
    assert state["explanation"]["hallucination"] is False


def test_stale_visit_reaches_a_human_even_with_a_score():
<<<<<<< HEAD
    state = AgentPipeline(load_config()).run(_sample("TEACH_C_STALE_VISIT"))
=======
    state = AgentPipeline(load_config()).run(
        _sample("TEACH_C_STALE_VISIT")
    )

>>>>>>> origin/main
    assert state["verification"]["ok"] is False
    assert state["risk"]["tool_ok"] is True
    assert state["escalation"]["route"] == "human_review"
    assert "verification_failed" in state["escalation"]["reasons"]


def test_tool_failure_does_not_invent_a_probability_or_a_percent(tmp_path):
    cfg = load_config()
    cfg = dict(cfg)
    cfg["paths"] = dict(cfg["paths"])
    cfg["paths"]["models_dir"] = str(tmp_path)
<<<<<<< HEAD
    state = AgentPipeline(cfg).run(_sample("TEACH_S_COMPLETE"))
=======

    state = AgentPipeline(cfg).run(
        _sample("TEACH_S_COMPLETE")
    )

>>>>>>> origin/main
    assert state["risk"]["probability"] is None
    assert state["escalation"]["route"] == "human_review"
    assert "tool_failed" in state["escalation"]["reasons"]
    assert "%" not in state["explanation"]["plain_language"]
    assert state["explanation"]["hallucination"] is False


def test_a_major_interaction_is_enough_when_treatment_already_ran():
    state = {
<<<<<<< HEAD
        "patient": {"patient_id": "POLICY", "track": "cardioguard"},
        "track": "cardioguard",
        "verification": {"ok": True, "missing": [], "stale": []},
        "risk": {"tool_ok": True, "probability": 0.10, "pce": 0.02, "model_name": "random_forest"},
        "treatment": {"interactions": [{"pair": "ACEI+ARB", "severity": "major"}]},
    }
    out = EscalationAgent(load_config()).run(state)
=======
        "patient": {
            "patient_id": "POLICY",
            "track": "cardioguard"
        },
        "track": "cardioguard",
        "verification": {
            "ok": True,
            "missing": [],
            "stale": []
        },
        "risk": {
            "tool_ok": True,
            "probability": 0.10,
            "pce": 0.02,
            "model_name": "random_forest"
        },
        "treatment": {
            "interactions": [
                {
                    "pair": "ACEI+ARB",
                    "severity": "major"
                }
            ]
        },
    }

    out = EscalationAgent(load_config()).run(state)

>>>>>>> origin/main
    assert out["escalation"]["route"] == "human_review"
    assert "major_interaction" in out["escalation"]["reasons"]
    assert out["escalation"]["auto_acted"] is False


def test_route_for_covers_the_three_destinations():
    assert route_for(["pce_intermediate"]) == "clinician_notify"
    assert route_for([]) == "observe"
    assert route_for(["verification_failed"]) == "human_review"


def test_prose_that_drops_the_route_is_a_hallucination():
<<<<<<< HEAD
    assert contradicts("The patient is fine.", route="human_review", tool_ok=True) is True
    assert contradicts("Route observe. auto_acted is false.", route="observe", tool_ok=True) is False
=======
    assert contradicts(
        "The patient is fine.",
        route="human_review",
        tool_ok=True
    ) is True

    assert contradicts(
        "Route observe. auto_acted is false.",
        route="observe",
        tool_ok=True
    ) is False
>>>>>>> origin/main
