# CardioGuard — paper outline

**Track:** chronic ASCVD-style risk + medication safety / PCE.
**Figures to cite:** `00`, `03`, `06`, `09`, `04`, `07`.

> Teaching prototype — not for clinical use. Fill every heading. Draft as you build (see STUDENT_BUILD_GUIDE.md).

## Title

<!-- One line. Name the population and the measure. -->

## Authors and repository

<!-- Names, roles (data / models / agents / HITL / writing), GitHub URL -->

## Abstract (150–200 words; rewrite after results)

<!-- Problem, method (verify → score → escalate → record), one Layer A number, one Layer B number, limitation. -->

## 1. Introduction and problem statement

<!-- Use / adapt the problem sentence in docs/hypotheses_and_research_goals.md -->

**Hypothesis IDs you will test:** H1, H2, H3 <!-- add H4–H6 if you claim them -->

## 2. Related work

### 2.1 Agentic AI in healthcare
<!-- Collaço 2026; Kolbinger 2026; Acharya 2025 -->

### 2.2 Evaluation of agents
<!-- Kehkashan 2026; Liu 2026 -->

### 2.3 Data infrastructure
<!-- Johnson 2023; Bennett 2023; synthetic EHR 2024 -->

### 2.4 Clinical measure
<!-- Singer 2016 OR Goff 2014 -->

### 2.5 Bias and regulation
<!-- Obermeyer 2019; FDA 2025; Cherecheș 2026 -->

**Gap sentence:** <!-- what your two-track demo shows that those papers do not -->

## 3. Methodology

### 3.1 Environment and tools
<!-- Figure 01. Python, Colab/VS Code, LangGraph vs sequential. -->

### 3.2 Data sources and cohort
<!-- Figure 04. N, hospitals, missingness, codes. -->

### 3.3 Preprocessing and verification
<!-- Verify before impute. YAML thresholds. -->

### 3.4 Baseline models and comparators
<!-- Figure 07. Feature lists from config. Alternatives considered. -->

### 3.5 Agent architecture
<!-- Figures 02/03 and 05/06. Tools each agent calls. NODE_ORDER. -->

### 3.6 LLM configuration
<!-- mock default; which live backend if any; why routing is not LLM-selected -->

### 3.7 Evaluation design
<!-- Layer A vs B; subgroups; HITL Approve/Modify/Deny; H1 ablation -->

### 3.8 Ethics / non-use
<!-- No PHI in synthetic path; MIMIC demo de-identified; not SaMD -->

## 4. Findings

<!-- Required: metrics vs comparator; subgroup; routing rates; one incomplete case; one SHAP/plain-language excerpt; cardio: one major interaction if this is CardioGuard. -->

Insert tables from `docs/results/metrics_tables.md`.

## 5. Discussion

- What agents added that the baseline script did not
- Acute vs chronic difference (H3)
- Cost/latency honesty (Liu 2026)
- Missingness as access (Obermeyer 2019)
- Feasibility / FDA lifecycle / validation gap

## 6. Conclusion and future work

<!-- 1 paragraph restating population, method, main number, not for clinical use. Then 3 specific future items. -->

## References

<!-- AMA or APA. ≥7 peer-reviewed. FDA draft is extra. -->
