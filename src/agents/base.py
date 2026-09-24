"""Shared agent state and base class.

Every agent implements run(state) -> dict with ONLY the keys it updates.
LangGraph, CrewAI-style, and sequential orchestration must call the same method.

Challenge
---------
1. Why must agents not call each other directly?
2. Which state key is written by Escalation, and which field is always False?
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, TypedDict


class CDSState(TypedDict, total=False):
    patient: Dict[str, Any]
    track: str
    verification: Dict[str, Any]
    preprocessing: Dict[str, Any]
    risk: Dict[str, Any]
    diagnosis: Dict[str, Any]
    treatment: Dict[str, Any]
    escalation: Dict[str, Any]
    explanation: Dict[str, Any]
    qc: Dict[str, Any]
    audit: Dict[str, Any]
    errors: List[str]
    messages: List[Dict[str, str]]


class BaseAgent:
    name = "base"
    role = "base"

    def __init__(self, cfg: Optional[Dict[str, Any]] = None):
        self.cfg = cfg or {}

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError(f"{self.name}.run is a student implementation")

    def _patient(self, state: Dict[str, Any]) -> Dict[str, Any]:
        return dict(state.get("patient") or {})

    def _track(self, state: Dict[str, Any]) -> str:
        return str(state.get("track") or self._patient(state).get("track") or "sepsis_sage")
