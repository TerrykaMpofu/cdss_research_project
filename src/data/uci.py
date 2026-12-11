"""UCI public tables — *calibration*, not default training rows.

Cleveland Heart and Pima Diabetes are open. They are NOT 10-year ASCVD
events and they are NOT ICU sepsis labels. If you train CardioGuard on
Cleveland rows, the disease flag is angiography-referral CAD, not Goff 2014
ASCVD. That is leakage of a different target.

Week 6 default: download if the network works, compute means, pass those
means into the synthetic generator. If the download fails, use the
hard-coded fallback moments below (documented, not hidden).
"""

from __future__ import annotations

from typing import Any, Dict

import numpy as np

# Published-scale fallbacks if UCI is unreachable during the working session.
# These are approximate Cleveland moments, not a secret second dataset.
FALLBACK = {
    "heart": {"age": 54.4, "sex_male": 0.68, "sbp": 131.6, "total_chol": 246.7},
    "diabetes": {"age": 33.2, "a1c_proxy": 5.8},
}


def load_uci_summaries(cfg: Dict[str, Any]) -> Dict[str, Any]:
    """Return {heart: {...}, diabetes: {...}, used_network: bool}."""
    # YAML can skip the network entirely (airplane / Colab without this URL).
    if not cfg.get("data", {}).get("download_uci", True):
        return {"heart": FALLBACK["heart"], "diabetes": FALLBACK["diabetes"], "used_network": False}
    try:
        import pandas as pd

        heart_url = "https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/processed.cleveland.data"
        # No header in the UCI file; names come from the UCI documentation.
        cols = ["age", "sex", "cp", "trestbps", "chol", "fbs", "restecg", "thalach", "exang", "oldpeak", "slope", "ca", "thal", "num"]
        heart = pd.read_csv(heart_url, header=None, names=cols, na_values="?")
        summary = {
            "heart": {
                # Means only. The `num` angiography target is intentionally unused.
                "age": float(np.nanmean(heart["age"])),
                "sex_male": float(np.nanmean(heart["sex"])),
                "sbp": float(np.nanmean(heart["trestbps"])),
                "total_chol": float(np.nanmean(heart["chol"])),
            },
            "diabetes": FALLBACK["diabetes"],
            "used_network": True,
            "n_heart": int(len(heart)),
        }
        return summary
    except Exception as exc:  # noqa: BLE001 — session must run offline
        return {
            "heart": FALLBACK["heart"],
            "diabetes": FALLBACK["diabetes"],
            "used_network": False,
            "error": str(exc),
<<<<<<< HEAD
        }
=======
        }
>>>>>>> origin/main
