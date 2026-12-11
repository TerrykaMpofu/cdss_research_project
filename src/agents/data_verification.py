<<<<<<< HEAD
"""Inspect the raw row before any imputation.

Week 8 implements this agent. It writes `verification` only.
It does not fill missing values and it does not call Risk Scoring.
"""
=======

"""Check patient data before preprocessing and risk scoring."""
>>>>>>> origin/main

from __future__ import annotations

from typing import Any, Dict, List

from src.agents.base import BaseAgent


def _missing(value: Any) -> bool:
<<<<<<< HEAD
=======
    #This helper function determines whether a clinical measurement is missing.
    # It recognizes None, empty strings and ordinary floating-point NaN values.
    #For example, _missing(None) returns True, while _missing(115) returns False.
>>>>>>> origin/main
    if value is None:
        return True
    if isinstance(value, str) and value.strip() == "":
        return True
    try:
        import math
        if isinstance(value, float) and math.isnan(value):
            return True
    except TypeError:
        pass
    return False


class DataVerificationAgent(BaseAgent):
    #The class inherits from the shared BaseAgent created for our agent architecture 
    # in Week 7. This allows our agents to use a consistent interface: run(state).
    # The state dictionary contains patient information and the selected clinical track

    name = "data_verification"
    role = "data_verification"

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        patient = self._patient(state)
        track = self._track(state)
        policy = ((self.cfg.get("agents") or {}).get("verification") or {})
<<<<<<< HEAD
=======

>>>>>>> origin/main
        missing: List[str] = []
        stale: List[str] = []

        if track == "cardioguard":
            required = list(policy.get("required_labs_cardio") or [])
            max_days = float(policy.get("max_visit_age_days", 365))
            age_days = patient.get("last_visit_days_ago")
<<<<<<< HEAD
            if not _missing(age_days) and float(age_days) > max_days:
                stale.append("visit")
=======

            if not _missing(age_days) and float(age_days) > max_days:
                stale.append("visit")

>>>>>>> origin/main
        else:
            required = list(policy.get("required_vitals") or []) + list(
                policy.get("required_labs_sepsis") or []
            )
<<<<<<< HEAD
            max_vital = float(policy.get("max_vital_age_hours", 4))
            max_lab = float(policy.get("max_lab_age_hours", 24))
            vital_age = patient.get("last_vital_hours_ago")
            lab_age = patient.get("last_lab_hours_ago")
            if not _missing(vital_age) and float(vital_age) > max_vital:
                stale.append("vitals")
=======

            max_vital = float(policy.get("max_vital_age_hours", 4))
            max_lab = float(policy.get("max_lab_age_hours", 24))

            vital_age = patient.get("last_vital_hours_ago")
            lab_age = patient.get("last_lab_hours_ago")

            if not _missing(vital_age) and float(vital_age) > max_vital:
                stale.append("vitals")

>>>>>>> origin/main
            if not _missing(lab_age) and float(lab_age) > max_lab:
                stale.append("labs")

        for field in required:
            if _missing(patient.get(field)):
                missing.append(field)
<<<<<<< HEAD

=======
        # The agent reads track to decide which configuration rules to apply. 
        # Sepsis-SAGE checks the required vitals and labs and their freshness. 
        # CardioGuard checks the required lipid measurements and the age of the last visit.
>>>>>>> origin/main
        return {
            "verification": {
                "ok": not missing and not stale,
                "missing": missing,
                "stale": stale,
                "imputed": False,
                "track": track,
            }
        }
