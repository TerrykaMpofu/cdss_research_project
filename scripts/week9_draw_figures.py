#!/usr/bin/env python
"""Week 9 figures: the four-agent path and the routes on the teaching log."""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "docs" / "figures"


def _box(ax, x, y, w, h, text, face, size=8.5, color="#1A1A1A", weight="regular"):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.012,rounding_size=0.08",
        facecolor=face, edgecolor="#1A1A1A", linewidth=0.8,
    )
    ax.add_patch(patch)
    ax.text(
        x + w / 2, y + h / 2, text, ha="center", va="center",
        fontsize=size, color=color, fontweight=weight,
    )


def draw_pipeline(path: Path) -> None:
    fig, ax = plt.subplots(figsize=(11.4, 4.8), facecolor="white")
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    ax.set_title("Week 9  —  verify, score, then route and record", loc="left", fontsize=14, fontweight="semibold")
    steps = [
        (0.25, "1  Verify\nraw row", "#1B3A4B", "white"),
        (2.55, "2  Preprocess\nimputed fields", "#F4F1EC", "#1A1A1A"),
        (4.85, "3  Score\nWeek 6 joblib", "#1B3A4B", "white"),
        (7.15, "4  Escalate\nYAML policy", "#6B4C2A", "white"),
        (9.45, "5  Audit\nJSON is truth", "#0F6E6E", "white"),
    ]
    for x, text, face, fg in steps:
        _box(ax, x, 2.3, 2.15, 1.7, text, face, size=9, color=fg, weight="semibold")
    _box(ax, 0.25, 0.35, 11.35, 1.35,
         "Later nodes stay unwired: diagnosis, treatment, validation / QC.\n"
         "A mock sentence may repeat the route. It does not choose the route.  auto_acted stays false.",
         "#F4F1EC", size=9)
    fig.savefig(path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def draw_routes(path: Path) -> None:
    example = ROOT / "docs" / "results" / "week9_decision_log_example.json"
    if not example.is_file():
        print("[week9] skip route figure until week9_run.py has written the example log")
        return
    rows = json.loads(example.read_text(encoding="utf-8"))
    counts = Counter(row["escalation"]["route"] for row in rows)
    reasons = Counter(reason for row in rows for reason in (row["escalation"]["reasons"] or []))
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.6), facecolor="white")
    route_names = ["human_review", "clinician_notify", "observe"]
    route_vals = [counts.get(name, 0) for name in route_names]
    axes[0].barh(route_names[::-1], route_vals[::-1], color=["#6B4C2A", "#C4A574", "#0F6E6E"][::-1])
    axes[0].set_xlabel("teaching rows")
    axes[0].set_title("Route", loc="left", fontsize=12, fontweight="semibold")
    for i, value in enumerate(route_vals[::-1]):
        axes[0].text(value, i, f"  {value}", va="center", fontsize=8)
    labels = list(reasons.keys()) or ["none"]
    values = [reasons[label] for label in labels] or [0]
    order = sorted(range(len(labels)), key=lambda i: values[i])
    axes[1].barh([labels[i] for i in order], [values[i] for i in order], color="#1B3A4B")
    axes[1].set_xlabel("rows carrying that reason")
    axes[1].set_title("Why the route fired", loc="left", fontsize=12, fontweight="semibold")
    fig.suptitle("Week 9 teaching log  —  policy agreement, not AUROC", fontsize=13, fontweight="semibold")
    fig.tight_layout()
    fig.savefig(path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    pipeline = FIG / "15_week9_pipeline.png"
    routes = FIG / "16_week9_routes.png"
    draw_pipeline(pipeline)
    draw_routes(routes)
    print(pipeline)
    print(routes)


if __name__ == "__main__":
    main()
