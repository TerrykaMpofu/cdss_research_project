#!/usr/bin/env python
"""Week 10 figures: same AUROC, different route; sepsis missingness by hospital."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "docs" / "figures"
REPORT = ROOT / "docs" / "results" / "week10_evaluation.json"


def draw_layers(path: Path, report: dict) -> None:
    tracks = ["sepsis_sage", "cardioguard"]
    labels = ["Sepsis-SAGE", "CardioGuard"]
    direct = [report["layer_a"][track]["direct_auroc"] for track in tracks]
    agent = [report["layer_a"][track]["agent_auroc"] for track in tracks]
    review = [report["layer_b"][track]["human_review_rate"] for track in tracks]
    verify = [report["layer_b"][track]["verification_fail_rate"] for track in tracks]
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.6), facecolor="white")
    x = range(len(labels))
    width = 0.36
    axes[0].bar([i - width / 2 for i in x], direct, width, label="joblib directly", color="#1B3A4B")
    axes[0].bar([i + width / 2 for i in x], agent, width, label="agent called the joblib", color="#0F6E6E")
    axes[0].set_xticks(list(x), labels)
    axes[0].set_ylim(0, 1)
    axes[0].set_ylabel("AUROC on this hold-out")
    axes[0].set_title("Layer A  —  the score does not move", loc="left", fontsize=12, fontweight="semibold")
    axes[0].legend(frameon=False, fontsize=8)
    axes[1].bar([i - width / 2 for i in x], review, width, label="human review", color="#6B4C2A")
    axes[1].bar([i + width / 2 for i in x], verify, width, label="verification failed", color="#C4A574")
    axes[1].set_xticks(list(x), labels)
    axes[1].set_ylim(0, 1)
    axes[1].set_ylabel("share of hold-out rows")
    axes[1].set_title("Layer B  —  the route does move", loc="left", fontsize=12, fontweight="semibold")
    axes[1].legend(frameon=False, fontsize=8)
    fig.suptitle("Week 10  —  same model, different decision", fontsize=13, fontweight="semibold")
    fig.tight_layout()
    fig.savefig(path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def draw_hospitals(path: Path, report: dict) -> None:
    missing = report["lactate_missing_by_hospital"]
    hospitals = sorted(missing)
    raw = [missing[name]["lactate_missing_rate"] for name in hospitals]
    holdout = [
        row for row in report["subgroups"]
        if row["track"] == "sepsis_sage" and row["by"] == "hospital_id"
    ]
    holdout_map = {row["slice"]: row["verification_fail_rate"] for row in holdout}
    verify = [holdout_map.get(name, 0) for name in hospitals]
    fig, ax = plt.subplots(figsize=(8.4, 4.6), facecolor="white")
    x = range(len(hospitals))
    width = 0.36
    ax.bar([i - width / 2 for i in x], raw, width, label="raw lactate missing", color="#1B3A4B")
    ax.bar([i + width / 2 for i in x], verify, width, label="hold-out verification failed", color="#6B4C2A")
    ax.set_xticks(list(x), hospitals)
    ax.set_ylim(0, max(raw + verify + [0.2]) * 1.25)
    ax.set_ylabel("share of sepsis rows")
    ax.set_title("Sepsis-SAGE  —  Hospital_B is the missingness knob", loc="left", fontsize=12, fontweight="semibold")
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def _card(ax, x, y, w, h, text, face, fg="#1A1A1A", size=10, weight="regular", edge="#1A1A1A", lw=1.0, ls="-"):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.012,rounding_size=0.12",
        facecolor=face, edgecolor=edge, linewidth=lw, linestyle=ls,
    )
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size, color=fg, fontweight=weight, linespacing=1.35)


def _arrow(ax, start, end):
    ax.add_patch(FancyArrowPatch(
        start, end, arrowstyle="-|>", mutation_scale=16,
        linewidth=1.6, color="#1B3A4B", shrinkA=2, shrinkB=2,
    ))


def draw_week9_to_week10(path: Path) -> None:
    fig, ax = plt.subplots(figsize=(13.4, 8.4), facecolor="white")
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(
        "Week 9  →  Week 10     one finished case becomes two measured layers",
        loc="left", fontsize=15, fontweight="semibold", color="#1A1A1A", pad=12,
    )
    steps = [
        (0.35, "1  Verify\nraw row", "#1B3A4B", "white"),
        (3.45, "2  Preprocess\nimputed fields", "#F4F1EC", "#1A1A1A"),
        (6.55, "3  Score\nWeek 6 joblib", "#1B3A4B", "white"),
        (9.65, "4  Escalate\nYAML policy", "#6B4C2A", "white"),
        (12.75, "5  Audit\nJSON is truth", "#0F6E6E", "white"),
    ]
    for x, text, face, fg in steps:
        _card(ax, x, 7.55, 2.9, 1.55, text, face, fg, size=11, weight="semibold")
    ax.text(
        8.0, 7.15, "Week 9 pipeline    ·    these five nodes already ran",
        ha="center", va="center", fontsize=11, color="#1B3A4B", fontweight="semibold",
    )
    _arrow(ax, (8.0, 6.8), (8.0, 6.5))
    _card(
        ax, 2.15, 4.55, 11.7, 1.85,
        "Decision record that crosses the boundary\n"
        "verification flag   ·   probability   ·   route   ·   reason codes\n"
        "auto_acted is false.  The paragraph repeats the route.  It does not choose it.",
        "#F7F5F2", size=12, weight="semibold",
    )
    _arrow(ax, (5.2, 4.45), (4.2, 3.85))
    _arrow(ax, (10.8, 4.45), (11.8, 3.85))
    _card(
        ax, 0.35, 0.45, 7.15, 3.3,
        "WEEK 10   ·   LAYER A\n\n"
        "Same joblib, called directly\nand called by the agent.\n\n"
        "AUROC gap  =  0\n"
        "Sepsis 0.606     Cardio 0.688\n\n"
        "Week 6 reference stays\n0.606 and 0.538",
        "#E6EEF4", size=12, weight="semibold",
    )
    _card(
        ax, 8.5, 0.45, 7.15, 3.3,
        "WEEK 10   ·   LAYER B\n\n"
        "Count each route  /  113 rows\n\n"
        "Human review     0.584  /  0.549\n"
        "Verify failed      0.053  /  0.088\n"
        "Audit complete          1.000\n\n"
        "Then slice hospital, age, comorbidity",
        "#F6EFE4", size=12, weight="semibold",
    )
    fig.savefig(path, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def draw_week10_to_week11(path: Path) -> None:
    fig, ax = plt.subplots(figsize=(13.4, 7.6), facecolor="white")
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis("off")
    ax.set_title(
        "Week 10  →  Week 11     the measured case becomes a human decision",
        loc="left", fontsize=15, fontweight="semibold", color="#1A1A1A", pad=12,
    )
    _card(ax, 0.4, 7.55, 6.5, 0.55, "WEEK 10    already measured", "#1B3A4B", "white", size=12, weight="semibold")
    produced = [
        (6.15, "Locked score\nAUROC gap is 0"),
        (4.55, "Route and reason codes\nhuman review has a denominator"),
        (2.95, "Subgroup slices\nhospital, age, comorbidity"),
        (1.35, "auto_acted is false\non every evaluated row"),
    ]
    for y, text in produced:
        _card(ax, 0.4, y, 6.5, 1.4, text, "#E6EEF4", size=12, weight="semibold")
    _arrow(ax, (7.15, 4.5), (8.55, 4.5))
    ax.text(7.85, 4.85, "same\naudit\nlog", ha="center", va="bottom", fontsize=9, color="#1B3A4B", fontweight="semibold")
    _card(
        ax, 8.7, 7.55, 6.9, 0.55,
        "WEEK 11    built next",
        "#6B4C2A", "white", size=12, weight="semibold",
    )
    _card(
        ax, 8.7, 4.35, 6.9, 2.95,
        "Gradio screen\nrecommendation  +  verification flag\n\n"
        "Approve      Modify      Deny\n\n"
        "Each action appends an override\nto this same audit log",
        "#F6EFE4", size=12, weight="semibold", edge="#6B4C2A", lw=1.4,
    )
    _card(
        ax, 8.7, 1.35, 6.9, 2.7,
        "One-page enterprise memo\n\n"
        "Copilot Studio  ·  Bedrock\n"
        "Vertex  ·  OpenAI enterprise\n\n"
        "Compared on paper.\nNot implemented.",
        "#F7F5F2", size=12, weight="semibold", edge="#8A8175", lw=1.2, ls="--",
    )
    fig.text(
        0.012, 0.012,
        "Week 11 does not refit the Week 6 model. Week 10 stops when the table, the route, and the subgroup slice exist.",
        fontsize=10, color="#333333",
    )
    fig.savefig(path, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main() -> int:
    FIG.mkdir(parents=True, exist_ok=True)
    handoff = FIG / "19_week9_to_week10_architecture.png"
    nxt = FIG / "20_week10_to_week11.png"
    draw_week9_to_week10(handoff)
    draw_week10_to_week11(nxt)
    print(handoff)
    print(nxt)
    if not REPORT.is_file():
        print("[week10] figures 17 and 18 wait for scripts/week10_evaluate.py")
        return 0
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    layers = FIG / "17_week10_layer_a_vs_layer_b.png"
    hospitals = FIG / "18_week10_hospital_missingness.png"
    draw_layers(layers, report)
    draw_hospitals(hospitals, report)
    print(layers)
    print(hospitals)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
