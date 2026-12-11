"""Route from the Week 8 state. The route is policy, not a model score.

auto_acted is false on every route. A probability never becomes an order.
Diagnosis, treatment, and QC are read when an earlier week has written them.
Week 9 does not invent those blocks.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from src.agents.base import BaseAgent
from src.utils.config import resolve_path
from src.utils.logging_utils import append_jsonl

HUMAN_REASONS = {
    "verification_failed",
    "tool_failed",
    "sepsis_high_risk",
    "sepsis_ambiguous",
    "qsofa_at_least_2",
    "pce_high_risk",
    "cardio_model_high_risk",
    "comparator_disagreement",
    "major_interaction",
    "qc_failed",
}


class EscalationAgent(BaseAgent):
    name = "escalation"
    role = "escalation"

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        if "verification" not in state or "risk" not in state:
            raise RuntimeError(
                "Escalation ran before verification and risk scoring. Week 9 refuses that order."
            )
        track = self._track(state)
        patient = self._patient(state)
        risk = dict(state.get("risk") or {})
        verification = dict(state.get("verification") or {})
        policy = ((self.cfg.get("agents") or {}).get("escalation") or {})
        reasons: List[str] = []

        if not verification.get("ok", False):
            reasons.append("verification_failed")

        probability = risk.get("probability")
        tool_ok = bool(risk.get("tool_ok")) and probability is not None
        if not tool_ok:
            reasons.append("tool_failed")
            probability = None
        else:
            probability = float(probability)

        if track == "cardioguard":
            reasons.extend(_cardio_reasons(risk, probability, policy))
        else:
            reasons.extend(_sepsis_reasons(risk, probability, policy))

        treatment = state.get("treatment") or {}
        if policy.get("route_drug_interaction_to_human", True):
            interactions = treatment.get("interactions") or []
            if any(str(item.get("severity", "")).lower() == "major" for item in interactions):
                reasons.append("major_interaction")

        qc = state.get("qc") or {}
        if qc and qc.get("ok") is False:
            reasons.append("qc_failed")

        route = route_for(reasons)
        payload = {
            "route": route,
            "reasons": reasons,
            "probability": probability,
            "auto_acted": False,
            "patient_id": patient.get("patient_id"),
            "track": track,
            "action": "hold_for_clinician" if route == "human_review" else "informational_only",
        }
        if route == "human_review":
            append_jsonl(resolve_path(self.cfg, "human_review_queue"), _queue_row(payload))
        return {"escalation": payload}


def route_for(reasons: List[str]) -> str:
    if any(reason in HUMAN_REASONS for reason in reasons):
        return "human_review"
    if "pce_intermediate" in reasons:
        return "clinician_notify"
    return "observe"


def _sepsis_reasons(risk: Dict[str, Any], probability: Optional[float], policy: Dict[str, Any]) -> List[str]:
    reasons: List[str] = []
    if probability is not None:
        high = float(policy.get("sepsis_high_risk", 0.35))
        band = list(policy.get("sepsis_ambiguous") or [0.20, 0.35])
        low, high_band = float(band[0]), float(band[1])
        if probability >= high:
            reasons.append("sepsis_high_risk")
        elif low <= probability < high_band:
            reasons.append("sepsis_ambiguous")
    qsofa = risk.get("qsofa")
    if qsofa is not None and int(qsofa) >= 2:
        reasons.append("qsofa_at_least_2")
    return reasons


def _cardio_reasons(
    risk: Dict[str, Any], probability: Optional[float], policy: Dict[str, Any]
) -> List[str]:
    reasons: List[str] = []
    pce = risk.get("pce")
    high = float(policy.get("cardio_high_risk", 0.075))
    mid = float(policy.get("cardio_intermediate", 0.050))
    if pce is not None:
        pce_value = float(pce)
        if pce_value >= high:
            reasons.append("pce_high_risk")
        elif pce_value >= mid:
            reasons.append("pce_intermediate")
    if probability is not None and probability >= 0.50:
        reasons.append("cardio_model_high_risk")
    if probability is not None and pce is not None:
        model_high = probability >= 0.50
        pce_high = float(pce) >= high
        if model_high != pce_high:
            reasons.append("comparator_disagreement")
    return reasons


def _queue_row(payload: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "patient_id": payload.get("patient_id"),
        "track": payload.get("track"),
        "route": payload.get("route"),
        "reasons": list(payload.get("reasons") or []),
        "auto_acted": False,
<<<<<<< HEAD
    }
=======
    }
>>>>>>> origin/main
