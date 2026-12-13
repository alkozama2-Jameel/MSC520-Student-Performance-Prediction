"""Static figures for the report (matplotlib, Agg backend)."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.metrics import precision_recall_curve, roc_curve  # noqa: E402

TEXT = "#191919"
MUTED = "#666666"
GRID = "#e6e6e6"
MODEL_COLORS = {
    "Dummy (majority)": "#c4c4c4",
    "Dummy (stratified)": "#a3a3a3",
    "Rule baseline": "#7a7a7a",
    "Logistic Regression": "#00b894",
    "Random Forest": "#257de0",
    "Neural Network (MLP)": "#f47230",
}
PASS_COLOR, FAIL_COLOR = "#257de0", "#f47230"

plt.rcParams.update({
    "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9, "axes.edgecolor": MUTED,
    "axes.labelcolor": TEXT, "xtick.color": MUTED, "ytick.color": MUTED, "text.color": TEXT,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "legend.frameon": False, "figure.dpi": 150, "savefig.bbox": "tight",
})


def _save(fig, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)


def class_distribution(profiles: dict, path: Path):
    """Pass/Fail counts per subject."""
    fig, ax = plt.subplots(figsize=(5, 3))
    names = {"por": "Portuguese (n=649)", "mat": "Mathematics (n=395)"}
    labels = [names[k] for k in profiles]
    fails = [profiles[k]["fail_count"] for k in profiles]
    passes = [profiles[k]["n_rows"] - profiles[k]["fail_count"] for k in profiles]
    x = np.arange(len(labels))
    ax.bar(x - 0.18, passes, 0.34, color=PASS_COLOR, label="Pass (G3 ≥ 10)")
    ax.bar(x + 0.18, fails, 0.34, color=FAIL_COLOR, label="Fail (G3 < 10)")
    for xi, p, f in zip(x, passes, fails):
        ax.text(xi - 0.18, p, f"{p}", ha="center", va="bottom", fontsize=8)
        ax.text(xi + 0.18, f, f"{f} ({f / (p + f):.1%})", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x, labels)
    ax.set_ylabel("Number of students")
    ax.set_title("Target class distribution by subject")
    ax.legend(loc="upper right")
    _save(fig, path)


def g3_histogram(df: pd.DataFrame, threshold: int, title: str, path: Path):
    fig, ax = plt.subplots(figsize=(5, 3))
    counts = df["G3"].value_counts().reindex(range(0, 21), fill_value=0)
    colors = [FAIL_COLOR if g < threshold else PASS_COLOR for g in counts.index]
    ax.bar(counts.index, counts.values, color=colors, width=0.85)
    ax.axvline(threshold - 0.5, color=TEXT, lw=1, ls="--")
    ax.text(threshold - 0.4, counts.max() * 0.95, "pass mark = 10", fontsize=8)
    ax.set_xlabel("Final grade G3 (0-20 scale)")
    ax.set_ylabel("Number of students")
    ax.set_title(title)
    _save(fig, path)


def grade_scatter(df: pd.DataFrame, path: Path):
    """G2 vs G3, showing why period grades nearly determine the target."""
    fig, ax = plt.subplots(figsize=(4.2, 3.4))
    jitter = np.random.default_rng(0).uniform(-0.25, 0.25, size=(2, len(df)))
    colors = np.where(df["G3"] < 10, FAIL_COLOR, PASS_COLOR)
    ax.scatter(df["G2"] + jitter[0], df["G3"] + jitter[1], s=9, c=colors, alpha=0.6, linewidths=0)
    r = np.corrcoef(df["G2"], df["G3"])[0, 1]
    ax.set_xlabel("Second-period grade G2")
    ax.set_ylabel("Final grade G3")
    ax.set_title(f"G2 vs G3 (Pearson r = {r:.2f})")
    _save(fig, path)


def confusion_grid(cms: dict, title: str, path: Path):
    n = len(cms)
    fig, axes = plt.subplots(1, n, figsize=(2.3 * n, 2.4))
    for ax, (name, cm) in zip(np.atleast_1d(axes), cms.items()):
        ax.imshow(cm, cmap="Blues", vmin=0)
        for i in range(2):
            for j in range(2):
                ax.text(j, i, str(cm[i, j]), ha="center", va="center",
                        color="white" if cm[i, j] > cm.max() * 0.6 else TEXT, fontsize=10)
        ax.set_xticks([0, 1], ["Pass", "Fail"])
        ax.set_yticks([0, 1], ["Pass", "Fail"])
        ax.set_xlabel("Predicted")
        ax.set_ylabel("Actual")
        ax.set_title(name, fontsize=8)
        ax.grid(False)
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    _save(fig, path)


def roc_pr_curves(curves: dict, base_rate: float, title: str, path: Path):
    """curves: name -> (y_true, y_score)."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(8, 3.4))
    for name, (yt, ys) in curves.items():
        c = MODEL_COLORS.get(name, MUTED)
        fpr, tpr, _ = roc_curve(yt, ys)
        prec, rec, _ = precision_recall_curve(yt, ys)
        a1.plot(fpr, tpr, color=c, lw=2, label=name)
        a2.step(rec, prec, where="post", color=c, lw=2, label=name)
    a1.plot([0, 1], [0, 1], color=MUTED, lw=1, ls=":")
    a1.set_xlabel("False-positive rate")
    a1.set_ylabel("True-positive rate (recall, Fail)")
    a1.set_title("ROC curve")
    a2.axhline(base_rate, color=MUTED, lw=1, ls=":", label=f"Chance (prevalence {base_rate:.2f})")
    a2.set_xlabel("Recall (Fail)")
    a2.set_ylabel("Precision (Fail)")
    a2.set_title("Precision-recall curve")
    a2.legend(loc="lower left", fontsize=7)
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    _save(fig, path)


def metric_comparison(table: pd.DataFrame, metric: str, label: str, title: str, path: Path):
    """Horizontal bars with bootstrap 95% CI whiskers; table has model, metric, ci_low, ci_high."""
    t = table.reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(5.5, 0.42 * len(t) + 0.8))
    y = np.arange(len(t))[::-1]
    vals = t[metric].to_numpy()
    err = np.vstack([vals - t[f"{metric}_ci_low"].to_numpy(), t[f"{metric}_ci_high"].to_numpy() - vals])
    ax.barh(y, vals, color=[MODEL_COLORS.get(m, MUTED) for m in t["model"]], height=0.6)
    ax.errorbar(vals, y, xerr=err, fmt="none", ecolor=TEXT, elinewidth=1, capsize=3)
    for yi, v in zip(y, vals):
        ax.text(0.01, yi, f"{v:.3f}", va="center", ha="left", fontsize=8, color="white" if v > 0.12 else TEXT)
    ax.set_yticks(y, t["model"])
    ax.set_xlim(0, 1)
    ax.set_xlabel(f"{label} on held-out test set (whiskers: 95% bootstrap CI)")
    ax.set_title(title)
    ax.grid(axis="y", visible=False)
    _save(fig, path)


def scenario_comparison(df: pd.DataFrame, path: Path):
    """F1(Fail) per model for Scenario A vs B (grouped bars)."""
    models = list(dict.fromkeys(df["model"]))
    fig, ax = plt.subplots(figsize=(6.5, 3.2))
    x = np.arange(len(models))
    for k, (sc, col, lab) in enumerate([("A_early", "#9ec5f0", "Scenario A (early, no grades)"),
                                        ("B_later", "#257de0", "Scenario B (with G1, G2)")]):
        sub = df[df["scenario"] == sc].set_index("model").reindex(models)
        ax.bar(x + (k - 0.5) * 0.38, sub["f1_fail"], 0.36, color=col, label=lab)
    ax.set_xticks(x, [m.replace(" (", "\n(") for m in models], fontsize=7)
    ax.set_ylabel("F1 (Fail) on test set")
    ax.set_ylim(0, 1)
    ax.set_title("Early vs later-stage prediction (Portuguese)")
    ax.legend(loc="upper left")
    _save(fig, path)


def cv_boxplot(folds: pd.DataFrame, title: str, path: Path):
    """folds: columns model, fold, f1. Box per model of 5-fold CV F1 (Fail)."""
    models = list(dict.fromkeys(folds["model"]))
    data = [folds.loc[folds["model"] == m, "f1"].to_numpy() for m in models]
    fig, ax = plt.subplots(figsize=(6, 3))
    bp = ax.boxplot(data, patch_artist=True, widths=0.5, medianprops={"color": TEXT})
    for patch, m in zip(bp["boxes"], models):
        patch.set_facecolor(MODEL_COLORS.get(m, MUTED))
        patch.set_alpha(0.8)
    for i, d in enumerate(data, start=1):
        ax.scatter(np.full(len(d), i), d, s=10, color=TEXT, zorder=3)
    ax.set_xticks(range(1, len(models) + 1), [m.replace(" (", "\n(") for m in models], fontsize=7)
    ax.set_ylabel("F1 (Fail), validation folds")
    ax.set_title(title)
    _save(fig, path)


def repeated_split_plot(df: pd.DataFrame, metric: str, label: str, title: str, path: Path):
    models = list(dict.fromkeys(df["model"]))
    data = [df.loc[df["model"] == m, metric].to_numpy() for m in models]
    fig, ax = plt.subplots(figsize=(6, 3))
    bp = ax.boxplot(data, patch_artist=True, widths=0.5, medianprops={"color": TEXT})
    for patch, m in zip(bp["boxes"], models):
        patch.set_facecolor(MODEL_COLORS.get(m, MUTED))
        patch.set_alpha(0.8)
    rng = np.random.default_rng(0)
    for i, d in enumerate(data, start=1):
        ax.scatter(i + rng.uniform(-0.08, 0.08, len(d)), d, s=10, color=TEXT, zorder=3)
    ax.set_xticks(range(1, len(models) + 1), [m.replace(" (", "\n(") for m in models], fontsize=7)
    ax.set_ylabel(label)
    ax.set_title(title)
    _save(fig, path)


def importance_plot(tables: dict, top_k: int, title: str, path: Path):
    """tables: model name -> permutation table. Side-by-side top-k bars."""
    fig, axes = plt.subplots(1, len(tables), figsize=(4.2 * len(tables), 0.3 * top_k + 1.2))
    for ax, (name, t) in zip(np.atleast_1d(axes), tables.items()):
        t = t.head(top_k).iloc[::-1]
        ax.barh(t["feature"], t["importance_mean"], xerr=t["importance_std"],
                color=MODEL_COLORS.get(name, MUTED), error_kw={"elinewidth": 0.8, "ecolor": TEXT})
        ax.axvline(0, color=MUTED, lw=0.8)
        ax.set_xlabel("Mean drop in PR-AUC when permuted")
        ax.set_title(name)
        ax.grid(axis="y", visible=False)
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    _save(fig, path)


def time_plot(df: pd.DataFrame, path: Path):
    """Two panels (separate axes, no dual axis): tuning+training time and inference time."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(8, 2.8))
    colors = [MODEL_COLORS.get(m, MUTED) for m in df["model"]]
    a1.barh(df["model"], df["search_time_s"], color=colors)
    a1.set_xlabel("Hyperparameter search time (s, 4 CPU cores)")
    a2.barh(df["model"], df["inference_time_ms"], color=colors)
    a2.set_xlabel("Inference time for test set (ms)")
    a2.set_yticks([])
    for a in (a1, a2):
        a.grid(axis="y", visible=False)
    fig.suptitle("Computational cost (Portuguese, Scenario A)", fontsize=10)
    fig.tight_layout()
    _save(fig, path)
