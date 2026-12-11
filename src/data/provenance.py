"""Identity / source stamps used before anyone imputes.

Week 6 writes these fields onto every row so you can count MIMIC-demo vs
synthetic vs UCI-calibrated in the cohort summary. Week 8's Data
Verification Agent will *read* the same fields and fail-closed if they are
missing.

Fail-closed means: if you cannot name the source, you do not pretend the
row is trustworthy.
"""

from __future__ import annotations

from typing import Any, Dict


def provenance_report(row: Dict[str, Any]) -> Dict[str, Any]:
    issues = []
    source = row.get("source")
    hospital_id = row.get("hospital_id")
    patient_id = row.get("patient_id")
    if not patient_id:
        issues.append("missing_patient_id")
    if not source:
        issues.append("missing_source")
    if not hospital_id:
        issues.append("missing_hospital_id")
    # MIMIC rows should keep subject_id so a join can be audited against the
    # original CSV. Synthetic rows correctly leave this null.
    if source in ("mimic_iv_demo", "mimic_iv") and not row.get("mimic_subject_id"):
        issues.append("missing_mimic_subject_id")
    return {
        "ok": len(issues) == 0,  # False → Week 8 should not impute or score
        "source": source,
        "hospital_id": hospital_id,
        "id_present": bool(patient_id),
        "issues": issues,
<<<<<<< HEAD
    }
=======
    }
>>>>>>> origin/main
