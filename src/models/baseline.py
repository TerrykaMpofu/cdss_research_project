"""Unfitted sklearn-compatible learners for Week 6 Layer A.

YAML names the *primary* (XGBoost for sepsis, random forest for cardio).
We still build logistic regression as the required alternative (syllabus:
"alternatives considered"). Do not rename the primary after you see test AUROC.

macOS XGBoost sometimes aborts (exit 134). Set CDSS_SKIP_XGBOOST=1 or we
probe once and fall back to GradientBoostingClassifier under the name
sklearn_gbm — never silently pretend it is XGBoost.
"""

from __future__ import annotations

import os
from typing import Any, Dict

from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression


def _xgboost_ok() -> bool:
    # Explicit skip for laptops where libomp / XGBoost crashes the kernel.
    if os.environ.get("CDSS_SKIP_XGBOOST") == "1":
        return False
    try:
        from xgboost import XGBClassifier

        # Tiny fit: import succeeding is not enough; the C++ lib can still abort.
        XGBClassifier(n_estimators=1, n_jobs=1).fit([[0], [1]], [0, 1])
        return True
    except Exception:
        return False


def build_estimator(name: str, cfg: Dict[str, Any]):
    seed = int(cfg.get("project", {}).get("random_seed", 42))
    key = name.lower()
    if key in ("logistic_regression", "lr"):
        # max_iter=800: unscaled features can need more than sklearn's default 100.
        return LogisticRegression(max_iter=800, random_state=seed)
    if key in ("random_forest", "rf"):
        # Depth/leaf caps keep the forest from memorizing 450 cardio rows.
        return RandomForestClassifier(
            n_estimators=300, max_depth=6, min_samples_leaf=8,
            random_state=seed, n_jobs=1,  # n_jobs=1 = reproducible classroom runs
        )
    if key in ("xgboost", "xgb"):
        if _xgboost_ok():
            from xgboost import XGBClassifier

            return XGBClassifier(
                n_estimators=200, max_depth=3, learning_rate=0.08,
                subsample=0.9, colsample_bytree=0.9, eval_metric="logloss",
                random_state=seed, n_jobs=1,
            )
        # Fallback is a *different algorithm*. Metrics JSON must not say "xgboost".
        print("[week6] XGBoost unavailable — using sklearn GradientBoostingClassifier")
        return GradientBoostingClassifier(
            n_estimators=200, max_depth=3, learning_rate=0.08, random_state=seed,
        )
    if key in ("sklearn_gbm", "gbm"):
        return GradientBoostingClassifier(
            n_estimators=200, max_depth=3, learning_rate=0.08, random_state=seed,
        )
<<<<<<< HEAD
    raise ValueError(f"Unknown estimator {name}. Use logistic_regression, random_forest, xgboost.")
=======
    raise ValueError(f"Unknown estimator {name}. Use logistic_regression, random_forest, xgboost.")
>>>>>>> origin/main
