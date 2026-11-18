# Week 11 workplan — Group 1 reference

**Title.** Comparing Agentic Clinical Decision Support for Sepsis and ASCVD Risk  
**Week.** 11 — Human review (Gradio) and the enterprise memo  
**Use.** Start-of-week plan. Each person runs Gradio on their own laptop. Cloud agent platforms are compared on paper only.

---

## 1. What changed since Week 10

| Week 10 | Week 11 |
|---|---|
| Score and route measured on 113 hold-out rows | Same record opens on a Gradio screen |
| No Approve / Modify / Deny | Each action appends `clinician_override` |
| Enterprise memo still a scaffold | One-page memo filled |
| `ablation_summary` raises | Still raises (Week 12) |

![Week 10 → Week 11](figures/21_week10_to_week11_architecture.png)

*Figure. Week 11 receives the locked score, the route with its denominator, and the subgroup slices. It adds Gradio and the memo. It does not refit.*

![Architecture strip](figures/25_week10_11_12_architecture_strip.png)

*Figure. Full three-week architecture strip for slides and the progress report.*

---

## 2. Files you touch this week

| Path | Job |
|---|---|
| `src/dashboard/app.py` | Gradio + `record_clinician_action` |
| `scripts/week11_run.py` | Scripted overrides + batch human-review rate |
| `scripts/week11_draw_figures.py` | Figures 21–25 |
| `tests/test_week11_dashboard.py` | Approve / Modify / Deny contract |
| `docs/enterprise_vs_opensource_memo.md` | One page |
| `docs/results/week11_hitl.json` | HITL rates |
| `notebooks/week11_hitl.ipynb` | Read the JSON; do not refit |
| `docs/weeks/Week_11_Working_Session.md` | Ordered steps |
| `docs/weeks/Week_11_Progress_Report_2.md` | Progress Report 2 |

![HITL architecture](figures/22_week11_hitl_architecture.png)

---

## 3. Safety rules (unchanged)

1. Verification still runs before imputation.  
2. `auto_acted` is always false.  
3. The GUI is the clinical decision surface; the JSONL row is the source of truth.  
4. The LLM must not press Approve.  
5. No EHR write. No medication order.  
6. MIMIC patient-level files stay out of git.

---

## 4. Challenge answers (required points)

**W11.1** Modify and Deny change or reject support output; a note is the accountability trail. Approve agrees with the existing hold; a note is optional in the reference script.

**W11.2** (a) Buttons are human-only in Gradio; the mock LLM only repeats the route. (b) `auto_acted` stays false and `record_clinician_action` is the only writer of `clinician_override`.

**W11.3** It counts how often the YAML policy opened human review. It is not a chart review and not AUROC.

**W11.4** Both: no BAA and no EHR write-back.

**W11.5** Whether impute-then-verify hides missingness that official order would route to human review (`ablation_summary` / Week 12).

---

## 5. Checklist

- [ ] `src/dashboard/app.py` records Approve / Modify / Deny with `auto_acted` false  
- [ ] Gradio launches locally  
- [ ] `python scripts/week11_run.py` writes `docs/results/week11_hitl.json`  
- [ ] Figures 21–25 exist and are cited in the working session  
- [ ] Enterprise memo is one page and names the no-BAA / no-write-back limit  
- [ ] Progress Report 2 points at the memo and the HITL JSON  
- [ ] `pytest tests/test_week11_dashboard.py` passes  

---

## 6. What you hand to Week 12

![Week 11 → Week 12](figures/24_week11_to_week12.png)

*Figure. Week 12 receives a full pass from row to human action. It adds the order ablation and the incomplete-row stress test. Gradio stays as built in Week 11.*
