
"""Week 9 agent orchestration.

Order: verify, preprocess, score, escalate, explain.

Diagnosis, treatment, and QC remain for later weeks.
No automated clinical actions are performed.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from src.agents.architecture import NODE_ORDER
from src.agents.data_verification import DataVerificationAgent
from src.agents.preprocessing import PreprocessingAgent
from src.agents.risk_scoring import RiskScoringAgent
from src.agents.escalation import EscalationAgent
from src.agents.explanation_audit import ExplanationAuditAgent


WEEK8_NODES: List[str] = [
    "data_verification",
    "preprocessing",
    "risk_scoring",
]

WEEK9_NODES: List[str] = WEEK8_NODES + [
    "escalation",
    "explanation_audit",
]


class AgentPipeline:

    def __init__(
        self,
        cfg: Dict[str, Any],
        bundles: Optional[Dict[str, Any]] = None
    ):
        self.cfg = cfg
        self.bundles = bundles or {}

    def run(
        self,
        patient: Dict[str, Any],
        orchestrator: Optional[str] = None
    ) -> Dict[str, Any]:

        del orchestrator

        state: Dict[str, Any] = {
            "patient": dict(patient),
            "track": patient.get("track") or "sepsis_sage",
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

    def run_sequential(
        self,
        state: Dict[str, Any]
    ) -> Dict[str, Any]:

        order = " → ".join(NODE_ORDER)

        raise NotImplementedError(
            "Week 9 runs verification, preprocessing, "
            "risk scoring, escalation, and explanation. "
            "Diagnosis, treatment, and validation/QC "
            f"remain in {order}."
        )
