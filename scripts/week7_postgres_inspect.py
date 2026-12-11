#!/usr/bin/env python
"""Connect to full MIMIC-IV in Postgres and print an inventory.

    python scripts/week7_postgres_inspect.py

Writes artifacts/postgres_inventory.md (gitignored). Does not download data
and does not scan chartevents. If the database is down, the script exits 1
after printing the next step. The schema figure is already in
docs/figures/11_postgres_mimic_iv.png.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.utils.bootstrap import ensure_repo_on_path

ensure_repo_on_path()

from src.data.postgres_mimic import connect, inventory  # noqa: E402


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    out = root / "artifacts" / "postgres_inventory.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        conn = connect()
    except Exception as exc:  # noqa: BLE001 — show the student the next action
        print("[week7] Postgres is not available.")
        print(f"[week7] {exc}")
        print("[week7] Follow docs/postgres/MIMIC_IV_Postgres.md, then re-run.")
        print("[week7] The schema figure is docs/figures/11_postgres_mimic_iv.png")
        return 1
    try:
        info = inventory(conn)
    finally:
        conn.close()

    lines = ["# Postgres inventory (local, do not commit)", ""]
    lines.append("Schemas: " + ", ".join(info["schemas"]))
    lines.append("")
    lines.append("| Schema | Table | N | Exact? |")
    lines.append("|---|---|---|---|")
    for row in info["tables"]:
        kind = "yes" if row["exact"] else "estimate"
        lines.append(f"| {row['schema']} | {row['table']} | {row['n']} | {kind} |")
    if info["missing"]:
        lines.append("")
        lines.append("Missing: " + ", ".join(info["missing"]))
    lines.append("")
    lines.append(
        "Derived concepts schema present: " + ("yes" if info["derived_present"] else "no")
    )
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[week7] wrote {out}")
    for row in info["tables"]:
        label = "exact" if row["exact"] else "estimate"
        print(f"  {row['schema']}.{row['table']}: {row['n']} ({label})")
    if info["missing"]:
        print("[week7] missing:", ", ".join(info["missing"]))
    return 0


if __name__ == "__main__":
<<<<<<< HEAD
    raise SystemExit(main())
=======
    raise SystemExit(main())
>>>>>>> origin/main
