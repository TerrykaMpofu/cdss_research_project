"""Multi-hospital synthetic EHR. Always available. No PHI.

Why synthetic exists in Week 6
------------------------------
The MIMIC-IV *demo* is ~100 ICU patients — too small for a stable AUROC and
it has no CardioGuard outpatient panel. This generator gives both tracks
enough N to train, with intentional missingness (Hospital_B) so you can see
why Week 8 verification must run on the *raw* row.
<<<<<<< HEAD
=======

Hospitals A/B/C (missingness and acuity) come from config.yaml.

Intentionally emit stale and incomplete rows so Escalation has work to do.
>>>>>>> origin/main

If sepsis AUROC hits 1.00, the label is too clean. The noise term in z is
the overlap that keeps AUROC in the 0.5–0.8 teaching band.
"""

from __future__ import annotations

from typing import Any, Dict, Optional, Tuple

import numpy as np
import pandas as pd

from src.data.preprocess import qsofa_points

<<<<<<< HEAD
=======
def generate_synthetic_ehr(
    cfg: Dict[str, Any],
    uci_summaries: Optional[Dict[str, Any]] = None,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Return patients_canonical and vitals_timeseries."""

    seed = int(cfg.get("project", {}).get("random_seed", 42))
    rng = np.random.default_rng(seed)
>>>>>>> origin/main

def _sigmoid(z: np.ndarray) -> np.ndarray:
    # Clip stops overflow: exp(40) is inf; the label would become all 1s.
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))


def generate_synthetic_ehr(
    cfg: Dict[str, Any],
    uci_summaries: Optional[Dict[str, Any]] = None,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Return (patients_canonical, vitals_timeseries).

    uci_summaries, when present, shift CardioGuard age/SBP/cholesterol means
    toward Cleveland. Those UCI *rows* are not appended (leakage of a
    different target).
    """
    # Seed from YAML so two laptops print the same AUROC for the lab write-up.
    seed = int(cfg.get("project", {}).get("random_seed", 42))
    rng = np.random.default_rng(seed)
    n = int(cfg.get("data", {}).get("n_synthetic_patients", 900))
    # Split the synthetic pool across tracks so both projects train.
    n_s = max(n // 2, 200)
    n_c = max(n - n_s, 200)
    hours = int(cfg.get("data", {}).get("n_timeseries_hours", 24))

    # Hospital_B has the highest missingness on purpose: Week 8 fail-closed demo.
    hospitals = cfg.get("data", {}).get("hospitals") or [
        {"id": "Hospital_A", "missingness": 0.04},
        {"id": "Hospital_B", "missingness": 0.12},
        {"id": "Hospital_C", "missingness": 0.08},
    ]
    names = [h["id"] for h in hospitals]
    miss = {h["id"]: float(h.get("missingness", 0.08)) for h in hospitals}

    sepsis = _sepsis_block(rng, n_s, names, miss)
    cardio = _cardio_block(rng, n_c, names, uci_summaries)
    patients = pd.concat([sepsis, cardio], ignore_index=True)
    # Hourly vitals are generated only for sepsis (acute track). CardioGuard
    # is a chronic snapshot; last_visit_days_ago carries that timescale.
    ts = _timeseries(rng, sepsis, hours)
    return patients, ts


def _sepsis_block(rng, n, names, miss) -> pd.DataFrame:
    # Distributions are "ICU-ish", not MIMIC-fitted. Do not treat them as real priors.
    lactate = rng.lognormal(0.35, 0.55, n).clip(0.4, 12)
    rr = rng.normal(20, 5.5, n).clip(8, 48)
    sbp = rng.normal(118, 18, n).clip(70, 190)
    wbc = rng.normal(11, 4.5, n).clip(1.5, 40)
    hr = rng.normal(92, 16, n).clip(40, 170)
    temp = rng.normal(37.2, 0.7, n)
    map_ = (sbp * 0.72 + rng.normal(10, 4, n)).clip(50, 140)
    creat = rng.lognormal(0.15, 0.45, n).clip(0.3, 8)
    platelets = rng.normal(220, 70, n).clip(30, 600)
    age = rng.normal(64, 13, n).clip(18, 95)
    comorb = rng.integers(0, 6, n)
    gcs = rng.binomial(1, 0.12, n)
    hosp = rng.choice(names, n)
    # Linear predictor for P(sepsis). Coefficients are teaching knobs, not
    # published odds ratios. The N(0, 1.35) term is what keeps AUROC < 1.0.
    z = (
        0.45 * (lactate - 1.6)
        + 0.07 * (rr - 18)
        - 0.015 * (sbp - 115)
        + 0.05 * (wbc - 10)
        + 0.12 * comorb
        + rng.normal(0, 1.35, n)  # overlap / irreducible error
        - 1.55                     # intercept → modest prevalence, not 50/50
    )
    y = rng.binomial(1, _sigmoid(z))
    # Missing lactate is applied AFTER the label is drawn, so the true physiology
    # still exists — the model just cannot see it. That is the H1 (verify-before-
    # impute) teaching case: imputing here would invent a number the EHR never had.
    lactate_obs = lactate.copy()
    for hid, rate in miss.items():
        idx = np.where(hosp == hid)[0]
        drop = idx[rng.random(len(idx)) < rate]
        lactate_obs[drop] = np.nan
    rows = []
    for i in range(n):
        row = {
            "patient_id": f"SYN_S_{i:04d}",  # namespace distinct from MIMICDEMO_*
            "hospital_id": str(hosp[i]),
            "source": "synthetic",
            "track": "sepsis_sage",
            "age": float(age[i]),
            "sex": "F" if i % 2 else "M",
            "sex_male": 0 if i % 2 else 1,
            "race": "White",
            "race_aa": 0,
            "heart_rate": float(hr[i]),
            "resp_rate": float(rr[i]),
            "temperature": float(temp[i]),
            "sbp": float(sbp[i]),
            "map": float(map_[i]),
            "spo2": float(rng.normal(96, 3)),
            "gcs_altered": int(gcs[i]),
            "wbc": float(wbc[i]),
            "lactate": None if np.isnan(lactate_obs[i]) else float(lactate_obs[i]),
            "creatinine": float(creat[i]),
            "platelets": float(platelets[i]),
            # Lipid / A1c columns exist in the canonical schema but are NaN on
            # the acute track so you cannot accidentally train sepsis on HDL.
            "total_chol": np.nan,
            "hdl": np.nan,
            "a1c": np.nan,
            "last_lab_hours_ago": float(rng.uniform(1, 20)),
            "last_vital_hours_ago": float(rng.uniform(0.2, 3)),
            "last_visit_days_ago": 0.0,  # in-hospital; CardioGuard uses days
            "diagnoses_icd10": "A41.9;R65.20" if y[i] else "J18.9",
            "procedures": "5A1935Z" if y[i] else "",
            "medication_names": "norepinephrine;vancomycin" if y[i] else "acetaminophen",
            "sepsis_flag": int(y[i]),
            "ascvd_event": 0,
            "bp_treated": int(rng.random() < 0.4),
            "diabetes": int(rng.random() < 0.2),
            "smoker": int(rng.random() < 0.15),
            "comorbidity_count": int(comorb[i]),
            "mimic_subject_id": None,  # provenance: this row is not MIMIC
            "mimic_hadm_id": None,
        }
        # Comparator is attached now so train.py does not re-invent qSOFA.
        row["qsofa"] = qsofa_points(row)
        rows.append(row)
    return pd.DataFrame(rows)


def _cardio_block(rng, n, names, uci_summaries) -> pd.DataFrame:
    # UCI Cleveland *means* shift the generator. UCI *rows* are never concatenated.
    heart = (uci_summaries or {}).get("heart") or {}
    age_mean = float(heart.get("age", 58))
    sbp_mean = float(heart.get("sbp", 130))
    chol_mean = float(heart.get("total_chol", 205))
    # PCE derivation age is 40–79; clip so the comparator is in-range.
    age = rng.normal(age_mean, 8, n).clip(40, 75)
    sex_male = rng.binomial(1, float(heart.get("sex_male", 0.48)), n)
    race_aa = rng.binomial(1, 0.20, n)
    chol = rng.normal(chol_mean, 38, n).clip(130, 340)
    hdl = rng.normal(52, 14, n).clip(25, 100)
    sbp = rng.normal(sbp_mean, 16, n).clip(95, 190)
    treated = rng.binomial(1, 0.45, n)
    dm = rng.binomial(1, 0.28, n)
    smoker = rng.binomial(1, 0.16, n)
    # A1c is higher when diabetes=1 so the forest has a correlated lab, not a
    # second independent label.
    a1c = np.where(dm == 1, rng.normal(7.2, 0.9, n), rng.normal(5.4, 0.35, n)).clip(4.5, 12)
    z = (
        0.035 * (age - 55)
        + 0.008 * (chol - 190)
        - 0.02 * (hdl - 55)
        + 0.012 * (sbp - 125)
        + 0.7 * dm
        + 0.55 * smoker
        + 0.2 * sex_male
        + rng.normal(0, 1.25, n)  # keep events overlapping with PCE, not a clone
        - 2.4
    )
    y = rng.binomial(1, _sigmoid(z))
    hosp = rng.choice(names, n)
    rows = []
    for i in range(n):
        meds = ["lisinopril"]
        if treated[i]:
            meds.append("amlodipine")
        if dm[i]:
            meds.append("metformin")
        if y[i] or chol[i] > 240:
            meds.append("simvastatin")
        rows.append({
            "patient_id": f"SYN_C_{i:04d}",
            "hospital_id": str(hosp[i]),
            "source": "synthetic",
            "track": "cardioguard",
            "age": float(age[i]),
            "sex": "M" if sex_male[i] else "F",
            "sex_male": int(sex_male[i]),
            "race": "Black" if race_aa[i] else "White",
            "race_aa": int(race_aa[i]),
            "heart_rate": float(rng.normal(76, 10)),
            "resp_rate": float(rng.normal(16, 2)),
            "temperature": 36.7,
            "sbp": float(sbp[i]),
            "map": float(sbp[i] * 0.7),
            "spo2": 98.0,
            # Acute labs are NaN on the chronic track (different care setting).
            "gcs_altered": 0,
            "wbc": np.nan,
            "lactate": np.nan,
            "creatinine": float(rng.normal(1.0, 0.25)),
            "platelets": np.nan,
            "total_chol": float(chol[i]),
            "hdl": float(hdl[i]),
            "a1c": float(a1c[i]),
            "last_lab_hours_ago": float(rng.uniform(24, 200)),
            "last_vital_hours_ago": float(rng.uniform(24, 200)),
            "last_visit_days_ago": float(rng.uniform(10, 400)),
            "diagnoses_icd10": ";".join(x for x in ["I10", "E11.9" if dm[i] else "", "I25.10" if y[i] else ""] if x),
            "procedures": "80061;83036",
            "medication_names": ";".join(meds),
            "sepsis_flag": 0,
            "ascvd_event": int(y[i]),
            "bp_treated": int(treated[i]),
            "diabetes": int(dm[i]),
            "smoker": int(smoker[i]),
            "comorbidity_count": int(dm[i] + treated[i] + smoker[i]),
            "mimic_subject_id": None,
            "mimic_hadm_id": None,
        })
    return pd.DataFrame(rows)


def _timeseries(rng, sepsis: pd.DataFrame, hours: int) -> pd.DataFrame:
    # Snapshot models in Week 6 ignore this table. It exists so Week 9–10 can
    # attach a sequence without regenerating the cohort.
    frames = []
    for _, row in sepsis.iterrows():
        for h in range(hours):
            frames.append({
                "patient_id": row["patient_id"],
                "hour": h,
                "heart_rate": float(row["heart_rate"] + rng.normal(0, 4)),
                "resp_rate": float(row["resp_rate"] + rng.normal(0, 1.5)),
                "temperature": float(row["temperature"] + rng.normal(0, 0.15)),
                "sbp": float(row["sbp"] + rng.normal(0, 5)),
                "spo2": float((row.get("spo2") or 96) + rng.normal(0, 1)),
            })
<<<<<<< HEAD
    return pd.DataFrame(frames)
=======
    return pd.DataFrame(frames)
>>>>>>> origin/main
