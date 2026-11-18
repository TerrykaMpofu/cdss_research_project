#!/usr/bin/env python
"""Week 10 evaluation: locked model versus the agent route.

    python scripts/week10_evaluate.py

Writes docs/results/week10_evaluation.json and prints the two layers.
The synthetic hold-out is seed 42. MIMIC subject identifiers are not used.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.eval.evaluate import build_report
from src.utils.config import load_config


def _plain(report: dict) -> dict:
    out = json.loads(json.dumps(report))
    for track, block in out["layer_b"].items():
        block["top_reason_codes"] = [
            [code, count] for code, count in block.get("top_reason_codes") or []
        ]
        out["layer_b"][track] = block
    return out


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    report = _plain(build_report(load_config()))
    path = root / "docs" / "results" / "week10_evaluation.json"
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    for track, layer in report["layer_a"].items():
        rates = report["layer_b"][track]
        print(
            f"{track:16} N={layer['n_holdout']:3}  "
            f"direct AUROC {layer['direct_auroc']:.3f}  "
            f"agent AUROC {layer['agent_auroc']:.3f}  "
            f"gap {layer['auroc_gap']:.6f}  "
            f"human_review {rates['human_review_rate']:.3f}  "
            f"verify_fail {rates['verification_fail_rate']:.3f}"
        )
    print("[week10]", path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
