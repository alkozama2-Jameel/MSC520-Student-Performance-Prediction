"""Evaluation metrics, bootstrap confidence intervals and timing utilities."""
from __future__ import annotations

import time

import numpy as np
from sklearn.metrics import (accuracy_score, average_precision_score, balanced_accuracy_score,
                             confusion_matrix, f1_score, precision_score, recall_score,
                             roc_auc_score)


def classification_metrics(y_true, y_pred, y_score) -> dict:
    """All test metrics. Positive class = 1 = Fail (student at risk)."""
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    has_both = len(np.unique(y_true)) == 2
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision_fail": precision_score(y_true, y_pred, pos_label=1, zero_division=0),
        "recall_fail": recall_score(y_true, y_pred, pos_label=1, zero_division=0),
        "f1_fail": f1_score(y_true, y_pred, pos_label=1, zero_division=0),
        "f1_pass": f1_score(y_true, y_pred, pos_label=0, zero_division=0),
        "f1_macro": f1_score(y_true, y_pred, average="macro", zero_division=0),
        "f1_weighted": f1_score(y_true, y_pred, average="weighted", zero_division=0),
        "balanced_accuracy": balanced_accuracy_score(y_true, y_pred),
        "specificity": tn / (tn + fp) if (tn + fp) else float("nan"),
        "roc_auc": roc_auc_score(y_true, y_score) if has_both else float("nan"),
        "pr_auc": average_precision_score(y_true, y_score) if has_both else float("nan"),
        "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp),
    }


BOOTSTRAP_METRICS = ("f1_fail", "recall_fail", "precision_fail", "balanced_accuracy",
                     "f1_macro", "accuracy", "roc_auc", "pr_auc")


def _bootstrap_indices(n: int, n_resamples: int, seed: int):
    rng = np.random.default_rng(seed)
    return rng.integers(0, n, size=(n_resamples, n))


def bootstrap_ci(y_true, y_pred, y_score, n_resamples=2000, level=0.95, seed=0) -> dict:
    """Percentile bootstrap CIs over test-set resamples (Efron & Tibshirani, 1993)."""
    y_true, y_pred, y_score = map(np.asarray, (y_true, y_pred, y_score))
    samples = {m: [] for m in BOOTSTRAP_METRICS}
    for idx in _bootstrap_indices(len(y_true), n_resamples, seed):
        if len(np.unique(y_true[idx])) < 2:
            continue
        m = classification_metrics(y_true[idx], y_pred[idx], y_score[idx])
        for k in BOOTSTRAP_METRICS:
            samples[k].append(m[k])
    alpha = (1 - level) / 2
    return {k: (float(np.quantile(v, alpha)), float(np.quantile(v, 1 - alpha))) for k, v in samples.items()}


def paired_bootstrap_difference(y_true, pred_a, score_a, pred_b, score_b,
                                metrics=("f1_fail", "balanced_accuracy", "roc_auc", "pr_auc"),
                                n_resamples=2000, level=0.95, seed=0) -> dict:
    """CI for metric(A) - metric(B) using the same resampled students for both models."""
    y_true, pred_a, score_a, pred_b, score_b = map(np.asarray, (y_true, pred_a, score_a, pred_b, score_b))
    diffs = {m: [] for m in metrics}
    for idx in _bootstrap_indices(len(y_true), n_resamples, seed):
        if len(np.unique(y_true[idx])) < 2:
            continue
        ma = classification_metrics(y_true[idx], pred_a[idx], score_a[idx])
        mb = classification_metrics(y_true[idx], pred_b[idx], score_b[idx])
        for m in metrics:
            diffs[m].append(ma[m] - mb[m])
    alpha = (1 - level) / 2
    out = {}
    for m, v in diffs.items():
        v = np.asarray(v)
        out[m] = {"mean_diff": float(v.mean()), "ci_low": float(np.quantile(v, alpha)),
                  "ci_high": float(np.quantile(v, 1 - alpha)),
                  "share_a_better": float((v > 0).mean())}
    return out


def time_inference(model, X, repeats: int = 20) -> float:
    """Median wall-clock seconds to score X (predict_proba) over `repeats` runs."""
    times = []
    for _ in range(repeats):
        start = time.perf_counter()
        model.predict_proba(X)
        times.append(time.perf_counter() - start)
    return float(np.median(times))
