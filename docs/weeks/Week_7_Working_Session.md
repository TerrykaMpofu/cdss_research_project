# Week 7 working session — your laptop

**What this file is.** The Week 7 guide for SAT5141. Use it in class and after hours, after you have read [`docs/Week7_Workplan_Group1.md`](../Week7_Workplan_Group1.md). Every student builds the database on that student’s own laptop. A group shares the research questions and the code. A group does not share one Postgres server.

**The long instructions** for Windows, Linux, and macOS are in [`docs/postgres/MIMIC_IV_Postgres.md`](../postgres/MIMIC_IV_Postgres.md). This file is the order of work. That file is the install and the load.

**Done, on your machine.** The notebook bar chart shows full MIMIC-IV and schema `cdss` from `localhost`, `use_mimic_demo` prints `False`, and the architecture test passes. Counts in the progress report are from your laptop.

---

## Why each laptop loads the data

Installing Postgres, loading MIMIC-IV, and writing the UCI-shaped cohort into the same database is part of the week’s skill. A single lab server would let some people skip that work. After class, this repo is the reference: clone it, follow the Postgres guide, and finish when `chartevents` finishes.

| Project | What you load yourself | What the Week 7 Python adds after MIMIC is in Postgres |
|---|---|---|
| **Sepsis-SAGE** | Full MIMIC-IV into `mimiciv_hosp` and `mimiciv_icu`. Not the demo. | View `cdss.v_mimic_adult_icu` |
| **CardioGuard** | Nothing from PhysioNet | `cdss.uci_moments` (four Cleveland means) and `cdss.patients` (synthetic rows, default 450) |

Both projects use database `mimiciv` on `127.0.0.1`.

![One Postgres database](../figures/11_postgres_mimic_iv.png)

Plan on **at least 100 GB free** and an evening for the MIMIC load. The Python step after that is a few minutes. Details and the per-step times are in the Postgres guide, section 2.

---

## Files you open in VS Code

| File | Role |
|---|---|
| `docs/postgres/MIMIC_IV_Postgres.md` | Install Postgres, download MIMIC-IV, load it, fix the usual errors. Windows, Linux, and macOS. |
| `notebooks/week7_one_postgres.ipynb` | Run top to bottom after the load. Kernel is this repo’s `.venv`. |
| `scripts/week7_postgres_inspect.py` | Counts the full extract without scanning `chartevents`. |
| `scripts/week7_load_postgres.py` | Creates `cdss` and loads UCI means plus synthetic CardioGuard. |
| `src/data/postgres_store.py` | The code those commands call. It refuses the demo. |
| `src/data/postgres_mimic.py` | Read-only inventory. |
| `src/agents/architecture.py` | Eight-role order. `AgentPipeline.run()` stays unimplemented. |
| `docs/weeks/Week_7_Progress_Report_1.md` | Milestone. Replace the blank counts with yours. |
| `docs/environment_notes.md` | Your OS, MIMIC version, and counts. One filled copy per laptop. |

---

## Before the MIMIC dump is on the laptop

You can leave class with this much done, then finish sections 6–9 of the Postgres guide at home.

```bash
cd Week_7_Student_Agentic_AI_Project
python3.9 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m pytest tests/test_week7_architecture.py -q
```

Windows PowerShell:

```powershell
cd Week_7_Student_Agentic_AI_Project
py -3.9 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python -m pytest tests/test_week7_architecture.py -q
```

**You should see** `4 passed`.

Also install PostgreSQL 16 and create role `mimic` and database `mimiciv` (Postgres guide, sections 4 and 5). Put the password only in `.env`. `MIMIC_DB_HOST` stays `localhost`.

`python scripts/week7_load_postgres.py` fails until the full extract is loaded. Leave that command for after the load. Do not flip `use_mimic_demo` to true.

In VS Code, select the `.venv` interpreter before you open the notebook.

---

## After the extract is loaded (often after hours)

Follow Postgres guide sections 6 and 7 while the laptop is plugged in and set not to sleep. Then:

```bash
python scripts/week7_postgres_inspect.py
python scripts/week7_load_postgres.py
```

**You should see** four UCI moments, 450 CardioGuard rows if you did not change `n_synthetic_patients`, and an adult ICU count from your database. Teammates who loaded the same MIMIC-IV version should see the same patient and ICU-stay counts. If yours is much smaller, the `COPY` stopped early. Run the MIT-LCP script again. It resumes. Do not restore someone else’s dump.

Open `notebooks/week7_one_postgres.ipynb` and run all cells. Then write your counts into `docs/environment_notes.md` and into the blank table in `docs/weeks/Week_7_Progress_Report_1.md`.

---

## Agent design, still not executed

`src/agents/architecture.py` is the design both tracks share. The last notebook cell prints the order and shows that `run()` raises `NotImplementedError`. That raise stays for Week 8.

![Message flow](../figures/12_week7_agent_message_flow.png)

Verification is before preprocessing. Risk Scoring will load a Week 6 joblib later. This week does not refit a model on `chartevents`. Escalation keeps `auto_acted` false.

The progress report’s enterprise section is a comparison only. Do not create a cloud agent.

---

## What you turn in versus what stays on the laptop

Turn in code, the progress report, and the counts. Do not turn in `.env`, the PhysioNet files, or a database dump. Each student’s GitHub repo is the project code. The database that proves they did the load is on their laptop, queried with the commands above.

---

## Expected outcome

```text
tests/test_week7_architecture.py ....  [4 passed]
```

Notebook: `use_mimic_demo` is `False`, host is `localhost`, and the chart has both a full-MIMIC layer and a `cdss` layer.

---

## Challenge questions (Suha's Answers added to the Challenge log)

Answer in `docs/results/challenge_log.md`. The reference answers are already there so you can check your reasoning after you have your own counts.

**W7.1** Why is a SQLite file the wrong thing to describe as this project’s database once full MIMIC-IV is loaded on your laptop?

**W7.2** `cdss.patients` is CardioGuard. `cdss.v_mimic_adult_icu` is Sepsis-SAGE. Why are those not the same table?

**W7.3** The loader stores UCI means and refuses UCI rows. What target would you be training on if you inserted `processed.cleveland.data` into `cdss.patients`?

**W7.4** A public GitHub repo can contain `postgres_store.py`. Which three things must stay off that repo even though they live in the Postgres database on your laptop?
