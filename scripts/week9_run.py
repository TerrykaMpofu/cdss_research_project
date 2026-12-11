<<<<<<< HEAD
#!/usr/bin/env python
"""Run the Week 9 path and write the decision log plus the agent metrics.

    python scripts/week9_run.py

Teaching rows go to docs/results/week9_decision_log_example.json.
MIMIC sample identifiers stay in artifacts/ only.
"""
=======

#!/usr/bin/env python
"""Run the Week 9 agents and calculate evaluation metrics."""
>>>>>>> origin/main

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.agents.escalation import route_for
from src.agents.graph import WEEK9_NODES, AgentPipeline
from src.data.week8_samples import TEACHING_SAMPLES
<<<<<<< HEAD
from src.utils.config import load_config, resolve_path
=======
from src.utils.config import load_config
>>>>>>> origin/main


def _risk_public(risk: dict) -> dict:
    out = dict(risk)
<<<<<<< HEAD
    name = Path(str(out.get("tool_path") or "")).name
    if name:
        out["tool_path"] = f"artifacts/models/{name}"
=======

    name = Path(str(out.get("tool_path") or "")).name

    if name:
        out["tool_path"] = f"artifacts/models/{name}"

    error = str(out.get("error") or "")
    if error.startswith("model tool missing:") and name:
        out["error"] = f"model tool missing: artifacts/models/{name}"

>>>>>>> origin/main
    return out


def _public(state: dict) -> dict:
    patient = state["patient"]
    escalation = state.get("escalation") or {}
    explanation = state.get("explanation") or {}
    audit = state.get("audit") or {}
<<<<<<< HEAD
=======

>>>>>>> origin/main
    return {
        "patient_id": patient.get("patient_id"),
        "track": state.get("track"),
        "source": patient.get("source"),
        "nodes": list(WEEK9_NODES),
        "verification": state.get("verification"),
        "preprocessing": {
<<<<<<< HEAD
            "imputed_fields": (state.get("preprocessing") or {}).get("imputed_fields"),
            "qsofa": (state.get("preprocessing") or {}).get("qsofa"),
=======
            "imputed_fields": (
                state.get("preprocessing") or {}
            ).get("imputed_fields"),
            "qsofa": (
                state.get("preprocessing") or {}
            ).get("qsofa"),
>>>>>>> origin/main
        },
        "risk": _risk_public(state.get("risk") or {}),
        "escalation": {
            "route": escalation.get("route"),
            "reasons": escalation.get("reasons"),
            "auto_acted": escalation.get("auto_acted"),
        },
        "explanation": {
            "method": explanation.get("method"),
            "plain_language": explanation.get("plain_language"),
            "hallucination": explanation.get("hallucination"),
            "route_copied_from": explanation.get("route_copied_from"),
        },
        "audit": {
            "written": audit.get("written"),
            "path": audit.get("path"),
        },
        "auto_acted": state.get("auto_acted"),
    }


def _metrics(rows: list) -> dict:
    n = len(rows) or 1
<<<<<<< HEAD
    task = sum(1 for row in rows if row["audit"]["written"] and row["escalation"]["route"])
    tool = 0
    policy = 0
    hallucinations = 0
    for row in rows:
        expect_tool = row["patient_id"] != "TEACH_S_MISSING_MODEL"
=======

    task = sum(
        1 for row in rows
        if row["audit"]["written"] and row["escalation"]["route"]
    )

    tool = 0
    policy = 0
    hallucinations = 0

    for row in rows:
        expect_tool = row["patient_id"] != "TEACH_S_MISSING_MODEL"

>>>>>>> origin/main
        if bool(row["risk"]["tool_ok"]) is expect_tool and (
            expect_tool or row["risk"]["probability"] is None
        ):
            tool += 1
<<<<<<< HEAD
        reasons = list(row["escalation"]["reasons"] or [])
        if row["escalation"]["route"] == route_for(reasons):
            policy += 1
        if row["explanation"]["hallucination"]:
            hallucinations += 1
=======

        reasons = list(row["escalation"]["reasons"] or [])

        if row["escalation"]["route"] == route_for(reasons):
            policy += 1

        if row["explanation"]["hallucination"]:
            hallucinations += 1

>>>>>>> origin/main
    return {
        "n": len(rows),
        "task_completion_rate": task / n,
        "tool_call_correctness": tool / n,
        "escalation_policy_agreement": policy / n,
        "hallucination_rate": hallucinations / n,
        "note": (
<<<<<<< HEAD
            "Escalation agreement is the route matching the YAML policy on this "
            "log. It is not a chart review and it is not an AUROC."
=======
            "Policy agreement checks whether routes match the "
            "recorded reasons. It is not clinical validation "
            "or an AUROC measurement."
>>>>>>> origin/main
        ),
    }


def main() -> int:
    root = Path(__file__).resolve().parents[1]
<<<<<<< HEAD
    cfg = load_config()
    for key in ("audit_log", "human_review_queue"):
        path = resolve_path(cfg, key)
        if path.is_file():
            path.unlink()
    pipe = AgentPipeline(cfg)
    rows = list(TEACHING_SAMPLES)
    mimic_path = root / "artifacts" / "week8_mimic_samples.json"
    if mimic_path.is_file():
        rows.extend(json.loads(mimic_path.read_text(encoding="utf-8")))
    broken = dict(cfg)
    broken["paths"] = dict(cfg["paths"])
    broken["paths"]["models_dir"] = str(root / "artifacts" / "models_missing_on_purpose")
    missing = dict(TEACHING_SAMPLES[0])
    missing["patient_id"] = "TEACH_S_MISSING_MODEL"
    log_path = root / "artifacts" / "logs" / "week9_decisions.jsonl"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    public = []
    with log_path.open("w", encoding="utf-8") as handle:
        jobs = [(pipe, row) for row in rows]
        jobs.append((AgentPipeline(broken), missing))
        for runner, patient in jobs:
            state = runner.run(patient)
            record = _public(state)
            handle.write(json.dumps(record) + "\n")
            if patient.get("source") == "teaching_sample": # Every patient is processed and printed, but only teaching samples are added to public 
                public.append(record)
            print(
                f"{record['patient_id']:28} route={record['escalation']['route']:16} "
=======

    cfg = load_config()
    pipeline = AgentPipeline(cfg)

    rows = list(TEACHING_SAMPLES)

    mimic_path = root / "artifacts" / "week8_mimic_samples.json"

    if mimic_path.is_file():
        rows.extend(
            json.loads(mimic_path.read_text(encoding="utf-8"))
        )

    broken_cfg = dict(cfg)
    broken_cfg["paths"] = dict(cfg["paths"])

    broken_cfg["paths"]["models_dir"] = str(
        root / "artifacts" / "models_missing_on_purpose"
    )

    missing = dict(TEACHING_SAMPLES[0])
    missing["patient_id"] = "TEACH_S_MISSING_MODEL"

    log_path = root / "artifacts" / "logs" / "week9_decisions.jsonl"
    log_path.parent.mkdir(parents=True, exist_ok=True)

    public = []

    with log_path.open("w", encoding="utf-8") as handle:
        jobs = [(pipeline, row) for row in rows]
        jobs.append((AgentPipeline(broken_cfg), missing))

        for runner, patient in jobs:
            state = runner.run(patient)
            record = _public(state)

            handle.write(json.dumps(record) + "\n")

            if patient.get("source") == "teaching_sample":
                public.append(record)

            print(
                f"{record['patient_id']:28} "
                f"route={record['escalation']['route']:16} "
>>>>>>> origin/main
                f"reasons={record['escalation']['reasons']} "
                f"tool_ok={record['risk']['tool_ok']} "
                f"hallucination={record['explanation']['hallucination']}"
            )
<<<<<<< HEAD
    example = root / "docs" / "results" / "week9_decision_log_example.json"
    example.write_text(json.dumps(public, indent=2), encoding="utf-8")
    metrics = _metrics(public)
    metrics_path = root / "docs" / "results" / "week9_agent_metrics.json"
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print("[week9] metrics", json.dumps(metrics))
    print(f"[week9] example {example}")
=======

    results_dir = root / "docs" / "results"
    results_dir.mkdir(parents=True, exist_ok=True)

    example = results_dir / "week9_decision_log_example.json"
    example.write_text(
        json.dumps(public, indent=2),
        encoding="utf-8"
    )

    metrics = _metrics(public)

    metrics_path = results_dir / "week9_agent_metrics.json"
    metrics_path.write_text(
        json.dumps(metrics, indent=2),
        encoding="utf-8"
    )

    print("[week9] metrics", json.dumps(metrics))
    print(f"[week9] example {example}")
    print(f"[week9] decisions {log_path}")

>>>>>>> origin/main
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
