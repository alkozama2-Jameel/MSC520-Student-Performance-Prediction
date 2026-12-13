"""Sensitivity analysis: Scenario A without `absences`.

`absences` comes from the school report for the same school year as G3, so at a
true start-of-year prediction time it would not yet be known (temporal leakage
risk). This script re-runs Scenario A with the identical protocol but without
`absences`, for both datasets, and writes outputs tagged `A_early_no_absences`.

Usage: python -m src.sensitivity_absences
"""
from __future__ import annotations

import json

import numpy as np

from . import main as M
from .config import load_config
from .data_loader import add_target, load_raw

SCENARIO = "A_early_no_absences"


def run():
    cfg = load_config()
    cfg["scenarios"][SCENARIO] = {
        "description": "Early prediction without grades and without absences",
        "drop_columns": ["G1", "G2", "G3", "absences"],
    }
    M.SCENARIO_NAMES[SCENARIO] = "Scenario A without absences"
    M.setup_logging("sensitivity_absences")
    np.random.seed(cfg["random_seed"])
    for d in (M.METRICS, M.FIGURES):
        d.mkdir(parents=True, exist_ok=True)
    summary = {}
    for ds in ("por", "mat"):
        df = add_target(load_raw(ds, cfg), cfg["target"]["pass_threshold"])
        table = M.run_scenario(df, ds, SCENARIO, cfg)
        summary[ds] = table.set_index("model")[["f1_fail", "recall_fail", "precision_fail",
                                                "roc_auc", "pr_auc"]].round(4).to_dict(orient="index")
    (M.METRICS / f"sensitivity_{SCENARIO}_summary.json").write_text(json.dumps(summary, indent=2))


if __name__ == "__main__":
    run()
