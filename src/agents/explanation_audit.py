"""SHAP or fallback + LLM/mock paragraph + JSONL audit row.

Challenge: write a unit test for this agent before you implement run().
See docs/guides/tools_and_architecture.md and STUDENT_BUILD_GUIDE.md Segment 5.
"""

from __future__ import annotations

from typing import Any, Dict

from src.agents.base import BaseAgent


class ExplanationAuditAgent(BaseAgent):
    name = "explanation_audit"
    role = "explanation_audit"

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError("ExplanationAuditAgent.run — implement using config/config.yaml")
