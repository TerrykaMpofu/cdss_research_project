"""Week 6 cohort builder: demo + synthetic → CSV + SQLite.

Order of operations (do not reverse)
------------------------------------
1. Try MIMIC-IV demo download (Sepsis-SAGE provenance rows).
2. Load UCI summaries (CardioGuard *means* only).
3. Generate synthetic EHR for both tracks (always, so AUROC is estimable).
4. Concatenate, write CSV, replace SQLite patients table.

Training still uses the synthetic sepsis block for discrimination. MIMIC demo
rows are kept in the same table so you can print N_demo vs N_synthetic. Do
<<<<<<< HEAD
not claim demo N ≈ 100 is a pivotal test set (Q4.2).
=======
not claim demo N ≈ 100 is a pivotal test set.
>>>>>>> origin/main
"""

from __future__ import annotations

from typing import Any, Dict, Tuple

import pandas as pd

<<<<<<< HEAD
from src.data.db import load_patients, replace_patients, replace_timeseries
from src.data.mimic import download_mimic_demo, map_mimic_to_canonical
from src.data.synthetic import generate_synthetic_ehr
from src.data.uci import load_uci_summaries
from src.utils.config import ensure_dirs, resolve_path


def download_all(cfg: Dict[str, Any]) -> Dict[str, Any]:
    """CLI --mode download. Network is optional; synthetic does not need it."""
    ensure_dirs(cfg)
    # Demo download is best-effort. A classroom firewall should not stop the lab.
    mimic = download_mimic_demo(cfg)
    # UCI is means-only. Failures here just use FALLBACK moments in uci.py.
    uci = load_uci_summaries(cfg)
    return {
        "mimic_demo": mimic,
        "uci": {"used_network": uci.get("used_network"), "error": uci.get("error")},
    }


def build_cohort(cfg: Dict[str, Any]) -> Tuple[pd.DataFrame, pd.DataFrame]:
    ensure_dirs(cfg)
    # Always attempt download first so SQLite can stamp source=mimic_iv_demo
    # when PhysioNet is reachable. Synthetic still runs either way.
    download_all(cfg)
    uci = load_uci_summaries(cfg)
    # Synthetic is the training fuel (N≈900). Demo is provenance, not AUROC N.
    patients, timeseries = generate_synthetic_ehr(cfg, uci_summaries=uci)
    try:
        demo = map_mimic_to_canonical(cfg)
    except Exception as exc:  # noqa: BLE001 — missing CSVs must not abort train
        demo = pd.DataFrame()
        print("[week6] MIMIC demo map skipped:", exc)
    if demo is not None and not demo.empty:
        # Concat after synthetic so patient_id namespaces never collide
        # (SYN_S_* / SYN_C_* vs MIMICDEMO_*).
        patients = pd.concat([patients, demo], ignore_index=True)
        print(f"[week6] appended {len(demo)} MIMIC-IV demo rows (source=mimic_iv_demo)")
    else:
        print("[week6] no MIMIC-IV demo rows — training on synthetic only (allowed)")

    processed = resolve_path(cfg, "processed_dir")
    processed.mkdir(parents=True, exist_ok=True)
    # CSV is the human-readable dump; SQLite is the queryable copy of record.
    patients.to_csv(processed / "patients_canonical.csv", index=False)
    timeseries.to_csv(processed / "vitals_timeseries.csv", index=False)
    # replace_* DELETE then INSERT so a new seed cannot mix with yesterday's rows.
    n_pat = replace_patients(cfg, patients)
    n_ts = replace_timeseries(cfg, timeseries)
    print(f"[week6] wrote {n_pat} patients and {n_ts} vital rows to SQLite")
    # Counts by source×track is the first number to copy into challenge_log.md.
    print(patients.groupby(["source", "track"]).size().to_string())
    return patients, timeseries


def load_processed(cfg: Dict[str, Any]) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Prefer SQLite; fall back to CSV; build if neither exists."""
    try:
        patients = load_patients(cfg)
        if len(patients):
            processed = resolve_path(cfg, "processed_dir")
            ts_path = processed / "vitals_timeseries.csv"
            # Timeseries currently lives in CSV; Week 6 snapshot models ignore it.
            ts = pd.read_csv(ts_path) if ts_path.is_file() else pd.DataFrame()
            return patients, ts
    except Exception:
        # Corrupt/empty sqlite is recoverable: try CSV, then regenerate.
        pass
    processed = resolve_path(cfg, "processed_dir")
    csv = processed / "patients_canonical.csv"
    if csv.is_file():
        ts_path = processed / "vitals_timeseries.csv"
        ts = pd.read_csv(ts_path) if ts_path.is_file() else pd.DataFrame()
        return pd.read_csv(csv), ts
    # First-run convenience: train can be called before download.
    return build_cohort(cfg)
=======
from src.data.db import (
    load_patients,
    replace_patients,
    replace_timeseries,
)

from src.data.mimic import (
    download_mimic_demo,
    map_mimic_to_canonical,
)

from src.data.synthetic import (
    generate_synthetic_ehr,
)

from src.data.uci import (
    load_uci_summaries,
)

from src.utils.config import (
    ensure_dirs,
    resolve_path,
)


def download_all(
    cfg: Dict[str, Any],
) -> Dict[str, Any]:
    """CLI --mode download. Network is optional; synthetic does not need it."""

    ensure_dirs(cfg)

    mimic = download_mimic_demo(
        cfg
    )

    uci = load_uci_summaries(
        cfg
    )

    return {
        "mimic_demo":
            mimic,

        "uci": {
            "used_network":
                uci.get(
                    "used_network"
                ),

            "error":
                uci.get(
                    "error"
                ),
        },
    }


def build_cohort(
    cfg: Dict[str, Any],
) -> Tuple[
    pd.DataFrame,
    pd.DataFrame,
]:

    ensure_dirs(cfg)

    download_all(
        cfg
    )

    uci = load_uci_summaries(
        cfg
    )

    patients, timeseries = (
        generate_synthetic_ehr(
            cfg,
            uci_summaries=uci,
        )
    )

    try:

        demo = map_mimic_to_canonical(
            cfg
        )

    except Exception as exc:

        demo = pd.DataFrame()

        print(
            "[week6] MIMIC demo map skipped:",
            exc,
        )

    if (
        demo is not None
        and not demo.empty
    ):

        patients = pd.concat(
            [
                patients,
                demo,
            ],
            ignore_index=True,
        )

        print(
            f"[week6] appended {len(demo)} "
            "MIMIC-IV demo rows "
            "(source=mimic_iv_demo)"
        )

    else:

        print(
            "[week6] no MIMIC-IV demo rows — "
            "training on synthetic only (allowed)"
        )

    processed = resolve_path(
        cfg,
        "processed_dir",
    )

    processed.mkdir(
        parents=True,
        exist_ok=True,
    )

    patients.to_csv(
        processed
        / "patients_canonical.csv",
        index=False,
    )

    timeseries.to_csv(
        processed
        / "vitals_timeseries.csv",
        index=False,
    )

    n_pat = replace_patients(
        cfg,
        patients,
    )

    n_ts = replace_timeseries(
        cfg,
        timeseries,
    )

    print(
        f"[week6] wrote {n_pat} patients "
        f"and {n_ts} vital rows to SQLite"
    )

    print(
        patients.groupby(
            [
                "source",
                "track",
            ]
        ).size().to_string()
    )

    return (
        patients,
        timeseries,
    )


def load_processed(
    cfg: Dict[str, Any],
) -> Tuple[
    pd.DataFrame,
    pd.DataFrame,
]:
    """Prefer SQLite; fall back to CSV; build if neither exists."""

    try:

        patients = load_patients(
            cfg
        )

        if len(patients):

            processed = resolve_path(
                cfg,
                "processed_dir",
            )

            ts_path = (
                processed
                / "vitals_timeseries.csv"
            )

            ts = (
                pd.read_csv(
                    ts_path
                )
                if ts_path.is_file()
                else pd.DataFrame()
            )

            return (
                patients,
                ts,
            )

    except Exception:
        pass

    processed = resolve_path(
        cfg,
        "processed_dir",
    )

    csv = (
        processed
        / "patients_canonical.csv"
    )

    if csv.is_file():

        ts_path = (
            processed
            / "vitals_timeseries.csv"
        )

        ts = (
            pd.read_csv(
                ts_path
            )
            if ts_path.is_file()
            else pd.DataFrame()
        )

        return (
            pd.read_csv(
                csv
            ),
            ts,
        )

    return build_cohort(
        cfg
    )
>>>>>>> origin/main
