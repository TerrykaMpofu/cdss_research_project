"""Treatment and Medication Safety Agent (proposed).

This agent is part of the proposed eight-agent CDSS architecture.
Its functionality has not been implemented, and it was not included
in the five-agent workflow evaluated in this study.

Future work will include implementing and evaluating this agent
for guideline-based treatment support and medication safety checks.

The intended functionality includes guideline-shaped language and
drug-interaction flags, without automatic medication orders.

Implementation guidance:
Write unit tests before implementing the run() method.
See docs/guides/tools_and_architecture.md and
STUDENT_BUILD_GUIDE.md (Segment 5).
"""

from __future__ import annotations

from typing import Any, Dict

from src.agents.base import BaseAgent


class TreatmentAgent(BaseAgent):
    name = "treatment"
    role = "treatment"

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError("TreatmentAgent.run — implement using config/config.yaml")
