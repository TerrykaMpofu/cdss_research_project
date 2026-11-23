# Week 12 workplan — Group 1 reference

**Title.** Comparing Agentic Clinical Decision Support for Sepsis and ASCVD Risk  
**Week.** 12 — Integration, order ablation, stress test, limitations  
**Use.** Start-of-week plan. Each person runs the ablation on their own laptop.

---

## 1. What changed since Week 11

| Week 11 | Week 12 |
|---|---|
| Gradio Approve / Modify / Deny | Unchanged |
| `ablation_summary` raised | Implemented |
| Order claim untested | Official vs impute-then-verify measured |
| Stress rows only in teaching log | Stress matrix in `week12_ablation.json` |

![Week 11 → Week 12](figures/26_week11_to_week12_architecture.png)

![Architecture strip](figures/31_week11_12_13_architecture_strip.png)

---

## 2. Files you touch this week

| Path | Job |
|---|---|
| `src/agents/graph.py` | `order="official"\|"swapped"` |
| `src/eval/evaluate.py` | `ablation_summary()` complete |
| `scripts/week12_ablation.py` | Writes JSON + markdown |
| `scripts/week12_draw_figures.py` | Figures 26–31 |
| `tests/test_week12_ablation.py` | Contract tests |
| `docs/results/week12_ablation.json` | Numbers |
| `notebooks/week12_ablation.ipynb` | Final results notebook |
| `docs/weeks/Week_12_Working_Session.md` | Ordered steps |

![Order ablation](figures/27_week12_order_ablation.png)

---

## 3. Safety rules (unchanged)

1. Official path still verifies before trusting the row.  
2. `auto_acted` is always false.  
3. Swapped order is a **study condition**, not the default product path.  
4. No EHR write. No medication order.  
5. MIMIC patient-level files stay out of git.

---

## 4. Challenge answers (required points)

**W12.1** Swap fills numeric defaults (lactate←1.0). Freshness fields are not rewritten, so stale vitals/visits still fail.

**W12.2** Verification failure flags, YAML route reasons, human-review queue, and audit JSONL.

**W12.3** How often the policy opened human review when the trust check could still see the gap — not discrimination performance.

**W12.4** Cherecheș et al. (validation gap) and FDA AI/SaMD lifecycle draft (change control / evidence across updates).

**W12.5** PowerPoint, grader-facing README, commented notebooks, timed rehearsal (Week 13).

---

## 5. Checklist

- [ ] `ablation_summary` no longer raises  
- [ ] `TEACH_S_MISSING_LACTATE` shows `swap_hides_verification_gap`  
- [ ] Stale vignettes still fail under both orders  
- [ ] Figures 26–31 exist and are cited  
- [ ] Limitations paragraph names Cherecheș + FDA lifecycle  
- [ ] `pytest tests/test_week12_ablation.py` passes  

---

## 6. What you hand to Week 13

![Week 12 → Week 13](figures/30_week12_to_week13.png)

*Figure. Week 13 receives the ablation evidence and limitations text. It drafts the talk; it does not re-fit or re-ablate.*
