#!/usr/bin/env python
"""Create the cdss schema in the full MIMIC-IV Postgres database.

Open this file in VS Code and run it, or run:

    python scripts/week7_load_postgres.py

The notebook notebooks/week7_one_postgres.ipynb calls the same function.
Full MIMIC-IV must already be loaded. The demo is not used. No rows are
written into the git repo.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.data.postgres_store import load_cdss


def main() -> int:
    try:
        result = load_cdss()
    except Exception as exc:  # noqa: BLE001 — the next action is the message
        print("[week7] load failed")
        print(f"[week7] {exc}")
        return 1
    print(f"[week7] database {result['database']}")
    print(f"[week7] schema {result['cdss_schema']}")
    print(f"[week7] uci moments stored: {result['uci_moments']} (network={result['uci_from_network']})")
    print(f"[week7] CardioGuard rows in cdss.patients: {result['cardioguard_rows']}")
    print(f"[week7] adult ICU stays in cdss.v_mimic_adult_icu: {result['adult_icu_stays']}")
    print("[week7] sepsis source is full MIMIC-IV. CardioGuard is synthetic in the same database.")
    return 0


if __name__ == "__main__":
<<<<<<< HEAD
    raise SystemExit(main())
=======
    raise SystemExit(main())
>>>>>>> origin/main
