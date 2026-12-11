<<<<<<< HEAD
#!/usr/bin/env python
"""Draw a few adult ICU stays from local MIMIC-IV 3.1.

Vitals and labs are left empty on purpose. Week 8 verification should
fail those rows until a later extract joins chartevents and labevents.
The subject_id stays in the gitignored artifact and is not printed.
=======

"""Extract three adult MIMIC-IV 3.1 ICU samples from PostgreSQL.

Vitals and labs remain missing intentionally for Week 8.
>>>>>>> origin/main
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

<<<<<<< HEAD
ROOT = Path(__file__).resolve().parents[1]
MIMIC = Path(r"C:\MIMIC-IV\MIMIC-IV")
=======
from src.data.postgres_mimic import connect, connection_settings
from src.utils.config import load_config

ROOT = Path(__file__).resolve().parents[1]
>>>>>>> origin/main


def _sepsis(code: str, version: str) -> bool:
    c = str(code).replace(".", "").upper()
<<<<<<< HEAD
    if str(version) == "10":
        return c.startswith("A40") or c.startswith("A41") or c.startswith("R652")
    if str(version) == "9":
        return c.startswith("038") or c in {"99591", "99592", "78552"}
=======

    if str(version) == "10":
        return c.startswith(("A40", "A41", "R652"))

    if str(version) == "9":
        return c.startswith("038") or c in {"99591", "99592", "78552"}

>>>>>>> origin/main
    return False


def main() -> int:
<<<<<<< HEAD
    import pandas as pd

    if not (MIMIC / "hosp" / "patients.csv.gz").is_file():
        print("[week8] MIMIC-IV is not under datasets/mimic-iv. Teaching samples still run.")
        return 1
    patients = pd.read_csv(
        MIMIC / "hosp" / "patients.csv.gz",
        usecols=["subject_id", "anchor_age", "gender"],
    )
    stays = pd.read_csv(
        MIMIC / "icu" / "icustays.csv.gz",
        usecols=["subject_id", "hadm_id", "stay_id"],
    )
    adult = stays.merge(patients, on="subject_id", how="inner")
    adult = adult.loc[adult["anchor_age"] >= 18].head(3)
    wanted = set(int(x) for x in adult["hadm_id"])
    sepsis_hadm = set()
    diagnoses = pd.read_csv(
        MIMIC / "hosp" / "diagnoses_icd.csv.gz",
        usecols=["hadm_id", "icd_code", "icd_version"],
    )
    for row in diagnoses.itertuples(index=False):
        hadm = int(row.hadm_id)
        if hadm in wanted and _sepsis(row.icd_code, row.icd_version):
            sepsis_hadm.add(hadm)

    samples = []
    for i, row in enumerate(adult.itertuples(index=False), start=1):
=======
    from psycopg2 import sql

    cfg = load_config()
    settings = connection_settings(cfg)

    try:
        conn = connect(cfg, readonly=True)
    except Exception as exc:
        print(f"[week8] PostgreSQL connection failed: {exc}")
        return 1

    try:
        with conn.cursor() as cur:
            query = sql.SQL("""
                SELECT
                    s.subject_id,
                    s.hadm_id,
                    p.anchor_age,
                    p.gender
                FROM {} AS s
                JOIN {} AS p
                    ON s.subject_id = p.subject_id
                WHERE p.anchor_age >= 18
                  AND s.hadm_id IS NOT NULL
                ORDER BY s.stay_id
                LIMIT 3
            """).format(
                sql.Identifier(settings["icu_schema"], "icustays"),
                sql.Identifier(settings["hosp_schema"], "patients"),
            )

            cur.execute(query)
            adult = cur.fetchall()

            if not adult:
                print("[week8] No adult ICU stays found.")
                return 1

            hadm_ids = [int(row[1]) for row in adult]

            diagnosis_query = sql.SQL("""
                SELECT hadm_id, icd_code, icd_version
                FROM {}
                WHERE hadm_id = ANY(%s)
            """).format(
                sql.Identifier(settings["hosp_schema"], "diagnoses_icd")
            )

            cur.execute(diagnosis_query, (hadm_ids,))

            sepsis_hadm = {
                int(hadm_id)
                for hadm_id, code, version in cur.fetchall()
                if _sepsis(code, version)
            }

    finally:
        conn.close()

    samples = []

    for i, row in enumerate(adult, start=1):
        subject_id, hadm_id, age, gender = row

>>>>>>> origin/main
        samples.append({
            "patient_id": f"MIMIC_SAMPLE_{i}",
            "track": "sepsis_sage",
            "source": "mimic_iv_3.1",
<<<<<<< HEAD
            "age": float(row.anchor_age),
            "sex": row.gender,
            "sepsis_icd": int(row.hadm_id) in sepsis_hadm,
=======
            "age": float(age),
            "sex": gender,
            "sepsis_icd": int(hadm_id) in sepsis_hadm,
>>>>>>> origin/main
            "heart_rate": None,
            "resp_rate": None,
            "temperature": None,
            "sbp": None,
            "map": None,
            "wbc": None,
            "lactate": None,
            "creatinine": None,
            "platelets": None,
            "comorbidity_count": None,
            "gcs_altered": None,
            "last_vital_hours_ago": None,
            "last_lab_hours_ago": None,
        })
<<<<<<< HEAD
    out = ROOT / "artifacts" / "week8_mimic_samples.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(samples, indent=2), encoding="utf-8")
    print(f"[week8] wrote {len(samples)} MIMIC sample rows to {out}")
    print("[week8] subject_id was not written")
=======

    out = ROOT / "artifacts" / "week8_mimic_samples.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(samples, indent=2), encoding="utf-8")

    print(f"[week8] Extracted {len(samples)} adult ICU stays.")
    print(f"[week8] Saved samples to {out}")
    print("[week8] MIMIC identifiers were not saved.")

>>>>>>> origin/main
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
