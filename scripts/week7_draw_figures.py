#!/usr/bin/env python
"""Draw the two Week 7 figures that ship in docs/figures/.

    python scripts/week7_draw_figures.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from src.utils.bootstrap import ensure_repo_on_path

ensure_repo_on_path()

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "docs" / "figures"


def _box(ax, x, y, w, h, text, face, edge="#1A1A1A", size=8, weight="regular", color="#1A1A1A"):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.012,rounding_size=0.08",
        facecolor=face, edgecolor=edge, linewidth=0.8,
    )
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size,
            fontweight=weight, color=color, wrap=True)


def draw_postgres(path: Path) -> None:
    fig, ax = plt.subplots(figsize=(11.2, 7.2), facecolor="white")
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_title(
        "One PostgreSQL database  —  full MIMIC-IV and the course cohort",
        loc="left", fontsize=13, fontweight="semibold", color="#1A1A1A", pad=8,
    )
    _box(ax, 0.25, 6.55, 3.7, 0.55, "mimiciv_hosp", "#0F6E6E", size=11, weight="semibold", color="white")
    _box(ax, 4.15, 6.55, 3.7, 0.55, "mimiciv_icu", "#1B3A4B", size=11, weight="semibold", color="white")
    _box(ax, 8.05, 6.55, 3.7, 0.55, "cdss   (same database)", "#6B4C2A", size=10, weight="semibold", color="white")

    hosp = [
        (5.55, "patients\nsubject_id, anchor_age"),
        (4.45, "admissions\nhadm_id"),
        (3.35, "diagnoses_icd\nICD-10"),
        (2.25, "labevents\nitemid, valuenum"),
    ]
    icu = [
        (5.55, "icustays\nstay_id, intime"),
        (4.45, "chartevents\nitemid, valuenum"),
        (3.35, "d_items\nlabel for each itemid"),
    ]
    cdss = [
        (5.55, "uci_moments\nage, sex, sbp, chol"),
        (4.45, "patients\nsynthetic CardioGuard"),
        (3.35, "v_mimic_adult_icu\nview of full MIMIC stays"),
    ]
    for y, text in hosp:
        _box(ax, 0.25, y, 3.7, 0.95, text, "#E7F3F3", size=8)
    for y, text in icu:
        _box(ax, 4.15, y, 3.7, 0.95, text, "#E6EEF4", size=8)
    for y, text in cdss:
        _box(ax, 8.05, y, 3.7, 0.95, text, "#F6EFE4", size=8)

    _box(
        ax, 1.3, 0.35, 9.4, 1.15,
        "Database mimiciv   ·   one host, one port, one role\n"
        "Sepsis-SAGE reads mimiciv_* (full extract, not the demo)\n"
        "CardioGuard rows and UCI moments are written into cdss by Python",
        "#F7F5F2", size=9, weight="semibold",
    )
    fig.text(
        0.01, 0.01,
        "Join keys: subject_id (patient) · hadm_id (admission) · stay_id (ICU stay).  "
        "Large tables are queried by itemid, never with SELECT *.",
        fontsize=8, color="#444",
    )
    fig.savefig(path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def draw_agents(path: Path) -> None:
    from src.agents.architecture import NODE_ORDER, ROLES

    fig, ax = plt.subplots(figsize=(11.2, 8.4), facecolor="white")
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(
        "Week 7 message flow  —  one order, two tracks",
        loc="left", fontsize=14, fontweight="semibold", pad=8,
    )
    # two columns of four
    positions = [
        (0.4, 7.6), (6.2, 7.6),
        (0.4, 5.5), (6.2, 5.5),
        (0.4, 3.4), (6.2, 3.4),
        (0.4, 1.3), (6.2, 1.3),
    ]
    for i, ((x, y), name) in enumerate(zip(positions, NODE_ORDER), start=1):
        role = ROLES[name]
        face = "#1B3A4B" if role["syllabus"] else "#F4F1EC"
        fg = "white" if role["syllabus"] else "#1A1A1A"
        kind = "syllabus" if role["syllabus"] else "supporting"
        writes = ", ".join(role["writes"])
        _box(
            ax, x, y, 5.4, 1.7,
            f"{i}. {role['title']}\n({kind})\nwrites: {writes}",
            face, size=9, color=fg, weight="semibold",
        )

    fig.text(
        0.08, 0.02,
        "Read left to right, then the next row: 1 → 2 → 3 → 4 → 5 → 6 → 7 → 8.  "
        "Navy boxes are the four syllabus agents.  "
        "auto_acted stays false inside escalation.  "
        "Risk Scoring loads the Week 6 joblib; it does not refit.",
        fontsize=8, color="#333",
    )
    fig.savefig(path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    postgres = FIG / "11_postgres_mimic_iv.png"
    agents = FIG / "12_week7_agent_message_flow.png"
    draw_postgres(postgres)
    draw_agents(agents)
    print(postgres)
    print(agents)


if __name__ == "__main__":
    main()
