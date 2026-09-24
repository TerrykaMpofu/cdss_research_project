"""Guideline-shaped language + drug-interaction flags. No auto-orders.

Challenge: write a unit test for this agent before you implement run().
See docs/guides/tools_and_architecture.md and STUDENT_BUILD_GUIDE.md Segment 5.
"""

from __future__ import annotations

from typing import Any, Dict

from src.agents.base import BaseAgent


class TreatmentAgent(BaseAgent):
    name = "treatment"
    role = "treatment"

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError("TreatmentAgent.run — implement using config/config.yaml")
