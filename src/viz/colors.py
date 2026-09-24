"""
Shared color language for architecture diagrams.

Stage colors are identical across Sepsis-SAGE and CardioGuard so a reader can
scan any figure and know which lifecycle phase they are in. Project accents
(sepsis red, cardio navy) distinguish the two tracks without changing the
stage palette.
"""

from __future__ import annotations

from typing import Dict, Tuple

# Lifecycle stages (used as column headers, chevrons, and legends)
STAGES: Dict[str, str] = {
    "environment": "#4A6FA5",  # steel blue
    "data": "#1B9A8A",  # teal
    "preprocess": "#1488A8",  # cyan
    "train": "#6F2DBD",  # purple
    "validate": "#E07A3D",  # terracotta
    "test": "#C9A227",  # gold
    "evaluate": "#1D4E89",  # navy
}

STAGE_LABELS: Dict[str, str] = {
    "environment": "1. Environment",
    "data": "2. Data intake",
    "preprocess": "3. Preprocessing",
    "train": "4. Training",
    "validate": "5. Validation",
    "test": "6. Testing",
    "evaluate": "7. Evaluation",
}

STAGE_ORDER = [
    "environment",
    "data",
    "preprocess",
    "train",
    "validate",
    "test",
    "evaluate",
]

# Project identity
SEPSIS = {
    "name": "Sepsis-SAGE",
    "subtitle": "Acute ICU deterioration  ·  Sepsis-3 / qSOFA",
    "accent": "#9B2226",
    "header": "#6A040F",
    "panel": "#FFF6F4",
    "panel_edge": "#E07A73",
    "page": "#FFFBF9",
    "ink": "#2B1B1B",
    "muted": "#6B4A4A",
    "arrow": "#9B2226",
}

CARDIO = {
    "name": "CardioGuard",
    "subtitle": "Chronic ASCVD risk  ·  PCE + medication safety",
    "accent": "#1D3557",
    "header": "#1D3557",
    "panel": "#F3F8FC",
    "panel_edge": "#7BA3C9",
    "page": "#F8FBFE",
    "ink": "#142033",
    "muted": "#4A5D73",
    "arrow": "#1D3557",
}

SHARED = {
    "name": "Shared platform",
    "accent": "#33415C",
    "header": "#33415C",
    "panel": "#F4F5F7",
    "panel_edge": "#8D99AE",
    "page": "#FAFAFA",
    "ink": "#1B1B1B",
    "muted": "#5C5C5C",
    "arrow": "#33415C",
}

AGENT = "#C44536"
HITL = "#2D6A4F"
WHITE = "#FFFFFF"
INK = "#1B1B1B"


def rgba(hex_color: str, alpha: float = 1.0) -> Tuple[float, float, float, float]:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return (r / 255.0, g / 255.0, b / 255.0, alpha)
