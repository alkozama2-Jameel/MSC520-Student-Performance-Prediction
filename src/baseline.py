"""Reference baselines: chance-level dummies, a one-rule expert heuristic and
regularised logistic regression."""
from __future__ import annotations

import numpy as np
from scipy.stats import loguniform
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from .preprocessing import build_preprocessor


def dummy_pipeline(X, strategy: str, seed: int) -> Pipeline:
    """Majority-class ('most_frequent') or class-prior ('stratified') dummy."""
    return Pipeline([("prep", build_preprocessor(X, scale_numeric=False)),
                     ("model", DummyClassifier(strategy=strategy, random_state=seed))])


class RuleBaseline(BaseEstimator, ClassifierMixin):
    """Transparent single-rule classifier: predict Fail if `column` meets a cut-off.

    Encodes the kind of rule a teacher might apply without any model, e.g.
    "a student with a previous course failure is at risk" (Scenario A) or
    "a student whose period-2 grade is below 10 is at risk" (Scenario B).
    It is a propositional rule in the sense of Chapter 3 (Rule -> Fail).
    """

    def __init__(self, column: str = "failures", threshold: float = 1.0, direction: str = ">="):
        self.column = column
        self.threshold = threshold
        self.direction = direction

    def fit(self, X, y):
        if self.column not in X.columns:
            raise ValueError(f"Rule column {self.column} not in features")
        if self.direction not in (">=", "<"):
            raise ValueError("direction must be '>=' or '<'")
        self.classes_ = np.array([0, 1])
        return self

    def _rule(self, X):
        values = X[self.column].astype(float).to_numpy()
        return values >= self.threshold if self.direction == ">=" else values < self.threshold

    def predict(self, X):
        return self._rule(X).astype(int)

    def predict_proba(self, X):
        p = self._rule(X).astype(float)
        return np.column_stack([1 - p, p])


def rule_for_scenario(scenario: str) -> RuleBaseline:
    if scenario.startswith("B"):
        return RuleBaseline(column="G2", threshold=10, direction="<")
    return RuleBaseline(column="failures", threshold=1, direction=">=")


def logistic_pipeline(X, seed: int) -> tuple[Pipeline, dict]:
    """L2-regularised logistic regression: the standard simple, interpretable learner.

    `alpha` is the penalty strength (scikit-learn >= 1.10; equivalent to 1/C)."""
    pipe = Pipeline([("prep", build_preprocessor(X, scale_numeric=True)),
                     ("model", LogisticRegression(max_iter=5000, random_state=seed))])
    space = {"model__alpha": loguniform(1e-2, 1e3), "model__class_weight": [None, "balanced"]}
    return pipe, space
