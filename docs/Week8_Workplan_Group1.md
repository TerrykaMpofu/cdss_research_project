# Week 8 Work Plan — Group 1

**Course:** SAT5141, Clinical Decision Support & AI Modeling  
**Project:** Agentic AI for Clinical Decision Support  
**Group:** Suha Khalil, Sandra Igboabuchukwu, Terence Mpofu  
**Use:** Start-of-week plan. Each person runs Agent v1 on their own laptop. MIMIC-IV **3.1** is the sepsis extract. This repository is the reference for the notebook, the decision log, and the counts.

The semester row for Week 8 is: implement Agent v1 (Data Verification and Risk Scoring wired to the baseline model) and run it on sample patients. Deliverable: a working agent notebook v1 with logged decisions. Topic: tool-calling reliability and failure modes.

---

## 1. What Week 7 already fixed

The eight-role order is in `src/agents/architecture.py`. Week 8 implements the first three nodes of that order and stops. Escalation and explanation remain Week 9.

| Week 7 decision | Week 8 use |
|---|---|
| Verification before preprocessing | `PreprocessingAgent` raises if `verification` is missing |
| One Postgres database per laptop | Unchanged. Load MIMIC-IV 3.1 into database `mimiciv` on `localhost` |
| CardioGuard is synthetic | The cardio tool is still the Week 6 random-forest joblib plus PCE |
| Do not refit after seeing the test AUROC | Risk Scoring calls `predict_proba` only |

---

## 2. MIMIC-IV 3.1

The extract used for this reference is version 3.1, under `datasets/mimic-iv` (`hosp/` and `icu/`). It is gitignored. Do not commit it, and do not commit `MIMIC-IV.zip`.

![MIMIC-IV 3.1 inventory](figures/14_mimic_iv_3_1_inventory.png)

*Figure. Row counts from the local 3.1 files. Patients 364,627. Admissions 546,028. ICU stays 94,458, all with anchor age at least 18 in this count. Diagnosis rows 6,364,488. Adult ICU admissions carrying a sepsis ICD: 14,122.*

Those 14,122 admissions are a billing flag (ICD-10 A40, A41, R65.2, or ICD-9 038, 995.91, 995.92, 785.52). They are not a Sepsis-3 onset time. Week 8 does not fit a new XGBoost on `chartevents`.

Postgres load, if the database is still empty: `docs/postgres/MIMIC_IV_Postgres.md`. Pass `datasets/mimic-iv` to `build_mimic.sh`. Keep `MIMIC_MAKE_CONCEPTS=false`. Host stays `localhost`.

---

## 3. Agent v1

![Week 8 Agent v1](figures/13_week8_agent_v1.png)

*Figure. Four boxes. Verification reads the raw row. Preprocessing records imputed fields and computes qSOFA from raw vitals. Risk Scoring loads the Week 6 joblib. The decision log stores `auto_acted` false and stops before escalation.*

```text
data_verification → preprocessing → risk_scoring → decision log
```

| Node | Writes | Tool |
|---|---|---|
| Data Verification | `verification.ok`, `missing`, `stale` | YAML required fields and freshness windows |
| Preprocessing | `imputed_fields`, `qsofa` | `qsofa_points` on the raw row |
| Risk Scoring | `probability`, `tool_ok`, `error` | `joblib.load` of `*_primary.joblib`. Cardio also calls `pce_risk`. |

A score with `verification.ok` false is still logged. It is not an order.

---

## 4. Files

| File | This week | Later |
|---|---|---|
| `notebooks/week8_agent_v1.ipynb` | Run all cells in VS Code | The v1 notebook you submit |
| `scripts/week8_run.py` | Prints one line per sample and writes the log | Same function the notebook calls |
| `src/agents/data_verification.py` | Implement the raw check | Week 9 reads `verification` when it routes |
| `src/agents/preprocessing.py` | Record gaps. Do not run first. | Same |
| `src/agents/risk_scoring.py` | Load the joblib. Do not `fit`. | Escalation reads `risk.probability` |
| `src/agents/graph.py` | `WEEK8_NODES` | Week 9 replaces `run_sequential` |
| `src/data/week8_samples.py` | Five teaching rows | Not MIMIC patients |
| `scripts/week8_mimic_samples.py` | Three stays from the local 3.1 files, vitals empty | A later week can join chart values |
| `docs/results/week8_decision_log_example.json` | Teaching-row log in git | Your full log stays in `artifacts/` |
| `docs/results/mimic_iv_3_1_inventory.md` | The counts above | Cite in the paper as table size, not AUROC |
| `tests/test_week8_agents.py` | Four tests | Keep them passing if you edit the agents |
| `artifacts/models/*_primary.joblib` | Produced by `python scripts/week6_run.py` | Gitignored. Rebuild on each laptop. |

---

## 5. Work to finish

### A. On your laptop

1. Create the venv and install `requirements.txt`. Windows: `py -3.9 -m venv .venv` then `.\.venv\Scripts\Activate.ps1`. macOS or Linux: `python3.9 -m venv .venv` then `source .venv/bin/activate`.
2. `python scripts/week6_run.py` so both joblibs exist.
3. Confirm `datasets/mimic-iv/hosp/patients.csv.gz` and `icu/icustays.csv.gz`. If they are missing, load version 3.1. Do not point Week 8 at the demo.
4. `python scripts/week8_mimic_samples.py`

### B. Agent v1

5. Read `src/agents/graph.py` and confirm the node list is verification, preprocessing, risk scoring.
6. `python scripts/week8_run.py`
7. Open `notebooks/week8_agent_v1.ipynb` and run all cells.
8. `python -m pytest tests/test_week8_agents.py -q` shows 4 passed.

### C. Be able to explain the log

9. For `TEACH_S_MISSING_LACTATE`, say which list holds `lactate` and why a probability can still be printed.
10. For `TEACH_S_STALE_VITALS`, say which freshness window failed (4 hours).
11. For a MIMIC sample, say why verification fails and which file you did not scan (`chartevents`).
12. Show a tool failure: an empty `models_dir` yields `tool_ok` false and a null probability.

---

## 6. How the three of you split the writing

Each person still runs the notebook on their own laptop.

| Owner | Drafts | Still runs |
|---|---|---|
| Sepsis | The verification examples and the 14,122 sepsis-ICD sentence, including that it is not Sepsis-3 | `week8_run.py` and the MIMIC samples |
| Cardio | The PCE line on `TEACH_C_COMPLETE` and `TEACH_C_STALE_VISIT` | The same command |
| Shared | The decision-log paragraph and the tool-failure table | The pytest |

---

## 7. Thinking questions

**W8.1** The missing-lactate row still receives a probability. Why is that not a successful verification?

**W8.2** What breaks if Risk Scoring calls `fit` on the patient it was just asked to score?

**W8.3** What would you have to read, and what must stay out of git, before a MIMIC sample can pass verification?

**W8.4** Name one tool failure that leaves `probability` empty, and one data failure that keeps the probability but sets `verification.ok` false.

Reference answers belong in `docs/results/challenge_log.md` after you have run the notebook.

---

## 8. Checklist

### In this reference kit

- [x] `DataVerificationAgent.run`, `PreprocessingAgent.run`, and `RiskScoringAgent.run`
- [x] `AgentPipeline.run` stops before diagnosis
- [x] Teaching samples and `scripts/week8_run.py`
- [x] MIMIC-IV 3.1 inventory and figure 14
- [x] Agent v1 figure 13
- [x] Notebook `notebooks/week8_agent_v1.ipynb`
- [x] Tests in `tests/test_week8_agents.py`
- [x] Postgres guide still describes one local database; version in config is 3.1

### On your laptop

- [ ] Both Week 6 joblibs exist under `artifacts/models/`
- [ ] `datasets/mimic-iv` is version 3.1, or you have written down where the loader stopped
- [ ] `python scripts/week8_run.py` printed the teaching rows
- [ ] The notebook ran in VS Code
- [ ] You can point to a log line where `verification.ok` is false and `tool_ok` is true
- [ ] You can point to a log line where the model tool failed
