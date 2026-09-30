"""Required JSON shapes for evaluation artifacts."""

LAYER_A_KEYS = (
    "auroc", "auprc", "brier", "accuracy",
    "sensitivity", "specificity", "ppv", "npv",
    "comparator_name", "comparator_score",
)

LAYER_B_KEYS = (
    "n", "human_review_rate", "verification_fail_rate", "qc_fail_rate",
    "pipeline_error_rate", "audit_complete_rate",
    "approve_rate", "modify_rate", "deny_rate", "top_reason_codes",
)
