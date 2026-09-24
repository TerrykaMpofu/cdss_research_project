"""Inspect RAW completeness, freshness, and provenance BEFORE imputation.

Challenge: write a unit test for this agent before you implement run().
See docs/guides/tools_and_architecture.md and STUDENT_BUILD_GUIDE.md Segment 5.
"""

from __future__ import annotations

from typing import Any, Dict

from src.agents.base import BaseAgent


class DataVerificationAgent(BaseAgent):
    name = "data_verification"
    role = "data_verification"

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError("DataVerificationAgent.run — implement using config/config.yaml")
