# Student build guide — files now, files later, questions to verify

Use this as the weekly engineering checklist. Last week’s `CDSS_Project_Guide.md` and `IMPLEMENTATION_GUIDE.md` remain the **target specification**. This page tells you what to build *here*, in what order, and what to prove.

Create `docs/results/challenge_log.md` and paste a short answer under each **Q** as you go.

---

## Segment 0 — Repository and submission skeleton

**Already here:** `README.md`, the comparison-paper outline, slide outline, this guide.

**You create now**

| File | Why |
|---|---|
| GitHub repo (clone of *this* starter) | Week 14 individual submission |
| `docs/results/challenge_log.md` | Written verification of each segment |
| `docs/environment_notes.md` | Python version, OS, Colab vs laptop |
| Paper title + author list in `docs/paper/Comparison of Sepsis_SAGE_vs_CardioGuard_Paper.md` | One paper covering both tracks; do not wait until Week 13 |

**Q0.1** Who owns which track (Sepsis-SAGE vs CardioGuard) and who owns HITL / evaluation / the comparison paper? Write names.

**Q0.2** What does “complete” mean on the Week 14 checklist in the syllabus? List the artifacts a grader must find without opening Canvas.

---

## Segment 1 — Environment and tools

**Figure:** `docs/figures/01_environment_setup.png`

**Already here:** `requirements.txt`, `.env.example`, `config/config.yaml`, `pyproject.toml`.

**You implement:** nothing required beyond a working venv. Optional: `src/utils/bootstrap.py` so notebooks can `import src` from `notebooks/`.

**You will use later**

| Tool | When | Function in the architecture |
|---|---|---|
| Python 3.9+ venv or Colab | Always | One package, two runtimes |
| `config/config.yaml` | Always | Thresholds, features, LLM provider — **not** hard-coded in agents |
| LangGraph | Agent orchestration | Stateful graph of `.run(state)` nodes |
| CrewAI-style wrapper | Alternative labels | Same tools, different orchestrator name |
| Gradio | Week 11 HITL | Clinician Approve / Modify / Deny |
| pytest | After agents exist | Trust-check: incomplete labs → `human_review` |
| mock / OpenAI / Ollama / HF | Explanation + chat | Language on top of structured JSON |

**Q1.1** Why do clinical cutoffs live in YAML instead of in `escalation.py`?

**Q1.2** If `python3` reports 3.7, what breaks, and what command do you use instead?

**Q1.3** What happens if `LLM_PROVIDER=openai` but no key is set? What *should* happen in a teaching prototype?

---

## Segment 2 — Getting data and proving provenance

**Figures:** `04_data_intake.png`, station 1 on `08` / `09`

**Already here:** `docs/canonical_schema.md`, `docs/guides/datasets_and_mimic_iv.md`, `src/data/*.py` stubs. **No datasets are shipped.**

**You create / implement**

- Obtain **full MIMIC-IV** (CITI + DUA) and implement `src/data/mimic.py` (not the demo-only mapper)
- `src/data/provenance.py` — identity / source / join-key checks
- `src/data/uci.py` — public tables to **calibrate** synthetic means (not as training rows unless you justify it)
- `src/data/synthetic.py` — multi-hospital EHR (A academic, B community, C outpatient)
- Optional Synthea loader for CardioGuard
- `src/data/loaders.py` — `build_cohort` → `datasets/processed/patients_canonical.csv`
- `datasets/reference/drug_interactions.csv` (you author and cite)
- `docs/codes_inventory.md` — ICD-10 / CPT / RxNorm table
- Frequency/cost table for both measures (syllabus)

**Q2.1** Which columns are *identity / provenance* fields, and which agent must read them **before** any imputation?

**Q2.2** UCI Cleveland Heart and Pima Diabetes: are they training rows, or calibration for the generator? What would leakage look like if you mixed them incorrectly?

**Q2.3** Hospital_B has 12% missingness by design. If your Verification fail rate is 0%, what probably went wrong?

**Q2.4** What does the MIMIC-IV DUA forbid you from posting on GitHub, and how will a grader still reproduce your N?

---

## Segment 3 — Verifying, then cleaning

**Figures:** stations 2–3 on `08` / `09`

**Rule:** `data_verification` → `preprocessing`. Never reverse this.

**You implement**

- `src/agents/data_verification.py` — completeness, freshness, `patient_id` present
- `src/data/preprocess.py` and `src/agents/preprocessing.py` — logged imputation; qSOFA / SOFA-lite
- Write `imputed_fields` into state so the audit can show what was filled

**Sepsis freshness (config):** labs ≤ 24 h, vitals ≤ 4 h, required HR/RR/temp/SBP + WBC/lactate/creatinine/platelets, completeness ≥ 75%.

**Cardio freshness:** `total_chol` + `hdl` present; last visit ≤ 365 days.

**Q3.1** A row is missing lactate. You impute 1.0 first, then verify. What false story does Verification tell? What does Escalation fail to do?

**Q3.2** Should an incomplete case be **dropped** or **continued** so Escalation can route it to a human? Why?

**Q3.3** Compute qSOFA by hand: RR 24, SBP 95, `gcs_altered=1`. What score do you expect? Write a unit test *before* you code the function.

---

## Segment 4 — Train, validate, test models

**Week 6 lab:** `docs/weeks/Week_6_Working_Session.md` (MIMIC-IV demo + SQLite + both baselines).

**Figure:** `07_train_validate_test_evaluate.png`

**You implement:** `src/models/baseline.py`, `neural_net.py`, `timeseries.py`, `pce.py`, `shap_explain.py`, `train.py`.

| Track | Target | Primary model (config) | Clinical comparator |
|---|---|---|---|
| Sepsis-SAGE | `sepsis_flag` | XGBoost (GBM fallback if XGB aborts) | qSOFA ≥ 2 |
| CardioGuard | `ascvd_event` | Random forest | Goff 2014 PCE |

**Q4.1** If sepsis AUROC is 1.00 on synthetic data, is that success or leakage / separable labels? What did you change?

**Q4.2** After inclusion criteria, what is your full MIMIC-IV N? Why is a single-center EHR still not a multi-site prospective validation?

**Q4.3** PCE was derived for Black and White adults. What does your code do for other race values, and what caveat do you print?

**Q4.4** List one alternative algorithm you considered and why you rejected it (syllabus: alternatives discussed).

---

## Segment 5 — Configure, train, and test agents (both tracks)

**Figures:** `02`, `03`, `05`, `06`, and stations 4–5 on `08` / `09`

**Syllabus four:** Data Verification, Risk Scoring, Escalation, Explanation & Audit.

**Supporting four:** Preprocessing, Diagnosis support, Treatment + med safety, Validation / QC.

**Order (do not reorder):**

```text
data_verification → preprocessing → risk_scoring → diagnosis
  → treatment → validation_qc → escalation → explanation_audit
```

Each agent: `run(state: dict) -> dict` (only the keys it owns). Orchestrators (LangGraph / sequential / crew) must call the **same** methods.

**Q5.1** Draw (or paste) the state keys after a full pass. Which key is written by Escalation, and which field must stay `False`?

**Q5.2** CardioGuard: when ML probability and PCE disagree by a large amount, what should the clinician see in the GUI?

**Q5.3** Name one agent behavior that is **different** on the acute track vs the chronic track (freshness window, comparator, or med safety). Name one behavior that must stay **identical**.

**Q5.4** Write a failing test first: null lactate + WBC, labs 72 h old → `verification.ok is False` and `escalation.route == "human_review"`.

---

## Segment 6 — Develop, configure, and test LLMs

**Guide:** `docs/guides/llm_development.md`  
**Figure:** station 5 on `08` / `09`

**You implement:** `src/llm/backends.py`, `src/llm/prompts.py`, `src/agents/conversation.py`.

Order of work:

1. `mock` backend that restates structured JSON (no key).
2. Prompts that receive **case state**, not a raw EHR dump (strip `risk.x` arrays).
3. One live backend (OpenAI **or** Ollama **or** Hugging Face).
4. Multi-turn chat bound to the **last case**.
5. Tests: two turns persist; missing key falls back to mock.

**Q6.1** Why is the JSONL audit row the source of truth when a live LLM can hallucinate?

**Q6.2** What is the difference between “explanation for the log” and “chat with a clinician”? Which module owns each?

**Q6.3** Measure something: empty-key fallback rate, or whether the mock output contains the route string. What number will you report?

---

## Segment 7 — Automate alerts and the clinician GUI

**Guide:** `docs/guides/hitl_clinician_workflow.md`  
**Figure:** station 6 on `08` / `09`

**You implement:** `src/agents/escalation.py` (queue writer) + `src/dashboard/app.py`.

Automation loop:

```text
new / updated patient
  → full agent graph
  → if discrepancy or alert → append human_review_queue.jsonl
  → GUI shows case + rationale + suggested next step
  → clinician Approve | Modify | Deny
  → append event=clinician_override to decision_audit.jsonl
  → never place an order
```

**Q7.1** List every condition that must open the human-review queue (track-specific + shared).

**Q7.2** If the clinician chooses **Modify**, what fields are they allowed to change, and what must remain immutable in the audit?

**Q7.3** Screenshot one Approve, one Modify, and one Deny. Put paths in `docs/results/`.

---

## Segment 8 — Evaluate acute vs chronic agentic performance

**Guide:** `docs/guides/evaluation_acute_vs_chronic.md`  
**Figure:** `07_train_validate_test_evaluate.png`

Two layers (do not report only AUROC):

| Layer | Question | Artifacts |
|---|---|---|
| A — models | Does the learner beat / match the clinical comparator on hold-out? | `model_metrics.json` |
| B — agents | Does the graph verify, escalate, and record? | `agent_eval.csv`, `ablation.json` |

Compare **Sepsis-SAGE vs CardioGuard** on human-review rate, verification-fail rate, QC-fail rate, and at least one subgroup (age or comorbidity). Put that table in the comparison paper (section 6).

**Q8.1** Why would a *higher* human-review rate on Hospital_B be a feature, not a bug?

**Q8.2** What claim are you **not** allowed to make (“agents beat XGBoost on AUROC”)? What claim can you make instead?

**Q8.3** Obermeyer 2019: how could missing labs proxy **access** rather than illness in your synthetic hospitals?

---

## Segment 9 — Paper, slides, video, enterprise memo

**Already here:** comparison-paper outline in `docs/paper/Comparison of Sepsis_SAGE_vs_CardioGuard_Paper.md` and `docs/presentation/SLIDE_OUTLINE.md`.

**You create:** the filled comparison paper, `docs/presentation/CDSS_Research_Presentation.pptx`, `CDSS_Presentation.mp4` (8–10 min), one-page `docs/enterprise_vs_opensource_memo.md`.

Do **not** submit separate Sepsis-SAGE and CardioGuard papers. Those filenames are retired redirects.

**Q9.1** Gap sentence: what do Collaço / Kolbinger / Liu *not* show that your two-track verify → escalate → record comparison shows?

**Q9.2** Name three enterprise platforms and one open-source counterpart. Which axis (cost, BAA, lock-in, FHIR) matters most for a hospital that will not deploy *this* prototype?
