"""ACC/AHA 2013 Pooled Cohort Equations (Goff et al., Circulation 2014).

This is CardioGuard's *clinical comparator*, not the model we train.

Why it lives in Python instead of YAML
--------------------------------------
The coefficients are published constants. Policy (the 7.5% cut) lives in
config.yaml. Mixing them would hide which number you are allowed to tune.

Race caveat
-----------
The published equations are for Black and White adults aged 40–79. For any
other race we still run the White equation and set caveat=True. Print that.
Do not invent a third equation.

Vignette check (run in Week 6): 55 y, TC 213, HDL 50, untreated SBP 120,
nonsmoker, no diabetes → about 2.1% / 3.0% / 5.3% / 6.1% for White woman,
Black woman, White man, Black man. If your numbers drift, the coefficients
are wrong — do not train until this check passes.
"""

from __future__ import annotations

import math
from typing import Any, Dict, Mapping

import numpy as np

# Black-woman ln(age)*ln(HDL) coefficient 4.475 reproduces the 3.0% vignette.
# Do not "round" these; a 0.01 change moves the vignette off the published table.
PCE = {
    ("F", "White"): dict(
        ln_age=-29.799, ln_age_sq=4.884, ln_tc=13.540, ln_age_ln_tc=-3.114,
        ln_hdl=-13.578, ln_age_ln_hdl=3.149, ln_treated_sbp=2.019,
        ln_age_ln_treated_sbp=0.0, ln_untreated_sbp=1.957,
        ln_age_ln_untreated_sbp=0.0, smoker=7.574, ln_age_smoker=-1.665,
        diabetes=0.661, mean=-29.18, s0=0.9665,
    ),
    ("F", "AA"): dict(
        ln_age=17.114, ln_age_sq=0.0, ln_tc=0.940, ln_age_ln_tc=0.0,
        ln_hdl=-18.920, ln_age_ln_hdl=4.475, ln_treated_sbp=29.291,
        ln_age_ln_treated_sbp=-6.432, ln_untreated_sbp=27.820,
        ln_age_ln_untreated_sbp=-6.087, smoker=0.691, ln_age_smoker=0.0,
        diabetes=0.874, mean=86.61, s0=0.9533,
    ),
    ("M", "White"): dict(
        ln_age=12.344, ln_age_sq=0.0, ln_tc=11.853, ln_age_ln_tc=-2.664,
        ln_hdl=-7.990, ln_age_ln_hdl=1.769, ln_treated_sbp=1.797,
        ln_age_ln_treated_sbp=0.0, ln_untreated_sbp=1.764,
        ln_age_ln_untreated_sbp=0.0, smoker=7.837, ln_age_smoker=-1.795,
        diabetes=0.658, mean=61.18, s0=0.9144,
    ),
    ("M", "AA"): dict(
        ln_age=2.469, ln_age_sq=0.0, ln_tc=0.302, ln_age_ln_tc=0.0,
        ln_hdl=-0.307, ln_age_ln_hdl=0.0, ln_treated_sbp=1.916,
        ln_age_ln_treated_sbp=0.0, ln_untreated_sbp=1.809,
        ln_age_ln_untreated_sbp=0.0, smoker=0.549, ln_age_smoker=0.0,
        diabetes=0.645, mean=19.54, s0=0.8954,
    ),
}


def pce_risk(row: Mapping[str, Any]) -> Dict[str, Any]:
    """Return {probability, equation, caveat} with probability in (0, 1)."""
    # PCE was derived on ages 40–79. Clip rather than extrapolate a 25-year-old.
    age = float(np.clip(float(row.get("age") or 55), 40, 79))
    sex_male = int(row.get("sex_male") or 0)
    race_aa = int(row.get("race_aa") or 0)
    # Outside Black/White derivation groups: White equation + caveat.
    race_value = str(row.get("race") or ("Black" if race_aa else "White"))
    caveat = race_value not in ("Black", "White", "AA", "African American") and not race_aa
    sex = "M" if sex_male else "F"
    race = "AA" if race_aa else "White"
    c = PCE[(sex, race)]
    # Logs of labs: floor the arguments so ln(0) cannot happen on a missing HDL.
    ln_age = math.log(age)
    ln_tc = math.log(max(float(row.get("total_chol") or 190), 100))
    ln_hdl = math.log(max(float(row.get("hdl") or 50), 20))
    ln_sbp = math.log(max(float(row.get("sbp") or 120), 80))
    score = c["ln_age"] * ln_age + c["ln_age_sq"] * ln_age ** 2
    score += c["ln_tc"] * ln_tc + c["ln_age_ln_tc"] * ln_age * ln_tc
    score += c["ln_hdl"] * ln_hdl + c["ln_age_ln_hdl"] * ln_age * ln_hdl
    # Treated vs untreated SBP uses different coefficients (Goff 2014 Table 4).
    if int(row.get("bp_treated") or 0):
        score += c["ln_treated_sbp"] * ln_sbp + c["ln_age_ln_treated_sbp"] * ln_age * ln_sbp
    else:
        score += c["ln_untreated_sbp"] * ln_sbp + c["ln_age_ln_untreated_sbp"] * ln_age * ln_sbp
    smoker = int(row.get("smoker") or 0)
    diabetes = int(row.get("diabetes") or 0)
    score += c["smoker"] * smoker + c["ln_age_smoker"] * ln_age * smoker
    score += c["diabetes"] * diabetes
    # Survival form: 1 − S0^exp(score − mean). Not a logistic regression.
    risk = 1.0 - c["s0"] ** math.exp(score - c["mean"])
    return {
        "probability": float(np.clip(risk, 1e-6, 1 - 1e-6)),
        "equation": f"{sex}_{race}",
        "caveat": caveat,
    }


def vignette_check() -> Dict[str, float]:
    """Four published example probabilities. Call this before you trust PCE."""
    base = dict(age=55, total_chol=213, hdl=50, sbp=120, bp_treated=0, smoker=0, diabetes=0)
    labels = {
        "White woman": dict(sex_male=0, race_aa=0, race="White"),
        "Black woman": dict(sex_male=0, race_aa=1, race="Black"),
        "White man": dict(sex_male=1, race_aa=0, race="White"),
        "Black man": dict(sex_male=1, race_aa=1, race="Black"),
    }
<<<<<<< HEAD
    return {k: pce_risk({**base, **v})["probability"] for k, v in labels.items()}
=======
    return {k: pce_risk({**base, **v})["probability"] for k, v in labels.items()}
>>>>>>> origin/main
