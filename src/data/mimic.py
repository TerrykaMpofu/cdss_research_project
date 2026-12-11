"""MIMIC-IV *Clinical Database Demo* (Week 6).

Syllabus data source for Sepsis-SAGE until the group has a PhysioNet DUA
for full MIMIC-IV. The demo is open, ~100 de-identified ICU patients, no
CITI. It is a *schema and provenance* check, not an external validation set.

What this file downloads (small hosp/icu tables)
------------------------------------------------
  hosp/patients.csv.gz       age, sex, subject_id
  hosp/admissions.csv.gz     hadm_id, admittime
  hosp/diagnoses_icd.csv.gz  ICD codes → sepsis_flag
  icu/icustays.csv.gz        ICU stay keys

Lab itemids we look for if labevents is present (optional, larger file):
  50813 lactate, 51300/51301 WBC, 50912 creatinine, 51265 platelets

If PhysioNet is unreachable, download_mimic_demo() returns False and the
loader falls back to synthetic (config data.allow_synthetic_fallback).
That is expected on some classroom networks. Record it in environment_notes.md.

Do not commit the downloaded CSVs. datasets/** is gitignored.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Optional

import numpy as np
import pandas as pd
import requests

from src.utils.config import ensure_dirs, resolve_path
<<<<<<< HEAD

SEPSIS_ICD = {"A419", "A4101", "A4102", "R6520", "R6521", "A41.9", "R65.20", "R65.21"}
# MIMIC-IV demo often stores ICD-10 without dots.
SEPSIS_PREFIXES = ("A41", "R652")

LAB_ITEMIDS = {
    "lactate": {50813},
    "wbc": {51300, 51301},
    "creatinine": {50912},
    "platelets": {51265},
}


def demo_dir(cfg: Dict[str, Any]) -> Path:
    ensure_dirs(cfg)
    key = "mimic_demo_dir" if "mimic_demo_dir" in cfg.get("paths", {}) else "mimic_dir"
    return resolve_path(cfg, key)


def ensure_mimic_available(cfg: Dict[str, Any]) -> Path:
    """Return the demo folder. Does not download credentials. Raises if missing
    and fallback is disabled."""
    path = demo_dir(cfg)
    patients = path / "hosp" / "patients.csv.gz"
    if patients.is_file() or (path / "hosp" / "patients.csv").is_file():
        return path
    if cfg.get("data", {}).get("allow_synthetic_fallback", True):
        return path
    raise FileNotFoundError(
        f"MIMIC-IV demo not found at {path}. Run: python -m src.main --mode download"
    )


def download_mimic_demo(cfg: Dict[str, Any]) -> Dict[str, Any]:
    """Fetch the open demo tables. Returns {ok, files, error}."""
    data_cfg = cfg.get("data", {})
    # YAML can turn the demo off when a group later points at full MIMIC-IV.
    if not data_cfg.get("use_mimic_demo", True):
        return {"ok": False, "skipped": True, "reason": "use_mimic_demo is false"}
=======


SEPSIS_ICD = {
    "A419",
    "A4101",
    "A4102",
    "R6520",
    "R6521",
    "A41.9",
    "R65.20",
    "R65.21",
}

SEPSIS_PREFIXES = (
    "A41",
    "R652",
)


LAB_ITEMIDS = {
    "lactate": {50813},
    "wbc": {51300, 51301},
    "creatinine": {50912},
    "platelets": {51265},
}


def demo_dir(cfg: Dict[str, Any]) -> Path:
    ensure_dirs(cfg)

    key = (
        "mimic_demo_dir"
        if "mimic_demo_dir" in cfg.get("paths", {})
        else "mimic_dir"
    )

    return resolve_path(
        cfg,
        key,
    )


def ensure_mimic_available(cfg: Dict[str, Any]) -> Path:
    """Return the demo folder.

    Does not download credentials. Raises if missing and fallback
    is disabled.
    """

    path = demo_dir(cfg)

    patients = (
        path
        / "hosp"
        / "patients.csv.gz"
    )

    if (
        patients.is_file()
        or (
            path
            / "hosp"
            / "patients.csv"
        ).is_file()
    ):
        return path

    if cfg.get(
        "data",
        {},
    ).get(
        "allow_synthetic_fallback",
        True,
    ):
        return path

    raise FileNotFoundError(
        f"MIMIC-IV demo not found at {path}. "
        "Run: python -m src.main --mode download"
    )


def download_mimic_demo(
    cfg: Dict[str, Any],
) -> Dict[str, Any]:
    """Fetch the open demo tables. Returns {ok, files, error}."""

    data_cfg = cfg.get(
        "data",
        {},
    )

    if not data_cfg.get(
        "use_mimic_demo",
        True,
    ):
        return {
            "ok": False,
            "skipped": True,
            "reason": "use_mimic_demo is false",
        }

>>>>>>> origin/main
    base = data_cfg.get(
        "mimic_iv_demo_base_url",
        "https://physionet.org/files/mimic-iv-demo/2.2",
    ).rstrip("/")
<<<<<<< HEAD
    root = demo_dir(cfg)
    # Intentionally skip chartevents/labevents here: they are large and would
    # eat the lab hour. Missing vitals on demo rows are a Week 8 teaching hook.
=======

    root = demo_dir(cfg)

>>>>>>> origin/main
    rels = [
        "hosp/patients.csv.gz",
        "hosp/admissions.csv.gz",
        "hosp/diagnoses_icd.csv.gz",
        "icu/icustays.csv.gz",
    ]
<<<<<<< HEAD
    saved = []
    # PhysioNet sometimes 403s anonymous clients with no User-Agent.
    headers = {"User-Agent": "SAT5141-student-week6/1.0 (teaching; educational use)"}
    for rel in rels:
        dest = root / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        # Reuse a previous download so the second notebook run is offline.
        if dest.is_file() and dest.stat().st_size > 100:
            saved.append(str(dest))
            continue
        url = f"{base}/{rel}"
        try:
            resp = requests.get(url, headers=headers, timeout=60)
            resp.raise_for_status()  # 404/403 become exceptions, not empty files
            dest.write_bytes(resp.content)
            saved.append(str(dest))
        except Exception as exc:  # noqa: BLE001 — class networks fail; do not crash the lab
            return {"ok": False, "files": saved, "error": f"{url}: {exc}"}
    return {"ok": True, "files": saved, "error": None}


def _read_table(folder: Path, rel: str) -> Optional[pd.DataFrame]:
    gz = folder / rel
    plain = folder / rel.replace(".csv.gz", ".csv")
    for path in (gz, plain):
        if path.is_file():
            return pd.read_csv(path, compression="infer")
=======

    saved = []

    headers = {
        "User-Agent":
        "SAT5141-student-week6/1.0 "
        "(teaching; educational use)"
    }

    for rel in rels:

        dest = root / rel

        dest.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        if (
            dest.is_file()
            and dest.stat().st_size > 100
        ):
            saved.append(
                str(dest)
            )
            continue

        url = f"{base}/{rel}"

        try:
            resp = requests.get(
                url,
                headers=headers,
                timeout=60,
            )

            resp.raise_for_status()

            dest.write_bytes(
                resp.content
            )

            saved.append(
                str(dest)
            )

        except Exception as exc:
            return {
                "ok": False,
                "files": saved,
                "error": f"{url}: {exc}",
            }

    return {
        "ok": True,
        "files": saved,
        "error": None,
    }


def _read_table(
    folder: Path,
    rel: str,
) -> Optional[pd.DataFrame]:

    gz = folder / rel

    plain = folder / rel.replace(
        ".csv.gz",
        ".csv",
    )

    for path in (
        gz,
        plain,
    ):

        if path.is_file():

            return pd.read_csv(
                path,
                compression="infer",
            )

>>>>>>> origin/main
    return None


def _is_sepsis_code(code: Any) -> bool:
<<<<<<< HEAD
    if code is None or (isinstance(code, float) and np.isnan(code)):
        return False
    # MIMIC stores A419; clinicians write A41.9. Strip dots so both match.
    s = str(code).replace(".", "").upper()
    return s in {c.replace(".", "") for c in SEPSIS_ICD} or s.startswith("A41") or s.startswith("R652")


def map_mimic_to_canonical(cfg: Dict[str, Any]) -> pd.DataFrame:
=======

    if code is None or (
        isinstance(code, float)
        and np.isnan(code)
    ):
        return False

    s = (
        str(code)
        .replace(".", "")
        .upper()
    )

    return (
        s in {
            c.replace(".", "")
            for c in SEPSIS_ICD
        }
        or s.startswith("A41")
        or s.startswith("R652")
    )


def map_mimic_to_canonical(
    cfg: Dict[str, Any],
) -> pd.DataFrame:
>>>>>>> origin/main
    """Map demo tables onto docs/canonical_schema.md (sepsis_sage track).

    Labs are often missing in this thin mapper (we skip the huge chartevents
    file on purpose so the working session stays minutes, not hours). Missing
    lactate is a *feature* for Week 8: verification should fail those rows.
    For Week 6 training we still concatenate synthetic sepsis rows so AUROC
    is estimable. Tag source='mimic_iv_demo' so you can count them.
    """
<<<<<<< HEAD
    root = demo_dir(cfg)
    patients = _read_table(root, "hosp/patients.csv.gz")
    admissions = _read_table(root, "hosp/admissions.csv.gz")
    diagnoses = _read_table(root, "hosp/diagnoses_icd.csv.gz")
    stays = _read_table(root, "icu/icustays.csv.gz")
    if patients is None or admissions is None:
        return pd.DataFrame()

    # One ICU-ish encounter per subject when icustays exist, else first admission.
    # drop_duplicates keeps the *first* stay — fine for a demo map, not a
    # research extract (full MIMIC would pick index ICU stay by policy).
    if stays is not None and "hadm_id" in stays.columns:
        enc = stays.drop_duplicates("subject_id")
        key = "hadm_id"
    else:
        enc = admissions.drop_duplicates("subject_id")
        key = "hadm_id"

    if diagnoses is not None and "icd_code" in diagnoses.columns:
        # Label = any sepsis ICD on that hadm_id. This is a billing flag, not
        # Sepsis-3 onset time. Say that when you write Q4.2.
        sepsis_hadm = set(
            diagnoses.loc[diagnoses["icd_code"].map(_is_sepsis_code), "hadm_id"].astype(str)
        )
    else:
        sepsis_hadm = set()

    demo_pat = patients.set_index("subject_id")
    rows = []
    for _, stay in enc.iterrows():
        sid = stay.get("subject_id")
        hadm = stay.get(key)
        if sid not in demo_pat.index:
            continue
        p = demo_pat.loc[sid]
        if isinstance(p, pd.DataFrame):
            p = p.iloc[0]
        gender = str(p.get("gender") or "U").upper()
        # MIMIC-IV uses anchor_age (shifted), not date of birth.
        age = p.get("anchor_age")
        hadm_s = str(int(hadm)) if pd.notna(hadm) else ""
        flag = int(hadm_s in sepsis_hadm)
        rows.append({
            "patient_id": f"MIMICDEMO_{sid}_{hadm_s or 'x'}",  # never SYN_*
            "hospital_id": "Hospital_A",  # demo is one site; synthetic has A/B/C
            "source": "mimic_iv_demo",  # never mix this tag with synthetic
            "track": "sepsis_sage",      # demo is ICU; CardioGuard is outpatient synthetic
            "age": float(age) if pd.notna(age) else np.nan,
            "sex": "F" if gender == "F" else ("M" if gender == "M" else "U"),
            "sex_male": 1 if gender == "M" else 0,
            "race": "White",
            "race_aa": 0,
            # NaNs on purpose: we did not download chartevents. Week 6 trains
            # on synthetic sepsis; Week 8 Verification must fail these demo rows
            # until labs/vitals are mapped from the full extract.
            "heart_rate": np.nan,
            "resp_rate": np.nan,
            "temperature": np.nan,
            "sbp": np.nan,
            "map": np.nan,
            "spo2": np.nan,
            "gcs_altered": 0,
            "wbc": np.nan,
            "lactate": np.nan,
            "creatinine": np.nan,
            "platelets": np.nan,
            "total_chol": np.nan,
            "hdl": np.nan,
            "a1c": np.nan,
            "last_lab_hours_ago": 6.0,
            "last_vital_hours_ago": 2.0,
            "last_visit_days_ago": 0.0,
            "diagnoses_icd10": "A41.9" if flag else "",
            "procedures": "",
            "medication_names": "",
            "sepsis_flag": flag,
            "ascvd_event": 0,
            "bp_treated": 0,
            "diabetes": 0,
            "smoker": 0,
            "comorbidity_count": 0,
            "mimic_subject_id": str(sid),
            "mimic_hadm_id": hadm_s,
        })
    return pd.DataFrame(rows)
=======

    root = demo_dir(cfg)

    patients = _read_table(
        root,
        "hosp/patients.csv.gz",
    )

    admissions = _read_table(
        root,
        "hosp/admissions.csv.gz",
    )

    diagnoses = _read_table(
        root,
        "hosp/diagnoses_icd.csv.gz",
    )

    stays = _read_table(
        root,
        "icu/icustays.csv.gz",
    )

    if patients is None or admissions is None:
        return pd.DataFrame()

    if (
        stays is not None
        and "hadm_id" in stays.columns
    ):

        enc = stays.drop_duplicates(
            "subject_id"
        )

        key = "hadm_id"

    else:

        enc = admissions.drop_duplicates(
            "subject_id"
        )

        key = "hadm_id"

    if (
        diagnoses is not None
        and "icd_code" in diagnoses.columns
    ):

        sepsis_hadm = set(
            diagnoses.loc[
                diagnoses[
                    "icd_code"
                ].map(
                    _is_sepsis_code
                ),
                "hadm_id",
            ].astype(
                str
            )
        )

    else:

        sepsis_hadm = set()

    demo_pat = patients.set_index(
        "subject_id"
    )

    rows = []

    for _, stay in enc.iterrows():

        sid = stay.get(
            "subject_id"
        )

        hadm = stay.get(
            key
        )

        if sid not in demo_pat.index:
            continue

        p = demo_pat.loc[
            sid
        ]

        if isinstance(
            p,
            pd.DataFrame,
        ):
            p = p.iloc[0]

        gender = str(
            p.get("gender")
            or "U"
        ).upper()

        age = p.get(
            "anchor_age"
        )

        hadm_s = (
            str(int(hadm))
            if pd.notna(hadm)
            else ""
        )

        flag = int(
            hadm_s in sepsis_hadm
        )

        rows.append(
            {
                "patient_id":
                    f"MIMICDEMO_{sid}_{hadm_s or 'x'}",

                "hospital_id":
                    "Hospital_A",

                "source":
                    "mimic_iv_demo",

                "track":
                    "sepsis_sage",

                "age":
                    float(age)
                    if pd.notna(age)
                    else np.nan,

                "sex":
                    "F"
                    if gender == "F"
                    else (
                        "M"
                        if gender == "M"
                        else "U"
                    ),

                "sex_male":
                    1
                    if gender == "M"
                    else 0,

                "race":
                    "White",

                "race_aa":
                    0,

                "heart_rate":
                    np.nan,

                "resp_rate":
                    np.nan,

                "temperature":
                    np.nan,

                "sbp":
                    np.nan,

                "map":
                    np.nan,

                "spo2":
                    np.nan,

                "gcs_altered":
                    0,

                "wbc":
                    np.nan,

                "lactate":
                    np.nan,

                "creatinine":
                    np.nan,

                "platelets":
                    np.nan,

                "total_chol":
                    np.nan,

                "hdl":
                    np.nan,

                "a1c":
                    np.nan,

                "last_lab_hours_ago":
                    6.0,

                "last_vital_hours_ago":
                    2.0,

                "last_visit_days_ago":
                    0.0,

                "diagnoses_icd10":
                    "A41.9"
                    if flag
                    else "",

                "procedures":
                    "",

                "medication_names":
                    "",

                "sepsis_flag":
                    flag,

                "ascvd_event":
                    0,

                "bp_treated":
                    0,

                "diabetes":
                    0,

                "smoker":
                    0,

                "comorbidity_count":
                    0,

                "mimic_subject_id":
                    str(sid),

                "mimic_hadm_id":
                    hadm_s,
            }
        )

    return pd.DataFrame(
        rows
    )
>>>>>>> origin/main
