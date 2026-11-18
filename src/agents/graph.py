"""Week 9 runs the syllabus path through explanation and audit.

Order: verify, preprocess, score, escalate, explain. Diagnosis, treatment,
and QC stay later. auto_acted is false on every row.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from src.agents.architecture import NODE_ORDER
from src.agents.data_verification import DataVerificationAgent
from src.agents.escalation import EscalationAgent
from src.agents.explanation_audit import ExplanationAuditAgent
from src.agents.preprocessing import PreprocessingAgent
from src.agents.risk_scoring import RiskScoringAgent

WEEK8_NODES: List[str] = [
    "data_verification",
    "preprocessing",
    "risk_scoring",
]
WEEK9_NODES: List[str] = WEEK8_NODES + ["escalation", "explanation_audit"]


class AgentPipeline:
    def __init__(self, cfg: Dict[str, Any], bundles: Optional[Dict[str, Any]] = None):
        self.cfg = cfg
        self.bundles = bundles or {}

    def run(
        self,
        patient: Dict[str, Any],
        orchestrator: Optional[str] = None,
        fast_audit: bool = False,
    ) -> Dict[str, Any]:
        del orchestrator  # Week 10 cohort rates stay sequential. LangGraph is not required.
        state: Dict[str, Any] = {
            "patient": dict(patient),
            "track": patient.get("track") or "sepsis_sage",
            "_fast_audit": bool(fast_audit),
        }
        agents = {
            "data_verification": DataVerificationAgent(self.cfg),
            "preprocessing": PreprocessingAgent(self.cfg),
            "risk_scoring": RiskScoringAgent(self.cfg),
            "escalation": EscalationAgent(self.cfg),
            "explanation_audit": ExplanationAuditAgent(self.cfg),
        }
        for name in WEEK9_NODES:
            state.update(agents[name].run(state))
        state["auto_acted"] = False
        state["week9_nodes"] = list(WEEK9_NODES)
        return state

    def run_sequential(self, state: Dict[str, Any]) -> Dict[str, Any]:
        order = " → ".join(NODE_ORDER)
        raise NotImplementedError(
            "Week 9 runs verification, preprocessing, risk scoring, escalation, "
            f"and explanation. diagnosis, treatment, and validation_qc remain in {order}."
        )
