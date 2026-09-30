# Evaluating agentic performance — acute sepsis vs chronic cardiovascular care

**Figure:** `07_train_validate_test_evaluate.png`

Required output keys live in `src/eval/evaluate.py` (`LAYER_A_KEYS`, `LAYER_B_KEYS`) and `compare_acute_vs_chronic()`.

Kehkashan 2026 and Liu 2026: papers that only report AUROC miss routing and safety.

---

## Layer A — models (non-agentic baseline)

On the **same** hold-out indices:

- AUROC, AUPRC, Brier, accuracy
- Sensitivity, specificity, PPV, NPV at a declared threshold
- Sepsis: qSOFA ≥ 2
- Cardio: PCE as a score (and disagreement with ML)

Write `artifacts/logs/model_metrics.json` and copy headline numbers into `docs/results/metrics_tables.md`.

---

## Layer B — agents

Run the full graph on a sample (start with 60–80 rows, both tracks):

| Metric | Meaning |
|---|---|
| `human_review_rate` | Share sent to the clinician |
| `verification_fail_rate` | Completeness / freshness failures |
| `qc_fail_rate` | Impossible values / bad probabilities |
| `pipeline_error_rate` | Exceptions |
| `approve_rate` / `modify_rate` / `deny_rate` | If you ran HITL on a subset |
| `audit_complete_rate` | Infer cases with a JSONL row |

---

## Acute vs chronic (required table)

Ask:

1. Are reason codes different (hours vs 365 days vs drugs)?
2. Does Hospital_B (high missingness) inflate verification failures?
3. Does dual-blockade change CardioGuard more than the 7.5% band?
4. Does the 6-hour model change Sepsis-SAGE routes (S1)?

**You must not claim** “agents beat XGBoost.” **You may claim** “agents verified, escalated, and recorded on incomplete data; the learner’s AUROC is reported separately.”

Put both tracks and the comparison table in the **one** comparison paper: `docs/paper/Comparison of Sepsis_SAGE_vs_CardioGuard_Paper.md`.

---

## Ablation for H1

Swap `NODE_ORDER` once in a scratch script (do not ship the swap). Same incomplete vignette. Report both routes in the comparison paper.
