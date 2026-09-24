"""Orchestrator: sequential first, then LangGraph, optional Crew wrapper.

NODE_ORDER is load-bearing. Verification MUST precede preprocessing.

Challenge
---------
1. Export NODE_ORDER as a list of strings matching src/agents/*.py roles.
2. run_sequential merges each agent's run() dict into state.
3. compile_langgraph is optional; on import/invoke error, fall back to sequential.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

NODE_ORDER: List[str] = [
    # TODO: fill in the eight node names in the required order
]


class AgentPipeline:
    def __init__(self, cfg: Dict[str, Any], bundles: Optional[Dict[str, Any]] = None):
        self.cfg = cfg
        self.bundles = bundles or {}

    def run(self, patient: Dict[str, Any], orchestrator: Optional[str] = None) -> Dict[str, Any]:
        raise NotImplementedError("Wire sequential (required) then LangGraph (optional)")

    def run_sequential(self, state: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError("for name in NODE_ORDER: merge(agent.run(state))")
