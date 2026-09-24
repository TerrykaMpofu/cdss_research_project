"""Gradio (or equivalent) HITL dashboard.

Required clinician actions: Approve | Modify | Deny
Log event=clinician_override. Never auto-act.

See docs/guides/hitl_clinician_workflow.md.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

import pandas as pd

CLINICIAN_ACTIONS = ("approve", "modify", "deny")


def launch_dashboard(patients: pd.DataFrame, cfg: Dict[str, Any], bundles: Optional[Dict[str, Any]] = None, share: bool = False):
    raise NotImplementedError("Build the GUI contract in the HITL guide")


def record_clinician_action(cfg, patient_id: str, action: str, notes: str, last_state: dict) -> str:
    if action not in CLINICIAN_ACTIONS:
        raise ValueError(f"action must be one of {CLINICIAN_ACTIONS}")
    raise NotImplementedError("append_jsonl clinician_override; keep auto_acted False")
