"""Week 7 architecture contract.

This module is the design. It does not run patients. Week 8 implements
AgentPipeline.run_sequential by calling each role's run() in NODE_ORDER.

Rules the diagram and the Progress Report must match
----------------------------------------------------
1. Verification reads the raw row and runs before preprocessing.
2. Each role returns only the state keys it owns. Roles do not call each other.
3. Risk Scoring loads the Week 6 joblib. It does not refit the model.
4. Escalation sets auto_acted to False on every route.
5. The same NODE_ORDER is used for Sepsis-SAGE and CardioGuard.
   Track differences live in config.yaml (freshness, features, thresholds, tools).
"""

from __future__ import annotations

from typing import Any, Dict, List

# Syllabus four are marked syllabus=True. The other four support them.
NODE_ORDER: List[str] = [
    "data_verification",
    "preprocessing",
    "risk_scoring",
    "diagnosis",
    "treatment",
    "validation_qc",
    "escalation",
    "explanation_audit",
]

ROLES: Dict[str, Dict[str, Any]] = {
    "data_verification": {
        "syllabus": True,
        "title": "Data Verification",
        "reads": ["patient"],
        "writes": ["verification"],
        "tools": ["YAML freshness and required-field lists"],
        "sepsis": "Vitals ≤ 4 h, labs ≤ 24 h, HR/RR/temp/SBP and WBC/lactate/creatinine/platelets.",
        "cardio": "total_chol and hdl present, last visit ≤ 365 days.",
    },
    "preprocessing": {
        "syllabus": False,
        "title": "Preprocessing",
        "reads": ["patient", "verification"],
        "writes": ["preprocessing"],
        "tools": ["qsofa_points"],
        "sepsis": "Record imputed_fields. Compute qSOFA from the raw vital values.",
        "cardio": "Record imputed lipid fields. Do not invent a qSOFA.",
    },
    "risk_scoring": {
        "syllabus": True,
        "title": "Risk Scoring",
        "reads": ["patient", "preprocessing"],
        "writes": ["risk"],
        "tools": [
            "artifacts/models/sepsis_sage_primary.joblib",
            "artifacts/models/cardioguard_primary.joblib",
            "pce_risk",
        ],
        "sepsis": "Call the locked XGBoost. Attach qSOFA ≥ 2 as the comparator.",
        "cardio": "Call the locked random forest. Attach PCE probability.",
    },
    "diagnosis": {
        "syllabus": False,
        "title": "Diagnosis support",
        "reads": ["patient", "risk"],
        "writes": ["diagnosis"],
        "tools": ["config.yaml codes (ICD-10, CPT, RxNorm)"],
        "sepsis": "Surface A41 / R65.2 context. Do not assign a new diagnosis.",
        "cardio": "Surface I10 / E11 / I25 context for the clinician.",
    },
    "treatment": {
        "syllabus": False,
        "title": "Treatment and medication safety",
        "reads": ["patient"],
        "writes": ["treatment"],
        "tools": ["datasets/reference/drug_interactions.csv"],
        "sepsis": "List vasopressor or antibiotic names already on the row. Place no order.",
        "cardio": "Flag major interactions (for example ACE inhibitor plus ARB) for escalation.",
    },
    "validation_qc": {
        "syllabus": False,
        "title": "Validation / QC",
        "reads": ["patient", "risk"],
        "writes": ["qc"],
        "tools": ["physiologic bounds"],
        "sepsis": "Impossible heart rate or lactate fails QC and must reach a human.",
        "cardio": "Cholesterol or blood pressure outside physiologic bounds fails QC.",
    },
    "escalation": {
        "syllabus": True,
        "title": "Escalation",
        "reads": ["verification", "risk", "treatment", "qc"],
        "writes": ["escalation"],
        "tools": ["YAML thresholds"],
        "sepsis": "Incomplete, stale, QC fail, or probability ≥ 0.35 → human_review.",
        "cardio": "Stale visit, missing lipids, major interaction, or PCE ≥ 0.075 → human_review.",
    },
    "explanation_audit": {
        "syllabus": True,
        "title": "Explanation and audit",
        "reads": ["verification", "risk", "escalation", "qc"],
        "writes": ["explanation", "audit"],
        "tools": ["shap_explain.plain_language"],
        "sepsis": "One plain-language reason plus the qSOFA value. The JSON record is the source of truth.",
        "cardio": "One plain-language reason plus the PCE value. The JSON record is the source of truth.",
    },
}


def message_keys() -> List[str]:
    """State keys written along NODE_ORDER. auto_acted is inside escalation."""
    keys: List[str] = []
    for name in NODE_ORDER:
        for key in ROLES[name]["writes"]:
            if key not in keys:
                keys.append(key)
<<<<<<< HEAD
    return keys
=======
    return keys
>>>>>>> origin/main
