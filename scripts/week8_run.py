<<<<<<< HEAD
#!/usr/bin/env python
"""Run Agent v1 on the teaching rows and, when present, MIMIC-IV samples.

    python scripts/week8_run.py

Writes artifacts/logs/week8_decisions.jsonl. That file is gitignored.
A copy of the teaching-row log, with no MIMIC identifiers, is also written
to docs/results/week8_decision_log_example.json so the reference kit shows
the shape of a decision.
"""
=======

#!/usr/bin/env python
"""Run Week 8 Agent v1 on teaching and optional MIMIC samples."""
>>>>>>> origin/main

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.agents.graph import WEEK8_NODES, AgentPipeline
from src.data.week8_samples import TEACHING_SAMPLES
from src.utils.config import load_config


def _public(state: dict) -> dict:
    patient = state["patient"]
<<<<<<< HEAD
=======

>>>>>>> origin/main
    return {
        "patient_id": patient.get("patient_id"),
        "track": state.get("track"),
        "source": patient.get("source"),
        "nodes": list(WEEK8_NODES),
        "verification": state.get("verification"),
        "preprocessing": {
            "imputed_fields": (state.get("preprocessing") or {}).get("imputed_fields"),
            "qsofa": (state.get("preprocessing") or {}).get("qsofa"),
        },
        "risk": _risk_public(state.get("risk") or {}),
        "auto_acted": state.get("auto_acted"),
        "week8_stopped_before": state.get("week8_stopped_before"),
    }


def _risk_public(risk: dict) -> dict:
    out = dict(risk)
    path = str(out.get("tool_path") or "")
    name = Path(path).name
<<<<<<< HEAD
    if name:
        out["tool_path"] = f"artifacts/models/{name}"
=======

    if name:
        out["tool_path"] = f"artifacts/models/{name}"

>>>>>>> origin/main
    return out


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    cfg = load_config()
    pipe = AgentPipeline(cfg)
<<<<<<< HEAD
    rows = list(TEACHING_SAMPLES)
    mimic_path = root / "artifacts" / "week8_mimic_samples.json"
    if mimic_path.is_file():
        rows.extend(json.loads(mimic_path.read_text(encoding="utf-8")))
    log_path = root / "artifacts" / "logs" / "week8_decisions.jsonl"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    public = []
=======

    rows = list(TEACHING_SAMPLES)

    mimic_path = root / "artifacts" / "week8_mimic_samples.json"

    if mimic_path.is_file():
        rows.extend(json.loads(mimic_path.read_text(encoding="utf-8")))

    log_path = root / "artifacts" / "logs" / "week8_decisions.jsonl"
    log_path.parent.mkdir(parents=True, exist_ok=True)

    public = []

>>>>>>> origin/main
    with log_path.open("w", encoding="utf-8") as handle:
        for patient in rows:
            state = pipe.run(patient)
            record = _public(state)
<<<<<<< HEAD
            handle.write(json.dumps(record) + "\n")
            if patient.get("source") == "teaching_sample":
                public.append(record)
            risk = record["risk"]
=======

            handle.write(json.dumps(record) + "\n")

            if patient.get("source") == "teaching_sample":
                public.append(record)

            risk = record["risk"]

>>>>>>> origin/main
            print(
                f"{record['patient_id']:28} verify={record['verification']['ok']} "
                f"imputed={record['preprocessing']['imputed_fields']} "
                f"tool_ok={risk['tool_ok']} p={risk['probability']}"
            )
<<<<<<< HEAD
    example = root / "docs" / "results" / "week8_decision_log_example.json"
    example.write_text(json.dumps(public, indent=2), encoding="utf-8")
    print(f"[week8] log {log_path}")
    print(f"[week8] example {example}")
=======

    example = root / "docs" / "results" / "week8_decision_log_example.json"
    example.parent.mkdir(parents=True, exist_ok=True)
    example.write_text(json.dumps(public, indent=2), encoding="utf-8")

    print(f"[week8] log {log_path}")
    print(f"[week8] example {example}")

>>>>>>> origin/main
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
