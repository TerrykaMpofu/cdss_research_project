#!/usr/bin/env python
"""Render architecture and sequence diagrams to docs/figures/."""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Writable matplotlib cache (sandbox / restricted home dirs)
mpl_dir = ROOT / "artifacts" / ".mplconfig"
mpl_dir.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(mpl_dir))

import matplotlib

matplotlib.use("Agg")

from src.viz.diagrams import generate_all


def main() -> None:
    paths = generate_all()
    print(f"Wrote {len(paths)} figures to {next(iter(paths.values())).parent}")
    for name, path in paths.items():
        print(f"  {name:18s}  {path.name}")


if __name__ == "__main__":
    main()
