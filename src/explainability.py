"""Model-agnostic explanation with permutation feature importance.

Permutation importance (Breiman, 2001; Fisher et al., 2019) measures the drop
in a score when one *original* input column is randomly shuffled on held-out
data. Because whole fitted pipelines are explained, a categorical variable is
permuted as one unit (all of its one-hot columns move together), which makes
the RF and MLP explanations directly comparable.
"""
from __future__ import annotations

import pandas as pd
from sklearn.inspection import permutation_importance


def permutation_table(model, X_test, y_test, scoring: str, n_repeats: int, seed: int) -> pd.DataFrame:
    result = permutation_importance(model, X_test, y_test, scoring=scoring,
                                    n_repeats=n_repeats, random_state=seed, n_jobs=1)
    table = pd.DataFrame({
        "feature": X_test.columns,
        "importance_mean": result.importances_mean,
        "importance_std": result.importances_std,
    })
    return table.sort_values("importance_mean", ascending=False).reset_index(drop=True)


def rf_impurity_importance(rf_pipeline) -> pd.DataFrame:
    """Mean decrease in impurity of the fitted forest (on one-hot columns).

    Reported only as a secondary view: it is computed on training data and is
    biased towards high-cardinality features (Strobl et al., 2007).
    """
    names = rf_pipeline.named_steps["prep"].get_feature_names_out()
    imp = rf_pipeline.named_steps["model"].feature_importances_
    return (pd.DataFrame({"feature": names, "mdi_importance": imp})
            .sort_values("mdi_importance", ascending=False).reset_index(drop=True))
