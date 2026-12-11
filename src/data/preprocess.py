"""Scoring helpers that MUST run after verification has already recorded issues.

Week 6 uses qSOFA as the *Sepsis-SAGE clinical comparator*, not as an agent.
Week 8 will call the same function from Data Verification / Preprocessing.

qSOFA (Singer 2016, Sepsis-3 companion):
    +1  respiratory rate >= 22
    +1  systolic BP <= 100
    +1  altered mentation (we store that as gcs_altered == 1)

A score >= 2 is the usual bedside positive call. It is a *rule*, not a
probability. When we report AUROC for qSOFA we use score/3 so the ROC has
more than one operating point — say that in the paper.

SOFA-lite is a teaching proxy (lactate, MAP, platelets, creatinine). It is
NOT the 24-hour ICU SOFA used in Sepsis-3. Label it as a proxy in the write-up.
"""

from __future__ import annotations

from typing import Any, Dict, Mapping

import numpy as np
import pandas as pd


def qsofa_points(row: Mapping[str, Any]) -> int:
    """Return 0–3. Write the test BEFORE you generate 800 patients (Q3.3)."""
    rr = row.get("resp_rate")
    sbp = row.get("sbp")
    altered = row.get("gcs_altered")
    score = 0
    # Missing RR cannot award the point. Do not impute 16 then score qSOFA.
    if rr is not None and not (isinstance(rr, float) and np.isnan(rr)) and float(rr) >= 22:
        score += 1
    # Hypotension point is SBP, not MAP. MAP belongs to SOFA-lite below.
    if sbp is not None and not (isinstance(sbp, float) and np.isnan(sbp)) and float(sbp) <= 100:
        score += 1
    # We do not recompute GCS here. gcs_altered is a 0/1 already on the row.
    if altered is not None and int(altered) == 1:
        score += 1
    return score


def sofa_lite(row: Mapping[str, Any]) -> float:
    """Unvalidated teaching proxy. Do not call this 'SOFA' in the paper without the caveat."""
    parts = []
    lactate = row.get("lactate")
    if lactate is not None and not (isinstance(lactate, float) and np.isnan(lactate)):
        parts.append(min(float(lactate) / 2.0, 4.0))
    map_ = row.get("map")
    if map_ is not None and not (isinstance(map_, float) and np.isnan(map_)):
        parts.append(max(0.0, (70.0 - float(map_)) / 20.0))
    platelets = row.get("platelets")
    if platelets is not None and not (isinstance(platelets, float) and np.isnan(platelets)):
        parts.append(max(0.0, (150.0 - float(platelets)) / 50.0))
    creat = row.get("creatinine")
    if creat is not None and not (isinstance(creat, float) and np.isnan(creat)):
        parts.append(min(max(float(creat) - 1.2, 0.0) / 1.0, 4.0))
    return float(sum(parts)) if parts else 0.0


def impute_for_scoring(row: Dict[str, Any], cfg: Dict[str, Any], *, already_verified: bool) -> Dict[str, Any]:
    """Median-style fill for *scoring only*.

    If already_verified is False we still fill (Week 6 has no Verification
    agent yet) but we stamp imputed_unchecked=True so later weeks can see
    that this path skipped the trust check. That stamp is the H1 teaching hook.
    """
    out = dict(row)
    # Flag is the audit trail: Week 8 should refuse to score when this is True
    # and required labs are still missing.
    out["imputed_unchecked"] = not already_verified
    numeric = [
        "heart_rate", "resp_rate", "temperature", "sbp", "map", "spo2",
        "wbc", "lactate", "creatinine", "platelets", "total_chol", "hdl", "a1c",
    ]
    # Healthy-ish defaults, not cohort medians. Using 1.0 for missing lactate
    # would *hide* sepsis if you scored qSOFA/SOFA after this fill — another
    # reason verification must run first.
    defaults = {
        "heart_rate": 80, "resp_rate": 16, "temperature": 36.8, "sbp": 120,
        "map": 80, "spo2": 97, "wbc": 8.0, "lactate": 1.0, "creatinine": 0.9,
        "platelets": 220, "total_chol": 190, "hdl": 50, "a1c": 5.6,
    }
    imputed = []
    for key in numeric:
        val = out.get(key)
        if val is None or (isinstance(val, float) and np.isnan(val)):
            out[key] = defaults[key]
            imputed.append(key)
    out["imputed_fields"] = imputed
    return out


def attach_qsofa(patients: pd.DataFrame) -> pd.DataFrame:
    """Vector helper used by train.py so every sepsis row has a comparator."""
    out = patients.copy()
    out["qsofa"] = out.apply(qsofa_points, axis=1)
<<<<<<< HEAD
    return out
=======
    return out
>>>>>>> origin/main
