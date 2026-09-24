# CDSS Agentic AI — Sepsis-SAGE & CardioGuard

Agentic clinical decision support for SAT5141. The pipeline follows the literature pattern **observe → verify → score → escalate → record**: four cooperating syllabus agents plus four supporting agents, classical and neural risk models, and LLM-backed explanation / multi-turn chat.

This is a **teaching prototype**. It does not diagnose, prescribe, or auto-act.

**Student start-to-finish playbook** (architecture, files to create, two-project paper, README, slides, .mp4): [`STUDENT_COMPLETION_GUIDE.md`](STUDENT_COMPLETION_GUIDE.md).

**Full technical walkthrough** (environment, code, datasets, agents, training, testing, evaluation): [`CDSS_Project_Guide.md`](CDSS_Project_Guide.md).

**Architecture diagrams** (Python/matplotlib, same color key on every figure): [`docs/figures/`](docs/figures/) — regenerate with `python scripts/generate_diagrams.py` or `notebooks/05_architecture_diagrams.ipynb`.

## What is implemented

**Tracks**
- **Sepsis-SAGE** — ICU deterioration / sepsis risk (Sepsis-3 / qSOFA features). Baseline = XGBoost vs qSOFA ≥ 2.
- **CardioGuard** — 10-year ASCVD-style risk plus medication-safety flags. Baseline = random forest vs ACC/AHA Pooled Cohort Equations (Goff et al., *Circulation* 2014).

**Agents (LangGraph primary, CrewAI-style wrapper, sequential fallback)**

| # | Agent | Role |
|---|---|---|
| 1 | Data Verification | Completeness / timeliness / provenance of vitals and labs |
| 2 | Preprocessing | Imputation that is *logged*, qSOFA / SOFA-lite |
| 3 | Risk Scoring | Calls the trained ML model as a tool; PCE on the cardio track |
| 4 | Diagnosis support | Risk band / Sepsis-3-informed category (not a diagnosis) |
| 5 | Treatment + med safety | Guideline-shaped next steps; dual-blockade / bleeding flags |
| 6 | Validation / QC | Impossible vitals, malformed probabilities |
| 7 | Escalation | High-risk, ambiguous, incomplete, or interaction → human-review queue |
| 8 | Explanation & Audit | SHAP plain-language rationale + JSONL decision log |

**Models:** logistic regression, random forest, XGBoost, sklearn MLP; windowed time-series RF; optional PyTorch LSTM.

**Data:** multi-hospital synthetic EHR (always available), UCI medical tables (calibrate the generator), MIMIC-IV Clinical Database Demo when PhysioNet is reachable (no credentialing).

**LLM:** `mock` (default, no key), OpenAI API, Ollama, or Hugging Face. Multi-turn chat uses LangChain memory when installed.

## Quick start (VS Code)

```bash
cd cdss_agentic_ai_project-main
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # optional; mock LLM works with no keys

python scripts/download_datasets.py
python scripts/train_models.py
python -m src.main --mode infer --patient-id P0001
python -m src.main --mode evaluate
python -m src.main --mode chat --patient-id P0001
python -m src.main --mode dashboard
```

Orchestrators: `--orchestrator langgraph` (default), `sequential`, or `crew`.

## Quick start (Google Colab)

1. Open `notebooks/00_colab_setup.ipynb`.
2. Run the first cell (clones the repo if needed and installs packages).
3. Continue with `01_data_exploration.ipynb` → `02_model_training.ipynb` → `03_agent_orchestration.ipynb` → `04_evaluation_dashboard.ipynb`.

To use a hosted LLM in Colab:

```python
import os
os.environ["OPENAI_API_KEY"] = "sk-..."
os.environ["LLM_PROVIDER"] = "openai"
```

Or set `llm.provider` in `config/config.yaml`.

## Project layout

```
config/config.yaml          # thresholds, features, LLM provider
src/agents/                 # 8 agents + LangGraph / Crew wrappers + chat
src/models/                 # LR, RF, XGBoost, MLP, LSTM, PCE, SHAP
src/data/                   # UCI, MIMIC-IV demo, synthetic multi-hospital
src/llm/                    # OpenAI / Ollama / HF / mock
src/eval/                   # model + agent metrics
src/dashboard/app.py        # Gradio HITL
scripts/                    # download, train, evaluate, run_pipeline
notebooks/                  # Colab-ready
datasets/reference/         # drug-interaction table
artifacts/                  # models + JSONL audit (gitignored)
tests/                      # offline pytest
```

## Configuration

Clinical policy lives in `config/config.yaml`, not in Python:

- Sepsis high-risk / ambiguous probability bands  
- ASCVD 7.5% and 5% bands  
- Maximum lab / visit age  
- Required vitals and labs per track  

Copy `.env.example` to `.env` for secrets only.

## Clinical codes (syllabus)

Documented in `src/utils/codes.py`:

- Sepsis ICD-10: A41.x, R65.20 / R65.21  
- Cardio ICD-10: I10, E11.x, I25.x  
- Procedures / CPT: ventilation, airway, central line; lipid panel (80061), A1c (83036)  
- RxNorm examples: norepinephrine, vancomycin, simvastatin, lisinopril, metformin  

## Evaluation

`python -m src.main --mode evaluate` writes:

- `artifacts/logs/model_metrics.json` — AUROC / AUPRC / sensitivity / specificity / Brier, plus qSOFA comparator  
- `artifacts/logs/agent_eval.csv` — per-patient route, verification, QC  
- `artifacts/logs/decision_audit.jsonl` — structured decision log  
- `artifacts/logs/human_review_queue.jsonl` — cases held for a clinician  

## Limitations

- MIMIC-IV **demo** (~100 patients) plus synthetic data is not an external validation set.  
- PCE was derived only for Black and White adults.  
- Drug-interaction table is a teaching subset, not a complete knowledge base.  
- Agentic LLM text can hallucinate; the JSON audit log is the source of truth.  
- Escalation never sets `auto_acted=True`.

## References (starter set)

See `SAT5141_Literature_Analysis_AgenticAI_Project.md` and `SAT5141_Agentic_AI_CDS_Semester_Project.md` for the assigned reading list (Collaço 2026, Kolbinger 2026, Johnson 2023 MIMIC-IV, Singer 2016 Sepsis-3, Goff 2014 PCE, Obermeyer 2019, FDA 2025 AI/SaMD draft, and others). You still need 7+ peer-reviewed sources in the final write-up.

## License

MIT — see `LICENSE`.
