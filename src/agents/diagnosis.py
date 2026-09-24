"""Support category / ASCVD band. Always include a not-a-diagnosis disclaimer.

Challenge: write a unit test for this agent before you implement run().
See docs/guides/tools_and_architecture.md and STUDENT_BUILD_GUIDE.md Segment 5.
"""

from __future__ import annotations

from typing import Any, Dict

from src.agents.base import BaseAgent


class DiagnosisAgent(BaseAgent):
    name = "diagnosis"
    role = "diagnosis"

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError("DiagnosisAgent.run — implement using config/config.yaml")
