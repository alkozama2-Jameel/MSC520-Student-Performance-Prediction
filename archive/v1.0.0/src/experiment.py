"""Compare two classifiers under matched feature and validation protocols."""
import argparse
import hashlib
import json
import platform
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import ConfusionMatrixDisplay, confusion_matrix, make_scorer
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_validate, train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

SEED = 42
SCENARIOS = {
    "A": ["school", "age", "failures", "nursery"],
    "B": ["school", "age", "failures", "nursery", "G1"],
}
METRICS = dict(accuracy="accuracy", **{
    name: make_scorer(metric, zero_division=0)
    for name, metric in [
        ("precision", precision_score), ("recall", recall_score), ("f1", f1_score)
    ]
})


def build_pipelines(features):
    categories = ["school", "nursery"]
    numbers = [feature for feature in features if feature not in categories]
    candidates = [
        ("Random Forest", RandomForestClassifier(n_estimators=200, random_state=SEED),
         "passthrough", {"model__max_depth": [3, 6, None],
                         "model__min_samples_leaf": [2, 5]}),
        ("MLP", MLPClassifier(solver="lbfgs", max_iter=1000, random_state=SEED),
         StandardScaler(), {"model__hidden_layer_sizes": [(8,), (16,)],
                            "model__alpha": [0.01, 0.1, 1.0]}),
    ]
    for name, estimator, scaler, settings in candidates:
        preprocess = ColumnTransformer([
            ("categories", OneHotEncoder(handle_unknown="ignore"), categories),
            ("numbers", scaler, numbers),
        ])
        yield name, Pipeline([("preprocess", preprocess), ("model", estimator)]), settings


def paired_f1_interval(actual, candidate, reference, replicates=2000):
    """Resample paired predictions on the fixed test set within each class."""
    rng = np.random.default_rng(SEED)
    groups = [np.flatnonzero(actual == label) for label in (0, 1)]
    differences = []
    for _ in range(replicates):
        indices = np.concatenate([rng.choice(g, size=len(g), replace=True) for g in groups])
        differences.append(
            f1_score(actual[indices], candidate[indices], zero_division=0)
            - f1_score(actual[indices], reference[indices], zero_division=0)
        )
    return np.quantile(differences, [0.025, 0.975])


def run(data_path, output):
    data = pd.read_csv(data_path, sep=";")
    required = SCENARIOS["B"] + ["G3"]
    if not set(required).issubset(data.columns):
        raise ValueError("Use the official semicolon-delimited student-mat.csv.")
    if data[required].isna().any().any() or data.duplicated().any():
        raise ValueError("Review missing values and exact duplicates before splitting.")
    if not data[["G1", "G3"]].apply(lambda grade: grade.between(0, 20)).all().all():
        raise ValueError("Grades must be between 0 and 20.")
    target = data["G3"].lt(10).astype(int)
    if target.value_counts().to_dict() != {0: 265, 1: 130}:
        raise ValueError("The class counts differ from the published mathematics file.")

    development, test = train_test_split(
        data.index, test_size=0.20, stratify=target, random_state=SEED
    )
    y_dev, y_test = target.loc[development], target.loc[test].to_numpy()
    folds = list(StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
                 .split(development, y_dev))
    majority = DummyClassifier(strategy="most_frequent")
    majority_input = np.zeros((len(development), 1))
    majority_scores = cross_validate(majority, majority_input, y_dev, scoring=METRICS, cv=folds)
    majority.fit(majority_input, y_dev)
    majority_test = majority.predict(np.zeros((len(test), 1)))

    output.mkdir(parents=True, exist_ok=True)
    test_rows, val_rows, candidate_rows = [], [], []
    test_predictions = {}
    fig, grids = plt.subplots(2, 4, figsize=(12, 6), layout="constrained")
    for row_index, (scenario, features) in enumerate(SCENARIOS.items()):
        predictions = {"Majority": majority_test}
        for fold_index in range(len(folds)):
            val_rows.append({"scenario": scenario, "model": "Majority", "fold": fold_index + 1,
                             **{m: majority_scores[f"test_{m}"][fold_index] for m in METRICS}})
        if scenario == "B":
            predictions["G1 < 10"] = data.loc[test, "G1"].lt(10).to_numpy(dtype=int)
            for fold_index, (_, validation) in enumerate(folds, 1):
                actual = y_dev.iloc[validation]
                guess = data.loc[development[validation], "G1"].lt(10)
                val_rows.append({"scenario": scenario, "model": "G1 < 10", "fold": fold_index,
                                 **measure(actual, guess)})

        for name, pipeline, settings in build_pipelines(features):
            search = GridSearchCV(pipeline, settings, scoring=METRICS, refit="f1", cv=folds,
                                  error_score="raise")
            search.fit(data.loc[development, features], y_dev)
            log = pd.DataFrame(search.cv_results_)
            log.insert(0, "model", name)
            log.insert(0, "scenario", scenario)
            log["selected"] = log.index == search.best_index_
            candidate_rows.append(log)
            for fold_index in range(len(folds)):
                val_rows.append({"scenario": scenario, "model": name, "fold": fold_index + 1,
                                 **{m: log.loc[search.best_index_, f"split{fold_index}_test_{m}"]
                                    for m in METRICS}})
            predictions[name] = search.predict(data.loc[test, features])

        for col_index, (name, guess) in enumerate(predictions.items()):
            matrix = confusion_matrix(y_test, guess, labels=[0, 1])
            tn, fp, fn, tp = matrix.ravel()
            test_rows.append(dict(scenario=scenario, model=name, **measure(y_test, guess),
                                  tn=tn, fp=fp, fn=fn, tp=tp))
            ax = grids[row_index, col_index]
            ConfusionMatrixDisplay(matrix, display_labels=["Pass", "Fail"]).plot(
                ax=ax, colorbar=False, cmap="Blues"
            )
            ax.set_title(f"{scenario} · {name}")
            test_predictions[(scenario, name)] = guess
    grids[0, 3].axis("off")
    fig.savefig(output / "confusion_matrices.png", dpi=160)
    plt.close(fig)

    comparisons = []
    for model in ("Random Forest", "MLP"):
        for label, left, right in [
            ("B minus A", ("B", model), ("A", model)),
            ("B minus G1 rule", ("B", model), ("B", "G1 < 10")),
        ]:
            candidate, reference = test_predictions[left], test_predictions[right]
            low, high = paired_f1_interval(y_test, candidate, reference)
            comparisons.append(dict(model=model, contrast=label,
                                    delta_f1=measure(y_test, candidate)["f1"]
                                    - measure(y_test, reference)["f1"],
                                    lower_95=low, upper_95=high))
    pd.DataFrame(val_rows).to_csv(output / "validation_folds.csv", index=False)
    pd.concat(candidate_rows, ignore_index=True).to_csv(output / "grid_search.csv", index=False)
    pd.DataFrame(test_rows).to_csv(output / "heldout_test_metrics.csv", index=False)
    pd.DataFrame(comparisons).to_csv(output / "paired_f1_intervals.csv", index=False)
    pd.DataFrame({"row": [*development, *test],
                  "partition": ["development"] * len(development) + ["test"] * len(test)}
                ).to_csv(output / "split_indices.csv", index=False)
    metadata = {"source": data_path.name, "sha256": hashlib.sha256(data_path.read_bytes()).hexdigest(),
                "seed": SEED, "python": platform.python_version(), "platform": platform.platform(),
                "pandas": pd.__version__, "numpy": np.__version__, "sklearn": sklearn.__version__,
                "matplotlib": matplotlib.__version__, "development_size": len(development),
                "test_size": len(test), "test_failures": int(y_test.sum())}
    (output / "run_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(pd.DataFrame(test_rows).round(3).to_string(index=False))


def measure(actual, predicted):
    return dict(accuracy=accuracy_score(actual, predicted),
                precision=precision_score(actual, predicted, zero_division=0),
                recall=recall_score(actual, predicted, zero_division=0),
                f1=f1_score(actual, predicted, zero_division=0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/student-mat.csv"))
    parser.add_argument("--output", type=Path, default=Path("results"))
    args = parser.parse_args()
    run(args.data, args.output)
