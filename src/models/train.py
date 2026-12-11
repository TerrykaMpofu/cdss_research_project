"""Week 6 Layer A: fit both tracks, write joblib + SQLite metrics + SHAP.

This is the *non-agentic* baseline. No Data Verification agent, no
escalation.route. Imputation lives inside the sklearn Pipeline and is fit
on the training fold only — that is correct for a model, and it is exactly
why Week 8 must inspect the raw row *before* this pipeline runs.

Split: stratified 75/25, seed from YAML, **separately per track**.
The comparator (qSOFA or PCE) is scored on the same hold-out indices.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import joblib
import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.data.preprocess import qsofa_points
from src.models.baseline import build_estimator
from src.models.pce import pce_risk, vignette_check
from src.models.shap_explain import explain, plain_language
from src.utils.config import ensure_dirs, resolve_path


def _sens_spec(y, pred):
    # labels=[0, 1] keeps the 2×2 shape even if a fold is all-negative.
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    # Guard division by zero: a fold with no events has undefined sensitivity.
    sens = tp / (tp + fn) if (tp + fn) else float("nan")
    spec = tn / (tn + fp) if (tn + fp) else float("nan")
    return sens, spec


def _metrics(y, proba, pred) -> Dict[str, float]:
    y = np.asarray(y).astype(int)
    # Clip so Brier/AUROC never see a 1.0000001 from floating error.
    proba = np.clip(np.asarray(proba, dtype=float), 0, 1)
    return {
        "auroc": float(roc_auc_score(y, proba)),
        "auprc": float(average_precision_score(y, proba)),
        "brier": float(brier_score_loss(y, proba)),
        "sensitivity": _sens_spec(y, pred)[0],
        "specificity": _sens_spec(y, pred)[1],
    }


def _pipe(estimator, scale: bool) -> Pipeline:
    # Imputer is *inside* the pipeline so medians come from X_tr only (no leak).
    steps = [("imp", SimpleImputer(strategy="median"))]
    # Trees do not need scaling; logistic regression / MLP do.
    if scale:
        steps.append(("sc", StandardScaler()))
    steps.append(("clf", estimator))
    return Pipeline(steps)


def train_all(patients: pd.DataFrame, timeseries, cfg: Dict[str, Any]) -> Dict[str, Any]:
    """Fit Sepsis-SAGE and CardioGuard. timeseries is unused in Week 6 snapshot models."""
    ensure_dirs(cfg)
    # Sanity checks first: if these fail, the rest of the lab is uninterpretable.
    print("PCE vignette (target ~0.021, 0.030, 0.053, 0.061)")
    for label, val in vignette_check().items():
        print(f"  {label}: {val:.4f}")
    print("qSOFA hand check RR 24, SBP 95, altered ->", qsofa_points(
        {"resp_rate": 24, "sbp": 95, "gcs_altered": 1}
    ))

    run_id = datetime.now(timezone.utc).strftime("week6_%Y%m%dT%H%M%SZ")
    bundles: Dict[str, Any] = {}
    metric_rows: List[Dict[str, Any]] = []

    sepsis = patients[patients["track"] == "sepsis_sage"].copy()
    cardio = patients[patients["track"] == "cardioguard"].copy()
    # Demo rows often lack labs; they stay in SQLite for provenance counts
    # but would collapse a median imputer. Train on synthetic sepsis.
    sepsis_train = sepsis[sepsis["source"] != "mimic_iv_demo"].copy()
    print(
        f"Sepsis rows total={len(sepsis)} synthetic_for_fit={len(sepsis_train)} "
        f"mimic_demo={int((sepsis['source'] == 'mimic_iv_demo').sum())} "
        f"prevalence={sepsis_train['sepsis_flag'].mean():.3f}"
    )
    print(
        f"Cardio rows={len(cardio)} prevalence={cardio['ascvd_event'].mean():.3f}"
    )

    bundles["sepsis_sage"] = _fit_track(
        sepsis_train, cfg, track="sepsis_sage", run_id=run_id, metric_rows=metric_rows,
    )
    bundles["cardioguard"] = _fit_track(
        cardio, cfg, track="cardioguard", run_id=run_id, metric_rows=metric_rows,
    )

    from src.data.db import record_metrics, record_shap

    record_metrics(cfg, run_id, metric_rows)
    models_dir = resolve_path(cfg, "models_dir")
    models_dir.mkdir(parents=True, exist_ok=True)
    for track, bundle in bundles.items():
        if not bundle:
            continue
        # joblib is the reusable artifact for later infer(); JSON is for the paper table.
        joblib.dump(bundle, models_dir / f"{track}_primary.joblib")
        with (models_dir / f"{track}_metrics.json").open("w", encoding="utf-8") as fh:
            json.dump(bundle.get("metrics"), fh, indent=2)
        if bundle.get("shap"):
            record_shap(cfg, run_id, bundle["shap"])
    print(f"[week6] run_id={run_id}  models → {models_dir}")
    print("[week6] Layer B agent rates: not computed (Week 8–10)")
    return bundles


def _fit_track(
    df: pd.DataFrame,
    cfg: Dict[str, Any],
    *,
    track: str,
    run_id: str,
    metric_rows: List[Dict[str, Any]],
) -> Optional[Dict[str, Any]]:
    if df.empty or df[cfg["models"]["sepsis" if track == "sepsis_sage" else "cardio"]["target"]].nunique() < 2:
        print(f"[week6] skip {track}: not enough labeled rows")
        return None
    mcfg = cfg["models"]["sepsis" if track == "sepsis_sage" else "cardio"]
    features = list(mcfg["features"])
    target = mcfg["target"]
    primary_name = mcfg["primary"]
    alts = [a for a in mcfg.get("algorithms", []) if a != primary_name]
    # Always include logistic regression as the documented alternative.
    if "logistic_regression" not in alts and primary_name != "logistic_regression":
        alts = ["logistic_regression"] + alts

    X = df[features]
    y = df[target].astype(int)
    extra = None
    # Comparator is computed on the *raw* row, then split with the same indices
    # as X/y so model and rule are evaluated on the identical hold-out.
    if track == "sepsis_sage":
        extra = df.apply(qsofa_points, axis=1)
    else:
        extra = df.apply(lambda r: pce_risk(r)["probability"], axis=1)

    test_size = float(cfg.get("models", {}).get("test_size", 0.25))
    seed = int(cfg.get("project", {}).get("random_seed", 42))
    # stratify=y keeps event rate similar in train and hold-out (needed for AUROC).
    X_tr, X_te, y_tr, y_te, e_tr, e_te = train_test_split(
        X, y, extra, test_size=test_size, random_state=seed, stratify=y,
    )
    print(f"{track} hold-out N={len(y_te)} events={int(y_te.sum())}")

    # Week 6: primary + logistic regression (+ the other tree if YAML listed it).
    # MLP is available via neural_net.py but is slow to converge on this N; skip it
    # in the default lab run so the printout stays readable.
    names_to_fit = [primary_name] + [
        a for a in alts if a in ("logistic_regression", "random_forest", "xgboost")
    ]
    fitted = {}
    # Sepsis uses the syllabus high-risk cut (0.35), not 0.50. CardioGuard
    # probability cut for *model* sensitivity is 0.50; the *PCE* cut is 0.075.
    thresh = (
        float(cfg.get("agents", {}).get("escalation", {}).get("sepsis_high_risk", 0.35))
        if track == "sepsis_sage"
        else 0.50
    )
    for name in names_to_fit:
        if name == "mlp":
            from src.models.neural_net import build_mlp
            est = build_mlp(cfg)
            scale = True
        else:
            est = build_estimator(name, cfg)
            scale = name in ("logistic_regression", "mlp")
        pipe = _pipe(est, scale=scale)
        pipe.fit(X_tr, y_tr)
        proba = pipe.predict_proba(X_te)[:, 1]  # column 1 = P(event)
        pred = (proba >= thresh).astype(int)
        mets = _metrics(y_te, proba, pred)
        fitted[name] = {"pipeline": pipe, "metrics": mets, "proba": proba}
        tag = "primary" if name == primary_name else "alternative"
        print(
            f"{track:12} {name:22} ({tag:11}) AUROC {mets['auroc']:.3f}  "
            f"AUPRC {mets['auprc']:.3f}  Brier {mets['brier']:.3f}  "
            f"Sens {mets['sensitivity']:.3f}  Spec {mets['specificity']:.3f}"
        )
        metric_rows.append({
            "track": track, "model_name": name, **mets,
            "n_holdout": int(len(y_te)), "n_events": int(y_te.sum()),
            "threshold": thresh, "comparator_name": "qSOFA>=2" if track == "sepsis_sage" else "PCE>=0.075",
            "notes": tag,
        })

    if track == "sepsis_sage":
        # Rule call is score>=2. AUROC uses score/3 so there are four operating points.
        pred = (np.asarray(e_te) >= 2).astype(int)
        mets = _metrics(y_te, np.asarray(e_te) / 3.0, pred)
        print(
            f"{track:12} {'qSOFA>=2':22} (comparator ) AUROC {mets['auroc']:.3f}  "
            f"Sens {mets['sensitivity']:.3f}  Spec {mets['specificity']:.3f}"
        )
        metric_rows.append({
            "track": track, "model_name": "qSOFA>=2", **mets,
            "n_holdout": int(len(y_te)), "n_events": int(y_te.sum()),
            "threshold": 2, "comparator_name": "qSOFA>=2", "notes": "comparator",
        })
        comp_te = np.asarray(e_te)
    else:
        # ACC/AHA statin-discussion threshold historically 7.5% 10-year risk.
        pred = (np.asarray(e_te) >= 0.075).astype(int)
        mets = _metrics(y_te, np.asarray(e_te), pred)
        print(
            f"{track:12} {'PCE>=0.075':22} (comparator ) AUROC {mets['auroc']:.3f}  "
            f"Sens {mets['sensitivity']:.3f}  Spec {mets['specificity']:.3f}"
        )
        metric_rows.append({
            "track": track, "model_name": "PCE>=0.075", **mets,
            "n_holdout": int(len(y_te)), "n_events": int(y_te.sum()),
            "threshold": 0.075, "comparator_name": "PCE>=0.075", "notes": "comparator",
        })
        comp_te = np.asarray(e_te)

    primary = fitted[primary_name]
    proba = primary["proba"]
    # Prefer a row where model and comparator can disagree — that is the
    # teaching case for the future Escalation agent.
    if track == "sepsis_sage":
        cands = np.where((proba >= 0.35) & (proba <= 0.85))[0]
    else:
        cands = np.where((proba >= 0.25) & (proba <= 0.80))[0]
    idx = int(cands[np.argmax(proba[cands])]) if len(cands) else int(np.argmax(proba))
    x_row = X_te.iloc[[idx]]
    shap_payload = explain(
        {"pipeline": primary["pipeline"], "feature_names": features, "model_name": primary_name},
        x_row, cfg,
    )
    y_val = int(np.asarray(y_te)[idx])
    p_val = float(proba[idx])
    c_val = float(comp_te[idx])
    text = plain_language(
        shap_payload,
        {"track": track, "probability": p_val, "comparator": c_val},
    )
    print(f"{track} SHAP row {idx}: label={y_val} probability={p_val:.3f} comparator={c_val:.3f}")
    for feat, val, contrib in shap_payload.get("top") or []:
        print(f"  {feat:20} value={val:8.2f}  shap={contrib:+.3f}")
    print(" ", text)

    return {
        "pipeline": primary["pipeline"],
        "primary_name": primary_name,
        "feature_names": features,
        "metrics": {k: v["metrics"] for k, v in fitted.items()},
        "shap": {
            "track": track,
            "row_index": idx,
            "patient_id": str(X_te.index[idx]),
            "probability": p_val,
            "label": y_val,
            "comparator_value": c_val,
            "top_features": shap_payload.get("top"),
            "plain_language": text,
        },
        "run_id": run_id,
<<<<<<< HEAD
    }
=======
    }
>>>>>>> origin/main
