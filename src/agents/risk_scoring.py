"""Call the trained model tool; on cardio also run PCE and disagreement.

Challenge: write a unit test for this agent before you implement run().
See docs/guides/tools_and_architecture.md and STUDENT_BUILD_GUIDE.md Segment 5.
"""

from __future__ import annotations

from typing import Any, Dict

from src.agents.base import BaseAgent


class RiskScoringAgent(BaseAgent):
    name = "risk_scoring"
    role = "risk_scoring"

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError("RiskScoringAgent.run — implement using config/config.yaml")
