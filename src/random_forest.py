"""Random Forest model definition and hyperparameter search space (Breiman, 2001)."""
from __future__ import annotations

from scipy.stats import randint
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline

from .preprocessing import build_preprocessor


def random_forest_pipeline(X, seed: int) -> tuple[Pipeline, dict]:
    """Pipeline (one-hot encoding, no scaling) + RandomForestClassifier and its search space."""
    pipe = Pipeline([
        ("prep", build_preprocessor(X, scale_numeric=False)),
        ("model", RandomForestClassifier(random_state=seed, n_jobs=1)),
    ])
    space = {
        "model__n_estimators": [100, 200, 300, 500],
        "model__max_depth": [None, 4, 6, 8, 12, 16],
        "model__min_samples_split": randint(2, 21),
        "model__min_samples_leaf": randint(1, 11),
        "model__max_features": ["sqrt", "log2", 0.3, 0.5],
        "model__class_weight": [None, "balanced", "balanced_subsample"],
    }
    return pipe, space
