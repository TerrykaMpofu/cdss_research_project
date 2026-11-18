"""Week 6 reference run: both baselines, comparators, and one SHAP row each.

Re-run from notebooks/02_model_training.ipynb. Seed 42. Synthetic fallback.
Prints AUROC, sensitivity, and specificity. Does not train agents.
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
import shap
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

# Goff 2014 vignette check: 55 y, TC 213, HDL 50, untreated SBP 120,
# nonsmoker, no diabetes -> ~2.1% / 3.0% / 5.3% / 6.1%.
# Black women: ln(age) x ln(HDL) coefficient 4.475 reproduces the 3.0% vignette.
PCE = {
    ("F", "White"): dict(ln_age=-29.799, ln_age_sq=4.884, ln_tc=13.540, ln_age_ln_tc=-3.114, ln_hdl=-13.578, ln_age_ln_hdl=3.149, ln_treated_sbp=2.019, ln_age_ln_treated_sbp=0.0, ln_untreated_sbp=1.957, ln_age_ln_untreated_sbp=0.0, smoker=7.574, ln_age_smoker=-1.665, diabetes=0.661, mean=-29.18, s0=0.9665),
    ("F", "AA"): dict(ln_age=17.114, ln_age_sq=0.0, ln_tc=0.940, ln_age_ln_tc=0.0, ln_hdl=-18.920, ln_age_ln_hdl=4.475, ln_treated_sbp=29.291, ln_age_ln_treated_sbp=-6.432, ln_untreated_sbp=27.820, ln_age_ln_untreated_sbp=-6.087, smoker=0.691, ln_age_smoker=0.0, diabetes=0.874, mean=86.61, s0=0.9533),
    ("M", "White"): dict(ln_age=12.344, ln_age_sq=0.0, ln_tc=11.853, ln_age_ln_tc=-2.664, ln_hdl=-7.990, ln_age_ln_hdl=1.769, ln_treated_sbp=1.797, ln_age_ln_treated_sbp=0.0, ln_untreated_sbp=1.764, ln_age_ln_untreated_sbp=0.0, smoker=7.837, ln_age_smoker=-1.795, diabetes=0.658, mean=61.18, s0=0.9144),
    ("M", "AA"): dict(ln_age=2.469, ln_age_sq=0.0, ln_tc=0.302, ln_age_ln_tc=0.0, ln_hdl=-0.307, ln_age_ln_hdl=0.0, ln_treated_sbp=1.916, ln_age_ln_treated_sbp=0.0, ln_untreated_sbp=1.809, ln_age_ln_untreated_sbp=0.0, smoker=0.549, ln_age_smoker=0.0, diabetes=0.645, mean=19.54, s0=0.8954),
}


def sigmoid(z):
    return 1 / (1 + np.exp(-np.clip(z, -30, 30)))


def pce_risk(age, sex_male, race_aa, total_chol, hdl, sbp, bp_treated, smoker, diabetes):
    """10-year ASCVD probability. White equation plus a caveat flag when race is not Black or White."""
    age = float(np.clip(age, 40, 79))
    sex = "M" if int(sex_male) else "F"
    race = "AA" if int(race_aa) else "White"
    c = PCE[(sex, race)]
    ln_age = math.log(age)
    ln_tc = math.log(max(float(total_chol), 100))
    ln_hdl = math.log(max(float(hdl), 20))
    ln_sbp = math.log(max(float(sbp), 80))
    score = c["ln_age"] * ln_age + c["ln_age_sq"] * ln_age**2
    score += c["ln_tc"] * ln_tc + c["ln_age_ln_tc"] * ln_age * ln_tc
    score += c["ln_hdl"] * ln_hdl + c["ln_age_ln_hdl"] * ln_age * ln_hdl
    if int(bp_treated):
        score += c["ln_treated_sbp"] * ln_sbp + c["ln_age_ln_treated_sbp"] * ln_age * ln_sbp
    else:
        score += c["ln_untreated_sbp"] * ln_sbp + c["ln_age_ln_untreated_sbp"] * ln_age * ln_sbp
    score += c["smoker"] * int(smoker) + c["ln_age_smoker"] * ln_age * int(smoker)
    score += c["diabetes"] * int(diabetes)
    risk = 1.0 - c["s0"] ** math.exp(score - c["mean"])
    return float(np.clip(risk, 0, 1))


def sens_spec(y, pred):
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    sens = tp / (tp + fn) if (tp + fn) else float("nan")
    spec = tn / (tn + fp) if (tn + fp) else float("nan")
    return sens, spec


def report(track, name, y, proba, pred):
    sens, spec = sens_spec(y, pred)
    print(
        f"{track:12} {name:22} AUROC {roc_auc_score(y, proba):.3f}  "
        f"AUPRC {average_precision_score(y, proba):.3f}  "
        f"Brier {brier_score_loss(y, np.clip(proba, 0, 1)):.3f}  "
        f"Sens {sens:.3f}  Spec {spec:.3f}"
    )


def top_shap(explainer, frame, feature_names, class_index=1):
    values = np.array(explainer.shap_values(frame))
    if values.ndim == 3 and values.shape[-1] == 2:
        values = values[0, :, class_index]
    elif values.ndim == 3 and values.shape[0] == 2:
        values = values[class_index, 0]
    elif values.ndim == 2:
        values = values[0]
    values = np.array(values).ravel()
    order = np.argsort(np.abs(values))[::-1][:5]
    return [(feature_names[j], float(frame.iloc[0, j]), float(values[j])) for j in order]


def main():
    rng = np.random.default_rng(42)
    print("PCE vignette (target 0.021, 0.030, 0.053, 0.061)")
    for sex_male, race_aa, label in [(0, 0, "White woman"), (0, 1, "Black woman"), (1, 0, "White man"), (1, 1, "Black man")]:
        print(f"  {label}: {pce_risk(55, sex_male, race_aa, 213, 50, 120, 0, 0, 0):.4f}")
    print("qSOFA hand check RR 24, SBP 95, altered mentation ->", int(24 >= 22) + int(95 <= 100) + 1)

    n = 800
    lactate = rng.lognormal(0.35, 0.55, n).clip(0.4, 12)
    rr = rng.normal(20, 5.5, n).clip(8, 48)
    sbp = rng.normal(118, 18, n).clip(70, 190)
    wbc = rng.normal(11, 4.5, n).clip(1.5, 40)
    hr = rng.normal(92, 16, n).clip(40, 170)
    temp = rng.normal(37.2, 0.7, n)
    map_ = (sbp * 0.72 + rng.normal(10, 4, n)).clip(50, 140)
    creat = rng.lognormal(0.15, 0.45, n).clip(0.3, 8)
    platelets = rng.normal(220, 70, n).clip(30, 600)
    age_s = rng.normal(64, 13, n).clip(18, 95)
    comorb = rng.integers(0, 6, n)
    gcs = rng.binomial(1, 0.12, n)
    hosp = rng.choice(["Hospital_A", "Hospital_B", "Hospital_C"], n, p=[0.4, 0.35, 0.25])
    # Noisy label. Shared features plus overlap, so AUROC should not reach 1.
    z = (
        0.45 * (lactate - 1.6)
        + 0.07 * (rr - 18)
        - 0.015 * (sbp - 115)
        + 0.05 * (wbc - 10)
        + 0.12 * comorb
        + rng.normal(0, 1.35, n)
        - 1.55
    )
    y_s = rng.binomial(1, sigmoid(z))
    lactate_obs = lactate.copy()
    b_idx = np.where(hosp == "Hospital_B")[0]
    drop = b_idx[rng.random(len(b_idx)) < 0.12]
    lactate_obs[drop] = np.nan
    print(
        f"Sepsis N={n} prevalence={y_s.mean():.3f}  "
        f"Hospital_B lactate missing before impute={np.isnan(lactate_obs[hosp == 'Hospital_B']).mean():.3f} "
        f"({len(drop)} rows)"
    )
    sepsis_cols = ["heart_rate", "resp_rate", "temperature", "sbp", "map", "wbc", "lactate", "creatinine", "platelets", "age", "comorbidity_count"]
    Xs = pd.DataFrame(
        {
            "heart_rate": hr,
            "resp_rate": rr,
            "temperature": temp,
            "sbp": sbp,
            "map": map_,
            "wbc": wbc,
            "lactate": lactate_obs,
            "creatinine": creat,
            "platelets": platelets,
            "age": age_s,
            "comorbidity_count": comorb,
        }
    )
    qsofa = ((rr >= 22).astype(int) + (sbp <= 100).astype(int) + gcs).astype(int)
    Xs_tr, Xs_te, ys_tr, ys_te, q_tr, q_te = train_test_split(
        Xs, y_s, qsofa, test_size=0.25, random_state=42, stratify=y_s
    )
    print(f"Sepsis hold-out N={len(ys_te)} events={int(ys_te.sum())}")
    sepsis_lr = Pipeline(
        [
            ("imp", SimpleImputer(strategy="median")),
            ("sc", StandardScaler()),
            ("clf", LogisticRegression(max_iter=800, random_state=42)),
        ]
    )
    sepsis_xgb = Pipeline(
        [
            ("imp", SimpleImputer(strategy="median")),
            (
                "clf",
                XGBClassifier(
                    n_estimators=200,
                    max_depth=3,
                    learning_rate=0.08,
                    subsample=0.9,
                    colsample_bytree=0.9,
                    eval_metric="logloss",
                    random_state=42,
                    n_jobs=1,
                ),
            ),
        ]
    )
    sepsis_lr.fit(Xs_tr, ys_tr)
    sepsis_xgb.fit(Xs_tr, ys_tr)
    for name, model in [("logistic_regression", sepsis_lr), ("xgboost", sepsis_xgb)]:
        proba = model.predict_proba(Xs_te)[:, 1]
        report("Sepsis-SAGE", name, ys_te, proba, (proba >= 0.35).astype(int))
    report("Sepsis-SAGE", "qSOFA>=2", ys_te, q_te / 3.0, (q_te >= 2).astype(int))

    sx = sepsis_xgb.predict_proba(Xs_te)[:, 1]
    cands = np.where((sx >= 0.35) & (sx <= 0.85))[0]
    i_s = int(cands[np.argmax(sx[cands])]) if len(cands) else int(np.argmax(sx))
    Xs_imp = pd.DataFrame(sepsis_xgb.named_steps["imp"].transform(Xs_te), columns=sepsis_cols)
    sepsis_expl = shap.TreeExplainer(sepsis_xgb.named_steps["clf"])
    print(
        f"Sepsis SHAP row {i_s}: label={int(ys_te[i_s])} "
        f"probability={sx[i_s]:.3f} qSOFA={int(q_te[i_s])}"
    )
    for feat, val, contrib in top_shap(sepsis_expl, Xs_imp.iloc[[i_s]], sepsis_cols, class_index=1):
        print(f"  {feat:20} value={val:8.2f}  shap={contrib:+.3f}")

    age = rng.uniform(40, 75, n)
    sex_male = rng.binomial(1, 0.48, n)
    race_aa = rng.binomial(1, 0.20, n)
    chol = rng.normal(205, 38, n).clip(130, 340)
    hdl = rng.normal(52, 14, n).clip(25, 100)
    sbp_c = rng.normal(130, 16, n).clip(95, 190)
    treated = rng.binomial(1, 0.45, n)
    dm = rng.binomial(1, 0.28, n)
    smoker = rng.binomial(1, 0.16, n)
    a1c = np.where(dm == 1, rng.normal(7.2, 0.9, n), rng.normal(5.4, 0.35, n)).clip(4.5, 12)
    zc = (
        0.035 * (age - 55)
        + 0.008 * (chol - 190)
        - 0.02 * (hdl - 55)
        + 0.012 * (sbp_c - 125)
        + 0.7 * dm
        + 0.55 * smoker
        + 0.2 * sex_male
        + rng.normal(0, 1.25, n)
        - 2.4
    )
    y_c = rng.binomial(1, sigmoid(zc))
    print(f"Cardio N={n} prevalence={y_c.mean():.3f} age {age.min():.1f}-{age.max():.1f}")
    cardio_cols = ["age", "sex_male", "race_aa", "total_chol", "hdl", "sbp", "bp_treated", "diabetes", "smoker", "a1c"]
    Xc = pd.DataFrame(
        {
            "age": age,
            "sex_male": sex_male,
            "race_aa": race_aa,
            "total_chol": chol,
            "hdl": hdl,
            "sbp": sbp_c,
            "bp_treated": treated,
            "diabetes": dm,
            "smoker": smoker,
            "a1c": a1c,
        }
    )
    pce = np.array(
        [
            pce_risk(age[k], sex_male[k], race_aa[k], chol[k], hdl[k], sbp_c[k], treated[k], smoker[k], dm[k])
            for k in range(n)
        ]
    )
    Xc_tr, Xc_te, yc_tr, yc_te, pce_tr, pce_te = train_test_split(
        Xc, y_c, pce, test_size=0.25, random_state=42, stratify=y_c
    )
    print(f"Cardio hold-out N={len(yc_te)} events={int(yc_te.sum())}")
    cardio_lr = Pipeline(
        [
            ("imp", SimpleImputer(strategy="median")),
            ("sc", StandardScaler()),
            ("clf", LogisticRegression(max_iter=800, random_state=42)),
        ]
    )
    cardio_rf = Pipeline(
        [
            ("imp", SimpleImputer(strategy="median")),
            (
                "clf",
                RandomForestClassifier(
                    n_estimators=300,
                    max_depth=6,
                    min_samples_leaf=8,
                    random_state=42,
                    n_jobs=1,
                ),
            ),
        ]
    )
    cardio_lr.fit(Xc_tr, yc_tr)
    cardio_rf.fit(Xc_tr, yc_tr)
    for name, model in [("logistic_regression", cardio_lr), ("random_forest", cardio_rf)]:
        proba = model.predict_proba(Xc_te)[:, 1]
        report("CardioGuard", name, yc_te, proba, (proba >= 0.50).astype(int))
    report("CardioGuard", "PCE>=0.075", yc_te, pce_te, (pce_te >= 0.075).astype(int))

    cx = cardio_rf.predict_proba(Xc_te)[:, 1]
    cands = np.where((cx >= 0.25) & (cx <= 0.80))[0]
    i_c = int(cands[np.argmax(cx[cands])]) if len(cands) else int(np.argmax(cx))
    Xc_imp = pd.DataFrame(cardio_rf.named_steps["imp"].transform(Xc_te), columns=cardio_cols)
    cardio_expl = shap.TreeExplainer(cardio_rf.named_steps["clf"])
    print(
        f"Cardio SHAP row {i_c}: label={int(yc_te[i_c])} "
        f"probability={cx[i_c]:.3f} PCE={pce_te[i_c]:.3f}"
    )
    for feat, val, contrib in top_shap(cardio_expl, Xc_imp.iloc[[i_c]], cardio_cols, class_index=1):
        print(f"  {feat:20} value={val:8.2f}  shap={contrib:+.3f}")
    print("UCI rows appended to training: no")
    print("Layer B agent rates: not computed in Week 6")


if __name__ == "__main__":
    main()
