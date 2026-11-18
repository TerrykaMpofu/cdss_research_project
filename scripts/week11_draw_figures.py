#!/usr/bin/env python
"""Week 11 figures: HITL screen, overrides, Week 10→11 and Week 11→12 architecture."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "docs" / "figures"
REPORT = ROOT / "docs" / "results" / "week11_hitl.json"


def _card(ax, x, y, w, h, text, facecolor, edge="#1A1A1A", lw=1.1, ls="-", size=11, weight="normal", color="#1A1A1A"):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.08",
        facecolor=facecolor, edgecolor=edge, linewidth=lw, linestyle=ls,
    )
    ax.add_patch(box)
    ax.text(
        x + w / 2, y + h / 2, text,
        ha="center", va="center", fontsize=size, fontweight=weight,
        color=color, wrap=True,
    )


def _arrow(ax, start, end, color="#1B3A4B"):
    ax.add_patch(
        FancyArrowPatch(
            start, end, arrowstyle="-|>", mutation_scale=14,
            linewidth=1.6, color=color, shrinkA=2, shrinkB=2,
        )
    )


def draw_week10_to_week11(path: Path) -> None:
    """Architecture handoff: measured Week 10 record → Gradio + memo."""
    fig, ax = plt.subplots(figsize=(14.2, 8.2), facecolor="#F7F5F2")
    ax.set_xlim(0, 17)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(
        "Architecture  ·  Week 10  →  Week 11",
        loc="left", fontsize=16, fontweight="semibold", color="#1A1A1A", pad=14,
    )
    ax.text(
        0.35, 9.35,
        "The hold-out table and route rates stay locked. Week 11 adds a human action on the same audit log.",
        fontsize=11, color="#333333",
    )

    _card(ax, 0.35, 8.35, 7.4, 0.7, "WEEK 10    already measured", "#1B3A4B", "white", size=13, weight="semibold", color="white")
    left = [
        (6.55, "Layer A\nAUROC gap = 0\nsame locked joblib"),
        (4.55, "Layer B\nhuman review / 113\nverification fail rate"),
        (2.55, "Subgroup slices\nhospital · age · comorbidity"),
        (0.55, "Decision record\nroute · reasons · auto_acted false"),
    ]
    for y, text in left:
        _card(ax, 0.35, y, 7.4, 1.75, text, "#E6EEF4", size=12, weight="semibold")

    _arrow(ax, (8.0, 5.0), (9.35, 5.0))
    ax.text(8.65, 5.35, "same\naudit\nJSONL", ha="center", va="bottom", fontsize=9, color="#6B4C2A", fontweight="semibold")

    _card(ax, 9.55, 8.35, 7.1, 0.7, "WEEK 11    built this week", "#6B4C2A", "white", size=13, weight="semibold", color="white")
    _card(
        ax, 9.55, 4.85, 7.1, 3.2,
        "Gradio HITL screen\n\n"
        "recommendation  ·  verification flag\n"
        "comparator  ·  plain-language why\n\n"
        "Approve      Modify      Deny\n\n"
        "each action → clinician_override",
        "#F6EFE4", size=12, weight="semibold", edge="#6B4C2A", lw=1.5,
    )
    _card(
        ax, 9.55, 1.55, 7.1, 2.95,
        "One-page enterprise memo\n\n"
        "This repo  ·  Copilot Studio\n"
        "Bedrock Agents  ·  Vertex\n"
        "OpenAI enterprise agents\n\n"
        "Compared on paper. Not built.\n"
        "No BAA. No EHR write-back.",
        "#FFFFFF", size=12, weight="semibold", edge="#8A8175", lw=1.2, ls="--",
    )
    fig.text(
        0.02, 0.015,
        "Week 11 does not refit the Week 6 model and does not run the order ablation. auto_acted stays false.",
        fontsize=10, color="#333333",
    )
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="#F7F5F2")
    plt.close(fig)


def draw_hitl_architecture(path: Path) -> None:
    """What the Gradio station shows and what it writes."""
    fig, ax = plt.subplots(figsize=(14.2, 8.4), facecolor="white")
    ax.set_xlim(0, 17)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(
        "Week 11  ·  HITL architecture (Gradio)",
        loc="left", fontsize=16, fontweight="semibold", color="#1A1A1A", pad=12,
    )

    stages = [
        (0.3, "1  Run case", "AgentPipeline\nverify → score\n→ escalate → audit", "#E6EEF4"),
        (4.5, "2  Screen", "patient · track\nverification chips\nML + comparator\nroute + reasons\nplain language", "#F6EFE4"),
        (8.7, "3  Clinician", "Approve\nModify\nDeny\n+ notes", "#E8F0E8"),
        (12.9, "4  Audit log", "event =\nclinician_override\nauto_acted false\nehr_write false", "#1B3A4B"),
    ]
    for i, (x, title, body, color) in enumerate(stages):
        title_color = "white" if color == "#1B3A4B" else "#1A1A1A"
        body_color = "white" if color == "#1B3A4B" else "#1A1A1A"
        _card(ax, x, 7.9, 3.7, 0.7, title, "#1B3A4B" if i < 3 else "#6B4C2A", color="white", size=12, weight="semibold")
        _card(ax, x, 4.4, 3.7, 3.2, body, color, size=12, weight="semibold", color=body_color)
        if i < 3:
            _arrow(ax, (x + 3.75, 6.0), (stages[i + 1][0] - 0.1, 6.0))

    # Modify contract strip
    _card(
        ax, 0.3, 2.35, 16.3, 1.7,
        "Modify may change only:  risk_band_note  ·  discussion_points  ·  request_additional_labs_note\n"
        "Source vitals stay in source_vitals_immutable. Deny and Modify require a note. The LLM never presses Approve.",
        "#F7F5F2", size=12, weight="semibold", edge="#8A8175",
    )
    _card(
        ax, 0.3, 0.35, 16.3, 1.7,
        "Observe / clinician_notify cases still display. Override buttons remain available.\n"
        "human_review opens the hold path the syllabus requires. Batch mode counts route==human_review without sixty clicks.",
        "#E6EEF4", size=12, weight="semibold",
    )
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def draw_override_bars(path: Path, report: dict) -> None:
    hitl = report.get("hitl_overrides") or {}
    labels = ["Approve", "Modify", "Deny"]
    values = [hitl.get("approve", 0), hitl.get("modify", 0), hitl.get("deny", 0)]
    colors = ["#0F6E6E", "#6B4C2A", "#8B3A3A"]
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.8), facecolor="white")
    axes[0].bar(labels, values, color=colors, width=0.62)
    axes[0].set_ylabel("teaching-script overrides")
    axes[0].set_title("Week 11  ·  clinician_override counts", loc="left", fontsize=12, fontweight="semibold")
    for i, v in enumerate(values):
        axes[0].text(i, v + 0.05, str(v), ha="center", fontsize=11, fontweight="semibold")
    axes[0].set_ylim(0, max(values + [1]) + 1.2)

    batch = report.get("batch_human_review") or {}
    tracks = ["sepsis_sage", "cardioguard"]
    names = ["Sepsis-SAGE", "CardioGuard"]
    rates = [(batch.get(t) or {}).get("human_review_rate") or 0 for t in tracks]
    ns = [(batch.get(t) or {}).get("n") or 0 for t in tracks]
    axes[1].bar(names, rates, color=["#8B3A3A", "#1B3A4B"], width=0.55)
    axes[1].set_ylim(0, 1)
    axes[1].set_ylabel("share opening human review")
    axes[1].set_title("Batch modal rate (≤60 hold-out rows)", loc="left", fontsize=12, fontweight="semibold")
    for i, (r, n) in enumerate(zip(rates, ns)):
        axes[1].text(i, r + 0.03, f"{r:.2f}\nn={n}", ha="center", fontsize=10)
    fig.suptitle("Human action on the audit log  ·  not a chart review", fontsize=13, fontweight="semibold")
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def draw_week11_to_week12(path: Path) -> None:
    fig, ax = plt.subplots(figsize=(14.2, 8.0), facecolor="#F7F5F2")
    ax.set_xlim(0, 17)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(
        "Architecture  ·  Week 11  →  Week 12",
        loc="left", fontsize=16, fontweight="semibold", color="#1A1A1A", pad=14,
    )
    ax.text(
        0.35, 9.35,
        "One case can now be verified, scored, routed, explained, and overridden. Week 12 stresses the order claim.",
        fontsize=11, color="#333333",
    )

    _card(ax, 0.35, 8.35, 7.4, 0.7, "WEEK 11    you have now", "#6B4C2A", color="white", size=13, weight="semibold")
    for y, text in (
        (6.55, "Full pass\nrow → human action\noverride stored"),
        (4.55, "Gradio contract\nApprove · Modify · Deny"),
        (2.55, "Enterprise memo\nBAA · lock-in · cost\nno cloud build"),
        (0.55, "auto_acted false\non every override"),
    ):
        _card(ax, 0.35, y, 7.4, 1.75, text, "#F6EFE4", size=12, weight="semibold")

    _arrow(ax, (8.0, 5.0), (9.35, 5.0))
    ax.text(8.65, 5.35, "stress\ntest", ha="center", va="bottom", fontsize=9, color="#1B3A4B", fontweight="semibold")

    _card(ax, 9.55, 8.35, 7.1, 0.7, "WEEK 12    built next", "#1B3A4B", color="white", size=13, weight="semibold")
    _card(
        ax, 9.55, 4.55, 7.1, 3.5,
        "Ablation + stress test\n\n"
        "official order  vs  impute-then-verify\n"
        "agentic path  vs  Week 6 model alone\n\n"
        "Incomplete vignettes:\n"
        "missing lactate · stale vitals\n"
        "stale visit · missing joblib",
        "#E6EEF4", size=12, weight="semibold", edge="#1B3A4B", lw=1.5,
    )
    _card(
        ax, 9.55, 1.35, 7.1, 2.85,
        "ablation_summary()\n\n"
        "Still raises in Week 11.\n"
        "Week 12 fills that study.\n\n"
        "Time-to-recommendation =\n"
        "median row-in → audit-out",
        "#FFFFFF", size=12, weight="semibold", edge="#8A8175", lw=1.2, ls="--",
    )
    fig.text(
        0.02, 0.015,
        "Week 12 does not add Gradio features. It tests whether verify-before-impute changes the route when the order is broken.",
        fontsize=10, color="#333333",
    )
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="#F7F5F2")
    plt.close(fig)


def draw_timeline(path: Path) -> None:
    """Compact three-week architecture strip for the working session."""
    fig, ax = plt.subplots(figsize=(14.2, 5.6), facecolor="white")
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title(
        "Architecture strip  ·  Week 10  →  11  →  12",
        loc="left", fontsize=15, fontweight="semibold", pad=10,
    )
    blocks = [
        (0.3, "#1B3A4B", "WEEK 10", "Measure\n\nLayer A gap = 0\nLayer B routes / 113\nsubgroups"),
        (5.15, "#6B4C2A", "WEEK 11", "Human decision\n\nGradio A / M / D\noverride on audit log\nenterprise memo"),
        (10.0, "#0F6E6E", "WEEK 12", "Stress the claim\n\norder ablation\nincomplete rows\nagent vs model alone"),
    ]
    for x, color, title, body in blocks:
        _card(ax, x, 4.7, 4.5, 0.7, title, color, color="white", size=13, weight="semibold")
        _card(ax, x, 1.1, 4.5, 3.3, body, "#F7F5F2", size=12, weight="semibold", edge=color, lw=1.4)
    _arrow(ax, (4.9, 2.7), (5.05, 2.7))
    _arrow(ax, (9.75, 2.7), (9.9, 2.7))
    ax.text(
        0.3, 0.35,
        "One lifecycle. The score stays locked. The route gains a human action in Week 11. Week 12 breaks the verify-first order on purpose.",
        fontsize=11, color="#333333",
    )
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main() -> int:
    FIG.mkdir(parents=True, exist_ok=True)
    paths = [
        FIG / "21_week10_to_week11_architecture.png",
        FIG / "22_week11_hitl_architecture.png",
        FIG / "24_week11_to_week12.png",
        FIG / "25_week10_11_12_architecture_strip.png",
    ]
    draw_week10_to_week11(paths[0])
    draw_hitl_architecture(paths[1])
    draw_week11_to_week12(paths[2])
    draw_timeline(paths[3])
    for p in paths:
        print(p)

    # Keep Week 10's figure 20 as the short handoff; regenerate if missing.
    from scripts.week10_draw_figures import draw_week10_to_week11 as draw20
    p20 = FIG / "20_week10_to_week11.png"
    draw20(p20)
    print(p20)

    if REPORT.is_file():
        report = json.loads(REPORT.read_text(encoding="utf-8"))
        p23 = FIG / "23_week11_override_counts.png"
        draw_override_bars(p23, report)
        print(p23)
    else:
        print("[week11] figure 23 waits for scripts/week11_run.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
