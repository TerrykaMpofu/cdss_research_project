"""Identity / provenance checks used by the Data Verification Agent.

Challenge
---------
1. What fields prove a row is the same patient after a MIMIC join?
2. If source is missing, do you fail-closed?
3. How do you record provenance in verification.provenance without PHI in the audit?
"""

from __future__ import annotations

from typing import Any, Dict


def provenance_report(row: Dict[str, Any]) -> Dict[str, Any]:
    """Return {ok, source, hospital_id, id_present, issues[]}."""
    raise NotImplementedError("Implement before DataVerificationAgent.run")
