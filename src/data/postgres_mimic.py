"""Read-only inventory of full MIMIC-IV in PostgreSQL.

Week 7 connects and counts. It does not copy chartevents or labevents into
the repository, and it does not retrain the Week 6 models.

Password comes from the environment (MIMIC_DB_PASSWORD) or a local .env file.
config.yaml may name the host, database, user, and schema. It must not hold
the password.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.utils.config import load_config


def _load_dotenv() -> None:
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    root = Path(__file__).resolve().parents[2]
    load_dotenv(root / ".env")

# Tables Week 7 expects. Large event tables are counted with the planner
# estimate (reltuples), not with SELECT COUNT(*), which can take many minutes.
SMALL_TABLES = (
    ("hosp", "patients"),
    ("hosp", "admissions"),
    ("hosp", "diagnoses_icd"),
    ("icu", "icustays"),
    ("icu", "d_items"),
)
LARGE_TABLES = (
    ("hosp", "labevents"),
    ("icu", "chartevents"),
)

# MetaVision itemids used when a later extract builds the canonical row.
# Confirm these against d_items in your database before you trust a value.
CHART_ITEMIDS = {
    "heart_rate": 220045,
    "resp_rate": 220210,
    "sbp_arterial": 220050,
    "sbp_noninvasive": 220179,
    "map": 220052,
    "spo2": 220277,
    "temperature_f": 223761,
    "temperature_c": 223762,
}
LAB_ITEMIDS = {
    "lactate": 50813,
    "wbc": (51300, 51301),
    "creatinine": 50912,
    "platelets": 51265,
}


def connection_settings(cfg: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Merge YAML defaults with environment variables. Password is env-only."""
    _load_dotenv()
    cfg = cfg or load_config()
    pg = dict(cfg.get("postgres") or {})
    return {
        "host": os.environ.get("MIMIC_DB_HOST", pg.get("host", "localhost")),
        "port": int(os.environ.get("MIMIC_DB_PORT", pg.get("port", 5432))),
        "dbname": os.environ.get("MIMIC_DB_NAME", pg.get("dbname", "mimiciv")),
        "user": os.environ.get("MIMIC_DB_USER", pg.get("user", "mimic")),
        "password": os.environ.get("MIMIC_DB_PASSWORD", ""),
        "hosp_schema": pg.get("hosp_schema", "mimiciv_hosp"),
        "icu_schema": pg.get("icu_schema", "mimiciv_icu"),
        "derived_schema": pg.get("derived_schema", "mimiciv_derived"),
        "cdss_schema": pg.get("cdss_schema", "cdss"),
    }


def connect(cfg: Optional[Dict[str, Any]] = None, *, readonly: bool = True):
    """Open the one Week 7 database.

    Inventory stays read-only. Loading the cdss schema passes readonly=False.
    There is no second database and no SQLite file on this path.
    """
    settings = connection_settings(cfg)
    if not settings["password"]:
        raise RuntimeError(
            "MIMIC_DB_PASSWORD is empty. Copy .env.example to .env and set the "
            "password there. Do not put it in config.yaml."
        )
    try:
        import psycopg2
    except ImportError as exc:
        raise RuntimeError(
            "psycopg2 is not installed. From the Week 7 venv: pip install -r requirements.txt"
        ) from exc
    conn = psycopg2.connect(
        host=settings["host"],
        port=settings["port"],
        dbname=settings["dbname"],
        user=settings["user"],
        password=settings["password"],
        connect_timeout=8,
    )
    if readonly:
        conn.set_session(readonly=True, autocommit=True)
    else:
        conn.set_session(readonly=False, autocommit=False)
    return conn


def _schema_name(settings: Dict[str, Any], kind: str) -> str:
    return settings["hosp_schema"] if kind == "hosp" else settings["icu_schema"]


def list_schemas(conn) -> List[str]:
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT nspname
            FROM pg_namespace
            WHERE nspname NOT LIKE 'pg_%' AND nspname <> 'information_schema'
            ORDER BY 1
            """
        )
        return [row[0] for row in cur.fetchall()]


def table_exists(conn, schema: str, table: str) -> bool:
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT 1
            FROM information_schema.tables
            WHERE table_schema = %s AND table_name = %s
            """,
            (schema, table),
        )
        return cur.fetchone() is not None


def count_exact(conn, schema: str, table: str) -> int:
    with conn.cursor() as cur:
        cur.execute(f'SELECT COUNT(*) FROM "{schema}"."{table}"')
        return int(cur.fetchone()[0])


def count_estimate(conn, schema: str, table: str) -> int:
    """Planner estimate. Safe for chartevents and labevents."""
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT COALESCE(c.reltuples, 0)::bigint
            FROM pg_class c
            JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE n.nspname = %s AND c.relname = %s
            """,
            (schema, table),
        )
        row = cur.fetchone()
        return int(row[0]) if row else 0


def inventory(conn, cfg: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Return schema names and row counts for the Week 7 map."""
    settings = connection_settings(cfg)
    out: Dict[str, Any] = {
        "schemas": list_schemas(conn),
        "tables": [],
        "missing": [],
    }
    for kind, table in SMALL_TABLES:
        schema = _schema_name(settings, kind)
        if table_exists(conn, schema, table):
            out["tables"].append(
                {"schema": schema, "table": table, "n": count_exact(conn, schema, table), "exact": True}
            )
        else:
            out["missing"].append(f"{schema}.{table}")
    for kind, table in LARGE_TABLES:
        schema = _schema_name(settings, kind)
        if table_exists(conn, schema, table):
            out["tables"].append(
                {
                    "schema": schema,
                    "table": table,
                    "n": count_estimate(conn, schema, table),
                    "exact": False,
                }
            )
        else:
            out["missing"].append(f"{schema}.{table}")
    derived = settings["derived_schema"]
    out["derived_present"] = derived in out["schemas"]
<<<<<<< HEAD
    return out
=======
    return out
>>>>>>> origin/main
