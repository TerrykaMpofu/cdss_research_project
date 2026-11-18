#!/usr/bin/env python
"""Week 8 figures: Agent v1 and the MIMIC-IV 3.1 inventory."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "docs" / "figures"


def _box(ax, x, y, w, h, text, face, size=9, color="#1A1A1A", weight="regular"):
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


def draw_agent_v1(path: Path) -> None:
    fig, ax = plt.subplots(figsize=(11.2, 4.6), facecolor="white")
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("Week 8 Agent v1  —  verify, then score, then log", loc="left", fontsize=14, fontweight="semibold")
    steps = [
        (0.3, "1  Data Verification\nraw row only\nwrites verification", "#1B3A4B", "white"),
        (3.3, "2  Preprocessing\nrecords imputed_fields\nqSOFA from raw vitals", "#F4F1EC", "#1A1A1A"),
        (6.3, "3  Risk Scoring\njoblib.load Week 6 model\ndoes not refit", "#1B3A4B", "white"),
        (9.3, "4  Decision log\nauto_acted = false\nstop before escalation", "#6B4C2A", "white"),
    ]
    for x, text, face, fg in steps:
        _box(ax, x, 1.6, 2.6, 2.2, text, face, size=9, color=fg, weight="semibold")
    fig.text(
        0.08, 0.08,
        "Week 9 adds escalation and explanation. A failed verification does not delete the score; the log keeps both.",
        fontsize=8, color="#333",
    )
    fig.savefig(path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def draw_inventory(path: Path) -> None:
    labels = [
        "patients",
        "admissions",
        "ICU stays",
        "diagnosis rows",
        "adult ICU admissions\nwith a sepsis ICD",
    ]
    values = [364_627, 546_028, 94_458, 6_364_488, 14_122]
    fig, ax = plt.subplots(figsize=(9.2, 4.8), facecolor="white")
    colors = ["#0F6E6E", "#0F6E6E", "#1B3A4B", "#8A8175", "#6B4C2A"]
    ax.barh(labels[::-1], values[::-1], color=colors[::-1])
    ax.set_xlabel("rows in the local MIMIC-IV 3.1 files")
    ax.set_title("MIMIC-IV 3.1 on this laptop  —  datasets/mimic-iv", loc="left", fontsize=13, fontweight="semibold")
    for i, value in enumerate(values[::-1]):
        ax.text(value, i, f"  {value:,}", va="center", fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    a = FIG / "13_week8_agent_v1.png"
    b = FIG / "14_mimic_iv_3_1_inventory.png"
    draw_agent_v1(a)
    draw_inventory(b)
    print(a)
    print(b)


if __name__ == "__main__":
    main()
