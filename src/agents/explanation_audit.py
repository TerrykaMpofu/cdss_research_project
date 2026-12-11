<<<<<<< HEAD
"""Write the reason the route already chose. Do not choose a new route.

The paragraph is built from verification, the Week 6 tool, and escalation.
A mock line may repeat that paragraph. It is marked mock so a later reader
can count a contradiction as a hallucination. The JSON record is the source
of truth.
"""
=======

"""Explain the selected route and write the Week 9 audit record."""
>>>>>>> origin/main

from __future__ import annotations

import re
from typing import Any, Dict, Optional

import pandas as pd

from src.agents.base import BaseAgent
from src.agents.risk_scoring import _load_tool
from src.models.shap_explain import explain, plain_language
from src.utils.config import resolve_path
from src.utils.logging_utils import append_jsonl


class ExplanationAuditAgent(BaseAgent):
    name = "explanation_audit"
    role = "explanation_audit"

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        if "escalation" not in state:
            raise RuntimeError(
                "Explanation ran before escalation. Week 9 refuses that order."
            )
<<<<<<< HEAD
=======

>>>>>>> origin/main
        patient = self._patient(state)
        track = self._track(state)
        risk = dict(state.get("risk") or {})
        escalation = dict(state.get("escalation") or {})
<<<<<<< HEAD
        route = escalation.get("route")
        probability = risk.get("probability") if risk.get("tool_ok") else None
        if state.get("_fast_audit"):
            shap_payload = {"method": "skipped_for_cohort", "top": []}
        else:
            shap_payload = _shap(self.cfg, patient, track, risk)
        comparator = risk.get("qsofa") if track == "sepsis_sage" else risk.get("pce")
        text = plain_language(
            shap_payload,
            {"track": track, "probability": probability, "comparator": comparator},
        )
        text = (
            f"Route {route}. Reasons: {', '.join(escalation.get('reasons') or ['none'])}. "
            + text
            + " auto_acted is false."
        )
=======

        route = escalation.get("route")
        probability = risk.get("probability") if risk.get("tool_ok") else None

        shap_payload = _shap(self.cfg, patient, track, risk)

        comparator = (
            risk.get("qsofa")
            if track == "sepsis_sage"
            else risk.get("pce")
        )

        text = plain_language(
            shap_payload,
            {
                "track": track,
                "probability": probability,
                "comparator": comparator,
            },
        )

        text = (
            f"Route {route}. Reasons: "
            f"{', '.join(escalation.get('reasons') or ['none'])}. "
            + text
            + " auto_acted is false."
        )

>>>>>>> origin/main
        if probability is None:
            text = (
                f"Route {route}. The model tool did not return a probability. "
                "No score was invented. auto_acted is false."
            )
<<<<<<< HEAD
        mock_line = (
            f"Mock LLM repeats route {route}. The mock does not choose the route."
        )
        hallucination = contradicts(text, route=route, tool_ok=bool(risk.get("tool_ok")))
=======

        mock_line = (
            f"Mock LLM repeats route {route}. "
            "The mock does not choose the route."
        )

        hallucination = contradicts(
            text,
            route=route,
            tool_ok=bool(risk.get("tool_ok")),
        )

>>>>>>> origin/main
        explanation = {
            "plain_language": text,
            "mock_line": mock_line,
            "method": shap_payload.get("method"),
            "top": shap_payload.get("top") or [],
            "hallucination": hallucination,
            "route_copied_from": route,
        }
<<<<<<< HEAD
=======

>>>>>>> origin/main
        audit = {
            "patient_id": patient.get("patient_id"),
            "track": track,
            "source": patient.get("source"),
            "route": route,
            "reasons": list(escalation.get("reasons") or []),
            "verification_ok": (state.get("verification") or {}).get("ok"),
            "tool_ok": risk.get("tool_ok"),
            "probability": probability,
            "model_name": risk.get("model_name"),
            "method": explanation["method"],
            "plain_language": text,
            "hallucination": hallucination,
            "auto_acted": False,
            "written": True,
        }
<<<<<<< HEAD
        path = resolve_path(self.cfg, "audit_log")
        append_jsonl(path, audit)
        return {"explanation": explanation, "audit": {**audit, "path": "artifacts/logs/decision_audit.jsonl"}}


def contradicts(text: str, *, route: Optional[str], tool_ok: bool) -> bool:
    """A hallucination here is prose that fights the structured route."""
    body = text or ""
    if not route or route not in body:
        return True
    if re.search(r"auto_acted is true|auto-acted", body, flags=re.IGNORECASE):
        return True
    if not tool_ok and re.search(r"\d+(\.\d+)?%", body):
        return True
    return False


def _shap(cfg: Dict[str, Any], patient: Dict[str, Any], track: str, risk: Dict[str, Any]) -> Dict[str, Any]:
    if not risk.get("tool_ok"):
        return {"method": "unavailable", "top": []}
    path = resolve_path(cfg, "models_dir") / f"{track}_primary.joblib"
    bundle = _load_tool(path)
    if bundle is None:
        return {"method": "unavailable", "top": []}
    names = list(bundle.get("feature_names") or [])
    frame = pd.DataFrame([{name: patient.get(name) for name in names}])
    bundle = dict(bundle)
    bundle["model_name"] = bundle.get("model_name") or bundle.get("primary_name")
    try:
        return explain(bundle, frame, cfg)
    except Exception as exc:  # noqa: BLE001 — the audit keeps the fallback
        return {"method": "unavailable", "top": [], "error": f"{type(exc).__name__}: {exc}"}
=======

        path = resolve_path(self.cfg, "audit_log")
        append_jsonl(path, audit)

        return {
            "explanation": explanation,
            "audit": {
                **audit,
                "path": "artifacts/logs/decision_audit.jsonl",
            },
        }


def contradicts(
    text: str,
    *,
    route: Optional[str],
    tool_ok: bool,
) -> bool:
    """Flag simple contradictions with the structured decision."""

    body = text or ""

    if not route or route not in body:
        return True

    if re.search(
        r"auto_acted is true|auto-acted",
        body,
        flags=re.IGNORECASE,
    ):
        return True

    if not tool_ok and re.search(r"\d+(\.\d+)?%", body):
        return True

    return False


def _shap(
    cfg: Dict[str, Any],
    patient: Dict[str, Any],
    track: str,
    risk: Dict[str, Any],
) -> Dict[str, Any]:

    if not risk.get("tool_ok"):
        return {"method": "unavailable", "top": []}

    path = resolve_path(cfg, "models_dir") / f"{track}_primary.joblib"
    bundle = _load_tool(path)

    if bundle is None:
        return {"method": "unavailable", "top": []}

    names = list(bundle.get("feature_names") or [])

    frame = pd.DataFrame([
        {name: patient.get(name) for name in names}
    ])

    bundle = dict(bundle)
    bundle["model_name"] = (
        bundle.get("model_name") or bundle.get("primary_name")
    )

    try:
        return explain(bundle, frame, cfg)

    except Exception as exc:
        return {
            "method": "unavailable",
            "top": [],
            "error": f"{type(exc).__name__}: {exc}",
        }
>>>>>>> origin/main
