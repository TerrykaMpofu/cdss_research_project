# Week 8 working session — Agent v1

**What this week is.** SAT5141 Week 8: implement Agent v1, the Data Verification agent and the Risk Scoring agent, wired to the Week 6 baseline model, and run them on sample patients. The meeting topic is tool-calling reliability and failure modes.

**What this week is not.** Escalation, explanation, the dashboard, and a new model fit on `chartevents`. Those are Weeks 9–11. `auto_acted` stays false.

**MIMIC-IV.** Version **3.1** is the sepsis source. On this reference machine the files are in `datasets/mimic-iv` (gitignored). Counts are in `docs/results/mimic_iv_3_1_inventory.md`. Postgres is still one local database per laptop. The load steps are `docs/postgres/MIMIC_IV_Postgres.md`, using version 3.1 and this folder.

**Done when you leave.** `python scripts/week8_run.py` prints a verification flag and a tool result for every teaching row, the decision example exists, and `tests/test_week8_agents.py` passes.

```bash
cd Week_8_Student_Agentic_AI_Project
python3.9 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/week6_run.py
python scripts/week8_mimic_samples.py
python scripts/week8_run.py
python -m pytest tests/test_week8_agents.py -q
```

Windows PowerShell:

```powershell
py -3.9 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/week6_run.py
python scripts/week8_mimic_samples.py
python scripts/week8_run.py
python -m pytest tests/test_week8_agents.py -q
```

Then open `notebooks/week8_agent_v1.ipynb` in VS Code and run all cells.

---

## Where Week 8 sits

```mermaid
flowchart LR
  W6[Week 6 joblib] --> RS[Risk Scoring]
  PG[(Postgres or CSV<br/>MIMIC-IV 3.1)] --> S[Sample rows]
  S --> V[Data Verification]
  V --> P[Preprocessing]
  P --> RS
  RS --> L[Decision log]
  L -.-> W9[Week 9 escalation]
```

![Agent v1](../figures/13_week8_agent_v1.png)

| Track | What the agent reads this week | Model tool |
|---|---|---|
| Sepsis-SAGE | Teaching rows, plus MIMIC-IV 3.1 sample stays with vitals still empty | `artifacts/models/sepsis_sage_primary.joblib` |
| CardioGuard | Teaching rows. MIMIC-IV is not an outpatient ASCVD table. | `artifacts/models/cardioguard_primary.joblib` plus `pce_risk` |

---

## Step 1 — Environment and the Week 6 model tool

**Summary.** Agent v1 does not refit. It loads the joblib Week 6 wrote. If `artifacts/models` is empty, run `python scripts/week6_run.py` first. That command rebuilds the synthetic baseline. It does not scan `chartevents`.

**You should see** two files:

- `artifacts/models/sepsis_sage_primary.joblib`
- `artifacts/models/cardioguard_primary.joblib`

---

## Step 2 — MIMIC-IV 3.1 on your laptop

**Summary.** Confirm `datasets/mimic-iv/hosp` and `datasets/mimic-iv/icu`. The reference counts are:

| Object | Rows |
|---|---|
| patients | 364,627 |
| admissions | 546,028 |
| ICU stays | 94,458 |
| adult ICU stays (`anchor_age` ≥ 18) | 94,458 |
| diagnosis rows | 6,364,488 |
| adult ICU admissions with a sepsis ICD | 14,122 |

![Inventory](../figures/14_mimic_iv_3_1_inventory.png)

Postgres, one database per laptop, is still the project database. Point the MIT-LCP loader at `datasets/mimic-iv` and set `MIMIC_MAKE_CONCEPTS=false` for this week. `config/config.yaml` says `mimic_iv_version: "3.1"`. Do not commit the CSV files or `.env`.

```bash
python scripts/week8_mimic_samples.py
```

**You should see** three sample rows in `artifacts/week8_mimic_samples.json`. Their vitals are null. Verification will fail them. That is the sample, not a broken script.

---

## Step 3 — Run the three Week 8 nodes

**Summary.** `AgentPipeline.run` walks only `data_verification → preprocessing → risk_scoring`. The order is fixed in `src/agents/graph.py`. Preprocessing raises if verification has not run.

**Files.** `src/agents/data_verification.py`, `src/agents/preprocessing.py`, `src/agents/risk_scoring.py`.

```bash
python scripts/week8_run.py
```

**You should see** lines like:

```text
TEACH_S_COMPLETE             verify=True imputed=[] tool_ok=True p=0.248
TEACH_S_MISSING_LACTATE      verify=False imputed=['lactate'] tool_ok=True p=0.585
TEACH_S_STALE_VITALS         verify=False imputed=[] tool_ok=True p=0.104
TEACH_C_COMPLETE             verify=True imputed=[] tool_ok=True p=0.424
TEACH_C_STALE_VISIT          verify=False imputed=[] tool_ok=True p=0.308
```

The reference joblib printed those probabilities (rounded). A rebuilt joblib from `python scripts/week6_run.py` with seed 42 should match. The flags are the part that must match even if the probability drifts. A missing lactate must stay `verify=False` even when the tool returns a probability. The pipeline median-imputes at score time. The log keeps `imputed_fields` so the gap is not erased.

`docs/results/week8_decision_log_example.json` is the teaching-row log. `artifacts/logs/week8_decisions.jsonl` also contains the MIMIC samples and is gitignored.

---

## Step 4 — Tool failure, on purpose

**Summary.** Rename the joblib or point `paths.models_dir` at an empty folder and run one patient. `tool_ok` becomes false and `probability` is null. The agent does not invent a score.

```bash
python -m pytest tests/test_week8_agents.py -q
```

**You should see** 4 passed. One of those tests uses an empty model directory.

Failure modes to be able to name:

| Failure | What the log shows | What you must not do |
|---|---|---|
| Required field missing | `verification.ok` false, field listed in `missing` and `imputed_fields` | Drop the row silently, or fill the value before verification |
| Vital or visit too old | `stale` lists `vitals`, `labs`, or `visit` | Treat the score as an order |
| Joblib missing or `predict_proba` raises | `tool_ok` false, `probability` null, `error` set | Substitute 0.5 or the class prior |
| MIMIC sample has no chart yet | Verification fails the required vitals | Copy a teammate’s `chartevents` into git to “fix” the sample |

---

## Step 5 — Stop before Week 9

Escalation and the explanation agent are not called. `auto_acted` is false. `run_sequential` still raises `NotImplementedError` for the full eight-node list.

---

## File map

| File | Role |
|---|---|
| `src/agents/data_verification.py` | Raw completeness and freshness |
| `src/agents/preprocessing.py` | `imputed_fields` and raw qSOFA. Refuses to run first. |
| `src/agents/risk_scoring.py` | `joblib.load` and `pce_risk` |
| `src/agents/graph.py` | `WEEK8_NODES` and `AgentPipeline.run` |
| `src/data/week8_samples.py` | Five teaching rows, no MIMIC identifiers |
| `scripts/week8_mimic_samples.py` | Three local MIMIC stays, vitals empty |
| `scripts/week8_run.py` | Writes the decision log |
| `scripts/week8_draw_figures.py` | Figures 13 and 14 |
| `notebooks/week8_agent_v1.ipynb` | The Week 8 notebook |
| `tests/test_week8_agents.py` | Order, stale data, missing tool |
| `docs/results/mimic_iv_3_1_inventory.md` | Counts from the 3.1 files |
| `docs/results/week8_decision_log_example.json` | Teaching-row log |
| `docs/Week8_Workplan_Group1.md` | Thursday checklist |

---

## Challenge questions (Suha's Answers added to the Challenge log)

Answer in `docs/results/challenge_log.md`.

**W8.1** The missing-lactate row still receives a probability. Why is that not a successful verification?

**W8.2** The model tool is a file, not a function you refit. What breaks if Risk Scoring calls `fit` on the patient it was just asked to score?

**W8.3** The three MIMIC samples have null vitals. What would you have to read, and what must you still not put in git, before those rows can pass verification?

**W8.4** Name one tool failure that should leave `probability` empty, and one data failure that should keep the probability but set `verification.ok` to false.
