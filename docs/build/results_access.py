"""Helpers that read the executed-experiment outputs, so report and slides quote
exactly the numbers in results/ (no manual transcription)."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
MET = ROOT / "results" / "metrics"
FIG = ROOT / "results" / "figures"

RF, MLP, LR, RULE = "Random Forest", "Neural Network (MLP)", "Logistic Regression", "Rule baseline"
DM, DS = "Dummy (majority)", "Dummy (stratified)"
ORDER = [DM, DS, RULE, LR, RF, MLP]


def metrics(ds: str, sc: str) -> pd.DataFrame:
    return pd.read_csv(MET / f"test_metrics_{ds}_{sc}.csv").set_index("model").loc[ORDER]


def paired(ds: str, sc: str) -> dict:
    return json.loads((MET / f"paired_bootstrap_{ds}_{sc}.json").read_text())


def importance(ds: str, sc: str, model: str) -> pd.DataFrame:
    key = "random" if model == RF else "neural"
    return pd.read_csv(MET / f"permutation_importance_{ds}_{sc}_{key}.csv")


def agreement(ds: str, sc: str) -> float:
    return json.loads((MET / f"importance_agreement_{ds}_{sc}.json").read_text())["spearman_rho_rf_vs_mlp"]


def fairness(ds: str, sc: str) -> pd.DataFrame:
    return pd.read_csv(MET / f"fairness_{ds}_{sc}.csv")


def errors(ds: str, sc: str) -> pd.DataFrame:
    return pd.read_csv(MET / f"error_analysis_{ds}_{sc}.csv")


def repeated(ds: str = "por") -> pd.DataFrame:
    return pd.read_csv(MET / f"repeated_splits_{ds}.csv")


def profile() -> dict:
    return json.loads((MET / "data_profile.json").read_text())


def env() -> dict:
    return json.loads((ROOT / "results" / "experiment_logs" / "environment.json").read_text())


def f3(x: float) -> str:
    return f"{x:.3f}"


def ci(m: pd.DataFrame, model: str, metric: str) -> str:
    r = m.loc[model]
    return f"{r[metric]:.3f} [{r[metric + '_ci_low']:.3f}, {r[metric + '_ci_high']:.3f}]"


def diff(p: dict, a: str, b: str, metric: str) -> str:
    d = p[f"{a} minus {b}"][metric]
    return f"{d['mean_diff']:+.3f} [{d['ci_low']:+.3f}, {d['ci_high']:+.3f}]"


def excludes_zero(p: dict, a: str, b: str, metric: str) -> bool:
    d = p[f"{a} minus {b}"][metric]
    return d["ci_low"] > 0 or d["ci_high"] < 0
