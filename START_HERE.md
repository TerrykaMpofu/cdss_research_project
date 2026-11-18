# Start here — how to use this starter repository


## Week 9 - Current Working Implementation

This repository contains the integrated work from Weeks 6-9.

Follow these resources for the Week 9 working session:

1. `docs/Week9_Workplan_Group1.md` - Week 9 checklist.
2. `docs/weeks/Week_9_Working_Session.md` - Working session instructions.
3. `docs/postgres/MIMIC_IV_Postgres.md` - Local PostgreSQL setup for MIMIC-IV 3.1.
4. `notebooks/week9_four_agents.ipynb` - Week 9 agent workflow.

Use the main repository's `.venv` environment in VS Code.

The Week 9 pipeline executes Data Verification, Preprocessing,
Risk Scoring, Escalation, and Explanation/Audit.

The eight-role architecture is defined in
`src/agents/architecture.py`. Diagnosis, Treatment, and
Validation/QC remain planned stages and are not part of the
working Week 9 pipeline.

The Week 7 and Week 8 notebooks remain available for their
respective working sessions.

You received three helper files last week. They describe a **finished** teaching prototype: folder names, agent order, datasets, training, tests, and evaluation. **Those files are still the specification.** This repository is the place you *build from*, not a copy of a completed implementation.

| File you already have | How to use it now |
|---|---|
| `README_cdss_ai_agentic.md` | Target feature list and CLI you will eventually support |
| `CDSS_Project_Guide.md` | Why the logic is ordered that way (verify → score → escalate → record) |
| `IMPLEMENTATION_GUIDE.md` | Same map from a “how it is put together” angle |

If a command in those guides fails here, that is expected until you implement the matching stub.

## 1. What is already in this folder

**Documentation and figures (use immediately)**

- Course syllabus + starter literature (`SAT5141_*.md`)
- Architecture figures `docs/figures/00`–`09` (same color key on every figure)
- Guides under `docs/guides/` for tools, data, agents, LLMs, HITL, and evaluation
- Hypotheses and research goals (`docs/hypotheses_and_research_goals.md`)
- **One** comparison-paper outline plus slide outline with prompts (not finished writing)
- Enterprise vs open-source memo **scaffold** (you write the one page)
- Commented `config/config.yaml` (policy lives here, not in Python)

**Scaffolding you must complete**

- `src/agents/*` — empty roles with `NotImplementedError`
- `src/data/*`, `src/models/*`, `src/llm/*`, `src/eval/*`, `src/dashboard/*`
- `scripts/*` except `generate_diagrams.py` (figures already work)
- `notebooks/00`–`05` — Colab-ready cells with **challenge questions**
- `tests/test_specifications.py` — behavior you must satisfy

**Not included on purpose**

- Any patient-level **datasets** (full MIMIC-IV, UCI, synthetic outputs, drug tables)
- Trained `.joblib` models
- A working LangGraph graph
- A finished Gradio app
- Evaluation numbers for you to copy into the paper

## 2. What you will create as the project continues

See the full map in `STUDENT_BUILD_GUIDE.md`. Minimum new writing:

```text
YOU CREATE / REWRITE
├── README.md                          (grader-facing story)
├── docs/paper/Comparison of Sepsis_SAGE_vs_CardioGuard_Paper.md
├── docs/annotated_bibliography.md
├── docs/codes_inventory.md
├── docs/enterprise_vs_opensource_memo.md
├── docs/results/metrics_tables.md
├── docs/environment_notes.md          (your machine / Colab notes)
├── docs/presentation/CDSS_Research_Presentation.pptx
└── docs/presentation/CDSS_Presentation.mp4

YOU IMPLEMENT
├── src/agents/*.py
├── src/data/*.py
├── src/models/*.py
├── src/llm/*.py
├── src/eval/*.py
├── src/dashboard/app.py               (Approve / Modify / Deny)
├── src/main.py
└── tests/ — make specification tests pass

YOU ADD / GENERATE (do not commit secrets or DUA-restricted files)
├── datasets/mimic-iv/             (full MIMIC-IV — you obtain)
├── datasets/raw/uci/              (you download)
├── datasets/reference/drug_interactions.csv
├── datasets/processed/patients_canonical.csv
├── artifacts/models/*_primary.joblib
└── artifacts/logs/{decision_audit,human_review_queue}.jsonl
```

The paper is **one** document: both projects plus a comparison of agentic AI for acute vs chronic conditions. Do not write a second track paper.

## 3. Suggested work order

```text
0  Repo + roles + paper headings
1  Environment (venv or Colab)
2  Data intake + provenance
3  Verify raw completeness  →  then clean / impute (logged)
4  Train / validate / test models (LR, RF, XGBoost, MLP; qSOFA or PCE comparator)
5  Wire 8 agents (4 syllabus + 4 supporting) for BOTH tracks
6  LLM backends (mock first, then one live option)
7  HITL GUI: alerts → clinician Approve / Modify / Deny
8  Evaluate: model layer + agent layer + acute vs chronic
9  Enterprise vs open-source memo
10 Comparison paper, slides, .mp4, rewrite README
```

After **every** numbered block, answer the **Challenge questions** in that section of `STUDENT_BUILD_GUIDE.md` in `docs/results/challenge_log.md` (create it). Graders should see that you verified, not only that you coded.

## 4. Color key (same on every figure)

| Color | Stage |
|---|---|
| Steel blue | Environment |
| Teal | Data intake |
| Cyan | Preprocessing |
| Purple | Training |
| Terracotta | Validation |
| Gold | Testing |
| Navy | Evaluation |

Sepsis-SAGE figures use a **deep red** header (acute). CardioGuard uses **navy** (chronic).

## 5. Non-negotiable safety rules

1. **Verification runs on the raw row, before imputation.** If you impute first, missing lactate becomes “complete” and the trust-check is fake.
2. **`auto_acted` is always `False`.** Incomplete, stale, high-risk, ambiguous, QC-fail, or major interaction cases go to the human-review queue.
3. The GUI is the clinical decision surface: **Approve**, **Modify**, or **Deny**. The JSONL audit row is the source of truth, not the LLM paragraph.
4. **Full MIMIC-IV** is in scope (CITI + DUA). Do not commit raw MIMIC files if the DUA forbids it. See `docs/guides/datasets_and_mimic_iv.md`.
5. No extra PHI. Synthetic / Synthea / UCI are the non-credentialed paths. Full MIMIC is de-identified under PhysioNet rules — treat it as restricted.

## 6. If you get stuck

1. Re-read the matching section of `CDSS_Project_Guide.md` (target behavior).
2. Look at the figure named in that build-guide step.
3. Answer the challenge question *in writing* before adding more code.
4. Prefer a sequential orchestrator that calls the same `.run(state)` methods so LangGraph / CrewAI stay interchangeable later.
