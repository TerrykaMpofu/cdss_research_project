#!/usr/bin/env python
"""Thin wrapper — implement the work in src/, not here."""

from src.utils.bootstrap import ensure_repo_on_path
ensure_repo_on_path()

from src.main import main

if __name__ == "__main__":
    raise SystemExit(main(["--mode", "evaluate"]))
