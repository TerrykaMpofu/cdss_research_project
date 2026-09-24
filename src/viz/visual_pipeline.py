"""
Object-heavy visual pipelines for Sepsis-SAGE and CardioGuard.

Nine stations (Data → Verify → Clean → Agents → LLM → GUI → Train → Test →
Metrics). Short labels, drawn pictograms, shared stage colors.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Sequence

import numpy as np
from matplotlib.axes import Axes
from matplotlib.patches import (
    Circle,
    Ellipse,
    FancyBboxPatch,
    Polygon,
    Rectangle,
    Wedge,
)

from src.viz.colors import AGENT, CARDIO, HITL, SEPSIS, STAGES, WHITE
from src.viz.draw import new_figure, save


# ---------------------------------------------------------------------------
# primitives
# ---------------------------------------------------------------------------

def _shadow(ax: Axes, x: float, y: float, w: float, h: float) -> None:
    ax.add_patch(
        FancyBboxPatch(
            (x + 0.28, y - 0.32),
            w,
            h,
            boxstyle="round,pad=0.12,rounding_size=0.7",
            linewidth=0,
            facecolor="#1B1B1B18",
            edgecolor="none",
            zorder=1,
        )
    )


def station(ax: Axes, x: float, y: float, w: float, h: float, color: str, title: str, n: int) -> None:
    _shadow(ax, x, y, w, h)
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.12,rounding_size=0.7",
            linewidth=1.35,
            facecolor=WHITE,
            edgecolor=color,
            zorder=2,
        )
    )
    ax.add_patch(Rectangle((x + 0.18, y + 0.35), 0.42, h - 0.7, facecolor=color, edgecolor="none", zorder=3))
    ax.add_patch(Circle((x + 2.15, y + h - 1.55), 0.78, facecolor=color, edgecolor="none", zorder=4))
    ax.text(x + 2.15, y + h - 1.55, str(n), ha="center", va="center", fontsize=9.5, color=WHITE, fontweight="bold", zorder=5)
    ax.text(x + 3.25, y + h - 1.55, title, ha="left", va="center", fontsize=11, color=color, fontweight="bold", zorder=5)


def chevron(ax: Axes, x: float, y: float, color: str, direction: str = "right") -> None:
    if direction == "down":
        pts = [(x - 0.72, y), (x, y - 1.35), (x + 0.72, y)]
    elif direction == "left":
        pts = [(x, y - 0.72), (x - 1.35, y), (x, y + 0.72)]
    else:
        pts = [(x, y - 0.72), (x + 1.35, y), (x, y + 0.72)]
    ax.add_patch(Polygon(pts, closed=True, facecolor=color, edgecolor="none", zorder=6))


def ehr_rows(ax: Axes, x: float, y: float, color: str) -> None:
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            10.6,
            4.15,
            boxstyle="round,pad=0.04,rounding_size=0.18",
            facecolor="#F4F7F8",
            edgecolor=color,
            lw=0.9,
            zorder=5,
        )
    )
    for i in range(3):
        yy = y + 2.95 - i * 1.05
        ax.add_patch(Circle((x + 0.85, yy + 0.28), 0.28, facecolor=color if i < 2 else "#D0D5DD", zorder=6))
        ax.add_patch(Rectangle((x + 1.5, yy + 0.12), 8.2, 0.32, facecolor="#D9DEE5" if i == 2 else color, alpha=0.35 if i < 2 else 1.0, zorder=6))


def medal(ax: Axes, cx: float, cy: float, color: str) -> None:
    ax.add_patch(Polygon([(cx - 0.85, cy + 1.85), (cx - 0.22, cy + 0.45), (cx - 0.55, cy + 2.05)], closed=True, facecolor="#C9A227", zorder=5))
    ax.add_patch(Polygon([(cx + 0.85, cy + 1.85), (cx + 0.22, cy + 0.45), (cx + 0.55, cy + 2.05)], closed=True, facecolor="#E0C354", zorder=5))
    ax.add_patch(Circle((cx, cy), 1.35, facecolor=color, edgecolor=WHITE, lw=0.8, zorder=6))
    ax.add_patch(Circle((cx, cy), 0.55, facecolor="#F7E7A8", zorder=7))


def cylinder(ax: Axes, cx: float, cy: float, w: float, h: float, color: str, tag: str = "") -> None:
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, facecolor=color, edgecolor="none", zorder=4, alpha=0.94))
    ax.add_patch(Ellipse((cx, cy - h / 2), w, w * 0.36, facecolor=color, edgecolor=WHITE, linewidth=0.55, zorder=5, alpha=0.82))
    ax.add_patch(Ellipse((cx, cy + h / 2), w, w * 0.38, facecolor=color, edgecolor=WHITE, linewidth=0.7, zorder=5))
    if tag:
        ax.text(cx, cy + 0.08, tag, ha="center", va="center", fontsize=6.2, color=WHITE, fontweight="bold", zorder=6)


def shield(ax: Axes, cx: float, cy: float, s: float, color: str) -> None:
    pts = [
        (cx, cy + s * 0.88),
        (cx + s * 0.64, cy + s * 0.46),
        (cx + s * 0.56, cy - s * 0.12),
        (cx, cy - s * 0.88),
        (cx - s * 0.56, cy - s * 0.12),
        (cx - s * 0.64, cy + s * 0.46),
    ]
    ax.add_patch(Polygon(pts, closed=True, facecolor=color, edgecolor=WHITE, linewidth=1.0, zorder=5))
    ax.plot(
        [cx - s * 0.22, cx - 0.02, cx + s * 0.30],
        [cy, cy - s * 0.22, cy + s * 0.34],
        color=WHITE,
        lw=2.15,
        zorder=6,
        solid_capstyle="round",
    )


def funnel(ax: Axes, cx: float, cy: float, color: str) -> None:
    top = [(cx - 3.2, cy + 2.15), (cx + 3.2, cy + 2.15), (cx + 0.72, cy - 0.2), (cx - 0.72, cy - 0.2)]
    ax.add_patch(Polygon(top, closed=True, facecolor=color, edgecolor=WHITE, lw=0.8, zorder=5))
    stem = [(cx - 0.62, cy - 0.2), (cx + 0.62, cy - 0.2), (cx + 0.45, cy - 2.25), (cx - 0.45, cy - 2.25)]
    ax.add_patch(Polygon(stem, closed=True, facecolor=color, edgecolor=WHITE, lw=0.8, zorder=5, alpha=0.88))
    ax.add_patch(Ellipse((cx, cy - 2.55), 1.45, 0.48, facecolor=color, edgecolor="none", zorder=5, alpha=0.7))
    for dx in (-1.6, 0.0, 1.6):
        ax.add_patch(Circle((cx + dx, cy + 2.55), 0.28, facecolor=color, zorder=6, alpha=0.85))


def waveform(ax: Axes, x0: float, y0: float, color: str, width: float = 14.0) -> None:
    xs = np.linspace(x0, x0 + width, 110)
    ys = y0 + 0.42 * np.sin(2.2 * (xs - x0)) + 0.18 * np.sin(6.4 * (xs - x0))
    i = int(0.28 * len(xs))
    ys[i : i + 4] += np.array([0.15, 1.45, -0.7, 0.2])
    ax.plot(xs, ys, color=color, lw=2.05, zorder=6, solid_capstyle="round")


def heart(ax: Axes, cx: float, cy: float, s: float, color: str) -> None:
    ax.add_patch(Circle((cx - s * 0.28, cy + s * 0.14), s * 0.34, facecolor=color, edgecolor="none", zorder=5))
    ax.add_patch(Circle((cx + s * 0.28, cy + s * 0.14), s * 0.34, facecolor=color, edgecolor="none", zorder=5))
    ax.add_patch(
        Polygon(
            [(cx - s * 0.62, cy + s * 0.06), (cx + s * 0.62, cy + s * 0.06), (cx, cy - s * 0.72)],
            closed=True,
            facecolor=color,
            edgecolor="none",
            zorder=5,
        )
    )


def pills(ax: Axes, cx: float, cy: float) -> None:
    ax.add_patch(
        FancyBboxPatch(
            (cx - 2.15, cy - 0.42),
            1.95,
            0.84,
            boxstyle="round,pad=0.02,rounding_size=0.42",
            facecolor="#C44536",
            edgecolor="none",
            zorder=5,
        )
    )
    ax.add_patch(
        FancyBboxPatch(
            (cx + 0.15, cy - 0.42),
            1.95,
            0.84,
            boxstyle="round,pad=0.02,rounding_size=0.42",
            facecolor="#1D4E89",
            edgecolor="none",
            zorder=5,
        )
    )
    ax.plot([cx - 1.18, cx - 1.18], [cy - 0.42, cy + 0.42], color=WHITE, lw=1.35, zorder=6)


def hospital(ax: Axes, cx: float, cy: float, color: str) -> None:
    ax.add_patch(Rectangle((cx - 2.05, cy - 2.05), 4.1, 4.15, facecolor=color, edgecolor="none", zorder=5))
    ax.add_patch(Rectangle((cx - 0.38, cy + 0.25), 0.76, 1.55, facecolor=WHITE, zorder=6))
    ax.add_patch(Rectangle((cx - 0.95, cy + 0.72), 1.9, 0.62, facecolor=WHITE, zorder=6))
    for i in range(2):
        for j in range(2):
            ax.add_patch(
                Rectangle((cx - 1.65 + i * 1.9, cy - 1.75 + j * 0.9), 0.65, 0.55, facecolor=WHITE, alpha=0.9, zorder=6)
            )


def magnifier(ax: Axes, cx: float, cy: float, color: str) -> None:
    ax.add_patch(Circle((cx, cy + 0.25), 1.05, facecolor="#F4F7FA", edgecolor=color, lw=2.05, zorder=5))
    ax.plot([cx + 0.78, cx + 1.65], [cy - 0.48, cy - 1.45], color=color, lw=2.3, zorder=6, solid_capstyle="round")


def clipboard(ax: Axes, x: float, y: float, color: str) -> None:
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            5.4,
            6.4,
            boxstyle="round,pad=0.04,rounding_size=0.28",
            facecolor="#F7F8FA",
            edgecolor=color,
            lw=1.2,
            zorder=5,
        )
    )
    ax.add_patch(FancyBboxPatch((x + 1.7, y + 5.95), 2.0, 0.7, boxstyle="round,pad=0.02,rounding_size=0.14", facecolor=color, zorder=6))
    for i in range(3):
        yy = y + 4.25 - i * 1.4
        ax.add_patch(Circle((x + 1.05, yy + 0.28), 0.38, facecolor=color, zorder=6))
        ax.plot([x + 0.88, x + 1.02, x + 1.24], [yy + 0.28, yy + 0.12, yy + 0.46], color=WHITE, lw=1.35, zorder=7, solid_capstyle="round")
        ax.add_patch(Rectangle((x + 1.7, yy + 0.1), 2.9, 0.38, facecolor="#D9DEE5", zorder=6))


def impute_grid(ax: Axes, x: float, y: float, color: str) -> None:
    filled = {(0, 0), (0, 2), (0, 3), (1, 1), (1, 3), (2, 0), (2, 1), (2, 2), (3, 1), (3, 2)}
    for r in range(4):
        for c in range(4):
            fc = color if (r, c) in filled else "#E6EAF0"
            ax.add_patch(Rectangle((x + c * 1.45, y + (3 - r) * 1.3), 1.25, 1.12, facecolor=fc, edgecolor=WHITE, lw=0.7, zorder=5))


def hexagon(ax: Axes, cx: float, cy: float, s: float, color: str) -> None:
    pts = [(cx + s * np.cos(a), cy + s * 0.86 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 7)]
    ax.add_patch(Polygon(pts, closed=True, facecolor=color, edgecolor=WHITE, lw=0.7, zorder=5))


def agent_graph(ax: Axes, x0: float, y0: float, colors: Sequence[str]) -> None:
    pos = [(x0 + c * 2.85, y0 - r * 3.15) for r in range(2) for c in range(4)]
    links = [(0, 1), (1, 2), (2, 3), (3, 7), (7, 6), (6, 5), (5, 4), (4, 0)]
    for a, b in links:
        ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]], color="#C5CDD6", lw=1.55, zorder=4)
    for (cx, cy), c in zip(pos, colors):
        hexagon(ax, cx, cy, 0.95, c)


def diamond_node(ax: Axes, cx: float, cy: float, color: str) -> None:
    s = 1.05
    pts = [(cx, cy + s), (cx + s * 0.82, cy), (cx, cy - s), (cx - s * 0.82, cy)]
    ax.add_patch(Polygon(pts, closed=True, facecolor="#FDEBD0", edgecolor=color, lw=1.35, zorder=5))


def go_stop(ax: Axes, x: float, y: float) -> None:
    ax.add_patch(Circle((x, y), 1.15, facecolor=HITL, edgecolor="none", zorder=5))
    ax.add_patch(Polygon([(x - 0.28, y - 0.58), (x - 0.28, y + 0.58), (x + 0.68, y)], closed=True, facecolor=WHITE, zorder=6))
    ang = np.linspace(np.pi / 8, 2 * np.pi + np.pi / 8, 9)
    pts = [(x + 5.4 + 1.2 * np.cos(a), y + 1.2 * np.sin(a)) for a in ang]
    ax.add_patch(Polygon(pts, closed=True, facecolor=AGENT, edgecolor="none", zorder=5))
    ax.plot([x + 4.95, x + 5.85], [y, y], color=WHITE, lw=2.4, zorder=6, solid_capstyle="round")


def bubbles(ax: Axes, cx: float, cy: float, color: str) -> None:
    ax.add_patch(
        FancyBboxPatch(
            (cx - 3.15, cy + 0.2),
            4.3,
            2.35,
            boxstyle="round,pad=0.08,rounding_size=0.55",
            facecolor=color,
            edgecolor="none",
            zorder=5,
        )
    )
    for i in range(3):
        ax.add_patch(Circle((cx - 2.15 + i * 0.7, cy + 1.35), 0.2, facecolor=WHITE, zorder=6))
    ax.add_patch(
        FancyBboxPatch(
            (cx - 0.2, cy - 2.35),
            3.55,
            1.85,
            boxstyle="round,pad=0.08,rounding_size=0.5",
            facecolor="#EEF2F6",
            edgecolor=color,
            lw=1.1,
            zorder=5,
        )
    )


def cloud(ax: Axes, cx: float, cy: float, color: str) -> None:
    ax.add_patch(Ellipse((cx, cy), 4.4, 1.95, facecolor=color, edgecolor="none", zorder=5))
    ax.add_patch(Circle((cx - 1.2, cy + 0.28), 0.92, facecolor=color, zorder=5))
    ax.add_patch(Circle((cx + 0.45, cy + 0.55), 1.12, facecolor=color, zorder=5))
    ax.add_patch(Circle((cx + 1.45, cy + 0.12), 0.72, facecolor=color, zorder=5))


def cubes(ax: Axes, x: float, y: float, colors: Sequence[str]) -> None:
    for i, c in enumerate(colors):
        ax.add_patch(
            FancyBboxPatch(
                (x + i * 3.05, y),
                2.55,
                2.55,
                boxstyle="round,pad=0.04,rounding_size=0.28",
                facecolor=c,
                edgecolor="none",
                zorder=5,
            )
        )


def window(ax: Axes, x: float, y: float, w: float, h: float, accent: str) -> None:
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.04,rounding_size=0.28",
            facecolor="#F4F6F8",
            edgecolor=accent,
            lw=1.35,
            zorder=5,
        )
    )
    ax.add_patch(Rectangle((x, y + h - 0.78), w, 0.78, facecolor=accent, zorder=6))
    for i, c in enumerate(["#E85D5D", "#E0C354", "#5CB85C"]):
        ax.add_patch(Circle((x + 0.52 + i * 0.5, y + h - 0.39), 0.14, facecolor=c, zorder=7))
    ax.add_patch(Rectangle((x, y), w * 0.28, h - 0.78, facecolor="#DEE4EA", zorder=6))
    for i in range(4):
        ax.add_patch(Rectangle((x + 0.35, y + h - 2.15 - i * 1.35), w * 0.22, 0.85, facecolor=WHITE, zorder=7))
        ax.add_patch(Circle((x + 0.75, y + h - 1.72 - i * 1.35), 0.22, facecolor="#9AA3AF", zorder=8))
    ax.add_patch(Circle((x + w * 0.52, y + h * 0.58), 1.45, facecolor="#D9DEE5", zorder=6))
    ax.add_patch(Circle((x + w * 0.52, y + h * 0.64), 0.62, facecolor="#9AA3AF", zorder=7))
    ax.add_patch(Wedge((x + w * 0.78, y + h * 0.58), 1.55, 0, 180, facecolor="#E8ECF0", zorder=6))
    ax.add_patch(Wedge((x + w * 0.78, y + h * 0.58), 1.55, 50, 180, facecolor=accent, zorder=7))
    ax.add_patch(Circle((x + w * 0.78, y + h * 0.58), 0.62, facecolor=WHITE, zorder=8))
    ax.add_patch(Rectangle((x + w * 0.38, y + 0.95), w * 0.26, 0.78, facecolor=HITL, zorder=6))
    ax.add_patch(Rectangle((x + w * 0.68, y + 0.95), w * 0.26, 0.78, facecolor=AGENT, zorder=6))
    ax.add_patch(Rectangle((x + w * 0.38, y + 0.28), w * 0.56, 0.45, facecolor="#C5CDD6", zorder=6))


def laptop(ax: Axes, x: float, y: float, w: float, h: float, accent: str) -> None:
    window(ax, x + 0.55, y + 1.05, w - 1.1, h - 1.05, accent)
    ax.add_patch(
        Polygon(
            [(x, y + 1.05), (x + w, y + 1.05), (x + w + 0.55, y), (x - 0.55, y)],
            closed=True,
            facecolor="#3D4A5C",
            edgecolor="none",
            zorder=7,
        )
    )
    ax.add_patch(Rectangle((x + w * 0.38, y + 0.22), w * 0.24, 0.28, facecolor="#6B7787", zorder=8))


def model_stack(ax: Axes, x: float, y: float, labels: Sequence[str], colors: Sequence[str]) -> None:
    for i, (lab, c) in enumerate(zip(labels, colors)):
        yy = y + (len(labels) - 1 - i) * 1.7
        ax.add_patch(
            FancyBboxPatch(
                (x, yy),
                9.2,
                1.45,
                boxstyle="round,pad=0.04,rounding_size=0.28",
                facecolor=c,
                edgecolor=WHITE,
                lw=0.8,
                zorder=5,
            )
        )
        ax.text(x + 4.6, yy + 0.72, lab, ha="center", va="center", fontsize=8.4, color=WHITE, fontweight="bold", zorder=6)


def net(ax: Axes, cx: float, cy: float, color: str) -> None:
    left = [(cx - 1.55, cy + 0.95), (cx - 1.55, cy), (cx - 1.55, cy - 0.95)]
    mid = [(cx, cy + 0.52), (cx, cy - 0.52)]
    right = [(cx + 1.55, cy)]
    for a in left:
        for b in mid:
            ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=0.75, alpha=0.55, zorder=5)
    for a in mid:
        ax.plot([a[0], right[0][0]], [a[1], right[0][1]], color=color, lw=0.75, alpha=0.55, zorder=5)
    for px, py in left + mid + right:
        ax.add_patch(Circle((px, py), 0.22, facecolor=color, edgecolor=WHITE, lw=0.55, zorder=6))


def pie(ax: Axes, cx: float, cy: float, r: float, color: str, frac: float = 0.75) -> None:
    ax.add_patch(Wedge((cx, cy), r, 90, 90 + 360 * frac, facecolor=color, edgecolor=WHITE, lw=0.6, zorder=5))
    ax.add_patch(Wedge((cx, cy), r, 90 + 360 * frac, 450, facecolor="#D5DBE3", edgecolor=WHITE, lw=0.6, zorder=5))


def checks(ax: Axes, x: float, y: float, color: str, n: int = 3) -> None:
    for i in range(n):
        yy = y + (n - 1 - i) * 2.05
        ax.add_patch(
            FancyBboxPatch((x, yy), 1.15, 1.15, boxstyle="round,pad=0.02,rounding_size=0.18", facecolor=color, edgecolor="none", zorder=5)
        )
        ax.plot([x + 0.25, x + 0.48, x + 0.88], [yy + 0.58, yy + 0.28, yy + 0.82], color=WHITE, lw=2.0, zorder=6, solid_capstyle="round")
        ax.add_patch(
            FancyBboxPatch(
                (x + 1.5, yy + 0.22),
                6.4,
                0.72,
                boxstyle="round,pad=0.02,rounding_size=0.14",
                facecolor="#EEF0F3",
                edgecolor="none",
                zorder=5,
            )
        )


def folder(ax: Axes, cx: float, cy: float, color: str) -> None:
    ax.add_patch(
        Polygon(
            [(cx - 2.35, cy + 0.85), (cx - 0.35, cy + 0.85), (cx + 0.15, cy + 1.65), (cx - 2.35, cy + 1.65)],
            closed=True,
            facecolor=color,
            zorder=5,
            alpha=0.75,
        )
    )
    ax.add_patch(
        FancyBboxPatch(
            (cx - 2.35, cy - 1.55),
            4.7,
            2.55,
            boxstyle="round,pad=0.04,rounding_size=0.22",
            facecolor=color,
            edgecolor="none",
            zorder=5,
        )
    )


def confusion(ax: Axes, x: float, y: float, color: str) -> None:
    pal = [color, "#E4E8EE", "#E4E8EE", color]
    s = 2.15
    k = 0
    for r in range(2):
        for c in range(2):
            ax.add_patch(Rectangle((x + c * s, y + (1 - r) * s), s * 0.9, s * 0.9, facecolor=pal[k], edgecolor=WHITE, lw=0.9, zorder=5))
            k += 1


def gauge(ax: Axes, cx: float, cy: float, color: str, value: float = 0.72) -> None:
    ax.add_patch(Wedge((cx, cy), 2.35, 0, 180, facecolor="#E8ECF0", edgecolor="none", zorder=5))
    ax.add_patch(Wedge((cx, cy), 2.35, 180 - 180 * value, 180, facecolor=color, edgecolor="none", zorder=6))
    ax.add_patch(Circle((cx, cy), 1.05, facecolor=WHITE, zorder=7))
    ax.text(cx, cy - 0.02, f"{int(value * 100)}", ha="center", va="center", fontsize=10.5, fontweight="bold", color=color, zorder=8)


def bars(ax: Axes, x: float, y: float, heights: Iterable[float], colors: Sequence[str]) -> None:
    for i, (h, c) in enumerate(zip(heights, colors)):
        ax.add_patch(Rectangle((x + i * 1.35, y), 1.05, 4.2 * h, facecolor=c, edgecolor="none", zorder=5))


def roc(ax: Axes, x: float, y: float, w: float, h: float, color: str) -> None:
    ax.plot([x, x, x + w], [y + h, y, y], color="#98A2B3", lw=1.05, zorder=5, solid_capstyle="round")
    xs = np.linspace(0, 1, 36)
    ys = 1 - (1 - xs) ** 2.35
    ax.plot(x + xs * w, y + ys * h, color=color, lw=2.15, zorder=6)
    ax.plot([x, x + w], [y, y + h], color="#D0D5DD", lw=0.8, ls="--", zorder=5)


def clock(ax: Axes, cx: float, cy: float, color: str) -> None:
    ax.add_patch(Circle((cx, cy), 0.95, facecolor=WHITE, edgecolor=color, lw=1.7, zorder=5))
    ax.plot([cx, cx], [cy, cy + 0.5], color=color, lw=1.7, zorder=6, solid_capstyle="round")
    ax.plot([cx, cx + 0.42], [cy, cy - 0.1], color=color, lw=1.7, zorder=6, solid_capstyle="round")


def calendar(ax: Axes, x: float, y: float, color: str) -> None:
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            8.4,
            8.2,
            boxstyle="round,pad=0.05,rounding_size=0.28",
            facecolor=WHITE,
            edgecolor=color,
            lw=1.25,
            zorder=5,
        )
    )
    ax.add_patch(Rectangle((x, y + 6.7), 8.4, 1.5, facecolor=color, zorder=6))
    rng = np.array([1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 1, 0, 0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1])
    k = 0
    for r in range(4):
        for c in range(7):
            if k >= len(rng):
                break
            xx, yy = x + 0.7 + c * 1.05, y + 5.35 - r * 1.25
            fc = color if rng[k] else "#E4E8EE"
            ax.add_patch(Circle((xx, yy), 0.28, facecolor=fc, zorder=6))
            k += 1


def vial(ax: Axes, cx: float, cy: float, color: str) -> None:
    ax.add_patch(Rectangle((cx - 0.4, cy + 1.65), 0.8, 0.55, facecolor=color, zorder=6))
    ax.add_patch(
        FancyBboxPatch(
            (cx - 0.58, cy - 2.05),
            1.16,
            3.75,
            boxstyle="round,pad=0.03,rounding_size=0.35",
            facecolor="#F4F6F8",
            edgecolor=color,
            lw=1.1,
            zorder=5,
        )
    )
    ax.add_patch(Rectangle((cx - 0.58, cy - 2.05), 1.16, 1.9, facecolor=color, zorder=6, alpha=0.92))


def sparkles(ax: Axes, cx: float, cy: float, color: str) -> None:
    for dx, dy, s in ((-1.7, 1.1, 0.22), (1.55, 1.35, 0.16), (1.9, 0.15, 0.2)):
        ax.add_patch(Circle((cx + dx, cy + dy), s, facecolor=color, zorder=6))


# ---------------------------------------------------------------------------
# layout
# ---------------------------------------------------------------------------

TITLES = ["Data", "Verify", "Clean", "Agents", "LLM", "GUI", "Train", "Test", "Metrics"]
STAGE_COLORS = [
    STAGES["data"],
    STAGES["environment"],
    STAGES["preprocess"],
    AGENT,
    STAGES["train"],
    HITL,
    STAGES["train"],
    STAGES["test"],
    STAGES["evaluate"],
]
AGENT_COLORS = [
    STAGES["data"],
    STAGES["preprocess"],
    STAGES["train"],
    STAGES["validate"],
    AGENT,
    STAGES["test"],
    STAGES["evaluate"],
    HITL,
]


def _grid() -> list:
    """Station boxes in pipeline order. Row 2 is reversed (snake)."""
    w, h = 28.4, 24.4
    xs = [3.5, 35.8, 68.1]
    ys = [65.2, 35.6, 6.0]
    pos = {
        0: (xs[0], ys[0], w, h),
        1: (xs[1], ys[0], w, h),
        2: (xs[2], ys[0], w, h),
        3: (xs[2], ys[1], w, h),  # Agents under Clean
        4: (xs[1], ys[1], w, h),  # LLM
        5: (xs[0], ys[1], w, h),  # GUI under Data
        6: (xs[0], ys[2], w, h),  # Train under GUI
        7: (xs[1], ys[2], w, h),
        8: (xs[2], ys[2], w, h),
    }
    return [pos[i] for i in range(9)]


def _arrows(ax: Axes, cells, color: str) -> None:
    for a, b in ((0, 1), (1, 2), (6, 7), (7, 8)):
        xa, ya, wa, ha = cells[a]
        chevron(ax, xa + wa + 0.7, ya + ha / 2, color, "right")
    for a, b in ((3, 4), (4, 5)):
        xa, ya, _wa, ha = cells[a]
        chevron(ax, xa - 0.7, ya + ha / 2, color, "left")
    for a, _b in ((2, 3), (5, 6)):
        xa, ya, wa, _ha = cells[a]
        chevron(ax, xa + wa / 2, ya - 0.35, color, "down")


def _banner(ax: Axes, project: dict) -> None:
    ax.add_patch(Rectangle((2.0, 93.2), 96.0, 5.2, facecolor=project["header"], zorder=2))
    ax.text(3.4, 96.35, project["name"], color=WHITE, fontsize=18, fontweight="bold", va="center", zorder=4)
    ax.text(3.4, 94.25, project.get("subtitle", ""), color="#F0E6E6", fontsize=8.4, va="center", zorder=4)


def _stations(ax: Axes, cells) -> None:
    for i, ((x, y, w, h), t, c) in enumerate(zip(cells, TITLES, STAGE_COLORS)):
        station(ax, x, y, w, h, c, t, i + 1)


# ---------------------------------------------------------------------------
# project figures
# ---------------------------------------------------------------------------

def figure_sepsis_visual(out: Path) -> Path:
    fig, ax = new_figure(21.0, 13.6, SEPSIS["page"])
    _banner(ax, SEPSIS)
    cells = _grid()
    _stations(ax, cells)

    x, y, *_ = cells[0]
    cylinder(ax, x + 6.8, y + 15.0, 4.1, 6.2, STAGES["data"], "MIMIC")
    cylinder(ax, x + 12.4, y + 13.8, 3.4, 5.0, "#2A9D8F", "A")
    cylinder(ax, x + 17.4, y + 13.8, 3.4, 5.0, "#1B7A6E", "B")
    hospital(ax, x + 23.2, y + 14.4, SEPSIS["accent"])
    waveform(ax, x + 4.6, y + 9.75, SEPSIS["accent"], width=20.5)
    ehr_rows(ax, x + 4.4, y + 3.05, STAGES["data"])

    x, y, *_ = cells[1]
    shield(ax, x + 8.4, y + 14.6, 3.7, STAGES["environment"])
    magnifier(ax, x + 16.0, y + 15.4, STAGES["environment"])
    clock(ax, x + 21.8, y + 15.4, STAGES["environment"])
    clipboard(ax, x + 14.8, y + 3.2, STAGES["environment"])

    x, y, *_ = cells[2]
    funnel(ax, x + 9.4, y + 14.6, STAGES["preprocess"])
    impute_grid(ax, x + 4.2, y + 3.3, STAGES["preprocess"])
    for i, c in enumerate(["#1488A8", "#1B9A8A", "#4A6FA5"]):
        ax.add_patch(Circle((x + 17.4 + i * 3.05, y + 12.2), 1.28, facecolor=c, zorder=5))

    x, y, *_ = cells[3]
    agent_graph(ax, x + 6.6, y + 17.0, AGENT_COLORS)
    diamond_node(ax, x + 14.2, y + 8.2, SEPSIS["accent"])
    go_stop(ax, x + 8.6, y + 4.85)

    x, y, *_ = cells[4]
    cloud(ax, x + 14.4, y + 16.8, STAGES["train"])
    sparkles(ax, x + 14.4, y + 17.0, "#C4B5FD")
    bubbles(ax, x + 14.4, y + 11.2, STAGES["train"])
    cubes(ax, x + 8.2, y + 4.2, [STAGES["train"], "#8B5CF6", "#4C1D95"])

    x, y, *_ = cells[5]
    laptop(ax, x + 3.6, y + 3.35, 21.6, 16.6, HITL)

    x, y, *_ = cells[6]
    model_stack(ax, x + 3.6, y + 6.4, ["XGB", "RF", "LR", "MLP"], [STAGES["train"], "#8B5CF6", "#6D28D9", "#4C1D95"])
    net(ax, x + 20.4, y + 16.0, STAGES["train"])
    pie(ax, x + 20.4, y + 9.6, 2.45, STAGES["train"], 0.75)

    x, y, *_ = cells[7]
    folder(ax, x + 8.2, y + 16.4, STAGES["test"])
    medal(ax, x + 20.6, y + 16.2, STAGES["test"])
    checks(ax, x + 12.4, y + 7.4, STAGES["test"], n=3)
    confusion(ax, x + 4.6, y + 3.15, STAGES["test"])

    x, y, *_ = cells[8]
    gauge(ax, x + 9.2, y + 13.8, STAGES["evaluate"], 0.78)
    roc(ax, x + 15.4, y + 11.2, 9.6, 7.4, STAGES["evaluate"])
    bars(ax, x + 7.8, y + 3.6, [0.86, 0.54, 0.72], [STAGES["evaluate"], STAGES["test"], AGENT])

    _arrows(ax, cells, SEPSIS["arrow"])
    path = out / "08_sepsis_sage_visual_pipeline.png"
    save(fig, path)
    return path


def figure_cardio_visual(out: Path) -> Path:
    fig, ax = new_figure(21.0, 13.6, CARDIO["page"])
    _banner(ax, CARDIO)
    cells = _grid()
    _stations(ax, cells)

    x, y, *_ = cells[0]
    cylinder(ax, x + 6.6, y + 13.8, 4.0, 6.0, STAGES["data"], "UCI")
    cylinder(ax, x + 12.6, y + 12.8, 3.6, 5.2, CARDIO["accent"], "C")
    heart(ax, x + 20.8, y + 15.0, 3.15, SEPSIS["accent"])
    pills(ax, x + 20.6, y + 8.8)
    ehr_rows(ax, x + 4.4, y + 3.15, STAGES["data"])

    x, y, *_ = cells[1]
    shield(ax, x + 8.0, y + 13.6, 4.0, STAGES["environment"])
    magnifier(ax, x + 15.2, y + 15.2, STAGES["environment"])
    calendar(ax, x + 15.6, y + 3.3, STAGES["environment"])

    x, y, *_ = cells[2]
    funnel(ax, x + 9.2, y + 14.8, STAGES["preprocess"])
    impute_grid(ax, x + 4.0, y + 3.3, STAGES["preprocess"])
    for i, c in enumerate(["#1D4E89", "#C44536", "#2A9D8F"]):
        vial(ax, x + 17.0 + i * 3.15, y + 11.6, c)

    x, y, *_ = cells[3]
    agent_graph(ax, x + 6.6, y + 17.0, AGENT_COLORS)
    diamond_node(ax, x + 14.2, y + 8.2, CARDIO["accent"])
    pills(ax, x + 21.6, y + 8.2)
    go_stop(ax, x + 8.6, y + 4.85)

    x, y, *_ = cells[4]
    cloud(ax, x + 14.4, y + 16.8, CARDIO["accent"])
    sparkles(ax, x + 14.4, y + 17.0, "#7BA3C9")
    bubbles(ax, x + 14.4, y + 11.2, CARDIO["accent"])
    cubes(ax, x + 8.2, y + 4.2, [CARDIO["accent"], "#4A6FA5", "#1D4E89"])

    x, y, *_ = cells[5]
    laptop(ax, x + 3.6, y + 3.35, 21.6, 16.6, CARDIO["accent"])

    x, y, *_ = cells[6]
    model_stack(ax, x + 3.5, y + 7.4, ["RF", "LR", "XGB"], [STAGES["train"], "#8B5CF6", "#6D28D9"])
    ax.add_patch(Circle((x + 20.6, y + 16.0), 2.7, facecolor=CARDIO["header"], zorder=5))
    ax.text(x + 20.6, y + 16.0, "PCE", ha="center", va="center", color=WHITE, fontsize=12, fontweight="bold", zorder=6)
    pie(ax, x + 20.6, y + 9.2, 2.4, STAGES["train"], 0.75)

    x, y, *_ = cells[7]
    folder(ax, x + 8.2, y + 16.4, STAGES["test"])
    medal(ax, x + 20.6, y + 16.2, STAGES["test"])
    checks(ax, x + 12.4, y + 7.4, STAGES["test"], n=3)
    confusion(ax, x + 4.6, y + 3.15, STAGES["test"])

    x, y, *_ = cells[8]
    gauge(ax, x + 9.2, y + 13.8, CARDIO["accent"], 0.62)
    roc(ax, x + 15.4, y + 11.2, 9.6, 7.4, CARDIO["accent"])
    bars(ax, x + 7.8, y + 3.6, [0.42, 0.70, 0.88], [HITL, STAGES["test"], AGENT])

    _arrows(ax, cells, CARDIO["arrow"])
    path = out / "09_cardioguard_visual_pipeline.png"
    save(fig, path)
    return path


def generate_visual_pipelines(out: Path) -> dict:
    return {
        "sepsis_visual": figure_sepsis_visual(out),
        "cardio_visual": figure_cardio_visual(out),
    }
