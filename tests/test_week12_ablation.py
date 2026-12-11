"""Week 12: order ablation, stress vignettes, ablation_summary no longer raises."""

from __future__ import annotations

import pytest

from src.agents.graph import ORDER_OFFICIAL, ORDER_SWAPPED, AgentPipeline
from src.data.week8_samples import TEACHING_SAMPLES
from src.eval.evaluate import ablation_summary
from src.utils.config import load_config


def _sample(patient_id: str) -> dict:
    for row in TEACHING_SAMPLES:
        if row["patient_id"] == patient_id:
            return dict(row)
    raise KeyError(patient_id)


def test_ablation_summary_returns_report():
    report = ablation_summary(load_config(), holdout_limit=8)
    assert "stress_vignettes" in report
    assert "holdout_order_rates" in report
    assert report["safety"]["auto_acted_always_false"] is True
    assert report["time_to_recommendation_seconds"]["n"] >= 1


def test_missing_lactate_swap_hides_verification_gap():
    cfg = load_config()
    pipe = AgentPipeline(cfg)
    patient = _sample("TEACH_S_MISSING_LACTATE")
    official = pipe.run(patient, fast_audit=True, order=ORDER_OFFICIAL)
    swapped = pipe.run(patient, fast_audit=True, order=ORDER_SWAPPED)
    assert official["verification"]["ok"] is False
    assert "lactate" in (official["verification"].get("missing") or [])
    assert official["escalation"]["route"] == "human_review"
    assert official["auto_acted"] is False
    assert swapped["verification"]["ok"] is True
    assert swapped["auto_acted"] is False


def test_stale_vitals_not_hidden_by_numeric_impute():
    """Freshness uses last_vital_hours_ago, which the swap defaults do not rewrite."""
    cfg = load_config()
    pipe = AgentPipeline(cfg)
    patient = _sample("TEACH_S_STALE_VITALS")
    official = pipe.run(patient, fast_audit=True, order=ORDER_OFFICIAL)
    swapped = pipe.run(patient, fast_audit=True, order=ORDER_SWAPPED)
    assert official["verification"]["ok"] is False
    assert swapped["verification"]["ok"] is False
    assert "vitals" in (official["verification"].get("stale") or [])


def test_model_alone_has_no_route():
    from src.eval.evaluate import _model_alone

    cfg = load_config()
    alone = _model_alone(cfg, _sample("TEACH_S_COMPLETE"))
    assert alone["route"] is None
    assert alone["verification_ok"] is None
    assert alone["auto_acted"] is False


def test_invalid_order_rejected():
    cfg = load_config()
    with pytest.raises(ValueError, match="order must be"):
        AgentPipeline(cfg).run(_sample("TEACH_S_COMPLETE"), order="backwards")
