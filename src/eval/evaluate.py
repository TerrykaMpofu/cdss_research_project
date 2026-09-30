"""Layer A (models) and Layer B (agents) — acute vs chronic.

This is a *code set* (function contracts + required output keys), not a
finished analysis. Fill the bodies. See docs/guides/evaluation_acute_vs_chronic.md.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

LAYER_A_KEYS = (
    "auroc",
    "auprc",
    "brier",
    "accuracy",
    "sensitivity",
    "specificity",
    "ppv",
    "npv",
    "comparator_name",
    "comparator_score",
)

LAYER_B_KEYS = (
    "n",
    "human_review_rate",
    "verification_fail_rate",
    "qc_fail_rate",
    "pipeline_error_rate",
    "audit_complete_rate",
    "approve_rate",
    "modify_rate",
    "deny_rate",
    "top_reason_codes",
)


def evaluate_models(patients, bundles, cfg) -> Dict[str, Dict[str, Any]]:
    """Return {track: {LAYER_A_KEYS...}} on the same hold-out for both tracks."""
    raise NotImplementedError


def evaluate_agents(patients, cfg, bundles=None, n: int = 80) -> Dict[str, Dict[str, Any]]:
    """Return {track: {LAYER_B_KEYS...}}."""
    raise NotImplementedError


def compare_acute_vs_chronic(layer_a: dict, layer_b: dict) -> dict:
    """One table-shaped dict for the paper: Sepsis-SAGE vs CardioGuard."""
    raise NotImplementedError


def subgroup_table(patients, bundles, cfg, by: str = "hospital_id"):
    raise NotImplementedError


def ablation_summary(cfg) -> dict:
    """H1: official NODE_ORDER vs swapped verify/impute on the same vignette."""
    raise NotImplementedError
