"""Subgroup (slicing) analysis of error rates for fairness auditing."""
from __future__ import annotations

import numpy as np
import pandas as pd


def _wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval for a binomial proportion (robust for small n)."""
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return (float(centre - half), float(centre + half))


def subgroup_report(groups: pd.Series, y_true, y_pred) -> pd.DataFrame:
    """Per-group n, base rate, selection rate, recall (TPR) and false-positive rate."""
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    rows = []
    for g in sorted(groups.unique()):
        mask = (groups == g).to_numpy()
        yt, yp = y_true[mask], y_pred[mask]
        pos, neg = int((yt == 1).sum()), int((yt == 0).sum())
        tp, fp = int(((yt == 1) & (yp == 1)).sum()), int(((yt == 0) & (yp == 1)).sum())
        tpr_ci = _wilson(tp, pos)
        fpr_ci = _wilson(fp, neg)
        rows.append({
            "group": g, "n": int(mask.sum()), "n_fail": pos,
            "base_rate": pos / mask.sum(), "selection_rate": float(yp.mean()),
            "recall_tpr": tp / pos if pos else float("nan"),
            "recall_ci_low": tpr_ci[0], "recall_ci_high": tpr_ci[1],
            "fpr": fp / neg if neg else float("nan"),
            "fpr_ci_low": fpr_ci[0], "fpr_ci_high": fpr_ci[1],
        })
    return pd.DataFrame(rows)
