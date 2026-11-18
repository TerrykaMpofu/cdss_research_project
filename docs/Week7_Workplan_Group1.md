# Week 7 Work Plan — Group 1

**Course:** SAT5141, Clinical Decision Support & AI Modeling  
**Project:** Agentic AI for Clinical Decision Support  
**Group:** Suha Khalil, Sandra Igboabuchukwu, Terence Mpofu  
**Use:** Each person completes the checklist on their own laptop. The MIMIC-IV load continues after class if `chartevents` is still copying. This repository is the reference for that work after the lab ends.

This page tells you which files to open, what “done” looks like on your laptop, and which design decisions are already written in the reference kit.

---

## 1. Where Week 6 left the project

Week 6 locked Layer A. Do not refit those models this week, and do not replace them with the MIMIC-IV demo.

| What Week 6 produced | Where it lives | What Week 7 does with it |
|---|---|---|
| Working title, 10 words | Paper, Title | Leave it. |
| Layer A metrics on the synthetic reference draw (seed 42) | `docs/results/metrics_tables.md` | Cite them as synthetic. They are not MIMIC performance. |
| UCI shapes CardioGuard by moments, not by rows | Paper §3.2 and `docs/figures/10_uci_shapes_cardioguard.png` | Those moments go into Postgres table `cdss.uci_moments`. The 286 Cleveland rows still stay out. |
| Primary models | `artifacts/models/*_primary.joblib` after `python scripts/week6_run.py` | Risk Scoring will load them in Week 8. Week 7 does not call `fit`. |
| Five agent-level outcomes, not yet computed | Paper §3.7 | The architecture must be able to record them. Do not compute them this week. |

Sepsis-SAGE primary remains XGBoost (hold-out AUROC 0.655 on the reference draw). CardioGuard primary remains random forest (AUROC 0.590; sensitivity 0.000 at the pre-specified 0.50 cut). Logistic regression scored higher on that draw. The primary names stay the names in `config/config.yaml`.

---

## 2. What Week 7 is in the semester plan

From the Weeks 3–14 guide:

| | Week 7 |
|---|---|
| Core activity | Design the 4-agent architecture (roles, tools, message flow). Draft the architecture diagram. |
| Deliverable | **Complete the tasks assigned in Week 7** |
| Topic for the meeting | Multi-agent orchestration patterns. A preview of enterprise agent platforms (Copilot Studio, Bedrock Agents, Vertex Agent Builder). Comparison only. Do not implement them. |

The reference kit already contains the design: eight roles in one order, two figures, a progress-report draft, and the Python that builds the local database. Your job is to make that database real on **your** laptop and to be able to defend the design from the code, not from a slide someone else loaded.

**This week’s code stops at a local Postgres database and a written architecture.** `AgentPipeline.run()` still raises `NotImplementedError`. That is Week 8. Gradio and the one-page enterprise memo stay on the Week 11 list. The progress report includes only a preview table.

---

## 3. Every laptop loads its own database

Helping a teammate debug is part of the group actions. Pointing `.env` at their computer is not. `MIMIC_DB_HOST` stays `localhost`.

| Project | What you load on your laptop | What `scripts/week7_load_postgres.py` adds after the extract is in Postgres |
|---|---|---|
| **Sepsis-SAGE** | Full MIMIC-IV into schemas `mimiciv_hosp` and `mimiciv_icu`. Not the demo. | View `cdss.v_mimic_adult_icu` |
| **CardioGuard** | Nothing from PhysioNet | `cdss.uci_moments` (four means) and `cdss.patients` (synthetic rows; 450 with the default YAML) |

Both live in one local database named `mimiciv`.

![One PostgreSQL database on the laptop](figures/11_postgres_mimic_iv.png)

*Figure. Full MIMIC-IV and the course cohort are schemas in database `mimiciv` on localhost. Sepsis-SAGE reads `mimiciv_hosp` and `mimiciv_icu`. CardioGuard rows and UCI moments are written into `cdss` by Python.*

**Time on each laptop.** Installing PostgreSQL, creating the empty database, the virtual environment, and the architecture test is about an hour and does not need the MIMIC files. The PhysioNet download plus the MIT-LCP load is the long part: many hours, mostly `chartevents`. Keep as much space on your computer's storage free, stay plugged in, and do not let the laptop sleep. The Python that fills `cdss` is a few minutes after that load succeeds.

**Before the files arrive, or while `COPY` is running,** you can still install Postgres, pass `python -m pytest tests/test_week7_architecture.py -q`, and read the architecture. `week7_load_postgres.py` is supposed to fail until `mimiciv_hosp.patients` exists. Do not turn `use_mimic_demo` on to get past that error.

Operating-system steps, the resume-after-interrupt command, and the usual authentication errors are in `docs/postgres/MIMIC_IV_Postgres.md` (macOS, Windows, and Linux). The order of work, is `docs/weeks/Week_7_Working_Session.md`.

---

## 4. Files you will use, and their place in the full project

| File | What you do with it this week | What it is for in the whole project |
|---|---|---|
| `docs/Week7_Workplan_Group1.md` | This checklist. | The Week 7 assignment page. |
| `docs/postgres/MIMIC_IV_Postgres.md` | Install PostgreSQL 16, create role `mimic` and database `mimiciv`, download full MIMIC-IV outside this repo, run the MIT-LCP loader. | The provenance trail for the sepsis source. Raw files never enter git. |
| `docs/weeks/Week_7_Working_Session.md` | Follow it in class and again at home when the load finishes. | The short path through the Python. |
| `.env` (from `.env.example`) | Set `MIMIC_DB_PASSWORD`. Host is `localhost`. | The only place the password lives. |
| `config/config.yaml` | Confirm `use_full_mimic: true`, `use_mimic_demo: false`, and `postgres.cdss_schema: cdss`. | Policy panel. Track differences stay here, not in a second agent graph. |
| `src/data/postgres_mimic.py` | Read-only inventory. Large tables are planner estimates, not `SELECT *`. | How later weeks will know the extract is present. |
| `src/data/postgres_store.py` | Creates schema `cdss`, stores UCI means, inserts synthetic CardioGuard rows, creates the adult-ICU view. | The course tables sitting beside MIMIC-IV. |
| `scripts/week7_postgres_inspect.py` | Run after the MIT-LCP load. | The counts you paste into the environment notes. |
| `scripts/week7_load_postgres.py` | Run after the inspect succeeds. | Same function the notebook calls. |
| `notebooks/week7_one_postgres.ipynb` | Open in VS Code. Select the `.venv` kernel. Run all cells. | The Week 7 notebook: one chart, both populations, one connection. |
| `src/agents/architecture.py` | This is the design. Learn `NODE_ORDER` and what each role reads and writes. | Week 8 implements `run()` by walking this list. |
| `src/agents/graph.py` | Confirm it imports `NODE_ORDER` and that `run()` still raises. | The orchestrator. Do not fill it in this week. |
| `docs/figures/12_week7_agent_message_flow.png` | Use this as the architecture diagram in the progress report. | Message flow for both tracks. |
| `docs/weeks/Week_7_Progress_Report_1.md` | Replace the blank count table with your laptop’s numbers. Add your name. Leave the role table as it is. | **Progress Report 1.** |
| `docs/environment_notes.md` | OS, MIMIC-IV version, and your counts. | What a teammate needs when your numbers disagree. |
| `docs/results/challenge_log.md` | Reference answers for W7.1–W7.4 are already written. After your load, keep the reasoning and replace any count that your laptop changed. | Evidence you checked the design, not only that a cell ran. |
| `docs/enterprise_vs_opensource_memo.md` | Leave the scaffold for Week 11. The preview table is already in the progress report. | The one-page memo. Do not build a cloud agent. |
| `tests/test_week7_architecture.py` | `python -m pytest tests/test_week7_architecture.py -q` prints 4 passed. | Locks verification-before-preprocessing, the four syllabus roles, and “no demo.” |

**The order both tracks share.**

```text
data_verification → preprocessing → risk_scoring → diagnosis
  → treatment → validation_qc → escalation → explanation_audit
```

The syllabus names the first, third, seventh, and eighth. The other four support them. Navy boxes in the figure are the syllabus four.

![Week 7 message flow](figures/12_week7_agent_message_flow.png)

*Figure. Read left to right, then the next row. Verification writes `verification` and does not impute. Risk Scoring loads the Week 6 joblib. Escalation writes `auto_acted` false. Explanation and audit is last.*

---

## 5. Work to finish first

Suggested pace after the meeting that introduces this plan.

### A. On your local Machine

1. Install PostgreSQL 16 using the section for your operating system in `docs/postgres/MIMIC_IV_Postgres.md`.
2. Create role `mimic` and database `mimiciv` on `localhost`.
3. Create `.venv`, install `requirements.txt`, and copy `.env.example` to `.env`. Put the password only in `.env`.
4. `python -m pytest tests/test_week7_architecture.py -q` shows 4 passed.
5. In VS Code, select that `.venv` as the interpreter and open `notebooks/week7_one_postgres.ipynb`. Do not run the database cells yet.

### B. Uploading MIMIC IV data

6. Download full MIMIC-IV from PhysioNet to a folder **outside** this repo (`~/physionet/mimiciv/2.2` or `C:\physionet\mimiciv\2.2`). Record the version you were actually given.
7. You can clone the `mimic-code` outside this repo and run `build_mimic.sh` with `MIMIC_MAKE_CONCEPTS=false`, or the Windows `psql` sequence in the Postgres guide.
8. Set the laptop not to sleep. If the script stops, run the same command again. Finished tables are skipped. A long pause on `chartevents` is expected.

### C. After `mimiciv_hosp.patients` exists — often after hours

9. `python scripts/week7_postgres_inspect.py` prints patients, admissions, and ICU stays. `chartevents` and `labevents` are estimates.
10. `python scripts/week7_load_postgres.py` prints 4 UCI moments, 450 CardioGuard rows (unless you changed `n_synthetic_patients`), and your adult ICU count.
11. Run all cells in `notebooks/week7_one_postgres.ipynb`. Teal bars are full MIMIC-IV. Brown bars are `cdss`. Host prints as `localhost`. `use_mimic_demo` prints `False`.
12. Compare `patients`, `icustays`, and adult ICU stays with teammates who loaded the same MIMIC-IV version. A much smaller count means your `COPY` stopped. Re-run the loader. Do not restore someone else’s dump.

---

## 6. How the three of you can split the writing

Each person still installs Postgres and loads MIMIC-IV and `cdss` on their own laptop. The split is who drafts which pages, not who is allowed to skip the load.

| Owner | Drafts | Still does on their own laptop |
|---|---|---|
| Sepsis baseline | The MIMIC schema paragraph in the progress report: join keys `subject_id`, `hadm_id`, `stay_id`, and the adult-ICU view | Full extract load, inspect script, adult-stay count |
| Cardio baseline | The `cdss.uci_moments` / `cdss.patients` paragraph, including why Cleveland rows are not inserted | Same Postgres install, then `week7_load_postgres.py` |
| Shared results | Progress-report role table check against `architecture.py`, enterprise preview sentence, environment-notes template, challenge log | Same load, plus the notebook chart |

If two laptops that loaded the same MIMIC-IV version disagree on `icustays`, the shared-results owner does not average them. The smaller database gets reloaded.

---

## 7. Thinking questions

Reference answers are in `docs/results/challenge_log.md`. Write from your laptop’s result where a count is involved.

1. **One database.** Why is a SQLite file the wrong thing to describe as this project’s database once full MIMIC-IV is loaded on your laptop?
2. **Two populations.** `cdss.patients` is CardioGuard. `cdss.v_mimic_adult_icu` is Sepsis-SAGE. Why are those not the same table?
3. **UCI rows.** What target would you be training on if you inserted `processed.cleveland.data` into `cdss.patients`?
4. **Public repo.** Which three things must stay off GitHub even though they live in the Postgres database on your laptop?
5. **Order.** What breaks if preprocessing runs before data verification, even when AUROC is unchanged?
6. **Platforms.** Name one thing a Bedrock or Vertex agent would not remove from this project: the DUA, the audit JSON, or the clinician’s approve / modify / deny step.

---

## 8. Week 7 deliverable, in one checklist

The first block is already in this reference repository. Read it before you rewrite the design. The second block is what each laptop still has to show.

### Already in this reference kit

- [x] Eight-role order, with verification before preprocessing, in `src/agents/architecture.py`.
- [x] `src/agents/graph.py` exports that order and does not run a patient.
- [x] Architecture figure `docs/figures/12_week7_agent_message_flow.png`.
- [x] One-database figure `docs/figures/11_postgres_mimic_iv.png`.
- [x] Postgres guide for macOS, Windows, and Linux: `docs/postgres/MIMIC_IV_Postgres.md`.
- [x] Notebook `notebooks/week7_one_postgres.ipynb` and `scripts/week7_load_postgres.py`.
- [x] Progress Report 1 draft, with the role table and the enterprise preview, counts left blank: `docs/weeks/Week_7_Progress_Report_1.md`.
- [x] `data.use_mimic_demo` is false. `tests/test_week7_architecture.py` locks that.
- [x] Challenge-log answers for W7.1–W7.4.

### On your laptop

- [ ] PostgreSQL 16 is running locally. Database `mimiciv`, user `mimic`, host `localhost`.
- [ ] Full MIMIC-IV is loaded, or the MIT-LCP script is still running and you can say which table.
- [ ] The demo is no used.
- [ ] `python scripts/week7_load_postgres.py` has written `cdss`, or you have the error that says the extract is not loaded yet.
- [ ] `notebooks/week7_one_postgres.ipynb` has been run in VS Code against your database.
- [ ] `docs/environment_notes.md` has your OS, MIMIC-IV version, and counts.
- [ ] Progress Report 1 has your name and your counts.
- [ ] You can explain the eight-role order and why CardioGuard is not a MIMIC table.
