"""Week 6 SHAP: one hold-out row per track, in plain language.

SHAP values describe *this fitted model*, not physiology. If a feature
pushes the wrong clinical direction (e.g. high MAP raising sepsis score),
write that disagreement down. Do not smooth it into a bedside story.

TreeExplainer is used for forests/XGBoost. LinearExplainer is the fallback
for logistic regression. If SHAP import fails, we rank |coef| or impurity.
"""

from __future__ import annotations

from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd


def explain(bundle: Dict[str, Any], x_row: pd.DataFrame, cfg: Dict[str, Any]) -> Dict[str, Any]:
    """bundle = {pipeline, feature_names, model_name}."""
    pipeline = bundle["pipeline"]
    names: List[str] = list(bundle["feature_names"])
    max_k = int(cfg.get("agents", {}).get("explanation", {}).get("shap_max_features", 8))
    clf = pipeline.named_steps.get("clf", pipeline)
    X = x_row[names]
    # Explain the *imputed* row the classifier actually saw. Explaining raw NaNs
    # would attribute mass to missingness instead of the filled median.
    if "imp" in pipeline.named_steps:
        X = pd.DataFrame(pipeline.named_steps["imp"].transform(X), columns=names)
    try:
        import shap

        if hasattr(clf, "feature_importances_") and type(clf).__name__ != "MLPClassifier":
            explainer = shap.TreeExplainer(clf)
            values = np.array(explainer.shap_values(X))
            # Binary trees sometimes return (n, features, 2); take the class-1 slice.
            if values.ndim == 3:
                values = values[0, :, -1] if values.shape[-1] == 2 else values[0, 0]
            else:
                values = values[0]
            pairs = _top(names, X.iloc[0], np.ravel(values), max_k)
            return {"method": "shap_tree", "top": pairs, "expected_value": _expected(explainer)}
        explainer = shap.LinearExplainer(clf, X)
        values = np.array(explainer.shap_values(X))
        pairs = _top(names, X.iloc[0], np.ravel(values[0] if values.ndim > 1 else values), max_k)
        return {"method": "shap_linear", "top": pairs}
    except Exception as exc:  # noqa: BLE001 — SHAP is optional on some Colab images
        if hasattr(clf, "feature_importances_"):
            imp = np.array(clf.feature_importances_)
            pairs = _top(names, X.iloc[0], imp, max_k)
            return {"method": "impurity_fallback", "top": pairs, "error": str(exc)}
        coef = np.ravel(getattr(clf, "coef_", np.zeros(len(names))))
        pairs = _top(names, X.iloc[0], coef, max_k)
        return {"method": "coef_fallback", "top": pairs, "error": str(exc)}


def _expected(explainer) -> float:
    ev = getattr(explainer, "expected_value", 0.0)
    if isinstance(ev, (list, np.ndarray)):
        ev = ev[-1]  # class-1 baseline for binary models
    return float(ev)


def _top(names, row, values, k) -> List[Tuple[str, float, float]]:
    values = np.ravel(values)[: len(names)]
    # Rank by |SHAP|, not by feature order in YAML.
    order = np.argsort(np.abs(values))[::-1][:k]
    return [(names[j], float(row.iloc[j]), float(values[j])) for j in order]


def plain_language(explanation: Dict[str, Any], state: Dict[str, Any]) -> str:
    track = state.get("track", "this track")
    proba = state.get("probability")
    comp = state.get("comparator")
    bits = [f"{track}: model probability {proba:.3f}." if proba is not None else f"{track}."]
    if comp is not None:
        bits.append(f"Comparator={comp}.")
    for name, val, shap_v in (explanation.get("top") or [])[:5]:
        direction = "raised" if shap_v > 0 else "lowered"
        bits.append(f"{name}={val:.2f} {direction} the score ({shap_v:+.3f}).")
    # Required disclaimer: SHAP ≠ physiology and this is not a diagnosis.
    bits.append("This describes the fitted model, not a diagnosis. Teaching prototype.")
<<<<<<< HEAD
    return " ".join(bits)
=======
    return " ".join(bits)
>>>>>>> origin/main
