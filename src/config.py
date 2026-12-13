"""Configuration loading and project paths."""
from __future__ import annotations

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = PROJECT_ROOT / "config" / "experiment_config.json"


def load_config(path: Path | str = DEFAULT_CONFIG) -> dict:
    """Read the JSON experiment configuration (the single source of truth)."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)
