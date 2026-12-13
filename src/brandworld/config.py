"""Paths and model settings. Loads .env with python-dotenv."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(os.environ.get("BRANDWORLD_HOME", Path(__file__).resolve().parents[2]))
KNOWLEDGE_DIR = ROOT / "knowledge"
SKILLS_DIR = ROOT / "skills"
DATA_DIR = ROOT / "data"
TREND_NOTES_DIR = DATA_DIR / "trend_notes"
PANEL_CSV = DATA_DIR / "audience_panel.csv"
EVAL_DIR = ROOT / "eval"
DEFAULT_CHECKPOINT_DB = ROOT / ".brandworld" / "checkpoints.sqlite"

AGENT_MODEL = "claude-sonnet-5-5"
JUDGE_MODEL = "claude-haiku-5-5"

load_dotenv(ROOT / ".env")


def use_live_model() -> bool:
    """True only when an API key is set and offline mode is not forced."""
    if os.environ.get("BRANDWORLD_MODEL", "").strip().lower() == "stub":
        return False
    return bool(os.environ.get("ANTHROPIC_API_KEY", "").strip())
