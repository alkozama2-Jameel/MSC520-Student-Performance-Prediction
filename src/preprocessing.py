"""Leakage-safe preprocessing built as a scikit-learn ColumnTransformer.

The transformer is always placed *inside* a Pipeline, so every learned statistic
(scaler means/variances, one-hot categories) is fitted only on the training
portion of each cross-validation fold or on the training split.
"""
from __future__ import annotations

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def split_column_types(X: pd.DataFrame) -> tuple[list[str], list[str]]:
    """Return (numeric, categorical) column names of a feature frame."""
    categorical = [c for c in X.columns if not pd.api.types.is_numeric_dtype(X[c])]
    numeric = [c for c in X.columns if c not in categorical]
    return numeric, categorical


def build_preprocessor(X: pd.DataFrame, scale_numeric: bool) -> ColumnTransformer:
    """One-hot encode nominal/binary columns; optionally standardise numeric columns.

    Scaling matters for gradient-based models (MLP, logistic regression) but not
    for tree ensembles, whose splits are invariant to monotone transformations.
    """
    numeric, categorical = split_column_types(X)
    numeric_step = StandardScaler() if scale_numeric else "passthrough"
    return ColumnTransformer(
        transformers=[
            ("num", numeric_step, numeric),
            ("cat", OneHotEncoder(drop="if_binary", handle_unknown="ignore", sparse_output=False), categorical),
        ],
        remainder="drop",
        verbose_feature_names_out=False,
    )
