"""Impute for scoring only; record imputed_fields; add qSOFA / SOFA-lite.

Challenge: write a unit test for this agent before you implement run().
See docs/guides/tools_and_architecture.md and STUDENT_BUILD_GUIDE.md Segment 5.
"""

from __future__ import annotations

from typing import Any, Dict

from src.agents.base import BaseAgent


class PreprocessingAgent(BaseAgent):
    name = "preprocessing"
    role = "preprocessing"

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError("PreprocessingAgent.run — implement using config/config.yaml")
