# STUDENT_cdss_agentic_ai_project

Starter kit for the SAT5141 agentic CDS project: **Sepsis-SAGE** (acute ICU / Sepsis-3) and **CardioGuard** (chronic ASCVD + medication safety).

This repository is **documentation and scaffolding**. It is **not** a finished clinical system and it does **not** contain a working eight-agent pipeline. You will implement the code, run the experiments, and write the paper, slides, and video.

This is a **teaching prototype**. It must never diagnose, prescribe, place orders, or set `auto_acted=True`.

## Start here

1. Read [`START_HERE.md`](START_HERE.md).
2. Follow [`STUDENT_BUILD_GUIDE.md`](STUDENT_BUILD_GUIDE.md) in order.
3. Treat last week’s three helper files as the **reference design** (what a finished system looks like), not as proof that the code already exists in *this* folder:
   - [`README_cdss_ai_agentic.md`](README_cdss_ai_agentic.md)
   - [`CDSS_Project_Guide.md`](CDSS_Project_Guide.md)
   - [`IMPLEMENTATION_GUIDE.md`](IMPLEMENTATION_GUIDE.md)
4. Use the syllabus and literature lists:
   - [`SAT5141_Agentic_AI_CDS_Semester_Project.md`](SAT5141_Agentic_AI_CDS_Semester_Project.md)
   - [`SAT5141_Literature_Analysis_AgenticAI_Project.md`](SAT5141_Literature_Analysis_AgenticAI_Project.md)

## What you will submit (one GitHub repo per student)

| Deliverable | Starter path | Your job |
|---|---|---|
| Project README | this file | Rewrite for *your* group’s results |
| Comparison paper (both tracks, acute vs chronic) | `docs/paper/Comparison of Sepsis_SAGE_vs_CardioGuard_Paper.md` | Fill every heading; ≥7 peer-reviewed sources |
| Slides + 8–10 min `.mp4` | `docs/presentation/` | Create PPT/Google Slides and record |
| Working code | `src/`, `scripts/`, `notebooks/` | Implement the stubs |
| Evaluation of **acute vs chronic** agentic CDS | `src/eval/`, `docs/results/` | Tables + write-up |
| Open-source vs enterprise memo | `docs/enterprise_vs_opensource_memo.md` | One page; do **not** implement cloud agents |
| Architecture figures | `docs/figures/` | Already provided; cite them in paper/slides |
| Datasets (full MIMIC-IV + others) | `datasets/` (empty) | **You add**; see `datasets/README.md` |
| Tests | `tests/` | Make the specification tests pass |

## Architecture in one picture

Both tracks share **one lifecycle** and **one agent pattern**. They differ in population, features, comparator, and escalation policy. The course paper is **one comparison** of those two settings, not two separate papers.

![Two tracks, one lifecycle](docs/figures/00_dual_project_overview.png)

Object-style pipelines (less text, more objects):

![Sepsis-SAGE visual pipeline](docs/figures/08_sepsis_sage_visual_pipeline.png)

![CardioGuard visual pipeline](docs/figures/09_cardioguard_visual_pipeline.png)

## Environment (do this first)

```bash
cd STUDENT_cdss_agentic_ai_project
python3.9 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # mock LLM needs no keys
```

**Python 3.9+ is required.** On some Macs `python3` is still 3.7.

You cannot yet run `train` / `infer` / `evaluate` until your group implements the stubs. The figures can be viewed immediately; regenerate them later with:

```bash
python scripts/generate_diagrams.py
```

## Research questions (preview)

See [`docs/hypotheses_and_research_goals.md`](docs/hypotheses_and_research_goals.md). You must **answer these with evidence**, not slogans:

- Does verify-before-impute change routing compared with impute-first?
- Does the agent layer add safety behavior that AUROC alone cannot show?
- How do acute (hours-old labs) and chronic (12-month visit freshness + polypharmacy) escalation patterns differ?
- What does an open-source Colab agent buy versus enterprise agent platforms (HIPAA/BAA, cost, lock-in)?

Write the answers in [`docs/paper/Comparison of Sepsis_SAGE_vs_CardioGuard_Paper.md`](docs/paper/Comparison%20of%20Sepsis_SAGE_vs_CardioGuard_Paper.md).

## Human-in-the-loop (required)

When the pipeline finds incomplete data, a QC failure, a major drug interaction, or a high/ambiguous risk, it must **stop auto-action** and send the case to a clinician GUI. The clinician chooses **Approve**, **Modify**, or **Deny**. Details: [`docs/guides/hitl_clinician_workflow.md`](docs/guides/hitl_clinician_workflow.md).

## License

MIT — see `LICENSE` if present. Course work remains the group’s academic responsibility.
