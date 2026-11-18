# Week 10 working session — evaluation and subgroups

**What this week is.** SAT5141 Week 10: compare the agentic pipeline with the locked baseline on the same hold-out, and slice the result by age, comorbidity, and hospital missingness. The meeting reading is Obermeyer et al. (2019).

**What this week is not.** A refit of the Week 6 model, a Gradio screen, or an order ablation. `auto_acted` stays false. Approve, Modify, and Deny are Week 11. Swapping verify and impute as a full study is Week 12.

**Data.** The evaluation cohort is synthetic, seed 42, from `config.yaml` (`n_synthetic_patients: 900`, so 450 rows per track, 113 in each hold-out). MIMIC-IV 3.1 remains the credentialed extract in `datasets/mimic-iv` and the Postgres load from Week 7. Its 14,122 sepsis-ICD admissions are a billing count. They are not the label in this AUROC.

**Done when you leave.** `python scripts/week10_evaluate.py` prints an AUROC gap of 0 for both tracks, figure 18 shows Hospital_B with the highest lactate-missing share, and `tests/test_week10_evaluation.py` passes.

```bash
cd Week_10_Student_Agentic_AI_Project
python3.9 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/week6_run.py
python scripts/week10_evaluate.py
python scripts/week10_draw_figures.py
python -m pytest tests/test_week10_evaluation.py tests/test_week9_agents.py -q
```

Windows PowerShell:

```powershell
py -3.9 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/week6_run.py
python scripts/week10_evaluate.py
python scripts/week10_draw_figures.py
python -m pytest tests/test_week10_evaluation.py tests/test_week9_agents.py -q
```

Then open `notebooks/week10_evaluation.ipynb` in VS Code and run all cells.

---

## Where Week 10 sits

Week 9 already ran five nodes and wrote one decision record. Week 10 does not add a node. It measures that record on the hold-out.

![Week 9 to Week 10 architecture](../figures/19_week9_to_week10_architecture.png)

*Read top to bottom. The five Week 9 nodes produce one record. Week 10 splits that record into Layer A, the score, and Layer B, the route, then slices Layer B.*

![Layer A and Layer B](../figures/17_week10_layer_a_vs_layer_b.png)

| Layer | Question | Reference result |
|---|---|---|
| A | Did the agent change the score? | No. Gap 0.000 on both tracks. |
| B | Did the agent change the route? | Yes. Human review 0.619 sepsis, 0.549 cardio. Audit written on every row. |

---

## Step 1 — Score the hold-out without fitting

**Summary.** `scripts/week10_evaluate.py` rebuilds the synthetic cohort, takes the stratified 25% hold-out the same way Week 6 did, calls the joblib directly, and calls `AgentPipeline.run(..., fast_audit=True)`. The fast path still writes the route and the audit flag. It skips a SHAP call on all 226 rows. One-row explanations stay in the Week 6 and Week 9 notebooks.

**You should see:**

```text
sepsis_sage      N=113  direct AUROC 0.606  agent AUROC 0.606  gap 0.000000
cardioguard      N=113  direct AUROC 0.688  agent AUROC 0.688  gap 0.000000
```

The Week 6 printed table (0.655 and 0.590) is the earlier 800-row reference fit. Keep both numbers. Do not retune 0.35 or 0.50 so this draw looks more sensitive.

---

## Step 2 — Read the rates with a denominator

`docs/results/week10_subgroup.md` and `docs/results/week10_evaluation.json`.

| Track | N | Human review | Verification failed | Pipeline error | Audit complete |
|---|---|---|---|---|---|
| Sepsis-SAGE | 113 | 70/113 = 0.619 | 6/113 = 0.053 | 0 | 113/113 |
| CardioGuard | 113 | 62/113 = 0.549 | 10/113 = 0.088 | 0 | 113/113 |

Sepsis human review is mostly the 0.35 cut and the 0.20–0.35 band, not missing labs. Cardio human review is mostly PCE ≥ 0.075, which often disagrees with the forest’s 0.50 cut. Verification failure is the smaller share. That is the point of reporting both.

---

## Step 3 — Hospital_B

![Hospital missingness](../figures/18_week10_hospital_missingness.png)

Raw lactate missingness follows the YAML knob: Hospital_A 0.031, Hospital_B 0.116, Hospital_C 0.077. On the sepsis hold-out, verification failure is 0.000, 0.119, and 0.028. Hospital_A’s hold-out slice happened to contain no missing lactate. The raw rate is the one that matches the configuration. The hold-out rate is a 35-row sample of that configuration.

**You should be able to say:** a median fill before verification would remove Hospital_B’s missing lactate from `verification.missing`. The score could then look ordinary. Obermeyer et al. (2019) is the reading for that mechanism. The write-up is `docs/results/week10_subgroup.md`.

Age and comorbidity slices are in the JSON. CardioGuard `75_plus` has 4 hold-out rows. Quote the count with any AUROC from a slice that small.

---

## Step 4 — Tests

```bash
python -m pytest tests/test_week10_evaluation.py -q
```

**You should see** 3 passed. One checks that Hospital_B’s raw lactate gap exceeds Hospital_A. One checks that a single hold-out probability matches the joblib to 1e-8 and that `auto_acted` is false. One checks that the order ablation still raises, because that study is Week 12.

---

## File map

| File | Role |
|---|---|
| `src/eval/evaluate.py` | Hold-out, Layer A, Layer B, subgroups |
| `scripts/week10_evaluate.py` | Writes the JSON |
| `scripts/week10_draw_figures.py` | Figures 17 through 20 |
| `notebooks/week10_evaluation.ipynb` | The Week 10 notebook |
| `docs/results/week10_subgroup.md` | The subgroup write-up, including Obermeyer |
| `docs/results/week10_evaluation.json` | The numbers behind the figures |
| `tests/test_week10_evaluation.py` | Missingness, probability match, Week 12 boundary |
| `docs/Week10_Workplan_Group1.md` | Checklist |

Postgres is unchanged: `docs/postgres/MIMIC_IV_Postgres.md`. Week 10 does not reload `chartevents`.

---

## What Week 11 receives

Week 10 stops when a person can sit in front of the score, the route, and the subgroup slice. Week 11 puts a human action on that same audit log.

![Week 10 to Week 11](../figures/20_week10_to_week11.png)

*Read left to right. The measured Week 10 record is the input. Week 11 adds Approve, Modify, and Deny on a Gradio screen, and a one-page enterprise memo. The memo compares cloud platforms. It does not build them.*

---

## Challenge questions( Suha's Answers added to the Challenge log)

**W10.1** The agent AUROC equals the direct AUROC. Why is that the expected Layer A result?

**W10.2** Human review is about 0.62 on the sepsis hold-out, and verification failure is about 0.05. Which of those is the agent layer changing, and which one would a median imputer hide?

**W10.3** Hospital_A’s hold-out verification-failure rate is 0. Why is the raw lactate-missing rate the number you cite from the configuration?

**W10.4** Why is a CardioGuard AUROC on 4 hold-out rows aged 75 and over not a subgroup finding?
