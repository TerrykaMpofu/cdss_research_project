# Architecture figures

Same color key on every figure (see START_HERE.md). Regenerated with:

```bash
python scripts/generate_diagrams.py
```

| File | What to learn |
|---|---|
| `00_dual_project_overview.png` | Two tracks, one lifecycle |
| `01_environment_setup.png` | Colab + venv + config |
| `02_sepsis_sage_sequence.png` | Acute columns |
| `03_cardioguard_sequence.png` | Chronic columns |
| `04_data_intake.png` | Data sources (you will use **full** MIMIC-IV; figure still shows the intake pattern) |
| `05_sepsis_sage_agents.png` | Eight-agent flow (ICU) |
| `06_cardioguard_agents.png` | Eight-agent flow (CV) |
| `07_train_validate_test_evaluate.png` | Model vs agent metrics |
| `08_sepsis_sage_visual_pipeline.png` | Object-style 9 stations (acute) |
| `09_cardioguard_visual_pipeline.png` | Object-style 9 stations (chronic) |
| `10_uci_shapes_cardioguard.png` | UCI Cleveland statistics compared with the synthetic CardioGuard cohort |
| `11_postgres_mimic_iv.png` | PostgreSQL database architecture: MIMIC-IV and CDSS schemas |
| `12_week7_agent_message_flow.png` | Week 7 eight-agent architecture and message flow |
| `13_week8_agent_v1.png` | Week 8 pipeline: Data Verification, Preprocessing, and Risk Scoring |
| `14_mimic_iv_3_1_inventory.png` | MIMIC-IV 3.1 dataset inventory |
| `15_week9_pipeline.png` | Week 9 five-agent pipeline |
| `16_week9_routes.png` | Week 9 teaching-case escalation routes and reasons |
| `17_week10_layer_a_vs_layer_b.png` | Week 10 model performance versus agent-level outcomes |
| `18_week10_hospital_missingness.png` | Sepsis-SAGE lactate missingness across synthetic hospitals |
| `19_week9_to_week10_architecture.png` | Transition from Week 9 agents to Week 10 evaluation |
| `20_week10_to_week11.png` | Week 10 evaluation handoff to Week 11 human review |
| `21_week10_to_week11_architecture.png` | Week 10 to Week 11 architecture |
| `22_week11_hitl_architecture.png` | Gradio human-in-the-loop workflow and audit logging |
| `23_week11_override_counts.png` | Clinician override counts and batch human-review rates |
| `24_week11_to_week12.png` | Week 11 to Week 12 evaluation handoff |
| `25_week10_11_12_architecture_strip.png` | Architecture overview spanning Weeks 10, 11, and 12 |



## Regenerating weekly figures

- Week 7: `python scripts/week7_draw_figures.py`
- Week 8: `python scripts/week8_draw_figures.py`
- Week 9: `python scripts/week9_draw_figures.py`
- Week 10: `python scripts/week10_draw_figures.py`
- Week 11: `python scripts/week11_draw_figures.py`

Run the corresponding weekly evaluation script first when a figure depends on generated results.
