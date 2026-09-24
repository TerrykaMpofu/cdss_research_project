"""CrewAI-style labels around the SAME .run() tools.

Do not require the crewai pip package for a passing demo.
"""

from __future__ import annotations

from typing import Any, Dict


class CDSCrew:
    def __init__(self, cfg: Dict[str, Any], bundles=None):
        self.cfg = cfg
        self.bundles = bundles

    def kickoff(self, patient: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError("Delegate to AgentPipeline.run_sequential")
