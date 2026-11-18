"""Week 10: the agent probability matches the locked model, and the route does not."""

from src.eval.evaluate import cohort, missing_lactate_by_hospital
from src.utils.config import load_config


def test_hospital_b_hides_more_lactate_than_hospital_a():
    rates = missing_lactate_by_hospital(cohort(load_config()))
    assert rates["Hospital_B"]["lactate_missing_rate"] > rates["Hospital_A"]["lactate_missing_rate"]


def test_agent_probability_matches_the_locked_model_on_one_holdout_row():
    from src.agents.graph import AgentPipeline
    from src.eval.evaluate import _direct_probabilities, _patient_dict, holdout_frame

    cfg = load_config()
    patients = cohort(cfg)
    frame = holdout_frame(patients, "sepsis_sage", "sepsis_flag", cfg).head(1)
    direct = _direct_probabilities(cfg, "sepsis_sage", frame)
    state = AgentPipeline(cfg).run(_patient_dict(frame.iloc[0]), fast_audit=True)
    assert state["auto_acted"] is False
    assert abs(state["risk"]["probability"] - float(direct[0])) < 1e-8


def test_order_ablation_stays_week_12():
    import pytest
    from src.eval.evaluate import ablation_summary

    with pytest.raises(NotImplementedError):
        ablation_summary(load_config())
