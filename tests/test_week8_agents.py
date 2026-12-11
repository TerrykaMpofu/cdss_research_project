"""Week 8: verification runs first, the model tool is called, nothing auto-acts."""

from src.agents.graph import WEEK8_NODES, AgentPipeline
from src.data.week8_samples import TEACHING_SAMPLES
from src.utils.config import load_config


def test_missing_lactate_is_recorded_before_the_model_tool():
    cfg = load_config()
    patient = next(row for row in TEACHING_SAMPLES if row["patient_id"] == "TEACH_S_MISSING_LACTATE")
    state = AgentPipeline(cfg).run(patient)
    assert state["verification"]["ok"] is False
    assert "lactate" in state["verification"]["missing"]
    assert "lactate" in state["preprocessing"]["imputed_fields"]
    assert state["verification"]["imputed"] is False
    assert state["auto_acted"] is False
    assert state["escalation"]["route"] == "human_review"
    assert "verification_failed" in state["escalation"]["reasons"]


def test_stale_vitals_fail_verification():
    cfg = load_config()
    patient = next(row for row in TEACHING_SAMPLES if row["patient_id"] == "TEACH_S_STALE_VITALS")
    state = AgentPipeline(cfg).run(patient)
    assert "vitals" in state["verification"]["stale"]
    assert state["verification"]["ok"] is False


def test_week8_prefix_still_runs_before_the_route():
    assert WEEK8_NODES == ["data_verification", "preprocessing", "risk_scoring"]
    cfg = load_config()
    state = AgentPipeline(cfg).run(TEACHING_SAMPLES[0])
    assert state["risk"]["tool"] == "joblib.load"
    assert state["week9_nodes"][:3] == WEEK8_NODES


def test_missing_model_is_a_tool_failure_not_a_made_up_score(tmp_path):
    cfg = load_config()
    cfg = dict(cfg)
    cfg["paths"] = dict(cfg["paths"])
    cfg["paths"]["models_dir"] = str(tmp_path)
    state = AgentPipeline(cfg).run(TEACHING_SAMPLES[0])
    assert state["risk"]["tool_ok"] is False
    assert state["risk"]["probability"] is None
<<<<<<< HEAD
    assert state["auto_acted"] is False
=======
    assert state["auto_acted"] is False
>>>>>>> origin/main
