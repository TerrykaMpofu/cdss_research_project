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
