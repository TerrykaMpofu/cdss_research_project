"""Matplotlib primitives for architecture / sequence diagrams."""

from __future__ import annotations

import textwrap
from typing import Iterable, List, Optional, Sequence, Tuple

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle
from matplotlib.figure import Figure
from matplotlib.axes import Axes

from src.viz.colors import INK, STAGE_LABELS, STAGE_ORDER, STAGES, WHITE


def new_figure(w: float, h: float, facecolor: str) -> Tuple[Figure, Axes]:
    fig, ax = plt.subplots(figsize=(w, h), dpi=160)
    fig.patch.set_facecolor(facecolor)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_axis_off()
    ax.set_facecolor(facecolor)
    return fig, ax


def wrapped(text: str, width: int = 28) -> str:
    return "\n".join(
        textwrap.fill(line, width=width, break_long_words=False, break_on_hyphens=False) if line else ""
        for line in text.split("\n")
    )


def rounded(
    ax: Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    facecolor: str,
    edgecolor: str,
    lw: float = 1.2,
    radius: float = 0.012,
) -> None:
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0.15,rounding_size={radius * 40}",
        linewidth=lw,
        facecolor=facecolor,
        edgecolor=edgecolor,
        mutation_aspect=0.6,
        zorder=2,
    )
    ax.add_patch(patch)


def header_box(
    ax: Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    lines: Sequence[str],
    header_color: str,
    body_color: str,
    edge_color: str,
    title_size: float = 8.0,
    body_size: float = 6.4,
    wrap: int = 24,
) -> None:
    """Box with a colored title bar and a list of body lines."""
    header_h = min(1.85, max(1.45, h * 0.22))
    body_h = h - header_h
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.02,rounding_size=0.28",
            linewidth=1.15,
            facecolor=body_color,
            edgecolor=edge_color,
            zorder=2,
        )
    )
    # Inset header bar so it sits inside the rounded outline
    inset = 0.12
    ax.add_patch(
        Rectangle(
            (x + inset, y + body_h),
            w - 2 * inset,
            header_h - inset,
            facecolor=header_color,
            edgecolor=header_color,
            zorder=3,
        )
    )
    ax.text(
        x + 0.55,
        y + body_h + (header_h - inset) / 2,
        title,
        ha="left",
        va="center",
        fontsize=title_size,
        color=WHITE,
        fontweight="bold",
        zorder=4,
        clip_on=True,
    )
    body = "\n".join(wrapped(line, wrap) for line in lines if line)
    ax.text(
        x + 0.5,
        y + body_h - 0.28,
        body,
        ha="left",
        va="top",
        fontsize=body_size,
        color=INK,
        linespacing=1.28,
        zorder=4,
        wrap=False,
    )


def simple_box(
    ax: Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    facecolor: str,
    edgecolor: str,
    fontsize: float = 7.0,
    fontcolor: str = INK,
    weight: str = "normal",
    wrap: int = 28,
) -> None:
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.08,rounding_size=0.35",
            linewidth=1.1,
            facecolor=facecolor,
            edgecolor=edgecolor,
            zorder=2,
        )
    )
    ax.text(
        x + w / 2,
        y + h / 2,
        wrapped(text, wrap),
        ha="center",
        va="center",
        fontsize=fontsize,
        color=fontcolor,
        fontweight=weight,
        zorder=4,
        linespacing=1.2,
    )


def diamond(
    ax: Axes,
    cx: float,
    cy: float,
    w: float,
    h: float,
    text: str,
    facecolor: str,
    edgecolor: str,
    fontsize: float = 6.5,
) -> None:
    pts = [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)]
    ax.add_patch(Polygon(pts, closed=True, facecolor=facecolor, edgecolor=edgecolor, linewidth=1.2, zorder=2))
    ax.text(cx, cy, wrapped(text, 16), ha="center", va="center", fontsize=fontsize, color=INK, zorder=4, fontweight="bold")


def arrow(
    ax: Axes,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    color: str,
    lw: float = 1.4,
) -> None:
    ax.add_patch(
        FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            arrowstyle="-|>",
            mutation_scale=11,
            linewidth=lw,
            color=color,
            zorder=3,
        )
    )


def chevron_row(ax: Axes, y: float, h: float = 4.6, labels: Optional[Sequence[str]] = None) -> None:
    """Numbered process chevrons across the page (the seven lifecycle stages)."""
    n = len(STAGE_ORDER)
    x0, total_w = 2.2, 95.6
    gap = 0.35
    cw = (total_w - gap * (n - 1)) / n
    tip = 1.15
    for i, key in enumerate(STAGE_ORDER):
        x = x0 + i * (cw + gap)
        color = STAGES[key]
        if i == n - 1:
            xs = [x, x + cw, x + cw, x]
            ys = [y, y, y + h, y + h]
        else:
            xs = [x, x + cw - tip, x + cw, x + cw - tip, x]
            ys = [y, y, y + h / 2, y + h, y + h]
        ax.add_patch(Polygon(list(zip(xs, ys)), closed=True, facecolor=color, edgecolor=WHITE, linewidth=0.8, zorder=2))
        label = STAGE_LABELS[key] if labels is None else labels[i]
        ax.text(
            x + (cw - (0 if i == n - 1 else tip)) / 2 + (0 if i == n - 1 else 0.15),
            y + h / 2,
            label,
            ha="center",
            va="center",
            fontsize=7.2,
            color=WHITE,
            fontweight="bold",
            zorder=4,
        )


def banner(ax: Axes, project: dict, y: float = 94.2, h: float = 5.2) -> None:
    ax.add_patch(Rectangle((1.5, y), 97.0, h, facecolor=project["header"], edgecolor=project["header"], zorder=2))
    ax.text(
        3.0,
        y + h / 2 + 0.55,
        project["name"],
        ha="left",
        va="center",
        fontsize=16,
        color=WHITE,
        fontweight="bold",
        zorder=4,
    )
    ax.text(
        3.0,
        y + h / 2 - 1.15,
        project.get("subtitle", ""),
        ha="left",
        va="center",
        fontsize=8.5,
        color="#F0E6E6",
        zorder=4,
    )


def footer_legend(ax: Axes, y: float = 1.3) -> None:
    ax.text(2.2, y + 1.7, "Color key (same on every figure)", fontsize=7.5, fontweight="bold", color=INK)
    x = 2.2
    for key in STAGE_ORDER:
        ax.add_patch(Rectangle((x, y), 1.5, 1.15, facecolor=STAGES[key], edgecolor=STAGES[key], zorder=2))
        ax.text(x + 1.75, y + 0.55, STAGE_LABELS[key].split(". ", 1)[-1], fontsize=6.2, va="center", color=INK)
        x += 13.4


def save(fig: Figure, path, tight: bool = True) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=170, bbox_inches="tight" if tight else None, facecolor=fig.get_facecolor())
    plt.close(fig)
