"""Agent orchestration for the CDSS project.

Week 7 defines the pipeline structure.
Week 8 will implement sequential agent execution.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from src.agents.architecture import NODE_ORDER

#  NODE_ORDER: List[str] = [
#     # TODO: fill in the eight node names in the required order
# ]



class AgentPipeline:
    def __init__(self, cfg: Dict[str, Any], bundles: Optional[Dict[str, Any]] = None):
        self.cfg = cfg
        self.bundles = bundles or {}

    def run(self, patient: Dict[str, Any], orchestrator: Optional[str] = None) -> Dict[str, Any]:
        raise NotImplementedError("Wire sequential (required) then LangGraph (optional)")

    def run_sequential(self, state: Dict[str, Any]) -> Dict[str, Any]:
        order = " → ".join(NODE_ORDER)
        raise NotImplementedError(
            f"Week 8 implements this loop: {order}. Week 7 only fixes the order."
        )
