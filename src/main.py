"""End-to-end experiment runner.

Usage (from the repository root):
    python -m src.main                 # full protocol (about 10-20 min on 4 CPU cores)
    python -m src.main --quick         # smoke test with tiny search budgets

All numbers in the report are read from the files this script writes under results/.
"""
from __future__ import annotations

import argparse
import json
import logging
import platform
import time
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import sklearn
from sklearn.base import clone
from sklearn.model_selection import RandomizedSearchCV, StratifiedKFold, cross_validate, train_test_split

from . import plots
from .baseline import dummy_pipeline, logistic_pipeline, rule_for_scenario
from .config import PROJECT_ROOT, load_config
from .data_loader import TARGET, add_target, data_profile, features_and_target, load_raw
from .evaluation import bootstrap_ci, classification_metrics, paired_bootstrap_difference, time_inference
from .explainability import permutation_table, rf_impurity_importance
from .fairness import subgroup_report
from .neural_network import neural_network_pipeline
from .overlap import overlap_summary
from .random_forest import random_forest_pipeline

RESULTS = PROJECT_ROOT / "results"
METRICS = RESULTS / "metrics"
FIGURES = RESULTS / "figures"
LOGS = RESULTS / "experiment_logs"
DATASET_NAMES = {"por": "Portuguese", "mat": "Mathematics"}
SCENARIO_NAMES = {"A_early": "Scenario A (early)", "B_later": "Scenario B (later-stage)"}
log = logging.getLogger("experiment")


def setup_logging(tag: str) -> None:
    LOGS.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.FileHandler(LOGS / f"run_{tag}_{stamp}.log", encoding="utf-8"),
                                  logging.StreamHandler()])


def environment_info() -> dict:
    import matplotlib
    import scipy
    return {
        "utc_time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": platform.python_version(), "platform": platform.platform(),
        "processor": platform.processor() or platform.machine(),
        "cpu_count": __import__("os").cpu_count(),
        "numpy": np.__version__, "pandas": pd.__version__, "scikit-learn": sklearn.__version__,
        "scipy": scipy.__version__, "matplotlib": matplotlib.__version__,
    }


def candidate_models(X, scenario: str, seed: int, n_iter: dict):
    """name -> (estimator, search space or None, n_iter)."""
    lr, lr_space = logistic_pipeline(X, seed)
    rf, rf_space = random_forest_pipeline(X, seed)
    mlp, mlp_space = neural_network_pipeline(X, seed)
    return {
        "Dummy (majority)": (dummy_pipeline(X, "most_frequent", seed), None, 0),
        "Dummy (stratified)": (dummy_pipeline(X, "stratified", seed), None, 0),
        "Rule baseline": (rule_for_scenario(scenario), None, 0),
        "Logistic Regression": (lr, lr_space, n_iter["logistic_regression"]),
        "Random Forest": (rf, rf_space, n_iter["random_forest"]),
        "Neural Network (MLP)": (mlp, mlp_space, n_iter["neural_network"]),
    }


def fit_model(name, estimator, space, n_iter, X_train, y_train, cv, seed):
    """Tune (if a search space is given) with stratified CV on the training split only,
    then refit on the full training split. Returns fitted model and CV diagnostics."""
    if space is None:
        start = time.perf_counter()
        cvres = cross_validate(clone(estimator), X_train, y_train, cv=cv, scoring="f1", return_train_score=True)
        fitted = clone(estimator)
        t0 = time.perf_counter()
        fitted.fit(X_train, y_train)
        fit_time = time.perf_counter() - t0
        return fitted, {
            "cv_f1_mean": float(cvres["test_score"].mean()), "cv_f1_std": float(cvres["test_score"].std()),
            "cv_train_f1_mean": float(cvres["train_score"].mean()),
            "fold_f1": cvres["test_score"].tolist(), "best_params": {},
            "search_time_s": time.perf_counter() - start, "refit_time_s": fit_time,
        }
    search = RandomizedSearchCV(estimator, space, n_iter=n_iter, scoring="f1", cv=cv, refit=True,
                                random_state=seed, n_jobs=-1, return_train_score=True, error_score="raise")
    start = time.perf_counter()
    search.fit(X_train, y_train)
    elapsed = time.perf_counter() - start
    i = search.best_index_
    res = search.cv_results_
    folds = [float(res[f"split{k}_test_score"][i]) for k in range(cv.get_n_splits())]
    params = {k.replace("model__", ""): (v if isinstance(v, (int, float, str, type(None), tuple)) else str(v))
              for k, v in search.best_params_.items()}
    return search.best_estimator_, {
        "cv_f1_mean": float(res["mean_test_score"][i]), "cv_f1_std": float(res["std_test_score"][i]),
        "cv_train_f1_mean": float(res["mean_train_score"][i]), "fold_f1": folds,
        "best_params": params, "search_time_s": elapsed, "refit_time_s": float(search.refit_time_),
    }


def run_scenario(df, dataset, scenario, cfg, quick=False, seed=None, make_outputs=True):
    seed = cfg["random_seed"] if seed is None else seed
    X, y = features_and_target(df, cfg["scenarios"][scenario]["drop_columns"])
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=cfg["split"]["test_size"], stratify=y, random_state=seed)
    cv = StratifiedKFold(n_splits=cfg["cross_validation"]["n_splits"], shuffle=True, random_state=seed)
    n_iter = {k: (3 if quick else v) for k, v in cfg["tuning"]["n_iter"].items()}
    tag = f"{dataset}_{scenario}"
    log.info("[%s] features=%d train=%d (fail=%d) test=%d (fail=%d)", tag, X.shape[1], len(X_train),
             int(y_train.sum()), len(X_test), int(y_test.sum()))

    ev = cfg["evaluation"]
    rows, folds, preds, fitted_models = [], [], {}, {}
    for name, (est, space, k) in candidate_models(X, scenario, seed, n_iter).items():
        model, info = fit_model(name, est, space, k, X_train, y_train, cv, seed)
        score = model.predict_proba(X_test)[:, 1]
        pred = (score >= ev["decision_threshold"]).astype(int)
        m = classification_metrics(y_test, pred, score)
        row = {"dataset": dataset, "scenario": scenario, "model": name, **m,
               "cv_f1_mean": info["cv_f1_mean"], "cv_f1_std": info["cv_f1_std"],
               "cv_train_f1_mean": info["cv_train_f1_mean"],
               "search_time_s": info["search_time_s"], "refit_time_s": info["refit_time_s"],
               "inference_time_ms": 1000 * time_inference(model, X_test, 3 if quick else ev["inference_timing_repeats"]),
               "best_params": json.dumps(info["best_params"])}
        if make_outputs:
            ci = bootstrap_ci(y_test, pred, score, 200 if quick else ev["bootstrap_resamples"],
                              ev["confidence_level"], seed)
            for metric, (lo, hi) in ci.items():
                row[f"{metric}_ci_low"], row[f"{metric}_ci_high"] = lo, hi
        rows.append(row)
        folds += [{"model": name, "fold": f, "f1": s} for f, s in enumerate(info["fold_f1"])]
        preds[name] = (pred, score)
        fitted_models[name] = model
        log.info("[%s] %-22s CV F1=%.3f±%.3f | test F1=%.3f rec=%.3f prec=%.3f BA=%.3f AUC=%.3f | %s",
                 tag, name, info["cv_f1_mean"], info["cv_f1_std"], m["f1_fail"], m["recall_fail"],
                 m["precision_fail"], m["balanced_accuracy"], m["roc_auc"], info["best_params"])
    table = pd.DataFrame(rows)
    if not make_outputs:
        return table

    table.to_csv(METRICS / f"test_metrics_{tag}.csv", index=False)
    pd.DataFrame(folds).to_csv(METRICS / f"cv_folds_{tag}.csv", index=False)
    pred_df = pd.DataFrame({"row_index": X_test.index, "y_true": y_test.to_numpy()})
    for name, (p, s) in preds.items():
        pred_df[f"{name}|pred"], pred_df[f"{name}|score"] = p, s
    pred_df.to_csv(METRICS / f"test_predictions_{tag}.csv", index=False)

    # Paired comparison RF vs MLP (and each vs best baseline) on identical test students.
    pairs = {}
    for a, b in [("Random Forest", "Neural Network (MLP)"), ("Random Forest", "Logistic Regression"),
                 ("Neural Network (MLP)", "Logistic Regression"), ("Random Forest", "Rule baseline"),
                 ("Neural Network (MLP)", "Rule baseline")]:
        pairs[f"{a} minus {b}"] = paired_bootstrap_difference(
            y_test, preds[a][0], preds[a][1], preds[b][0], preds[b][1],
            n_resamples=200 if quick else ev["bootstrap_resamples"], seed=seed)
    (METRICS / f"paired_bootstrap_{tag}.json").write_text(json.dumps(pairs, indent=2))

    # Figures
    title = f"{DATASET_NAMES[dataset]} – {SCENARIO_NAMES[scenario]}"
    cm_models = ["Dummy (majority)", "Rule baseline", "Logistic Regression", "Random Forest", "Neural Network (MLP)"]
    cms = {n: np.array([[r["tn"], r["fp"]], [r["fn"], r["tp"]]]) for n in cm_models
           for r in rows if r["model"] == n}
    plots.confusion_grid(cms, f"Confusion matrices (test set) – {title}", FIGURES / f"confusion_{tag}.png")
    curve_models = ["Logistic Regression", "Random Forest", "Neural Network (MLP)"]
    plots.roc_pr_curves({n: (y_test.to_numpy(), preds[n][1]) for n in curve_models}, float(y_test.mean()),
                        title, FIGURES / f"roc_pr_{tag}.png")
    plots.metric_comparison(table, "f1_fail", "F1 (Fail)", f"Test F1 for the at-risk class – {title}",
                            FIGURES / f"f1_comparison_{tag}.png")
    plots.cv_boxplot(pd.DataFrame(folds), f"5-fold CV F1 (Fail) of selected configurations – {title}",
                     FIGURES / f"cv_folds_{tag}.png")

    # Explainability (both principal models, identical method and test data)
    xcfg = cfg["explainability"]
    imp = {}
    for name in ("Random Forest", "Neural Network (MLP)"):
        t = permutation_table(fitted_models[name], X_test, y_test, xcfg["scoring"],
                              3 if quick else xcfg["n_repeats"], seed)
        t.to_csv(METRICS / f"permutation_importance_{tag}_{name.split(' ')[0].lower()}.csv", index=False)
        imp[name] = t
    rank = imp["Random Forest"][["feature", "importance_mean"]].merge(
        imp["Neural Network (MLP)"][["feature", "importance_mean"]], on="feature", suffixes=("_rf", "_mlp"))
    rho = rank["importance_mean_rf"].corr(rank["importance_mean_mlp"], method="spearman")
    (METRICS / f"importance_agreement_{tag}.json").write_text(json.dumps({"spearman_rho_rf_vs_mlp": rho}, indent=2))
    rf_impurity_importance(fitted_models["Random Forest"]).to_csv(METRICS / f"rf_mdi_importance_{tag}.csv", index=False)
    plots.importance_plot(imp, 10, f"Permutation importance (test set) – {title}", FIGURES / f"importance_{tag}.png")

    # Fairness slicing on the test set
    frames = []
    test_raw = df.loc[X_test.index]
    for name in ("Random Forest", "Neural Network (MLP)", "Logistic Regression"):
        for attr in cfg["fairness"]["attributes"]:
            rep = subgroup_report(test_raw[attr], y_test, preds[name][0])
            rep.insert(0, "attribute", attr)
            rep.insert(0, "model", name)
            frames.append(rep)
    pd.concat(frames).to_csv(METRICS / f"fairness_{tag}.csv", index=False)

    # Error analysis: profile of false negatives vs true positives for the principal models
    err_rows = []
    for name in ("Random Forest", "Neural Network (MLP)"):
        p = preds[name][0]
        for label, mask in {"FN": (y_test == 1) & (p == 0), "TP": (y_test == 1) & (p == 1),
                            "FP": (y_test == 0) & (p == 1), "TN": (y_test == 0) & (p == 0)}.items():
            sub = df.loc[X_test.index[mask.to_numpy()]]
            err_rows.append({"model": name, "outcome": label, "n": len(sub),
                             "mean_G3": sub["G3"].mean(), "share_G3_zero": (sub["G3"] == 0).mean(),
                             "mean_failures": sub["failures"].mean(), "mean_absences": sub["absences"].mean(),
                             "mean_G1": sub["G1"].mean(), "mean_G2": sub["G2"].mean(),
                             "share_higher_no": (sub["higher"] == "no").mean(),
                             "mean_studytime": sub["studytime"].mean()})
    pd.DataFrame(err_rows).to_csv(METRICS / f"error_analysis_{tag}.csv", index=False)
    return table


def repeated_splits(df, dataset, cfg, quick=False):
    """Re-run split + tuning + test for several seeds to measure split variability."""
    rc = cfg["repeated_splits"]
    n_seeds = 2 if quick else rc["n_seeds"]
    sub_cfg = json.loads(json.dumps(cfg))
    sub_cfg["tuning"]["n_iter"] = {k: rc["n_iter_per_model"] for k in cfg["tuning"]["n_iter"]}
    frames = []
    for scenario in cfg["scenarios"]:
        for s in range(rc["first_seed"], rc["first_seed"] + n_seeds):
            t = run_scenario(df, dataset, scenario, sub_cfg, quick=quick, seed=s, make_outputs=False)
            t["split_seed"] = s
            frames.append(t)
    out = pd.concat(frames)
    out.to_csv(METRICS / f"repeated_splits_{dataset}.csv", index=False)
    for scenario in cfg["scenarios"]:
        plots.repeated_split_plot(out[out["scenario"] == scenario], "f1_fail", "Test F1 (Fail)",
                                  f"F1 (Fail) over {n_seeds} random splits – {DATASET_NAMES[dataset]}, "
                                  f"{SCENARIO_NAMES[scenario]}", FIGURES / f"repeated_{dataset}_{scenario}.png")
    summary = (out.groupby(["scenario", "model"])[["f1_fail", "recall_fail", "balanced_accuracy", "roc_auc", "pr_auc"]]
               .agg(["mean", "std"]).round(4))
    summary.to_csv(METRICS / f"repeated_splits_summary_{dataset}.csv")
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="tiny budgets for a smoke test")
    parser.add_argument("--skip-repeated", action="store_true", help="skip the repeated-split study")
    args = parser.parse_args(argv)
    cfg = load_config()
    for d in (METRICS, FIGURES, LOGS):
        d.mkdir(parents=True, exist_ok=True)
    setup_logging("quick" if args.quick else "full")
    env = environment_info()
    env["config"] = cfg
    env["mode"] = "quick" if args.quick else "full"
    (LOGS / "environment.json").write_text(json.dumps(env, indent=2))
    log.info("Environment: %s", {k: v for k, v in env.items() if k != "config"})
    np.random.seed(cfg["random_seed"])
    start = time.perf_counter()

    frames = {k: add_target(load_raw(k, cfg), cfg["target"]["pass_threshold"]) for k in cfg["data"]["files"]}
    profiles = {k: data_profile(v) for k, v in frames.items()}
    profiles["overlap_por_mat"] = overlap_summary(frames["por"], frames["mat"])
    (METRICS / "data_profile.json").write_text(json.dumps(profiles, indent=2))
    log.info("Data profile: %s", profiles)
    plots.class_distribution({k: profiles[k] for k in ("por", "mat")}, FIGURES / "class_distribution.png")
    for k, v in frames.items():
        plots.g3_histogram(v, cfg["target"]["pass_threshold"], f"Distribution of final grade G3 – {DATASET_NAMES[k]}",
                           FIGURES / f"g3_hist_{k}.png")
    plots.grade_scatter(frames["por"], FIGURES / "g2_vs_g3_por.png")

    all_tables = []
    for dataset in [cfg["data"]["primary_dataset"], *cfg["data"]["replication_datasets"]]:
        for scenario in cfg["scenarios"]:
            all_tables.append(run_scenario(frames[dataset], dataset, scenario, cfg, quick=args.quick))
    summary = pd.concat(all_tables)
    summary.to_csv(METRICS / "all_test_metrics.csv", index=False)
    por = summary[summary["dataset"] == "por"]
    plots.scenario_comparison(por, FIGURES / "scenario_comparison_por.png")
    plots.time_plot(por[(por["scenario"] == "A_early") & por["model"].isin(
        ["Logistic Regression", "Random Forest", "Neural Network (MLP)"])], FIGURES / "compute_time_por_A.png")

    if not args.skip_repeated:
        for dataset in cfg["repeated_splits"]["datasets"]:
            repeated_splits(frames[dataset], dataset, cfg, quick=args.quick)
    log.info("Finished in %.1f s", time.perf_counter() - start)


if __name__ == "__main__":
    main()
