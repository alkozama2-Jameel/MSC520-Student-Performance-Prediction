"""Feed-forward neural network (multilayer perceptron) with optional class weighting.

scikit-learn's MLPClassifier has no `class_weight` argument, but its `fit`
accepts `sample_weight`. The small wrapper below exposes `class_weight` as a
tunable hyperparameter so that the MLP receives exactly the same imbalance
treatment options as the Random Forest and logistic regression.
"""
from __future__ import annotations

import numpy as np
from scipy.stats import loguniform
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.utils.class_weight import compute_sample_weight

from .preprocessing import build_preprocessor


class WeightedMLPClassifier(ClassifierMixin, BaseEstimator):
    """MLPClassifier (Adam optimiser, cross-entropy loss, L2 penalty `alpha`)."""

    def __init__(self, hidden_layer_sizes=(32,), activation="relu", alpha=1e-3,
                 learning_rate_init=1e-3, batch_size=32, max_iter=500,
                 early_stopping=True, class_weight=None, random_state=None):
        self.hidden_layer_sizes = hidden_layer_sizes
        self.activation = activation
        self.alpha = alpha
        self.learning_rate_init = learning_rate_init
        self.batch_size = batch_size
        self.max_iter = max_iter
        self.early_stopping = early_stopping
        self.class_weight = class_weight
        self.random_state = random_state

    def fit(self, X, y):
        y = np.asarray(y)
        self.mlp_ = MLPClassifier(
            hidden_layer_sizes=self.hidden_layer_sizes, activation=self.activation,
            solver="adam", alpha=self.alpha, learning_rate_init=self.learning_rate_init,
            batch_size=self.batch_size, max_iter=self.max_iter,
            early_stopping=self.early_stopping, validation_fraction=0.15,
            n_iter_no_change=20, random_state=self.random_state,
        )
        weights = None if self.class_weight is None else compute_sample_weight(self.class_weight, y)
        self.mlp_.fit(X, y, sample_weight=weights)
        self.classes_ = self.mlp_.classes_
        self.n_iter_ = self.mlp_.n_iter_
        return self

    def predict(self, X):
        return self.mlp_.predict(X)

    def predict_proba(self, X):
        return self.mlp_.predict_proba(X)


def neural_network_pipeline(X, seed: int) -> tuple[Pipeline, dict]:
    """Pipeline (one-hot + standardisation) + MLP and its search space.

    Architectures are deliberately shallow (1-2 hidden layers, <= 64 units):
    with ~520 training rows, deeper networks would mainly add variance.
    """
    pipe = Pipeline([
        ("prep", build_preprocessor(X, scale_numeric=True)),
        ("model", WeightedMLPClassifier(random_state=seed)),
    ])
    space = {
        "model__hidden_layer_sizes": [(8,), (16,), (32,), (64,), (16, 8), (32, 16), (64, 32)],
        "model__activation": ["relu", "tanh"],
        "model__alpha": loguniform(1e-5, 1e0),
        "model__learning_rate_init": loguniform(1e-4, 1e-2),
        "model__batch_size": [16, 32, 64],
        "model__class_weight": [None, "balanced"],
    }
    return pipe, space
