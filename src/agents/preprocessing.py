<<<<<<< HEAD
"""Record which fields are still missing, then hand a row to the model.

Imputation of those fields happens inside the sklearn pipeline at score
time. This agent does not hide the gap: `imputed_fields` is the list
verification already saw. qSOFA is computed from the raw vital values.
"""
=======

"""Record missing model features and calculate qSOFA."""
>>>>>>> origin/main

from __future__ import annotations

from typing import Any, Dict, List

from src.agents.base import BaseAgent
from src.agents.data_verification import _missing
from src.data.preprocess import qsofa_points


class PreprocessingAgent(BaseAgent):
    name = "preprocessing"
    role = "preprocessing"

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        patient = self._patient(state)
        track = self._track(state)
<<<<<<< HEAD
=======

>>>>>>> origin/main
        if "verification" not in state:
            raise RuntimeError(
                "Preprocessing ran before Data Verification. Week 8 refuses that order."
            )
<<<<<<< HEAD
        model_key = "sepsis" if track == "sepsis_sage" else "cardio"
        features: List[str] = list(
            ((self.cfg.get("models") or {}).get(model_key) or {}).get("features") or []
        )
        imputed = [field for field in features if _missing(patient.get(field))]
        qsofa = qsofa_points(patient) if track == "sepsis_sage" else None
=======

        model_key = "sepsis" if track == "sepsis_sage" else "cardio"

        features: List[str] = list(
            ((self.cfg.get("models") or {}).get(model_key) or {}).get("features") or []
        )

        imputed = [field for field in features if _missing(patient.get(field))]

        qsofa = qsofa_points(patient) if track == "sepsis_sage" else None

>>>>>>> origin/main
        return {
            "preprocessing": {
                "imputed_fields": imputed,
                "qsofa": qsofa,
                "features": features,
            }
        }
