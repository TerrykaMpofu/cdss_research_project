"""
Configuration and filesystem helpers.

All tunables live in config/config.yaml so Colab users and local VS Code
users can change thresholds without editing Python. Environment variables
(.env) override LLM secrets only — never clinical policy.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict

import yaml

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None


def project_root() -> Path:
    """Return the repository root (parent of src/), even when cwd is notebooks/."""
    here = Path(__file__).resolve()
    return here.parents[2]


def load_config(path: str | Path | None = None) -> Dict[str, Any]:
    """Load YAML config and apply LLM_* environment overrides."""
    root = project_root()
    cfg_path = Path(path) if path else root / "config" / "config.yaml"

    if not cfg_path.is_file():
        cfg_path = root / "config.yaml"

    if cfg_path.is_file():
        with cfg_path.open("r", encoding="utf-8") as handle:
            cfg = yaml.safe_load(handle) or {}
    else:
        cfg = {}

    env_file = root / ".env"

    if load_dotenv and env_file.is_file():
        load_dotenv(env_file)

    # LLM keys are Week 7+. Week 6 does not call a model; overrides are harmless.
    llm = cfg.setdefault("llm", {})

    if os.getenv("LLM_PROVIDER"):
        llm["provider"] = os.getenv("LLM_PROVIDER")

    if os.getenv("OPENAI_MODEL"):
        llm["openai_model"] = os.getenv("OPENAI_MODEL")

    if os.getenv("OLLAMA_MODEL"):
        llm["ollama_model"] = os.getenv("OLLAMA_MODEL")

    if os.getenv("OLLAMA_BASE_URL"):
        llm["ollama_base_url"] = os.getenv("OLLAMA_BASE_URL")

    if os.getenv("HF_MODEL"):
        llm["hf_model"] = os.getenv("HF_MODEL")

    return cfg


def ensure_dirs(cfg: Dict[str, Any]) -> None:
    """Create data/artifact folders referenced by the config."""
    root = project_root()
    paths = cfg.get("paths", {})

    for key in (
        "data_dir",
        "raw_dir",
        "processed_dir",
        "mimic_dir",
        "mimic_demo_dir",
        "models_dir",
        "logs_dir",
    ):
        rel = paths.get(key)

        if rel:
            (root / rel).mkdir(
                parents=True,
                exist_ok=True,
            )


def resolve_path(cfg: Dict[str, Any], key: str) -> Path:
<<<<<<< HEAD
    """Resolve a paths.<key> value against the project root.

    Why not Path.cwd()? Running from notebooks/ would write SQLite next to
    the .ipynb instead of artifacts/. Always join to project_root().
    """
    rel = cfg.get("paths", {}).get(key, key)
=======
    """Resolve a paths.<key> value against the project root."""
    rel = cfg.get("paths", {}).get(
        key,
        key,
    )

>>>>>>> origin/main
    p = Path(rel)

    return (
        p
        if p.is_absolute()
        else project_root() / p
    )