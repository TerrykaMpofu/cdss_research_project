"""Call the locked Week 6 model. Do not refit it.

The tool is joblib.load of artifacts/models/<track>_primary.joblib.
A missing file or a failed predict is a tool failure: probability stays
empty and tool_ok is false. The agent still returns. It does not invent
a score and it does not set auto_acted.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Optional

import pandas as pd

from src.agents.base import BaseAgent
from src.models.pce import pce_risk
from src.utils.config import resolve_path


class RiskScoringAgent(BaseAgent):
    name = "risk_scoring"
    role = "risk_scoring"

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        patient = self._patient(state)
        track = self._track(state)
        prepared = state.get("preprocessing") or {}
        features = list(prepared.get("features") or [])
        model_path = resolve_path(self.cfg, "models_dir") / f"{track}_primary.joblib"
        loaded = _load_tool(model_path)
        probability: Optional[float] = None
        error = None
        model_name = None
        if loaded is None:
            error = f"model tool missing: {model_path}"
        else:
            model_name = loaded.get("model_name") or loaded.get("primary_name")
            names = list(loaded.get("feature_names") or features)
            frame = pd.DataFrame([{name: patient.get(name) for name in names}])
            try:
                probability = float(loaded["pipeline"].predict_proba(frame)[0, 1])
            except Exception as exc:  # noqa: BLE001 — the log must keep the tool error
                error = f"{type(exc).__name__}: {exc}"
        payload: Dict[str, Any] = {
            "probability": probability,
            "model_name": model_name,
            "tool": "joblib.load",
            "tool_path": str(model_path),
            "tool_ok": error is None,
            "error": error,
            "threshold": _threshold(self.cfg, track),
        }
        if track == "sepsis_sage":
            payload["qsofa"] = prepared.get("qsofa")
        else:
            try:
                payload["pce"] = float(pce_risk(patient)["probability"])
            except Exception as exc:  # noqa: BLE001
                payload["pce"] = None
                payload["pce_error"] = f"{type(exc).__name__}: {exc}"
        return {"risk": payload}


def _threshold(cfg: Dict[str, Any], track: str) -> float:
    escalation = ((cfg.get("agents") or {}).get("escalation") or {})
    if track == "sepsis_sage":
        return float(escalation.get("sepsis_high_risk", 0.35))
    return 0.50


def _load_tool(path: Path) -> Optional[Dict[str, Any]]:
    if not path.is_file():
        return None
    import joblib

    bundle = joblib.load(path)
    if not isinstance(bundle, dict) or "pipeline" not in bundle:
        return None
    return bundle
