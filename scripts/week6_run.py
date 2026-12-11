#!/usr/bin/env python
"""One command for the Week 6 working session.

Builds (or rebuilds) the canonical cohort, trains both baselines, prints
AUROC / sensitivity / specificity, and writes SQLite + joblib artifacts.

    python scripts/week6_run.py

Same work as:
    python -m src.main --mode download
    python -m src.main --mode train
"""

from src.utils.bootstrap import ensure_repo_on_path

# scripts/ is not the package root; this makes `import src` work from any cwd.
ensure_repo_on_path()

from src.main import main

if __name__ == "__main__":
    # Download first so train_all can count source=mimic_iv_demo rows in SQLite
    # even though it fits on synthetic sepsis only.
    code = main(["--mode", "download"])
    if code:
        raise SystemExit(code)
<<<<<<< HEAD
    raise SystemExit(main(["--mode", "train"]))
=======
    raise SystemExit(main(["--mode", "train"]))
>>>>>>> origin/main
