"""CLI for the student kit.

Week 6 implements:
    python -m src.main --mode download
    python -m src.main --mode train

Later weeks add infer / evaluate / chat / dashboard. Those modes still
print a pointer instead of pretending agents exist.
"""

from __future__ import annotations

import argparse

from src.utils.bootstrap import ensure_repo_on_path

# Notebooks and `python scripts/week6_run.py` may start with cwd != repo root.
ensure_repo_on_path()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="STUDENT CDSS agentic AI")
    parser.add_argument(
        "--mode",
        required=True,
        choices=["download", "train", "infer", "evaluate", "chat", "dashboard"],
    )
    parser.add_argument("--patient-id", default="P0001")
    parser.add_argument("--orchestrator", default=None, help="langgraph | sequential | crew")
    args = parser.parse_args(argv)

    from src.utils.config import load_config, ensure_dirs

    cfg = load_config()
    ensure_dirs(cfg)

    if args.mode == "download":
        from src.data.loaders import download_all, build_cohort

        info = download_all(cfg)
        print("[week6] download:", info)
        # download_all fetches files; build_cohort maps + synthesizes + writes SQLite.
        build_cohort(cfg)
        print("[week6] cohort is in datasets/processed/ and artifacts/cdss_week6.sqlite")
        return 0

    if args.mode == "train":
        from src.data.loaders import load_processed
        from src.models.train import train_all

        patients, timeseries = load_processed(cfg)
        if patients.empty:
            # First-run convenience: train without a prior download still works.
            from src.data.loaders import build_cohort

            patients, timeseries = build_cohort(cfg)
        train_all(patients, timeseries, cfg)
        return 0

    # Infer/evaluate/chat/dashboard are real flags so students see the future CLI
    # without this kit silently implementing Layer B.
    print(
        f"[later week] mode={args.mode} is not part of Week 6. "
        "Week 6 is baseline models (download + train). "
        "Agents start Week 7–8; HITL dashboard is Week 11. "
        "See docs/weeks/Week_6_Working_Session.md."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
