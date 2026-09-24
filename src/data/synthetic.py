"""Multi-hospital synthetic EHR. Always available. No PHI.

Hospitals A/B/C (missingness and acuity) come from config.yaml.
Intentionally emit stale and incomplete rows so Escalation has work to do.

Challenge: if sepsis AUROC is 1.0, your labels are too clean. Add overlap.
"""

def generate_synthetic_ehr(cfg):
    raise NotImplementedError("Return (patients_df, vitals_timeseries_df)")
