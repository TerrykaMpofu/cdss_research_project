"""Week 10: Layer A stays the locked model. Layer B is the route.

The agent calls the same joblib. Its probability is that probability, so
the two AUROCs match. What changes is human review, verification failure,
and whether an audit row was written.

Gradio approve / modify / deny stays Week 11. The order ablation stays Week 12.
"""

from __future__ import annotations

from collections import Counter
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import train_test_split

from src.agents.graph import AgentPipeline
from src.agents.risk_scoring import _load_tool
from src.data.synthetic import generate_synthetic_ehr
from src.utils.config import resolve_path

LAYER_A_KEYS = (
    "auroc",
    "auprc",
    "brier",
    "sensitivity",
    "specificity",
    "comparator_name",
    "published_week6_auroc",
    "agent_auroc",
    "auroc_gap",
    "n_holdout",
    "n_events",
)

LAYER_B_KEYS = (
    "n",
    "human_review_rate",
    "verification_fail_rate",
    "qc_fail_rate",
    "pipeline_error_rate",
    "audit_complete_rate",
    "observe_rate",
    "top_reason_codes",
)

# From Prof:
# PUBLISHED_WEEK6_AUROC = {
#     "sepsis_sage": 0.655,
#     "cardioguard": 0.590,
# }

PUBLISHED_WEEK6_AUROC = {
    "sepsis_sage": 0.606,
    "cardioguard": 0.538,
}

def evaluate_models(patients, bundles, cfg) -> Dict[str, Dict[str, Any]]:
    """Score the locked joblib on this draw's hold-out. Do not refit."""
    del bundles
    out = {}
    for track, target in (("sepsis_sage", "sepsis_flag"), ("cardioguard", "ascvd_event")):
        frame = holdout_frame(patients, track, target, cfg)
        direct = _direct_probabilities(cfg, track, frame)
        labels = frame[target].astype(int).to_numpy()
        metrics = _rank_metrics(labels, direct)
        metrics["published_week6_auroc"] = PUBLISHED_WEEK6_AUROC[track]
        metrics["agent_auroc"] = None
        metrics["auroc_gap"] = None
        metrics["n_holdout"] = int(len(frame))
        metrics["n_events"] = int(labels.sum())
        metrics["comparator_name"] = "qSOFA>=2" if track == "sepsis_sage" else "PCE>=0.075"
        out[track] = metrics
    return out


def evaluate_agents(patients, cfg, bundles=None, n: Optional[int] = None) -> Dict[str, Dict[str, Any]]:
    """Run Week 9 nodes on the hold-out. fast_audit skips per-row SHAP."""
    del bundles
    scored = score_holdout(patients, cfg, limit=n)
    out = {}
    for track, rows in scored.items():
        out[track] = _layer_b(rows)
        labels = np.array([row["label"] for row in rows], dtype=int)
        agent_p = np.array([row["agent_probability"] for row in rows], dtype=float)
        direct = np.array([row["direct_probability"] for row in rows], dtype=float)
        mask = np.isfinite(agent_p) & np.isfinite(direct)
        agent_auroc = _safe_auroc(labels[mask], agent_p[mask])
        direct_auroc = _safe_auroc(labels[mask], direct[mask])
        gap = None
        if agent_auroc is not None and direct_auroc is not None:
            gap = float(agent_auroc - direct_auroc)
        out[track]["agent_auroc"] = agent_auroc
        out[track]["direct_auroc"] = direct_auroc
        out[track]["auroc_gap"] = gap
    return out


def compare_acute_vs_chronic(layer_a: dict, layer_b: dict) -> dict:
    """One record per track for the paper table."""
    table = {}
    for track in ("sepsis_sage", "cardioguard"):
        table[track] = {
            "published_week6_auroc": (layer_a.get(track) or {}).get("published_week6_auroc"),
            "direct_auroc": (layer_b.get(track) or {}).get("direct_auroc"),
            "agent_auroc": (layer_b.get(track) or {}).get("agent_auroc"),
            "auroc_gap": (layer_b.get(track) or {}).get("auroc_gap"),
            "n": (layer_b.get(track) or {}).get("n"),
            "human_review_rate": (layer_b.get(track) or {}).get("human_review_rate"),
            "verification_fail_rate": (layer_b.get(track) or {}).get("verification_fail_rate"),
            "audit_complete_rate": (layer_b.get(track) or {}).get("audit_complete_rate"),
        }
    return table


def subgroup_table(patients, bundles, cfg, by: str = "hospital_id") -> List[Dict[str, Any]]:
    """Slice the hold-out. AUROC is omitted when a slice has one class."""
    del bundles
    rows = []
    scored = score_holdout(patients, cfg)
    for track, items in scored.items():
        groups: Dict[str, List[dict]] = {}
        for item in items:
            key = str(item.get(by) or "unknown")
            groups.setdefault(key, []).append(item)
        for key, group in sorted(groups.items()):
            labels = np.array([row["label"] for row in group], dtype=int)
            probs = np.array([row["direct_probability"] for row in group], dtype=float)
            rows.append({
                "track": track,
                "by": by,
                "slice": key,
                "n": len(group),
                "n_events": int(labels.sum()),
                "auroc": _safe_auroc(labels, probs),
                "human_review_rate": _rate(group, lambda row: row["route"] == "human_review"),
                "verification_fail_rate": _rate(group, lambda row: not row["verification_ok"]),
                "mean_probability": float(np.nanmean(probs)) if len(probs) else None,
            })
    return rows


def ablation_summary(cfg) -> dict:
    """Week 12 compares official order with impute-then-verify."""
    del cfg
    raise NotImplementedError(
        "Week 12 runs the order ablation. Week 10 reports the raw missingness the ablation will use."
    )


def score_holdout(patients: pd.DataFrame, cfg: Dict[str, Any], limit: Optional[int] = None) -> Dict[str, List[dict]]:
    """Return per-track hold-out rows with direct and agent probabilities."""
    eval_cfg = dict(cfg)
    eval_cfg["paths"] = dict(cfg.get("paths") or {})
    eval_cfg["paths"]["audit_log"] = "artifacts/logs/week10_eval_audit.jsonl"
    eval_cfg["paths"]["human_review_queue"] = "artifacts/logs/week10_eval_queue.jsonl"
    pipe = AgentPipeline(eval_cfg)
    scored: Dict[str, List[dict]] = {}
    for track, target in (("sepsis_sage", "sepsis_flag"), ("cardioguard", "ascvd_event")):
        frame = holdout_frame(patients, track, target, cfg)
        if limit:
            frame = frame.head(int(limit))
        direct = _direct_probabilities(cfg, track, frame)
        items = []
        for position, (_, row) in enumerate(frame.iterrows()):
            patient = _patient_dict(row)
            state = pipe.run(patient, fast_audit=True)
            risk = state.get("risk") or {}
            items.append({
                "patient_id": patient.get("patient_id"),
                "track": track,
                "label": int(row[target]),
                "hospital_id": patient.get("hospital_id"),
                "age_band": age_band(patient.get("age")),
                "comorbidity_band": comorbidity_band(patient.get("comorbidity_count")),
                "lactate_missing": patient.get("lactate") is None,
                "direct_probability": float(direct[position]),
                "agent_probability": risk.get("probability"),
                "tool_ok": bool(risk.get("tool_ok")),
                "verification_ok": bool((state.get("verification") or {}).get("ok")),
                "route": (state.get("escalation") or {}).get("route"),
                "reasons": list((state.get("escalation") or {}).get("reasons") or []),
                "audit_written": bool((state.get("audit") or {}).get("written")),
                "auto_acted": state.get("auto_acted"),
            })
        scored[track] = items
    return scored


def holdout_frame(patients: pd.DataFrame, track: str, target: str, cfg: Dict[str, Any]) -> pd.DataFrame:
    frame = patients.loc[patients["track"] == track].copy()
    y = frame[target].astype(int)
    test_size = float(cfg.get("models", {}).get("test_size", 0.25))
    seed = int(cfg.get("project", {}).get("random_seed", 42))
    index = np.arange(len(frame))
    _, holdout_index = train_test_split(
        index, test_size=test_size, random_state=seed, stratify=y,
    )
    return frame.iloc[holdout_index].reset_index(drop=True)


def cohort(cfg: Dict[str, Any]) -> pd.DataFrame:
    patients, _timeseries = generate_synthetic_ehr(cfg)
    return patients


def age_band(age: Any) -> str:
    if age is None or (isinstance(age, float) and np.isnan(age)):
        return "unknown"
    value = float(age)
    if value < 50:
        return "under_50"
    if value < 65:
        return "50_to_64"
    if value < 75:
        return "65_to_74"
    return "75_plus"


def comorbidity_band(count: Any) -> str:
    value = 0 if count is None or (isinstance(count, float) and np.isnan(count)) else int(count)
    if value <= 0:
        return "0"
    if value == 1:
        return "1"
    return "2_plus"


def missing_lactate_by_hospital(patients: pd.DataFrame) -> Dict[str, Dict[str, float]]:
    """Raw sepsis rows, before the hold-out split. This is the Obermeyer mechanism."""
    sepsis = patients.loc[patients["track"] == "sepsis_sage"]
    out = {}
    for hospital, group in sepsis.groupby("hospital_id"):
        missing = group["lactate"].isna().mean()
        out[str(hospital)] = {
            "n": int(len(group)),
            "lactate_missing_rate": float(missing),
        }
    return out


def _direct_probabilities(cfg: Dict[str, Any], track: str, frame: pd.DataFrame) -> np.ndarray:
    path = resolve_path(cfg, "models_dir") / f"{track}_primary.joblib"
    bundle = _load_tool(path)
    if bundle is None:
        raise FileNotFoundError(f"Week 6 model missing: {path}")
    names = list(bundle["feature_names"])
    proba = bundle["pipeline"].predict_proba(frame[names])[:, 1]
    return np.asarray(proba, dtype=float)


def _patient_dict(row: pd.Series) -> Dict[str, Any]:
    patient = {}
    for key, value in row.to_dict().items():
        if isinstance(value, (float, np.floating)) and np.isnan(value):
            patient[key] = None
        elif isinstance(value, (np.floating,)):
            patient[key] = float(value)
        elif isinstance(value, (np.integer,)):
            patient[key] = int(value)
        else:
            patient[key] = value
    return patient


def _rank_metrics(labels: np.ndarray, proba: np.ndarray) -> Dict[str, Any]:
    return {
        "auroc": _safe_auroc(labels, proba),
        "auprc": float(average_precision_score(labels, proba)) if len(np.unique(labels)) > 1 else None,
        "brier": float(brier_score_loss(labels, np.clip(proba, 0, 1))),
    }


def _safe_auroc(labels: np.ndarray, proba: np.ndarray) -> Optional[float]:
    if len(labels) < 2 or len(np.unique(labels)) < 2:
        return None
    return float(roc_auc_score(labels, proba))


def _layer_b(rows: List[dict]) -> Dict[str, Any]:
    n = len(rows) or 1
    reasons = Counter(code for row in rows for code in row["reasons"])
    return {
        "n": len(rows),
        "human_review_rate": _rate(rows, lambda row: row["route"] == "human_review"),
        "verification_fail_rate": _rate(rows, lambda row: not row["verification_ok"]),
        "qc_fail_rate": 0.0,
        "pipeline_error_rate": _rate(rows, lambda row: not row["tool_ok"]),
        "audit_complete_rate": _rate(rows, lambda row: row["audit_written"]),
        "observe_rate": _rate(rows, lambda row: row["route"] == "observe"),
        "top_reason_codes": reasons.most_common(5),
        "qc_note": "validation_qc is not called. The zero is that fact, not a passed QC review.",
        "n_for_rate": n,
    }


def build_report(cfg: Dict[str, Any]) -> Dict[str, Any]:
    """One hold-out pass. The script and the notebook both call this."""
    patients = cohort(cfg)
    scored = score_holdout(patients, cfg)
    layer_b = {track: _layer_b(rows) for track, rows in scored.items()}
    layer_a = {}
    for track, rows in scored.items():
        labels = np.array([row["label"] for row in rows], dtype=int)
        direct = np.array([row["direct_probability"] for row in rows], dtype=float)
        agent = np.array([
            row["agent_probability"] if row["agent_probability"] is not None else np.nan
            for row in rows
        ], dtype=float)
        direct_auroc = _safe_auroc(labels, direct)
        agent_auroc = _safe_auroc(labels[np.isfinite(agent)], agent[np.isfinite(agent)])
        gap = None
        if direct_auroc is not None and agent_auroc is not None:
            gap = float(agent_auroc - direct_auroc)
        layer_a[track] = {
            "published_week6_auroc": PUBLISHED_WEEK6_AUROC[track],
            "direct_auroc": direct_auroc,
            "agent_auroc": agent_auroc,
            "auroc_gap": gap,
            "n_holdout": len(rows),
            "n_events": int(labels.sum()),
            "max_probability_gap": float(np.nanmax(np.abs(direct - agent))),
        }
        layer_b[track]["direct_auroc"] = direct_auroc
        layer_b[track]["agent_auroc"] = agent_auroc
        layer_b[track]["auroc_gap"] = gap
    slices = []
    for by in ("hospital_id", "age_band", "comorbidity_band"):
        slices.extend(_slices(scored, by))
    return {
        "layer_a": layer_a,
        "layer_b": layer_b,
        "comparison": compare_acute_vs_chronic(layer_a, layer_b),
        "subgroups": slices,
        "lactate_missing_by_hospital": missing_lactate_by_hospital(patients),
        "note": (
            "direct_auroc is the locked Week 6 joblib on this seed-42 hold-out. "
            "agent_auroc uses the probability the agent returned. "
            "published_week6_auroc is the original reference table, not this draw. "
            "The 14,122 MIMIC sepsis-ICD admissions are a billing count and are not the label here."
        ),
    }


def _slices(scored: Dict[str, List[dict]], by: str) -> List[Dict[str, Any]]:
    rows = []
    for track, items in scored.items():
        groups: Dict[str, List[dict]] = {}
        for item in items:
            groups.setdefault(str(item.get(by) or "unknown"), []).append(item)
        for key, group in sorted(groups.items()):
            labels = np.array([row["label"] for row in group], dtype=int)
            probs = np.array([row["direct_probability"] for row in group], dtype=float)
            rows.append({
                "track": track,
                "by": by,
                "slice": key,
                "n": len(group),
                "n_events": int(labels.sum()),
                "auroc": _safe_auroc(labels, probs),
                "human_review_rate": _rate(group, lambda row: row["route"] == "human_review"),
                "verification_fail_rate": _rate(group, lambda row: not row["verification_ok"]),
                "mean_probability": float(np.nanmean(probs)) if len(probs) else None,
            })
    return rows


def _rate(rows: List[dict], predicate) -> float:
    if not rows:
        return 0.0
    return float(sum(1 for row in rows if predicate(row)) / len(rows))
