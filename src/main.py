"""CLI: download | train | infer | evaluate | chat | dashboard

These modes are specified in last week's README_cdss_ai_agentic.md.
They will fail until you implement the stubs — that is expected.
"""

from __future__ import annotations

import argparse

from src.utils.bootstrap import ensure_repo_on_path

ensure_repo_on_path()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="STUDENT CDSS agentic AI")
    parser.add_argument("--mode", required=True, choices=["download", "train", "infer", "evaluate", "chat", "dashboard"])
    parser.add_argument("--patient-id", default="P0001")
    parser.add_argument("--orchestrator", default=None, help="langgraph | sequential | crew")
    args = parser.parse_args(argv)
    raise SystemExit(
        f"[student stub] mode={args.mode} is not implemented yet. "
        "See START_HERE.md and STUDENT_BUILD_GUIDE.md."
    )


if __name__ == "__main__":
    raise SystemExit(main())
