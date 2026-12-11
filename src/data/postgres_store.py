"""One PostgreSQL database for Week 7.

Full MIMIC-IV already occupies mimiciv_hosp and mimiciv_icu. This module
adds a cdss schema in that same database:

* cdss.uci_moments — the Cleveland means that shape CardioGuard
* cdss.patients — synthetic CardioGuard rows only (UCI rows are not copied)
* cdss.v_mimic_adult_icu — a view over full MIMIC adult ICU stays

Nothing here reads the MIMIC-IV demo, writes SQLite, or copies chartevents.
The public GitHub repo contains this code. It does not contain the rows.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import pandas as pd

from src.data.postgres_mimic import connect, connection_settings, table_exists
from src.data.synthetic import generate_synthetic_ehr
from src.data.uci import load_uci_summaries
from src.utils.config import load_config

# Columns written for the chronic cohort. Sepsis stays in the MIMIC schemas.
PATIENT_COLUMNS: List[str] = [
    "patient_id",
    "hospital_id",
    "source",
    "track",
    "age",
    "sex",
    "sex_male",
    "race",
    "race_aa",
    "sbp",
    "total_chol",
    "hdl",
    "a1c",
    "last_visit_days_ago",
    "diagnoses_icd10",
    "medication_names",
    "ascvd_event",
    "bp_treated",
    "diabetes",
    "smoker",
    "comorbidity_count",
]


def require_week7_config(cfg: Dict[str, Any]) -> None:
    """Full MIMIC-IV in Postgres. The demo is not a Week 7 source."""
    data = cfg.get("data") or {}
    if not data.get("use_full_mimic", False):
        raise RuntimeError("Week 7 requires data.use_full_mimic: true.")
    if data.get("use_mimic_demo", False):
        raise RuntimeError(
            "Week 7 does not use the MIMIC-IV demo. Set data.use_mimic_demo: false."
        )


def require_full_mimic(conn, settings: Dict[str, Any]) -> None:
    """The credentialed schemas must already be loaded. Demo CSVs do not count."""
    hosp = settings["hosp_schema"]
    icu = settings["icu_schema"]
    needed = ((hosp, "patients"), (hosp, "admissions"), (icu, "icustays"))
    missing = [f"{schema}.{table}" for schema, table in needed if not table_exists(conn, schema, table)]
    if missing:
        raise RuntimeError(
            "Full MIMIC-IV is not in this database. Missing "
            + ", ".join(missing)
            + ". Load the credentialed extract (see docs/postgres/MIMIC_IV_Postgres.md). "
            "Do not point Week 7 at the demo."
        )


def _q(name: str) -> str:
    return '"' + name.replace('"', "") + '"'


def ensure_cdss(conn, settings: Dict[str, Any]) -> str:
    """Create the course schema next to mimiciv_hosp and mimiciv_icu."""
    schema = settings["cdss_schema"]
    hosp = settings["hosp_schema"]
    icu = settings["icu_schema"]
    s, h, i = _q(schema), _q(hosp), _q(icu)
    statements = [
        f"CREATE SCHEMA IF NOT EXISTS {s}",
        f"""
        CREATE TABLE IF NOT EXISTS {s}.uci_moments (
            feature TEXT PRIMARY KEY,
            value DOUBLE PRECISION,
            note TEXT
        )
        """,
        f"""
        CREATE TABLE IF NOT EXISTS {s}.patients (
            patient_id TEXT PRIMARY KEY,
            hospital_id TEXT,
            source TEXT,
            track TEXT,
            age DOUBLE PRECISION,
            sex TEXT,
            sex_male INTEGER,
            race TEXT,
            race_aa INTEGER,
            sbp DOUBLE PRECISION,
            total_chol DOUBLE PRECISION,
            hdl DOUBLE PRECISION,
            a1c DOUBLE PRECISION,
            last_visit_days_ago DOUBLE PRECISION,
            diagnoses_icd10 TEXT,
            medication_names TEXT,
            ascvd_event INTEGER,
            bp_treated INTEGER,
            diabetes INTEGER,
            smoker INTEGER,
            comorbidity_count INTEGER
        )
        """,
        f"""
        CREATE OR REPLACE VIEW {s}.v_mimic_adult_icu AS
        SELECT
            s.subject_id,
            s.hadm_id,
            s.stay_id,
            p.anchor_age,
            p.gender,
            s.intime,
            s.outtime
        FROM {i}.icustays AS s
        JOIN {h}.patients AS p ON p.subject_id = s.subject_id
        WHERE p.anchor_age >= 18
        """,
    ]
    with conn.cursor() as cur:
        for statement in statements:
            cur.execute(statement)
    return schema


def _execute_values(cur, sql: str, rows: list) -> None:
    try:
        from psycopg2.extras import execute_values
    except ImportError as exc:
        raise RuntimeError(
            "psycopg2 is not installed. From the Week 7 venv: pip install -r requirements.txt"
        ) from exc
    execute_values(cur, sql, rows)


def _clean(value: Any) -> Any:
    if value is None:
        return None
    try:
        if pd.isna(value):
            return None
    except TypeError:
        pass
    return value

<<<<<<< HEAD
# the following function stores the Cleveland 
# statistics in PostgreSQL.
=======

>>>>>>> origin/main
def _replace_moments(conn, schema: str, uci: Dict[str, Any]) -> int:
    heart = uci.get("heart") or {}
    note = (
        "Cleveland moments used to shape CardioGuard. "
        "UCI rows are not stored. Angiographic num is not ascvd_event."
    )
    rows = [(feature, float(value), note) for feature, value in heart.items()]
    with conn.cursor() as cur:
        cur.execute(f"DELETE FROM {_q(schema)}.uci_moments")
        if rows:
            _execute_values(
                cur,
                f"INSERT INTO {_q(schema)}.uci_moments (feature, value, note) VALUES %s",
                rows,
            )
    return len(rows)

<<<<<<< HEAD
## _replace_cardio(...) stores the CardioGuard
#  synthetic patient records in cdss.patients.
=======

>>>>>>> origin/main
def _replace_cardio(conn, schema: str, patients: pd.DataFrame) -> int:
    cardio = patients.loc[patients["track"] == "cardioguard"].copy()
    if cardio.empty:
        raise RuntimeError("Synthetic generator returned no CardioGuard rows.")
    cardio["source"] = "synthetic_uci_shaped"
    present = [column for column in PATIENT_COLUMNS if column in cardio.columns]
    values = [
        tuple(_clean(row[column]) for column in present)
        for _, row in cardio.iterrows()
    ]
    column_sql = ", ".join(present)
    with conn.cursor() as cur:
        cur.execute(f"DELETE FROM {_q(schema)}.patients")
        _execute_values(
            cur,
            f"INSERT INTO {_q(schema)}.patients ({column_sql}) VALUES %s",
            values,
        )
    return len(values)


def load_cdss(cfg: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Create cdss in the MIMIC database and fill the chronic cohort.

    Sepsis is not generated here. Adult ICU stays are read through the view
    over full MIMIC-IV.
    """
    cfg = cfg or load_config()
    require_week7_config(cfg)
    settings = connection_settings(cfg)
    conn = connect(cfg, readonly=False)
    try:
        require_full_mimic(conn, settings)
        schema = ensure_cdss(conn, settings)
        uci = load_uci_summaries(cfg)
        patients, _timeseries = generate_synthetic_ehr(cfg, uci_summaries=uci)
        n_moments = _replace_moments(conn, schema, uci)
        n_cardio = _replace_cardio(conn, schema, patients)
        with conn.cursor() as cur:
            cur.execute(f"SELECT COUNT(*) FROM {_q(schema)}.v_mimic_adult_icu")
            n_adult = int(cur.fetchone()[0])
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    return {
        "database": settings["dbname"],
        "cdss_schema": schema,
        "uci_moments": n_moments,
        "cardioguard_rows": n_cardio,
        "adult_icu_stays": n_adult,
        "uci_from_network": bool(uci.get("used_network")),
    }


def _relation_exists(conn, schema: str, name: str) -> bool:
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT 1 FROM information_schema.tables
            WHERE table_schema = %s AND table_name = %s
            UNION ALL
            SELECT 1 FROM information_schema.views
            WHERE table_schema = %s AND table_name = %s
            """,
            (schema, name, schema, name),
        )
        return cur.fetchone() is not None


def cohort_frame(cfg: Optional[Dict[str, Any]] = None) -> pd.DataFrame:
    """One frame for the notebook chart: MIMIC objects and cdss objects."""
    cfg = cfg or load_config()
    settings = connection_settings(cfg)
    conn = connect(cfg, readonly=True)
    try:
        queries = [
            ("full MIMIC-IV", settings["hosp_schema"], "patients"),
            ("full MIMIC-IV", settings["icu_schema"], "icustays"),
            ("cdss (same database)", settings["cdss_schema"], "patients"),
            ("cdss (same database)", settings["cdss_schema"], "uci_moments"),
            ("cdss (same database)", settings["cdss_schema"], "v_mimic_adult_icu"),
        ]
        rows = []
        for layer, schema_name, table in queries:
            present = _relation_exists(conn, schema_name, table)
            n = 0
            if present:
                with conn.cursor() as cur:
                    cur.execute(f"SELECT COUNT(*) FROM {_q(schema_name)}.{_q(table)}")
                    n = int(cur.fetchone()[0])
            rows.append(
                {
                    "layer": layer,
                    "object": f"{schema_name}.{table}",
                    "n": n,
                    "present": present,
                }
            )
        return pd.DataFrame(rows)
    finally:
<<<<<<< HEAD
        conn.close()
=======
        conn.close()
>>>>>>> origin/main
