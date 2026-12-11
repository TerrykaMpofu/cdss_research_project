#!/usr/bin/env python
"""Week 12 figures: order ablation, stress matrix, Week 11→12 architecture."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "docs" / "figures"
REPORT = ROOT / "docs" / "results" / "week12_ablation.json"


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


def draw_week11_to_week12(path: Path) -> None:
    fig, ax = plt.subplots(figsize=(14.2, 8.2), facecolor="#F7F5F2")
    ax.set_xlim(0, 17)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(
        "Architecture  ·  Week 11  →  Week 12",
        loc="left", fontsize=16, fontweight="semibold", color="#1A1A1A", pad=14,
    )
    ax.text(
        0.35, 9.35,
        "Week 11 delivered the human gate. Week 12 stress-tests the verify-before-impute claim.",
        fontsize=11, color="#333333",
    )
    _card(ax, 0.35, 8.35, 7.4, 0.7, "WEEK 11    already built", "#6B4C2A", color="white", size=13, weight="semibold")
    for y, text in (
        (6.55, "Gradio\nApprove · Modify · Deny\noverride on audit log"),
        (4.55, "Enterprise memo\nno BAA · no EHR write"),
        (2.55, "Full pass\nrow → human action"),
        (0.55, "auto_acted false\non every override"),
    ):
        _card(ax, 0.35, y, 7.4, 1.75, text, "#F6EFE4", size=12, weight="semibold")
    _arrow(ax, (8.0, 5.0), (9.35, 5.0))
    ax.text(8.65, 5.35, "stress\ntest", ha="center", va="bottom", fontsize=9, color="#1B3A4B", fontweight="semibold")
    _card(ax, 9.55, 8.35, 7.1, 0.7, "WEEK 12    built this week", "#1B3A4B", color="white", size=13, weight="semibold")
    _card(
        ax, 9.55, 4.55, 7.1, 3.5,
        "Order ablation\n\n"
        "official: verify → impute\n"
        "swapped: impute → verify\n\n"
        "missing lactate is the H1 case\n"
        "where the swap hides the gap",
        "#E6EEF4", size=12, weight="semibold", edge="#1B3A4B", lw=1.5,
    )
    _card(
        ax, 9.55, 1.15, 7.1, 3.05,
        "Stress vignettes\n\n"
        "missing lactate · stale vitals\n"
        "stale visit · missing joblib\n\n"
        "agentic vs model alone\n"
        "median time-to-recommendation",
        "#FFFFFF", size=12, weight="semibold", edge="#8A8175", lw=1.2, ls="--",
    )
    fig.text(
        0.02, 0.015,
        "Week 12 does not add Gradio features and does not refit the Week 6 model. auto_acted stays false.",
        fontsize=10, color="#333333",
    )
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="#F7F5F2")
    plt.close(fig)


def draw_order_compare(path: Path) -> None:
    fig, ax = plt.subplots(figsize=(14.2, 7.6), facecolor="white")
    ax.set_xlim(0, 17)
    ax.set_ylim(0, 9)
    ax.axis("off")
    ax.set_title(
        "Week 12  ·  official order vs impute-then-verify",
        loc="left", fontsize=16, fontweight="semibold", pad=12,
    )
    _card(ax, 0.4, 7.6, 7.6, 0.7, "OFFICIAL    verify → preprocess → score", "#1B3A4B", color="white", size=13, weight="semibold")
    _card(
        ax, 0.4, 3.9, 7.6, 3.4,
        "Raw row keeps missing lactate\n\n"
        "verification.ok = false\n"
        "reason: verification_failed\n"
        "route: human_review\n\n"
        "Imputed score may still exist.\n"
        "The route does not trust it as complete.",
        "#E6EEF4", size=12, weight="semibold",
    )
    _card(ax, 8.9, 7.6, 7.6, 0.7, "SWAPPED    impute → verify → score", "#8B3A3A", color="white", size=13, weight="semibold")
    _card(
        ax, 8.9, 3.9, 7.6, 3.4,
        "Numeric defaults fill first\n(lactate ← 1.0)\n\n"
        "verification.ok can become true\n"
        "the gap is no longer visible\n\n"
        "That is the H1 failure mode\nthe course is measuring.",
        "#F6EFE4", size=12, weight="semibold", edge="#8B3A3A", lw=1.4,
    )
    _card(
        ax, 0.4, 0.45, 16.1, 3.1,
        "Freshness fields (last_vital_hours_ago, last_visit_days_ago) are not rewritten by the numeric fill.\n"
        "Stale vitals and stale visits still fail verification under both orders.\n"
        "Only missingness that the defaults overwrite can disappear under the swap.",
        "#F7F5F2", size=12, weight="semibold", edge="#8A8175",
    )
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def draw_stress_bars(path: Path, report: dict) -> None:
    rows = report.get("stress_vignettes") or []
    labels = [r["patient_id"].replace("TEACH_", "") for r in rows]
    official = [0 if r["official"]["verification_ok"] else 1 for r in rows]
    swapped = [0 if r["swapped"]["verification_ok"] else 1 for r in rows]
    fig, axes = plt.subplots(1, 2, figsize=(12.4, 5.0), facecolor="white")
    x = range(len(labels))
    width = 0.38
    axes[0].bar([i - width / 2 for i in x], official, width, label="official fail", color="#1B3A4B")
    axes[0].bar([i + width / 2 for i in x], swapped, width, label="swapped fail", color="#C4A574")
    axes[0].set_xticks(list(x), labels, rotation=25, ha="right")
    axes[0].set_ylim(0, 1.25)
    axes[0].set_ylabel("verification failed (1=yes)")
    axes[0].set_title("Stress vignettes", loc="left", fontsize=12, fontweight="semibold")
    axes[0].legend(frameon=False, fontsize=8)

    hold = report.get("holdout_order_rates") or {}
    tracks = ["sepsis_sage", "cardioguard"]
    names = ["Sepsis-SAGE", "CardioGuard"]
    off = [(hold.get(t) or {}).get("official_verification_fail_rate") or 0 for t in tracks]
    sw = [(hold.get(t) or {}).get("swapped_verification_fail_rate") or 0 for t in tracks]
    axes[1].bar([i - width / 2 for i in range(2)], off, width, label="official", color="#1B3A4B")
    axes[1].bar([i + width / 2 for i in range(2)], sw, width, label="swapped", color="#C4A574")
    axes[1].set_xticks([0, 1], names)
    axes[1].set_ylim(0, 1)
    axes[1].set_ylabel("verification-fail rate")
    axes[1].set_title("Hold-out (≤60 rows)", loc="left", fontsize=12, fontweight="semibold")
    axes[1].legend(frameon=False, fontsize=8)
    fig.suptitle("Week 12  ·  does impute-first hide the trust gap?", fontsize=13, fontweight="semibold")
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def draw_agentic_vs_model(path: Path, report: dict) -> None:
    fig, ax = plt.subplots(figsize=(14.0, 6.8), facecolor="white")
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_title(
        "Week 12  ·  agentic path vs Week 6 model alone",
        loc="left", fontsize=16, fontweight="semibold", pad=12,
    )
    _card(ax, 0.4, 5.6, 7.2, 1.8, "MODEL ALONE\n\npredict_proba only\nno route · no verification flag", "#E6EEF4", size=13, weight="semibold")
    _card(ax, 8.4, 5.6, 7.2, 1.8, "AGENTIC (official)\n\nsame joblib + route + audit\nauto_acted false", "#F6EFE4", size=13, weight="semibold", edge="#6B4C2A", lw=1.4)
    _arrow(ax, (7.7, 6.5), (8.3, 6.5))
    lines = ["patient_id                  model p     agent route              agent adds route"]
    for row in report.get("agentic_vs_model") or []:
        mp = row.get("model_alone_probability")
        mp_s = f"{mp:.3f}" if isinstance(mp, float) else "none"
        lines.append(
            f"{row['patient_id']:<26} {mp_s:<10} {str(row.get('agent_route')):<22} {row.get('agent_adds_route')}"
        )
    ax.text(
        0.5, 0.6, "\n".join(lines),
        fontfamily="monospace", fontsize=10, va="bottom",
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#F7F5F2", edgecolor="#8A8175"),
    )
    fig.savefig(path, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def draw_week12_to_week13(path: Path) -> None:
    fig, ax = plt.subplots(figsize=(14.2, 7.2), facecolor="#F7F5F2")
    ax.set_xlim(0, 17)
    ax.set_ylim(0, 9)
    ax.axis("off")
    ax.set_title(
        "Architecture  ·  Week 12  →  Week 13",
        loc="left", fontsize=16, fontweight="semibold", pad=14,
    )
    _card(ax, 0.35, 7.5, 7.4, 0.7, "WEEK 12    evidence ready", "#1B3A4B", color="white", size=13, weight="semibold")
    for y, text in (
        (5.5, "Ablation JSON + charts\norder claim measured"),
        (3.5, "Stress vignettes\nincomplete / stale / missing tool"),
        (1.5, "Limitations paragraph\nCherecheș · FDA lifecycle"),
    ):
        _card(ax, 0.35, y, 7.4, 1.7, text, "#E6EEF4", size=12, weight="semibold")
    _arrow(ax, (8.0, 4.5), (9.35, 4.5))
    _card(ax, 9.55, 7.5, 7.1, 0.7, "WEEK 13    draft the talk", "#0F6E6E", color="white", size=13, weight="semibold")
    _card(
        ax, 9.55, 2.6, 7.1, 4.6,
        "PowerPoint from the outline\n\n"
        "Draft README for graders\n"
        "Comment the cited notebooks\n"
        "Rehearse 8–10 minutes\n\n"
        "Do not invent new AUROCs.\n"
        "Cite Week 6 / 10 / 11 / 12 files.",
        "#FFFFFF", size=12, weight="semibold", edge="#0F6E6E", lw=1.4,
    )
    fig.text(
        0.02, 0.02,
        "Week 13 assembles the submission draft. It does not re-open the order ablation study.",
        fontsize=10, color="#333333",
    )
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="#F7F5F2")
    plt.close(fig)


def draw_strip(path: Path) -> None:
    fig, ax = plt.subplots(figsize=(14.2, 5.4), facecolor="white")
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("Architecture strip  ·  Week 11  →  12  →  13", loc="left", fontsize=15, fontweight="semibold", pad=10)
    blocks = [
        (0.3, "#6B4C2A", "WEEK 11", "Human gate\n\nGradio A/M/D\nenterprise memo"),
        (5.15, "#1B3A4B", "WEEK 12", "Stress the claim\n\norder ablation\nstress vignettes"),
        (10.0, "#0F6E6E", "WEEK 13", "Draft submission\n\nPPT · README\nrehearsal"),
    ]
    for x, color, title, body in blocks:
        _card(ax, x, 4.7, 4.5, 0.7, title, color, color="white", size=13, weight="semibold")
        _card(ax, x, 1.2, 4.5, 3.2, body, "#F7F5F2", size=12, weight="semibold", edge=color, lw=1.4)
    _arrow(ax, (4.9, 2.7), (5.05, 2.7))
    _arrow(ax, (9.75, 2.7), (9.9, 2.7))
    ax.text(
        0.3, 0.35,
        "One lifecycle. Week 12 measures whether verify-before-impute still matters when the order is broken on purpose.",
        fontsize=11, color="#333333",
    )
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main() -> int:
    FIG.mkdir(parents=True, exist_ok=True)
    paths = {
        "26": FIG / "26_week11_to_week12_architecture.png",
        "27": FIG / "27_week12_order_ablation.png",
        "30": FIG / "30_week12_to_week13.png",
        "31": FIG / "31_week11_12_13_architecture_strip.png",
    }
    draw_week11_to_week12(paths["26"])
    draw_week11_to_week12(FIG / "24_week11_to_week12.png")  # older handoff filename
    draw_order_compare(paths["27"])
    draw_week12_to_week13(paths["30"])
    draw_strip(paths["31"])
    for p in paths.values():
        print(p)
    print(FIG / "24_week11_to_week12.png")

    if REPORT.is_file():
        report = json.loads(REPORT.read_text(encoding="utf-8"))
        p28 = FIG / "28_week12_stress_verification.png"
        p29 = FIG / "29_week12_agentic_vs_model.png"
        draw_stress_bars(p28, report)
        draw_agentic_vs_model(p29, report)
        print(p28)
        print(p29)
    else:
        print("[week12] figures 28–29 wait for scripts/week12_ablation.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
