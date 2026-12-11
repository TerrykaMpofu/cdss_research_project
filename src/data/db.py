<<<<<<< HEAD
"""Week 6 teaching file (SQLite).

Week 7 does not use this module. The public architecture is one PostgreSQL
database: full MIMIC-IV plus schema cdss. See src/data/postgres_store.py.

=======
"""Week 6 teaching database (SQLite).
>>>>>>> origin/main

Why a database at all?
----------------------
CSV files are fine for a first dump. A small SQLite file is the next step toward
how a hospital actually stores a cohort: one place with a schema, queryable
without re-reading giant CSVs, and a home for *run metadata* (who trained what,
on which N, with which seed).

This is NOT an EHR. It is a local file under artifacts/. Do not put PHI in it.
MIMIC-IV demo is de-identified; still treat it as restricted and do not push
the .sqlite to a public GitHub repo (artifacts/ is gitignored).

Tables
------
patients            one row per encounter in the canonical schema
vitals_timeseries   optional hourly ICU vitals (Sepsis-SAGE)
model_metrics       Layer A numbers from each train run
shap_explanations   one explained hold-out row per track per run

Week 7+ will still read the same patients table. Agents do not get a second
copy of the truth.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

import pandas as pd

from src.utils.config import ensure_dirs, resolve_path


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS patients (
    patient_id TEXT PRIMARY KEY,
    hospital_id TEXT,
    source TEXT,                 -- mimic_iv_demo | synthetic | uci_calibrated
    track TEXT,                  -- sepsis_sage | cardioguard
    age REAL,
    sex TEXT,
    sex_male INTEGER,
    race TEXT,
    race_aa INTEGER,
    heart_rate REAL,
    resp_rate REAL,
    temperature REAL,
    sbp REAL,
    map REAL,
    spo2 REAL,
    gcs_altered INTEGER,
    wbc REAL,
    lactate REAL,
    creatinine REAL,
    platelets REAL,
    total_chol REAL,
    hdl REAL,
    a1c REAL,
    last_lab_hours_ago REAL,
    last_vital_hours_ago REAL,
    last_visit_days_ago REAL,
    diagnoses_icd10 TEXT,
    procedures TEXT,
    medication_names TEXT,
    sepsis_flag INTEGER,
    ascvd_event INTEGER,
    bp_treated INTEGER,
    diabetes INTEGER,
    smoker INTEGER,
    comorbidity_count INTEGER,
    mimic_subject_id TEXT,       -- provenance; null for synthetic
    mimic_hadm_id TEXT
);

CREATE TABLE IF NOT EXISTS vitals_timeseries (
    patient_id TEXT,
    hour INTEGER,
    heart_rate REAL,
    resp_rate REAL,
    temperature REAL,
    sbp REAL,
    spo2 REAL,
    PRIMARY KEY (patient_id, hour)
);

CREATE TABLE IF NOT EXISTS model_metrics (
    run_id TEXT,
    created_at TEXT,
    track TEXT,
    model_name TEXT,
    n_holdout INTEGER,
    n_events INTEGER,
    auroc REAL,
    auprc REAL,
    brier REAL,
    sensitivity REAL,
    specificity REAL,
    threshold REAL,
    comparator_name TEXT,
    notes TEXT,
    PRIMARY KEY (run_id, track, model_name)
);

CREATE TABLE IF NOT EXISTS shap_explanations (
    run_id TEXT,
    track TEXT,
    row_index INTEGER,
    patient_id TEXT,
    probability REAL,
    label INTEGER,
    comparator_value REAL,
    top_features_json TEXT,
    plain_language TEXT,
    PRIMARY KEY (run_id, track)
);
"""


def db_path(cfg: Dict[str, Any]) -> Path:
    """Resolve artifacts/cdss_week6.sqlite (or whatever YAML names)."""
    ensure_dirs(cfg)  # mkdir so the first run does not fail on a missing artifacts/
    return resolve_path(cfg, "sqlite_db")  # always relative to repo root, not cwd


def connect(cfg: Dict[str, Any]) -> sqlite3.Connection:
    """Open SQLite and create tables if this is the first run."""
    path = db_path(cfg)
    path.parent.mkdir(parents=True, exist_ok=True)
    # One file = one database. No host, port, or password for Week 6.
    conn = sqlite3.connect(path)
    # Future-proof: if we add FKs later, SQLite will actually enforce them.
    conn.execute("PRAGMA foreign_keys = ON")
    # IF NOT EXISTS so a second train run does not wipe the schema definition.
    conn.executescript(SCHEMA_SQL)
    return conn


def replace_patients(cfg: Dict[str, Any], patients: pd.DataFrame) -> int:
    """Overwrite the patients table with the current canonical cohort.

    We replace (not append) so a re-run with a new seed cannot mix two
    generations and silently leak rows across the train/test split.
    """
    conn = connect(cfg)
    try:
        # DELETE (not DROP) keeps the schema. Append-only would mix two seeds
        # and leak yesterday's patients into today's test fold.
        conn.execute("DELETE FROM patients")
        # Only persist canonical columns. Extra notebook columns stay out of SQL.
        cols = [
            c for c in patients.columns
            if c in {
                "patient_id", "hospital_id", "source", "track", "age", "sex",
                "sex_male", "race", "race_aa", "heart_rate", "resp_rate",
                "temperature", "sbp", "map", "spo2", "gcs_altered", "wbc",
                "lactate", "creatinine", "platelets", "total_chol", "hdl", "a1c",
                "last_lab_hours_ago", "last_vital_hours_ago", "last_visit_days_ago",
                "diagnoses_icd10", "procedures", "medication_names", "sepsis_flag",
                "ascvd_event", "bp_treated", "diabetes", "smoker",
                "comorbidity_count", "mimic_subject_id", "mimic_hadm_id",
            }
        ]
        patients[cols].to_sql("patients", conn, if_exists="append", index=False)
        conn.commit()  # without commit, another process would see an empty table
        return len(patients)
    finally:
        conn.close()  # always close, even if to_sql raises


def replace_timeseries(cfg: Dict[str, Any], timeseries: Optional[pd.DataFrame]) -> int:
    if timeseries is None or timeseries.empty:
        return 0
    conn = connect(cfg)
    try:
        # Same replace-not-append rule as patients: a new seed must not mix hours.
        conn.execute("DELETE FROM vitals_timeseries")
        keep = [c for c in timeseries.columns if c in {
            "patient_id", "hour", "heart_rate", "resp_rate", "temperature", "sbp", "spo2",
        }]
        timeseries[keep].to_sql("vitals_timeseries", conn, if_exists="append", index=False)
        conn.commit()
        return len(timeseries)
    finally:
        conn.close()


def load_patients(cfg: Dict[str, Any]) -> pd.DataFrame:
    conn = connect(cfg)
    try:
        # SELECT * is acceptable here: the table *is* the canonical schema.
        return pd.read_sql_query("SELECT * FROM patients", conn)
    finally:
        conn.close()


def record_metrics(cfg: Dict[str, Any], run_id: str, rows: list) -> None:
    """Persist Layer A metrics so the notebook and the CLI share one source of truth."""
    conn = connect(cfg)
    try:
        # UTC so two laptops in different timezones can compare run_id folders.
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        for row in rows:
            conn.execute(
                """
                INSERT OR REPLACE INTO model_metrics
                (run_id, created_at, track, model_name, n_holdout, n_events,
                 auroc, auprc, brier, sensitivity, specificity, threshold,
                 comparator_name, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id, now, row["track"], row["model_name"],
                    row.get("n_holdout"), row.get("n_events"),
                    row.get("auroc"), row.get("auprc"), row.get("brier"),
                    row.get("sensitivity"), row.get("specificity"),
                    row.get("threshold"), row.get("comparator_name"),
                    row.get("notes", ""),
                ),
            )
        conn.commit()
    finally:
        conn.close()


def record_shap(cfg: Dict[str, Any], run_id: str, payload: Dict[str, Any]) -> None:
    conn = connect(cfg)
    try:
        # One explained row per (run_id, track). Re-running Week 6 overwrites it.
        conn.execute(
            """
            INSERT OR REPLACE INTO shap_explanations
            (run_id, track, row_index, patient_id, probability, label,
             comparator_value, top_features_json, plain_language)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id, payload["track"], payload.get("row_index"),
                payload.get("patient_id"), payload.get("probability"),
                payload.get("label"), payload.get("comparator_value"),
                json.dumps(payload.get("top_features") or []),
                payload.get("plain_language", ""),
            ),
        )
        conn.commit()
    finally:
<<<<<<< HEAD
        conn.close()
=======
        conn.close()
>>>>>>> origin/main
