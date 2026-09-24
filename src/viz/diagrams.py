"""
Architecture and sequence diagrams for Sepsis-SAGE and CardioGuard.

Each figure uses the same seven-stage color key:
  Environment → Data intake → Preprocessing → Training → Validation → Testing → Evaluation
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Sequence

from matplotlib.patches import FancyBboxPatch, Rectangle

from src.viz.colors import (
    AGENT,
    CARDIO,
    HITL,
    INK,
    SEPSIS,
    SHARED,
    STAGES,
    WHITE,
)
from src.viz.draw import (
    arrow,
    banner,
    chevron_row,
    diamond,
    footer_legend,
    header_box,
    new_figure,
    save,
    simple_box,
)
from src.viz.visual_pipeline import generate_visual_pipelines


def _stage_columns(ax, columns: Sequence[dict], y_top: float = 86.5, col_h: float = 72.0) -> None:
    """Draw seven equal stage columns. Each item is {key, boxes: [(title, lines), ...]}."""
    n = 7
    x0, total_w = 1.8, 96.4
    gap = 0.55
    cw = (total_w - gap * (n - 1)) / n
    for i, col in enumerate(columns):
        x = x0 + i * (cw + gap)
        color = STAGES[col["key"]]
        ax.add_patch(
            FancyBboxPatch(
                (x, y_top - col_h),
                cw,
                col_h,
                boxstyle="round,pad=0.05,rounding_size=0.4",
                linewidth=0,
                facecolor=color,
                alpha=0.07,
                zorder=1,
            )
        )
        boxes = col["boxes"]
        inner_gap = 0.55
        usable = col_h - 1.0
        bh = (usable - inner_gap * (len(boxes) - 1)) / len(boxes)
        for j, (title, lines) in enumerate(boxes):
            by = y_top - 0.5 - (j + 1) * bh - j * inner_gap
            header_box(
                ax,
                x + 0.28,
                by,
                cw - 0.55,
                bh,
                title,
                lines,
                header_color=color,
                body_color=WHITE,
                edge_color=color,
                title_size=7.3,
                body_size=6.35,
                wrap=26,
            )
        if i < n - 1:
            arrow(
                ax,
                x + cw + 0.02,
                y_top - col_h / 2,
                x + cw + gap - 0.05,
                y_top - col_h / 2,
                color,
                lw=1.5,
            )


def figure_overview(out: Path) -> Path:
    fig, ax = new_figure(18.5, 11.2, SHARED["page"])
    banner(
        ax,
        {
            "name": "CDSS Agentic AI — two tracks, one lifecycle",
            "subtitle": "Shared stage colors  ·  Sepsis-SAGE (acute) vs CardioGuard (chronic)",
            "header": SHARED["header"],
        },
    )
    chevron_row(ax, y=87.6, h=4.4)

    ax.add_patch(Rectangle((2.0, 48.5), 47.0, 36.5, facecolor=SEPSIS["panel"], edgecolor=SEPSIS["accent"], linewidth=1.4, zorder=1))
    ax.add_patch(Rectangle((2.0, 80.5), 47.0, 4.5, facecolor=SEPSIS["header"], zorder=3))
    ax.text(25.5, 82.75, "Sepsis-SAGE  ·  acute ICU", ha="center", va="center", color=WHITE, fontsize=13, fontweight="bold", zorder=4)

    ax.add_patch(Rectangle((51.0, 48.5), 47.0, 36.5, facecolor=CARDIO["panel"], edgecolor=CARDIO["accent"], linewidth=1.4, zorder=1))
    ax.add_patch(Rectangle((51.0, 80.5), 47.0, 4.5, facecolor=CARDIO["header"], zorder=3))
    ax.text(74.5, 82.75, "CardioGuard  ·  chronic outpatient", ha="center", va="center", color=WHITE, fontsize=13, fontweight="bold", zorder=4)

    sepsis_pts = [
        (4.0, 76.5, "Population: adult ICU-style encounters (synthetic + MIMIC-IV demo)"),
        (4.0, 72.5, "Measure: near-term sepsis / deterioration (Sepsis-3, qSOFA)"),
        (4.0, 68.5, "Codes: ICD-10 A41.x, R65.20/21  ·  vent / central line  ·  vasopressors"),
        (4.0, 64.5, "Models: LR, RF, XGBoost, MLP + 6-hour vital time series"),
        (4.0, 60.5, "Comparator: qSOFA ≥ 2 bedside rule"),
        (4.0, 56.5, "Escalate if P ≥ 0.35, ambiguous 0.20–0.35, or incomplete/stale data"),
        (4.0, 52.5, "Output: human-review queue + SHAP audit log"),
    ]
    cardio_pts = [
        (53.0, 76.5, "Population: outpatient adults with HTN / diabetes risk (synthetic)"),
        (53.0, 72.5, "Measure: 10-year ASCVD-style risk + medication-safety flags"),
        (53.0, 68.5, "Codes: I10, E11.x, I25.x  ·  CPT 80061 / 83036  ·  statin / ACEI / metformin"),
        (53.0, 64.5, "Models: LR, RF, XGBoost  ·  PCE equations as clinical reference"),
        (53.0, 60.5, "Comparator: Goff 2014 Pooled Cohort Equations (7.5% band)"),
        (53.0, 56.5, "Escalate if risk ≥ 7.5%, major drug interaction, or stale visit > 365d"),
        (53.0, 52.5, "Output: statin-discussion support + interaction flags"),
    ]
    for x, y, t in sepsis_pts + cardio_pts:
        ax.text(x, y, "▸  " + t, fontsize=7.4, va="center", color=INK, zorder=4)

    ax.add_patch(Rectangle((2.0, 14.5), 96.0, 31.5, facecolor=WHITE, edgecolor=SHARED["panel_edge"], linewidth=1.2, zorder=1))
    ax.text(50, 43.2, "Shared sequence (both projects)", ha="center", fontsize=11, fontweight="bold", color=SHARED["header"], zorder=4)
    shared_steps = [
        ("Environment", STAGES["environment"], "Python 3.9+\nvenv or Colab\nconfig.yaml\noptional .env"),
        ("Data intake", STAGES["data"], "UCI calibrate\nSynthetic A/B/C\nMIMIC-IV demo\ncanonical CSV"),
        ("Preprocess", STAGES["preprocess"], "Verify FIRST\nthen impute\nqSOFA / PCE\nlog missingness"),
        ("Train", STAGES["train"], "75/25 split\nLR · RF · XGB\nMLP · optional LSTM\n.joblib bundle"),
        ("Validate", STAGES["validate"], "Hold-out AUROC\nclinical comparator\nsubgroup slices\nSHAP background"),
        ("Test", STAGES["test"], "pytest × 9\nmock LLM\nincomplete → HITL\naudit JSONL"),
        ("Evaluate", STAGES["evaluate"], "Model metrics\nagent routing\nGradio override\nablation.json"),
    ]
    for i, (title, color, body) in enumerate(shared_steps):
        x = 3.4 + i * 13.5
        header_box(ax, x, 17.0, 12.6, 23.5, f"{i+1}. {title}", body.split("\n"), color, WHITE, color, 7.4, 6.6, 20)
        if i < 6:
            arrow(ax, x + 12.6, 28.7, x + 13.5 - 0.15, 28.7, SHARED["arrow"], lw=1.3)

    footer_legend(ax, y=1.2)
    path = out / "00_dual_project_overview.png"
    save(fig, path)
    return path


def figure_environment(out: Path) -> Path:
    fig, ax = new_figure(17.5, 11.0, SHARED["page"])
    banner(
        ax,
        {
            "name": "Environment setup — VS Code and Google Colab",
            "subtitle": "Same package, same config.yaml  ·  LLM key is optional (mock default)",
            "header": STAGES["environment"],
        },
    )
    chevron_row(ax, y=87.8, h=4.2)

    ax.add_patch(Rectangle((2.0, 48.0), 47.5, 37.5, facecolor="#EAF0F7", edgecolor=STAGES["environment"], linewidth=1.3, zorder=1))
    ax.text(25.75, 82.6, "Lane A  ·  VS Code / local venv", ha="center", fontsize=12, fontweight="bold", color=STAGES["environment"], zorder=4)
    vscode = [
        (4.0, 73.5, 20.5, 7.2, "A1. Check Python", "python3 --version\nNeed 3.9+ (not 3.7)\npython3.9 -m venv .venv"),
        (25.8, 73.5, 21.2, 7.2, "A2. Activate + install", "source .venv/bin/activate\npip install -r requirements.txt\noptional: requirements-optional.txt"),
        (4.0, 63.5, 20.5, 7.2, "A3. Config, not secrets", "Copy .env.example → .env\nEdit config/config.yaml\nPolicy lives in YAML"),
        (25.8, 63.5, 21.2, 7.2, "A4. Smoke CLI", "python -m src.main --mode download\nthen train → infer → evaluate"),
        (4.0, 53.5, 43.0, 7.5, "A5. If XGBoost aborts on macOS (exit 134)", "Code probes libxgboost in a subprocess and falls back to sklearn GradientBoosting. Or set CDSS_SKIP_XGBOOST=1."),
    ]
    for x, y, w, h, t, b in vscode:
        header_box(ax, x, y, w, h, t, b.split("\n"), STAGES["environment"], WHITE, STAGES["environment"], 7.2, 6.2, 32)
    arrow(ax, 24.5, 77.1, 25.8, 77.1, STAGES["environment"])
    arrow(ax, 14.25, 73.5, 14.25, 70.7, STAGES["environment"])
    arrow(ax, 36.4, 73.5, 36.4, 70.7, STAGES["environment"])
    arrow(ax, 25.5, 63.5, 25.5, 61.0, STAGES["environment"])

    ax.add_patch(Rectangle((50.5, 48.0), 47.5, 37.5, facecolor="#F4FBFA", edgecolor=STAGES["data"], linewidth=1.3, zorder=1))
    ax.text(74.25, 82.6, "Lane B  ·  Google Colab", ha="center", fontsize=12, fontweight="bold", color=STAGES["data"], zorder=4)
    colab = [
        (52.5, 73.5, 20.5, 7.2, "B1. Open setup notebook", "notebooks/00_colab_setup.ipynb\nDetects google.colab\nClones repo if src/ missing"),
        (74.3, 73.5, 21.2, 7.2, "B2. Install in the runtime", "First cell pip-installs the stack\nensure_repo_on_path()\nWorks if cwd is notebooks/"),
        (52.5, 63.5, 20.5, 7.2, "B3. Walk notebooks 01–04", "01 data  →  02 train\n03 agents  →  04 eval/dashboard\nSame src.* imports as CLI"),
        (74.3, 63.5, 21.2, 7.2, "B4. Optional live LLM", "os.environ['OPENAI_API_KEY']\nLLM_PROVIDER=openai\nMissing key → mock, no crash"),
        (52.5, 53.5, 43.0, 7.5, "B5. Offline-safe data path", "If PhysioNet is blocked, synthetic multi-hospital EHR is still generated. UCI loaders have statistical fallbacks."),
    ]
    for x, y, w, h, t, b in colab:
        header_box(ax, x, y, w, h, t, b.split("\n"), STAGES["data"], WHITE, STAGES["data"], 7.2, 6.2, 32)

    header_box(
        ax,
        2.0,
        16.5,
        96.0,
        28.5,
        "Both lanes converge here — ready for data intake",
        [
            "Load config/config.yaml  ·  create datasets/ and artifacts/ folders  ·  LLM provider = mock | openai | ollama | huggingface",
            "Entry points: scripts/download_datasets.py   ·   python -m src.main --mode …   ·   notebooks/01_data_exploration.ipynb",
            "Do not hard-code sepsis 0.35 / ASCVD 7.5% in Python — those thresholds are agent policy in YAML.",
        ],
        STAGES["environment"],
        WHITE,
        STAGES["environment"],
        9.0,
        7.4,
        110,
    )
    tools = [
        (5.0, "config.yaml", STAGES["preprocess"]),
        (24.0, ".env (optional)", STAGES["train"]),
        (43.0, "src/ package", STAGES["validate"]),
        (62.0, "pytest pythonpath", STAGES["test"]),
        (81.0, "artifacts/ logs", STAGES["evaluate"]),
    ]
    for x, label, c in tools:
        simple_box(ax, x, 18.0, 16.5, 4.6, label, c, c, 7.5, WHITE, "bold", 20)

    footer_legend(ax, y=1.2)
    path = out / "01_environment_setup.png"
    save(fig, path)
    return path


def _sepsis_columns() -> List[dict]:
    return [
        {
            "key": "environment",
            "boxes": [
                ("Runtime", ["Python 3.9+ venv or Colab", "pip install -r requirements.txt"]),
                ("Policy file", ["config.yaml: sepsis_high_risk 0.35", "ambiguous band 0.20–0.35", "labs ≤ 24h, vitals ≤ 4h"]),
                ("LLM", ["mock default (no key)", "optional OpenAI / Ollama"]),
            ],
        },
        {
            "key": "data",
            "boxes": [
                ("Synthetic ICU", ["Hospitals A/B (acuity shift)", "24h hourly vitals", "intentional missingness"]),
                ("MIMIC-IV demo", ["PhysioNet, ~100 ICU pts", "No credentialing", "Mapped to canonical schema"]),
                ("Codes", ["ICD-10 A41.x, R65.20/21", "PCS vent / airway / line", "RxNorm: NE, vanco"]),
            ],
        },
        {
            "key": "preprocess",
            "boxes": [
                ("Verify FIRST", ["Required: HR, RR, temp, SBP", "Labs: WBC, lactate, Cr, Plt", "Completeness ≥ 75%"]),
                ("Then impute", ["Logged median defaults", "Never hide missingness", "Identity/provenance check"]),
                ("Clinical scores", ["qSOFA (RR, SBP, mentation)", "SOFA-lite (SpO2, Plt, MAP, Cr)"]),
            ],
        },
        {
            "key": "train",
            "boxes": [
                ("Features", ["HR, RR, temp, SBP, MAP", "WBC, lactate, Cr, Plt", "age, comorbidity_count"]),
                ("Algorithms", ["LR, RF, XGBoost, MLP", "Windowed RF (6h)", "Optional PyTorch LSTM"]),
                ("Split", ["Stratified 75 / 25", "seed = 42", "Primary: xgboost"]),
            ],
        },
        {
            "key": "validate",
            "boxes": [
                ("Hold-out", ["AUROC, AUPRC, Brier", "Sens / spec at 0.5"]),
                ("Comparator", ["qSOFA ≥ 2 on same test ids", "Not a second learned model"]),
                ("Subgroups", ["Hospital A vs B", "Age band, comorbidity", "SHAP background n≤80"]),
            ],
        },
        {
            "key": "test",
            "boxes": [
                ("pytest", ["Offline, mock LLM", "Sequential orchestrator", "CDSS_SKIP_XGBOOST=1"]),
                ("Trust-check", ["Null lactate + stale labs", "MUST route human_review", "Impute-first would fail"]),
                ("Safety", ["auto_acted is always False", "Audit event=cds_decision"]),
            ],
        },
        {
            "key": "evaluate",
            "boxes": [
                ("Layer A — model", ["model_metrics.json", "vs qSOFA rule"]),
                ("Layer B — agents", ["human_review_rate", "verification_fail_rate", "pipeline_error_rate"]),
                ("HITL", ["Gradio override", "decision_audit.jsonl", "human_review_queue.jsonl"]),
            ],
        },
    ]


def _cardio_columns() -> List[dict]:
    return [
        {
            "key": "environment",
            "boxes": [
                ("Runtime", ["Same venv / Colab as SAGE", "No second install"]),
                ("Policy file", ["cardio_high_risk 0.075", "intermediate 0.050", "visit ≤ 365 days"]),
                ("LLM", ["Same backends", "Prompts forbid invented labs"]),
            ],
        },
        {
            "key": "data",
            "boxes": [
                ("Synthetic clinic", ["Hospital C outpatient mix", "UCI heart + diabetes stats", "No PHI"]),
                ("Risk factors", ["age, sex, race grouping", "TC, HDL, SBP, A1c", "diabetes, smoker, BP Rx"]),
                ("Codes", ["I10, E11.x, I25.x", "CPT 80061, 83036", "statin, ACEI, metformin"]),
            ],
        },
        {
            "key": "preprocess",
            "boxes": [
                ("Verify FIRST", ["Required: total_chol, HDL", "Stale visit > 365d fails", "Missing lipid panel flagged"]),
                ("Then impute", ["Logged defaults for scoring", "Keep original missingness"]),
                ("Clinical score", ["PCE 10-year risk (Goff 2014)", "Caveat if race not B/W"]),
            ],
        },
        {
            "key": "train",
            "boxes": [
                ("Features", ["age, sex_male, race_aa", "TC, HDL, SBP, A1c", "bp_treated, DM, smoker"]),
                ("Algorithms", ["LR, RF, XGBoost", "Primary: random_forest"]),
                ("Reference", ["PCE is NOT the learned label", "Used as comparator / tool"]),
            ],
        },
        {
            "key": "validate",
            "boxes": [
                ("Hold-out", ["AUROC / AUPRC / Brier", "Expect modest AUROC on small N"]),
                ("Comparator", ["PCE vs ML |disagreement|", "Bands: 5%, 7.5%, 20%"]),
                ("Subgroups", ["DM+HTN vs HTN alone", "Polypharmacy count", "Hospital C vs A/B"]),
            ],
        },
        {
            "key": "test",
            "boxes": [
                ("pytest", ["PCE vignette in (0.05, 0.8)", "lisinopril+losartan = major"]),
                ("Routing", ["Major interaction → HITL", "Stale visit → HITL"]),
                ("Safety", ["auto_order is False", "Codes I10 / A41.9 present"]),
            ],
        },
        {
            "key": "evaluate",
            "boxes": [
                ("Layer A — model", ["ML vs PCE calibration talk", "Not a new risk equation"]),
                ("Layer B — agents", ["Interaction catch rate", "Stale-visit catch rate"]),
                ("HITL", ["Statin-discussion support", "Override logged to JSONL"]),
            ],
        },
    ]


def figure_project_sequence(out: Path, project: dict, columns: List[dict], filename: str, sequence_caption: str) -> Path:
    fig, ax = new_figure(20.0, 12.4, project["page"])
    banner(ax, project)
    chevron_row(ax, y=88.0, h=4.5)
    ax.text(50, 86.6, sequence_caption, ha="center", fontsize=8.0, color=project["muted"], style="italic")
    _stage_columns(ax, columns, y_top=85.4, col_h=71.5)
    footer_legend(ax, y=1.15)
    path = out / filename
    save(fig, path)
    return path


def figure_data_intake(out: Path) -> Path:
    fig, ax = new_figure(18.0, 11.4, SHARED["page"])
    banner(
        ax,
        {
            "name": "Data intake — three sources, one canonical schema",
            "subtitle": "Synthetic is always produced  ·  UCI calibrates  ·  MIMIC-IV demo is optional",
            "header": STAGES["data"],
        },
    )
    chevron_row(ax, y=87.7, h=4.2)

    sources = [
        (2.2, STAGES["data"], "UCI (calibrate, no PHI)", ["Heart Disease: age, SBP, chol", "Pima diabetes: glucose, BMI", "Hepatitis: missingness pattern", "Breast cancer: sklearn offline", "Fallback means if URL fails"]),
        (34.7, SEPSIS["accent"], "MIMIC-IV demo (ICU realism)", ["PhysioNet 2.2, ~100 patients", "No CITI / no DUA for demo", "patients, labs, chartevents", "ICD A41 / R652 → sepsis_flag", "Skip if download blocked"]),
        (67.2, CARDIO["accent"], "Synthetic multi-hospital", ["Hospital_A academic (4% miss)", "Hospital_B community (12%)", "Hospital_C clinic (outpatient)", "Stale labs / visits injected", "Label overlap so AUROC ≠ 1.0"]),
    ]
    for x, color, title, lines in sources:
        header_box(ax, x, 52.0, 30.5, 33.0, title, lines, color, WHITE, color, 9.0, 7.4, 34)
        arrow(ax, x + 15.25, 52.0, 50.0, 46.5, STAGES["preprocess"], lw=1.3)

    header_box(
        ax,
        22.0,
        33.0,
        56.0,
        12.5,
        "Canonical patient table  →  datasets/processed/patients_canonical.csv",
        [
            "Identity · demographics · vitals · labs · freshness · ICD/CPT/RxNorm · labels (sepsis_flag, ascvd_event)",
            "Second table: vitals_timeseries.csv (hourly HR/RR/temp/SBP/SpO2 for ICU track)",
        ],
        STAGES["preprocess"],
        WHITE,
        STAGES["preprocess"],
        8.5,
        7.0,
        90,
    )

    header_box(
        ax,
        2.2,
        14.8,
        46.5,
        16.0,
        "Sepsis-SAGE uses",
        ["Synthetic ICU + MIMIC demo rows with track=sepsis_sage", "Hourly series for windowed RF / LSTM", "qSOFA / SOFA-lite added here"],
        SEPSIS["header"],
        SEPSIS["panel"],
        SEPSIS["accent"],
        8.5,
        7.0,
        48,
    )
    header_box(
        ax,
        51.3,
        14.8,
        46.5,
        16.0,
        "CardioGuard uses",
        ["Mostly Hospital_C + UCI-calibrated lipids/A1c", "Medication lists for interaction agent", "PCE inputs: age, lipids, SBP, DM, smoking"],
        CARDIO["header"],
        CARDIO["panel"],
        CARDIO["accent"],
        8.5,
        7.0,
        48,
    )
    footer_legend(ax, y=1.2)
    path = out / "04_data_intake.png"
    save(fig, path)
    return path


def _agent_flow(ax, project: dict, extras: Sequence[str]) -> None:
    """Vertical 8-agent sequence with a decision diamond at escalation."""
    names = [
        ("1  Data Verification", STAGES["data"], "Raw completeness / staleness / provenance"),
        ("2  Preprocessing", STAGES["preprocess"], "Logged impute  ·  qSOFA or PCE inputs"),
        ("3  Risk Scoring", STAGES["train"], extras[0]),
        ("4  Diagnosis support", STAGES["validate"], extras[1]),
        ("5  Treatment + safety", AGENT, extras[2]),
        ("6  Validation / QC", STAGES["test"], "Range checks  ·  probability finite"),
    ]
    x, w, h, gap = 31.0, 38.0, 5.7, 0.85
    y = 84.2
    last_bottom = y
    for i, (title, color, sub) in enumerate(names):
        bottom = y - h
        header_box(ax, x, bottom, w, h, title, [sub], color, WHITE, color, 7.8, 6.5, 42)
        if i < len(names) - 1:
            arrow(ax, x + w / 2, bottom, x + w / 2, bottom - gap + 0.12, project["arrow"])
        last_bottom = bottom
        y = bottom - gap

    dia_cy = last_bottom - 6.2
    diamond(ax, x + w / 2, dia_cy, 20.0, 8.2, "7  Escalate?\npolicy YAML", "#FDEBD0", STAGES["validate"])
    arrow(ax, x + w / 2, last_bottom, x + w / 2, dia_cy + 4.1, project["arrow"])

    yes_x, no_x = x + w + 1.2, x - 23.2
    simple_box(
        ax,
        yes_x,
        dia_cy - 3.1,
        22.0,
        6.2,
        "YES  →  human_review queue\nincomplete · high-risk · interaction",
        AGENT,
        AGENT,
        6.6,
        WHITE,
        "bold",
        28,
    )
    simple_box(
        ax,
        no_x,
        dia_cy - 3.1,
        22.0,
        6.2,
        "NO  →  observe / routine\ninformational only",
        HITL,
        HITL,
        6.6,
        WHITE,
        "bold",
        28,
    )
    arrow(ax, x + w / 2 + 10.0, dia_cy, yes_x, dia_cy, AGENT)
    arrow(ax, x + w / 2 - 10.0, dia_cy, no_x + 22.0, dia_cy, HITL)

    header_box(
        ax,
        8.0,
        3.6,
        84.0,
        8.2,
        "8  Explanation & Audit  (always runs)",
        [
            extras[3],
            "Writes artifacts/logs/decision_audit.jsonl  ·  SHAP or coefficient fallback  ·  LLM restates JSON only",
        ],
        STAGES["evaluate"],
        WHITE,
        STAGES["evaluate"],
        8.0,
        6.7,
        100,
    )
    arrow(ax, x + w / 2, dia_cy - 4.1, x + w / 2, 11.8, STAGES["evaluate"])


def figure_agents_sepsis(out: Path) -> Path:
    fig, ax = new_figure(16.5, 13.4, SEPSIS["page"])
    banner(ax, SEPSIS)
    chevron_row(ax, y=88.2, h=3.6)
    ax.text(
        50,
        86.6,
        "Agent sequence (LangGraph / sequential / crew)  ·  verification before imputation",
        ha="center",
        fontsize=8,
        color=SEPSIS["muted"],
        style="italic",
    )
    _agent_flow(
        ax,
        SEPSIS,
        extras=[
            "Tool: XGBoost (or GBM) P(sepsis)",
            "High / possible / low  ·  Sepsis-3 language",
            "Cultures, bundle review, lactate  ·  no orders",
            "Plain-language SHAP drivers for vitals/labs",
        ],
    )
    path = out / "05_sepsis_sage_agents.png"
    save(fig, path)
    return path


def figure_agents_cardio(out: Path) -> Path:
    fig, ax = new_figure(16.5, 13.4, CARDIO["page"])
    banner(ax, CARDIO)
    chevron_row(ax, y=88.2, h=3.6)
    ax.text(
        50,
        86.6,
        "Same eight roles  ·  PCE + drug-interaction tools unique to this track",
        ha="center",
        fontsize=8,
        color=CARDIO["muted"],
        style="italic",
    )
    _agent_flow(
        ax,
        CARDIO,
        extras=[
            "Tool: RF probability + PCE 10-year risk",
            "Low / borderline / intermediate / high band",
            "Statin discussion  ·  ACEI+ARB / bleed flags",
            "Explain ML vs PCE disagreement + SHAP",
        ],
    )
    path = out / "06_cardioguard_agents.png"
    save(fig, path)
    return path


def figure_train_eval(out: Path) -> Path:
    fig, ax = new_figure(18.5, 12.0, SHARED["page"])
    banner(
        ax,
        {
            "name": "Training → validation → testing → evaluation",
            "subtitle": "Hold-out is for the model  ·  pytest is for the agents  ·  evaluation reports both layers",
            "header": STAGES["train"],
        },
    )
    chevron_row(ax, y=87.6, h=4.2)

    header_box(
        ax,
        2.0,
        62.0,
        31.0,
        23.0,
        "4. Training  (src/models/train.py)",
        [
            "Fit BOTH tracks from patients_canonical.csv",
            "Sepsis: LR, RF, XGB, MLP + windowed RF",
            "Cardio: LR, RF, XGB  ·  PCE is reference only",
            "Writes <track>_primary.joblib + _metrics.json",
        ],
        STAGES["train"],
        WHITE,
        STAGES["train"],
        8.5,
        7.0,
        42,
    )
    header_box(
        ax,
        34.5,
        62.0,
        31.0,
        23.0,
        "5. Validation  (hold-out 25%)",
        [
            "Stratified split, seed 42, median impute",
            "Sepsis comparator: qSOFA ≥ 2 on same ids",
            "Cardio comparator: PCE 10-year risk",
            "Subgroup: hospital, age, comorbidity / DM",
        ],
        STAGES["validate"],
        WHITE,
        STAGES["validate"],
        8.5,
        7.0,
        42,
    )
    header_box(
        ax,
        67.0,
        62.0,
        31.0,
        23.0,
        "6. Testing  (pytest, offline)",
        [
            "9 tests, mock LLM, sequential graph",
            "Trust-check: missing labs → human_review",
            "PCE range, dual-blockade interaction",
            "Audit JSONL + auto_acted is False",
        ],
        STAGES["test"],
        WHITE,
        STAGES["test"],
        8.5,
        7.0,
        42,
    )
    arrow(ax, 33.0, 73.5, 34.5, 73.5, STAGES["train"])
    arrow(ax, 65.5, 73.5, 67.0, 73.5, STAGES["validate"])

    header_box(
        ax,
        2.0,
        14.8,
        96.0,
        43.5,
        "7. Evaluation — two layers (src/eval/evaluate.py + Gradio)",
        [],
        STAGES["evaluate"],
        WHITE,
        STAGES["evaluate"],
        10.0,
        7.0,
        80,
    )
    header_box(
        ax,
        4.5,
        18.0,
        44.5,
        32.0,
        "Layer A  ·  model quality",
        [
            "AUROC · AUPRC · Brier · accuracy",
            "Sensitivity / specificity / PPV / NPV @ 0.5",
            "Sepsis: table vs qSOFA rule",
            "Cardio: discuss ML vs PCE, do not claim a new equation",
            "File: artifacts/logs/model_metrics.json",
            "Fairness: subgroup_table(hospital_id, …)",
        ],
        STAGES["evaluate"],
        "#EEF3F9",
        STAGES["evaluate"],
        8.5,
        7.2,
        48,
    )
    header_box(
        ax,
        51.0,
        18.0,
        44.5,
        32.0,
        "Layer B  ·  agentic behavior",
        [
            "human_review_rate  (should be > 0 by design)",
            "verification_fail_rate  ·  qc_fail_rate",
            "pipeline_error_rate  ·  model_available",
            "Files: agent_eval.csv  ·  ablation.json",
            "HITL: python -m src.main --mode dashboard",
            "Overrides append event=clinician_override",
        ],
        AGENT,
        "#FDECEC",
        AGENT,
        8.5,
        7.2,
        48,
    )

    footer_legend(ax, y=1.15)
    path = out / "07_train_validate_test_evaluate.png"
    save(fig, path)
    return path


def generate_all(out_dir: str | Path | None = None) -> Dict[str, Path]:
    """Render every architecture / sequence figure. Returns {name: path}."""
    from src.utils.config import project_root

    out = Path(out_dir) if out_dir else project_root() / "docs" / "figures"
    out.mkdir(parents=True, exist_ok=True)
    return {
        "overview": figure_overview(out),
        "environment": figure_environment(out),
        "sepsis_sequence": figure_project_sequence(
            out,
            SEPSIS,
            _sepsis_columns(),
            "02_sepsis_sage_sequence.png",
            "Read left → right. Each column is one lifecycle stage. Red accent = acute ICU track.",
        ),
        "cardio_sequence": figure_project_sequence(
            out,
            CARDIO,
            _cardio_columns(),
            "03_cardioguard_sequence.png",
            "Read left → right. Same stage colors as Sepsis-SAGE. Navy accent = chronic CV track.",
        ),
        "data": figure_data_intake(out),
        "sepsis_agents": figure_agents_sepsis(out),
        "cardio_agents": figure_agents_cardio(out),
        "train_eval": figure_train_eval(out),
        **generate_visual_pipelines(out),
    }
