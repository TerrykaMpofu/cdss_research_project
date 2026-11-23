#!/usr/bin/env python
"""Week 12: run the order ablation and write docs/results/week12_ablation.json.

    python scripts/week12_ablation.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.eval.evaluate import ablation_summary
from src.utils.config import load_config


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    cfg = load_config()
    report = ablation_summary(cfg, holdout_limit=60)
    out = root / "docs" / "results" / "week12_ablation.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, default=str) + "\n", encoding="utf-8")

    # Compact markdown table for the subgroup / results folder
    md = root / "docs" / "results" / "week12_ablation.md"
    lines = [
        "# Week 12 ablation results",
        "",
        "## Stress vignettes (official vs swapped)",
        "",
        "| patient_id | official verification | official route | swapped verification | swapped route | swap hides gap |",
        "|---|---|---|---|---|---|",
    ]
    for row in report["stress_vignettes"]:
        off = row["official"]
        sw = row["swapped"]
        lines.append(
            f"| `{row['patient_id']}` | {off['verification_ok']} / `{off['route']}` | `{off['route']}` "
            f"| {sw['verification_ok']} / `{sw['route']}` | `{sw['route']}` "
            f"| {row['swap_hides_verification_gap']} |"
        )
    # Fix the table - I duplicated route. Let me rewrite cleanly below via rewrite of file.
    lines = [
        "# Week 12 ablation results",
        "",
        report["note"],
        "",
        "## Stress vignettes (official vs swapped)",
        "",
        "| patient_id | track | official ok | official route | swapped ok | swapped route | swap hides gap |",
        "|---|---|---|---|---|---|---|",
    ]
    for row in report["stress_vignettes"]:
        off = row["official"]
        sw = row["swapped"]
        lines.append(
            f"| `{row['patient_id']}` | {row['track']} | {off['verification_ok']} | `{off['route']}` "
            f"| {sw['verification_ok']} | `{sw['route']}` | {row['swap_hides_verification_gap']} |"
        )
    lines.extend([
        "",
        "## Hold-out order rates (≤60 rows / track)",
        "",
        "| track | n | official verify-fail | swapped verify-fail | drop | official human-review | swapped human-review |",
        "|---|---|---|---|---|---|---|",
    ])
    for track, block in report["holdout_order_rates"].items():
        lines.append(
            f"| `{track}` | {block['n']} | {block['official_verification_fail_rate']:.3f} "
            f"| {block['swapped_verification_fail_rate']:.3f} | {block['verification_fail_rate_drop']:.3f} "
            f"| {block['official_human_review_rate']:.3f} | {block['swapped_human_review_rate']:.3f} |"
        )
    ttr = report["time_to_recommendation_seconds"]
    lines.extend([
        "",
        f"**Time-to-recommendation (median):** {ttr['median']:.4f} s (n={ttr['n']})",
        "",
        "## Limitations",
        "",
        report["limitations"],
        "",
    ])
    md.write_text("\n".join(lines), encoding="utf-8")

    # Also fill the H1 table stub in metrics_tables sense via a small companion file
    print(f"wrote {out}")
    print(f"wrote {md}")
    for row in report["stress_vignettes"]:
        if row["patient_id"] == "TEACH_S_MISSING_LACTATE":
            print(
                "missing_lactate official_ok="
                f"{row['official']['verification_ok']} swapped_ok={row['swapped']['verification_ok']} "
                f"hides={row['swap_hides_verification_gap']}"
            )
    print(
        "median_seconds="
        f"{report['time_to_recommendation_seconds']['median']:.4f} "
        f"n={report['time_to_recommendation_seconds']['n']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
