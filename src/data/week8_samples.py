<<<<<<< HEAD
"""Teaching rows for Agent v1. These are not MIMIC patients.

MIMIC-IV 3.1 samples are built at runtime by scripts/week8_mimic_samples.py
and written under artifacts/, which is gitignored.
=======

"""Teaching rows for Agent v1. These are not MIMIC patients.

MIMIC-IV 3.1 samples are built at runtime by
scripts/week8_mimic_samples.py.
>>>>>>> origin/main
"""

from __future__ import annotations

from typing import Any, Dict, List

TEACHING_SAMPLES: List[Dict[str, Any]] = [
    {
        "patient_id": "TEACH_S_COMPLETE",
        "track": "sepsis_sage",
        "source": "teaching_sample",
        "age": 67,
        "heart_rate": 118,
        "resp_rate": 26,
        "temperature": 38.4,
        "sbp": 88,
        "map": 62,
        "wbc": 16.2,
        "lactate": 3.4,
        "creatinine": 1.6,
        "platelets": 140,
        "comorbidity_count": 3,
        "gcs_altered": 1,
        "last_vital_hours_ago": 0.5,
        "last_lab_hours_ago": 2,
    },
    {
        "patient_id": "TEACH_S_MISSING_LACTATE",
        "track": "sepsis_sage",
        "source": "teaching_sample",
        "age": 71,
        "heart_rate": 102,
        "resp_rate": 24,
        "temperature": 37.8,
        "sbp": 96,
        "map": 70,
        "wbc": 13.1,
        "lactate": None,
        "creatinine": 1.1,
        "platelets": 180,
        "comorbidity_count": 2,
        "gcs_altered": 0,
        "last_vital_hours_ago": 1,
        "last_lab_hours_ago": 6,
    },
    {
        "patient_id": "TEACH_S_STALE_VITALS",
        "track": "sepsis_sage",
        "source": "teaching_sample",
        "age": 58,
        "heart_rate": 90,
        "resp_rate": 18,
        "temperature": 37.0,
        "sbp": 124,
        "map": 84,
        "wbc": 9.4,
        "lactate": 1.2,
        "creatinine": 0.9,
        "platelets": 220,
        "comorbidity_count": 1,
        "gcs_altered": 0,
        "last_vital_hours_ago": 9,
        "last_lab_hours_ago": 3,
    },
    {
        "patient_id": "TEACH_C_COMPLETE",
        "track": "cardioguard",
        "source": "teaching_sample",
        "age": 62,
        "sex_male": 1,
        "race_aa": 0,
        "total_chol": 230,
        "hdl": 42,
        "sbp": 148,
        "bp_treated": 1,
        "diabetes": 1,
        "smoker": 0,
        "a1c": 7.1,
        "last_visit_days_ago": 40,
    },
    {
        "patient_id": "TEACH_C_STALE_VISIT",
        "track": "cardioguard",
        "source": "teaching_sample",
        "age": 70,
        "sex_male": 0,
        "race_aa": 1,
        "total_chol": 210,
        "hdl": 55,
        "sbp": 136,
        "bp_treated": 1,
        "diabetes": 0,
        "smoker": 0,
        "a1c": 5.8,
        "last_visit_days_ago": 500,
    },
<<<<<<< HEAD
=======

>>>>>>> origin/main
    {
        "patient_id": "TEACH_S_QUIET",
        "track": "sepsis_sage",
        "source": "teaching_sample",
        "age": 40,
        "heart_rate": 72,
        "resp_rate": 14,
        "temperature": 36.8,
        "sbp": 128,
        "map": 90,
        "wbc": 7.0,
        "lactate": 0.8,
        "creatinine": 0.8,
        "platelets": 250,
        "comorbidity_count": 0,
        "gcs_altered": 0,
        "last_vital_hours_ago": 0.5,
        "last_lab_hours_ago": 2,
    },
<<<<<<< HEAD
=======

>>>>>>> origin/main
]
