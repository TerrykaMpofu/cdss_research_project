"""Week 10 Layer A/B harness plus Week 12 order ablation.

Layer A stays the locked model. Layer B is the route.
The agent calls the same joblib. Its probability is that probability, so
the two AUROCs match. What changes is human review, verification failure,
and whether an audit row was written.

Week 11 Gradio Approve / Modify / Deny lives in src/dashboard/app.py.
Week 12 fills ablation_summary: official verify-before-impute versus
impute-then-verify, agentic versus model-alone, and stress vignettes.
"""

from __future__ import annotations

import time
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import train_test_split

from src.agents.graph import ORDER_OFFICIAL, ORDER_SWAPPED, AgentPipeline
from src.agents.risk_scoring import _load_tool
from src.data.synthetic import generate_synthetic_ehr
from src.data.week8_samples import TEACHING_SAMPLES
from src.utils.config import project_root, resolve_path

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

# Reference AUROC values from the baseline model evaluation.
# These values are retained for comparison and are not recalculated
# from the agentic evaluation cohort.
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
        # Compare direct and agent-returned probabilities on the same cases.
        # Only cases with valid scores from both paths are included in the
        # AUROC comparison to avoid differences caused by unequal samples.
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


def ablation_summary(cfg: Optional[Dict[str, Any]] = None, *, holdout_limit: int = 60) -> dict:
    """Week 12: official verify→impute vs impute→verify, plus stress vignettes.

    Official order keeps verification on the raw row. Swapped order fills
    missing numeric fields first so verification can no longer see the gap.
    Agentic vs model-alone compares the route record with a bare joblib call.
    Time-to-recommendation is the median seconds from row in to audit out.
    """
    cfg = dict(cfg or {})
    if not cfg:
        from src.utils.config import load_config

        cfg = load_config()

    eval_cfg = dict(cfg)
    eval_cfg["paths"] = dict(cfg.get("paths") or {})
    eval_cfg["paths"]["audit_log"] = "artifacts/logs/week12_ablation_audit.jsonl"
    eval_cfg["paths"]["human_review_queue"] = "artifacts/logs/week12_ablation_queue.jsonl"
    for key in ("audit_log", "human_review_queue"):
        path = resolve_path(eval_cfg, key)
        if path.is_file():
            path.unlink()
    # Test whether changing the order of verification and imputation
    # conceals missing clinical information or changes escalation decisions.
    # The swapped order is an experimental ablation, not the intended workflow.
    stress = _stress_vignettes(eval_cfg)
    holdout = _holdout_order_rates(eval_cfg, limit=holdout_limit)
    timings = [row["seconds"] for row in stress if row.get("seconds") is not None]
    timings.extend(holdout.get("timings_seconds") or [])
    median_s = float(np.median(timings)) if timings else None

    return {
        "stress_vignettes": stress,
        "holdout_order_rates": {
            track: {k: v for k, v in block.items() if k != "timings_seconds"}
            for track, block in (holdout.get("by_track") or {}).items()
        },
        "time_to_recommendation_seconds": {
            "median": median_s,
            "n": len(timings),
            "note": "Median wall time from row in to audit-capable state out (fast_audit).",
        },
        "agentic_vs_model": _agentic_vs_model_table(stress),
        "safety": {
            "auto_acted_always_false": all(
                row.get("official", {}).get("auto_acted") is False
                and row.get("swapped", {}).get("auto_acted") is False
                for row in stress
                if "official" in row
            ),
            "ehr_write": False,
            "order_placed": False,
        },
        "limitations": (
            "Teaching prototype. Not a device submission. No BAA. No EHR write-back. "
            "Synthetic hold-out and teaching vignettes are not multi-site prospective "
            "validation (Cherecheș 2026; FDA AI/SaMD lifecycle draft)."
        ),
        "note": (
            "Official order verifies the raw row. Swapped order imputes numeric fields "
            "first. Missing lactate is the H1 vignette where the swap hides the gap. "
            "Stale visit/vitals ages are not filled by the swap defaults, so freshness "
            "failures still fire."
        ),
    }


def _public_run(state: Dict[str, Any], *, seconds: Optional[float] = None) -> Dict[str, Any]:
    risk = state.get("risk") or {}
    escalation = state.get("escalation") or {}
    verification = state.get("verification") or {}
    out = {
        "order": state.get("order"),
        "verification_ok": bool(verification.get("ok")),
        "missing": list(verification.get("missing") or []),
        "stale": list(verification.get("stale") or []),
        "probability": risk.get("probability") if risk.get("tool_ok") else None,
        "tool_ok": bool(risk.get("tool_ok")),
        "route": escalation.get("route"),
        "reasons": list(escalation.get("reasons") or []),
        "auto_acted": state.get("auto_acted"),
        "audit_written": bool((state.get("audit") or {}).get("written")),
    }
    if seconds is not None:
        out["seconds"] = float(seconds)
    return out


def _model_alone(cfg: Dict[str, Any], patient: Dict[str, Any]) -> Dict[str, Any]:
    """Bare joblib call. No verification, no route, no audit."""
    track = patient.get("track") or "sepsis_sage"
    path = resolve_path(cfg, "models_dir") / f"{track}_primary.joblib"
    loaded = _load_tool(path)
    if loaded is None:
        return {
            "probability": None,
            "tool_ok": False,
            "route": None,
            "verification_ok": None,
            "auto_acted": False,
            "note": "model tool missing",
        }
    names = list(loaded.get("feature_names") or [])
    frame = pd.DataFrame([{name: patient.get(name) for name in names}])
    try:
        probability = float(loaded["pipeline"].predict_proba(frame)[0, 1])
        tool_ok = True
        error = None
    except Exception as exc:  # noqa: BLE001
        probability = None
        tool_ok = False
        error = f"{type(exc).__name__}: {exc}"
    return {
        "probability": probability,
        "tool_ok": tool_ok,
        "route": None,
        "verification_ok": None,
        "auto_acted": False,
        "error": error,
        "note": "Model alone has no route and no verification flag.",
    }


def _stress_patients(cfg: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Incomplete/stale teaching rows plus a missing-joblib twin."""
    wanted = {
        "TEACH_S_MISSING_LACTATE",
        "TEACH_S_STALE_VITALS",
        "TEACH_C_STALE_VISIT",
        "TEACH_S_COMPLETE",
        "TEACH_C_COMPLETE",
    }
    rows = [dict(row) for row in TEACHING_SAMPLES if row["patient_id"] in wanted]
    missing = dict(TEACHING_SAMPLES[0])
    missing["patient_id"] = "TEACH_S_MISSING_MODEL"
    rows.append(missing)
    return rows


def _stress_vignettes(cfg: Dict[str, Any]) -> List[Dict[str, Any]]:
    root = project_root()
    broken = dict(cfg)
    broken["paths"] = dict(cfg.get("paths") or {})
    # Simulate an unavailable prediction model to evaluate whether
    # the agentic workflow handles tool failure without automatic action.
    broken["paths"]["models_dir"] = str(root / "artifacts" / "models_missing_on_purpose")
    Path(broken["paths"]["models_dir"]).mkdir(parents=True, exist_ok=True)

    out: List[Dict[str, Any]] = []
    for patient in _stress_patients(cfg):
        run_cfg = broken if patient["patient_id"] == "TEACH_S_MISSING_MODEL" else cfg
        runner = AgentPipeline(run_cfg)
        t0 = time.perf_counter()
        official = runner.run(patient, fast_audit=True, order=ORDER_OFFICIAL)
        t1 = time.perf_counter()
        swapped = runner.run(patient, fast_audit=True, order=ORDER_SWAPPED)
        t2 = time.perf_counter()
        model = _model_alone(run_cfg, patient)
        official_pub = _public_run(official, seconds=t1 - t0)
        swapped_pub = _public_run(swapped, seconds=t2 - t1)
        out.append({
            "patient_id": patient["patient_id"],
            "track": patient.get("track"),
            "official": official_pub,
            "swapped": swapped_pub,
            "model_alone": model,
            "seconds": official_pub["seconds"],
            "swap_hides_verification_gap": (
                official_pub["verification_ok"] is False and swapped_pub["verification_ok"] is True
            ),
            "route_changed_under_swap": official_pub["route"] != swapped_pub["route"],
        })
    return out


def _holdout_order_rates(cfg: Dict[str, Any], limit: int = 60) -> Dict[str, Any]:
    patients = cohort(cfg)
    pipe = AgentPipeline(cfg)
    by_track: Dict[str, Any] = {}
    timings: List[float] = []
    for track, target in (("sepsis_sage", "sepsis_flag"), ("cardioguard", "ascvd_event")):
        frame = holdout_frame(patients, track, target, cfg).head(int(limit))
        official_fail = 0
        swapped_fail = 0
        official_human = 0
        swapped_human = 0
        n = 0
        for _, row in frame.iterrows():
            patient = _patient_dict(row)
            t0 = time.perf_counter()
            official = pipe.run(patient, fast_audit=True, order=ORDER_OFFICIAL)
            timings.append(time.perf_counter() - t0)
            swapped = pipe.run(patient, fast_audit=True, order=ORDER_SWAPPED)
            n += 1
            if not (official.get("verification") or {}).get("ok"):
                official_fail += 1
            if not (swapped.get("verification") or {}).get("ok"):
                swapped_fail += 1
            if (official.get("escalation") or {}).get("route") == "human_review":
                official_human += 1
            if (swapped.get("escalation") or {}).get("route") == "human_review":
                swapped_human += 1
        by_track[track] = {
            "n": n,
            "official_verification_fail_rate": official_fail / n if n else None,
            "swapped_verification_fail_rate": swapped_fail / n if n else None,
            "official_human_review_rate": official_human / n if n else None,
            "swapped_human_review_rate": swapped_human / n if n else None,
            "verification_fail_rate_drop": (
                (official_fail - swapped_fail) / n if n else None
            ),
        }
    return {"by_track": by_track, "timings_seconds": timings}


def _agentic_vs_model_table(stress: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    rows = []
    for item in stress:
        official = item.get("official") or {}
        model = item.get("model_alone") or {}
        rows.append({
            "patient_id": item.get("patient_id"),
            "track": item.get("track"),
            "model_alone_probability": model.get("probability"),
            "model_alone_has_route": model.get("route") is not None,
            "agent_probability": official.get("probability"),
            "agent_route": official.get("route"),
            "agent_verification_ok": official.get("verification_ok"),
            "agent_adds_route": official.get("route") is not None and model.get("route") is None,
            "auto_acted": official.get("auto_acted"),
        })
    return rows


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
    # Use the configured random seed and stratify by outcome to obtain
    # a reproducible holdout while preserving the target class distribution.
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
    """Measure hospital-level lactate missingness in the full synthetic sepsis cohort.
    
    This descriptive analysis examines variation in data availability.
    It does not establish clinical bias or healthcare disparities.
    """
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
        # The Validation/QC agent is not implemented in this workflow.
        # A zero value is a reporting placeholder, not evidence of passed QC.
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
