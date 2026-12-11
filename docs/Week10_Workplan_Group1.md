# Week 10 Work Plan — Group 1

**Course:** SAT5141, Clinical Decision Support & AI Modeling  
**Project:** Agentic AI for Clinical Decision Support  
**Group:** Suha Khalil, Sandra Igboabuchukwu, Terence Mpofu  
**Use:** Start-of-week plan. Each person runs the evaluation on their own laptop. The cohort is the seed-42 synthetic hold-out. MIMIC-IV 3.1 stays the credentialed extract and is not the label in this AUROC.

The semester row for Week 10 is: build an evaluation harness that compares the agentic pipeline with the baseline model, and run a subgroup and severity-adjustment analysis. Deliverable: evaluation notebook and a subgroup write-up. Topic: Obermeyer et al. (2019) on bias and fairness.

---

## 1. What Week 9 already fixed

Week 9 writes a route and an audit row. Week 10 counts those routes on a hold-out and sets them next to the locked model’s AUROC.

| Week 9 result | Week 10 use |
|---|---|
| Route comes from YAML, not from the paragraph | Human-review rate has a denominator |
| A failed verification still keeps the score | Both facts appear in the subgroup table |
| `auto_acted` is false | Still false on every evaluated row |
| Teaching samples are five or seven rows | The harness uses the 113-row hold-out per track |

![Week 9 to Week 10 architecture](figures/19_week9_to_week10_architecture.png)

*Figure. Week 9’s five nodes write one decision record. Week 10 measures that record as Layer A (the score does not move) and Layer B (the route does), then slices hospital, age, and comorbidity.*

---

## 2. Same score, different decision

![Layer A and Layer B](figures/17_week10_layer_a_vs_layer_b.png)

*Figure. Left: direct joblib AUROC and agent AUROC are the same bar. Sepsis-SAGE 0.606. CardioGuard 0.688. Right: human-review share and verification-failure share. The right panel is Layer B.*

The published Week 6 numbers remain XGBoost 0.655 and random forest 0.590 on the earlier reference cohort. This week’s 0.606 and 0.688 are the locked joblib on the current seed-42 draw. The claim is the gap of 0 between the two ways of calling that joblib.

---

## 3. Subgroups

![Hospital missingness](figures/18_week10_hospital_missingness.png)

*Figure. Raw lactate missingness and hold-out verification failure for Sepsis-SAGE. Hospital_B is the configured high-missingness site (0.116 raw, 0.119 on the hold-out). Hospital_A’s hold-out slice has no missing lactate even though the raw rate is 0.031.*

The write-up, including the Obermeyer paragraph, is `docs/results/week10_subgroup.md`. Age and comorbidity bands are in `docs/results/week10_evaluation.json`. Quote the row count with any slice AUROC. CardioGuard ages 75 and over are 4 hold-out rows.

Postgres is the same local database as Weeks 7–9. This week does not reload `chartevents` and does not train on the 14,122 billing-code admissions.

---

## 4. Files

| File | This week | Later |
|---|---|---|
| `notebooks/week10_evaluation.ipynb` | Run all cells in VS Code | The evaluation notebook you submit |
| `scripts/week10_evaluate.py` | Writes the JSON | Same numbers the notebook reads |
| `src/eval/evaluate.py` | Hold-out, rates, slices | Week 12 adds the order ablation |
| `docs/results/week10_subgroup.md` | Obermeyer write-up | Cited from the paper |
| `docs/results/week10_evaluation.json` | Machine-readable table | Do not hand-edit; rerun the script |
| `tests/test_week10_evaluation.py` | Three checks | Keep Hospital_B above Hospital_A |
| `artifacts/models/*_primary.joblib` | `python scripts/week6_run.py` if the folder is empty | Gitignored |

---

## 5. Work to finish

### A. On your laptop

1. Create the venv and install `requirements.txt`. Windows: `py -3.9 -m venv .venv` then `.\.venv\Scripts\Activate.ps1`. macOS or Linux: `python3.9 -m venv .venv` then `source .venv/bin/activate`.
2. `python scripts/week6_run.py` if `artifacts/models` has no joblib.

### B. The harness

3. `python scripts/week10_evaluate.py`
4. `python scripts/week10_draw_figures.py`
5. Open `notebooks/week10_evaluation.ipynb` and run all cells.
6. `python -m pytest tests/test_week10_evaluation.py -q` shows 3 passed.

### C. Be able to explain the table

7. Point at the two sepsis bars in figure 17 and say why they match.
8. Point at Hospital_B in figure 18 and say what a median impute would hide.
9. Name the Week 6 AUROC and this draw’s AUROC without swapping them.
10. Say why `qc_fail_rate` is 0.
11. Say why the 14,122 MIMIC admissions are not in the denominator.

---

## 6. How the three of you split the writing

Each person still runs the script on their own laptop.

| Owner | Drafts | Still runs |
|---|---|---|
| Sepsis | The Hospital_B paragraph and the qSOFA reason count | `week10_evaluate.py` |
| Cardio | The PCE-versus-0.50 paragraph and the small age-slice caveat | The same command |
| Shared | The Obermeyer mechanism paragraph | The pytest |

---

## 7. Thinking questions

**W10.1** Why is an AUROC gap of 0 the expected Layer A result?

**W10.2** Which rate would a median imputer hide, human review or verification failure?

**W10.3** Why cite Hospital_A’s raw missingness when its hold-out verification failure is 0?

**W10.4** Why is an AUROC on 4 rows not a subgroup finding?

Reference answers belong in `docs/results/challenge_log.md` after the script has been run.

---

## 8. What you hand to Week 11

![Week 10 to Week 11](figures/20_week10_to_week11.png)

*Figure. Week 11 receives the locked score, the route with its denominator, and the subgroup slices. It adds a Gradio screen with Approve, Modify, and Deny, written onto the same audit log, plus the one-page enterprise memo. Week 10 does not build that screen.*

---

## 9. Checklist

### In this reference kit

- [x] `src/eval/evaluate.py` scores the locked joblib and the agent on one hold-out
- [x] Layer A gap is 0; Layer B rates have denominators
- [x] Subgroup write-up and figures 17 and 18
- [x] Architecture handoff, figure 19, and the Week 11 handoff, figure 20
- [x] Notebook `notebooks/week10_evaluation.ipynb`
- [x] Tests in `tests/test_week10_evaluation.py`
- [x] MIMIC-IV 3.1 remains local and gitignored
- [x] Order ablation still raises for Week 12

### On your laptop

- [ ] Both Week 6 joblibs exist
- [ ] `python scripts/week10_evaluate.py` printed gap 0.000000
- [ ] The notebook ran in VS Code
- [ ] You can point to Hospital_B on figure 18
- [ ] You can separate the Week 6 reference AUROC from this draw’s AUROC
- [ ] You can say what Obermeyer’s paper is doing in this write-up
