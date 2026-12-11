# Week 12 working session — ablation, stress test, and limits

**What this week is.** SAT5141 Week 12: run the full agentic path on both tracks, compare **official verify-before-impute** with **impute-then-verify**, stress the incomplete Week 8 vignettes, and write the limitations paragraph (Cherecheș; FDA lifecycle). Deliverable: final results notebook plus `docs/results/week12_ablation.json`.

**What this week is not.** A Gradio redesign. A model refit. A cloud agent. Diagnosis / treatment / QC wiring. `auto_acted` stays false.

**Data.** Teaching stress rows plus a ≤60-row hold-out cap per track (same seed-42 generator as Weeks 6–10). MIMIC-IV 3.1 remains the credentialed extract in `datasets/mimic-iv` and local Postgres from Week 7. Week 12 does not reload `chartevents`.

![Architecture strip Week 11 → 12 → 13](../figures/31_week11_12_13_architecture_strip.png)

*Read left to right. Week 11 added the human gate. Week 12 measures the order claim. Week 13 will draft the talk from this evidence.*

---

## From Week 11

One case can be verified, scored, routed, explained, and overridden. The verify-before-impute claim had not been broken on purpose.

![Week 11 to Week 12 architecture](../figures/26_week11_to_week12_architecture.png)

*Figure. Gradio stays as built. Ablation and stress vignettes are new.*

The shorter handoff from Week 11 remains: `docs/figures/24_week11_to_week12.png`.

---

## Step 1 — Official vs swapped order

![Order ablation](../figures/27_week12_order_ablation.png)

**Official.** `verify → preprocess → score → escalate → explain` on the raw row.  
**Swapped.** `impute_for_scoring(..., already_verified=False)` fills numeric defaults first, then the same agents run. Missing lactate can disappear. Stale ages do not.

```bash
python scripts/week12_ablation.py
python scripts/week12_draw_figures.py
```

**You should see** `docs/results/week12_ablation.json` and figures 26–31. For `TEACH_S_MISSING_LACTATE`, official verification fails and swapped verification passes (`swap_hides_verification_gap: true`).

---

## Step 2 — Stress vignettes

| Case | What it stresses |
|---|---|
| `TEACH_S_MISSING_LACTATE` | Missing lab; H1 hide-under-swap |
| `TEACH_S_STALE_VITALS` | Vitals older than 4 hours |
| `TEACH_C_STALE_VISIT` | Visit older than 365 days |
| `TEACH_S_MISSING_MODEL` | Missing joblib; no invented percent |
| Complete rows | Control: swap should not invent a failure |

![Stress verification](../figures/28_week12_stress_verification.png)

---

## Step 3 — Agentic vs model alone

![Agentic vs model](../figures/29_week12_agentic_vs_model.png)

Model alone is `predict_proba` with **no route**. The agent keeps the same joblib and adds verification + route + audit. AUROC is not the claim; the route is.

---

## Step 4 — Time-to-recommendation

`ablation_summary` records wall time per official run (`fast_audit=True`) and reports the **median** seconds from row in to audit-capable state out. Quote the median and `n`. Do not invent a dollar cost.

---

## Step 5 — Tests

```bash
python -m pytest tests/test_week12_ablation.py tests/test_week10_evaluation.py tests/test_week11_dashboard.py tests/test_week9_agents.py -q
```

**You should see** the Week 12 tests pass, including missing-lactate hide-under-swap and stale-vitals still failing under both orders.

---

## Step 6 — Notebook and limitations

Open `notebooks/week12_ablation.ipynb`. Read the JSON. Write the limitations paragraph using Cherecheș (validation gap) and the FDA AI/SaMD lifecycle draft (change control). Keep the prototype on the teaching side of a device submission.

Fill `docs/weeks/Week_12_Progress_Report.md`.

---

## What Week 13 receives

![Week 12 to Week 13](../figures/30_week12_to_week13.png)

*Figure. Week 13 drafts the PowerPoint, README, and rehearsal from these numbers. It does not re-open the ablation.*

---

## Challenge questions

**W12.1** Why does missing lactate become `verification.ok=true` under the swap while stale vitals do not?

**W12.2** Model alone returns a probability with no route. What Layer B behavior would you lose if you shipped only the joblib?

**W12.3** Human-review rate falling under the swap is not “better AUROC.” What is it measuring?

**W12.4** Name two citations that keep this prototype off a device-submission claim.

**W12.5** What does Week 13 still have to produce that Week 12 intentionally leaves as a draft?
