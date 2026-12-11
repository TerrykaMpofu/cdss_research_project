<<<<<<< HEAD
"""Week 9–12 syllabus path through explanation and audit.

Official order: verify → preprocess → score → escalate → explain.
Week 12 also exposes the swapped order: impute first, then verify.
Diagnosis, treatment, and QC stay later. auto_acted is false on every row.
=======

"""Week 9 agent orchestration.

Order: verify, preprocess, score, escalate, explain.

Diagnosis, treatment, and QC remain for later weeks.
No automated clinical actions are performed.
>>>>>>> origin/main
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from src.agents.architecture import NODE_ORDER
from src.agents.data_verification import DataVerificationAgent
<<<<<<< HEAD
from src.agents.escalation import EscalationAgent
from src.agents.explanation_audit import ExplanationAuditAgent
from src.agents.preprocessing import PreprocessingAgent
from src.agents.risk_scoring import RiskScoringAgent
from src.data.preprocess import impute_for_scoring

# The implemented workflow contains five agents.
# Diagnosis Support, Treatment and Medication Safety, and
# Validation and Quality Control remain outside this pipeline
# and are planned for future work.
=======
from src.agents.preprocessing import PreprocessingAgent
from src.agents.risk_scoring import RiskScoringAgent
from src.agents.escalation import EscalationAgent
from src.agents.explanation_audit import ExplanationAuditAgent


>>>>>>> origin/main
WEEK8_NODES: List[str] = [
    "data_verification",
    "preprocessing",
    "risk_scoring",
<<<<<<< HEAD
=======
]

WEEK9_NODES: List[str] = WEEK8_NODES + [
    "escalation",
    "explanation_audit",
>>>>>>> origin/main
]
WEEK9_NODES: List[str] = WEEK8_NODES + ["escalation", "explanation_audit"]

ORDER_OFFICIAL = "official"
ORDER_SWAPPED = "swapped"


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
<<<<<<< HEAD
        orchestrator: Optional[str] = None,
        fast_audit: bool = False,
        order: str = ORDER_OFFICIAL,
    ) -> Dict[str, Any]:
        del orchestrator  # Cohort rates stay sequential. LangGraph is not required.
        order = (order or ORDER_OFFICIAL).strip().lower()
        if order not in (ORDER_OFFICIAL, ORDER_SWAPPED):
            raise ValueError(f"order must be {ORDER_OFFICIAL!r} or {ORDER_SWAPPED!r}")

        raw = dict(patient)
        if order == ORDER_SWAPPED:
            # Fill missing numeric fields before verification sees the row.
            # That is the H1 anti-pattern: imputation hides the trust gap.
            working = impute_for_scoring(raw, self.cfg, already_verified=False)
        else:
            # Official policy: verify the original patient record before imputation
            # so missing clinical measurements remain detectable.
            working = raw

        state: Dict[str, Any] = {
            "patient": working,
            "patient_raw": raw,
            "track": patient.get("track") or "sepsis_sage",
            "_fast_audit": bool(fast_audit),
            "_order": order,
        }
        agents = {
            "data_verification": DataVerificationAgent(self.cfg),
            "preprocessing": PreprocessingAgent(self.cfg),
            "risk_scoring": RiskScoringAgent(self.cfg),
            "escalation": EscalationAgent(self.cfg),
            "explanation_audit": ExplanationAuditAgent(self.cfg),
        }
        # Execute the five implemented agents sequentially.
        # Each agent updates the shared state for the next agent.
        for name in WEEK9_NODES:
            state.update(agents[name].run(state))
        # Safety restriction: the prototype does not automatically execute
        # clinical interventions. Escalation decisions require human oversight.
        state["auto_acted"] = False
        state["week9_nodes"] = list(WEEK9_NODES)
        state["order"] = order
        return state

    def run_sequential(self, state: Dict[str, Any]) -> Dict[str, Any]:
        order = " → ".join(NODE_ORDER)
        raise NotImplementedError(
            "Week 9–12 run verification, preprocessing, risk scoring, escalation, "
            f"and explanation. diagnosis, treatment, and validation_qc remain in {order}."
=======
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
>>>>>>> origin/main
        )
