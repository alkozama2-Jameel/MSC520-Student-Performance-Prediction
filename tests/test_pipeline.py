"""Basic automated tests: data integrity, leakage guards and model interfaces.

Run with:  python -m pytest -q
"""
import numpy as np
import pandas as pd
import pytest
from sklearn.model_selection import train_test_split

from src.baseline import RuleBaseline, dummy_pipeline, logistic_pipeline
from src.config import load_config
from src.data_loader import TARGET, add_target, features_and_target, load_raw, validate
from src.evaluation import bootstrap_ci, classification_metrics
from src.fairness import subgroup_report
from src.neural_network import WeightedMLPClassifier, neural_network_pipeline
from src.preprocessing import build_preprocessor
from src.random_forest import random_forest_pipeline

CFG = load_config()


@pytest.fixture(scope="module")
def por():
    return add_target(load_raw("por", CFG), CFG["target"]["pass_threshold"])


def test_dataset_shape_and_checksum(por):
    assert por.shape == (649, 34)
    assert por.isna().sum().sum() == 0


def test_target_definition(por):
    assert ((por["G3"] < 10) == (por[TARGET] == 1)).all()
    assert por[TARGET].sum() == 100


@pytest.mark.parametrize("scenario,expected_absent", [
    ("A_early", {"G1", "G2", "G3", TARGET}),
    ("B_later", {"G3", TARGET}),
])
def test_no_target_leakage(por, scenario, expected_absent):
    X, _ = features_and_target(por, CFG["scenarios"][scenario]["drop_columns"])
    assert expected_absent.isdisjoint(X.columns)
    if scenario == "B_later":
        assert {"G1", "G2"} <= set(X.columns)


def test_validate_rejects_out_of_range(por):
    bad = por.drop(columns=[TARGET]).copy()
    bad.loc[0, "age"] = 99
    with pytest.raises(ValueError):
        validate(bad)


def test_preprocessor_fitted_on_train_only(por):
    X, y = features_and_target(por, ["G1", "G2"])
    X_tr, X_te, _, _ = train_test_split(X, y, test_size=0.2, stratify=y, random_state=0)
    prep = build_preprocessor(X_tr, scale_numeric=True).fit(X_tr)
    scaler = prep.named_transformers_["num"]
    np.testing.assert_allclose(scaler.mean_[list(prep.transformers_[0][2]).index("absences")],
                               X_tr["absences"].mean())


def test_rule_baseline():
    X = pd.DataFrame({"failures": [0, 1, 3], "G2": [12, 9, 10]})
    assert RuleBaseline("failures", 1, ">=").fit(X, [0, 1, 1]).predict(X).tolist() == [0, 1, 1]
    assert RuleBaseline("G2", 10, "<").fit(X, [0, 1, 0]).predict(X).tolist() == [0, 1, 0]


def test_models_fit_and_predict(por):
    X, y = features_and_target(por, ["G1", "G2"])
    for build in (random_forest_pipeline, neural_network_pipeline, logistic_pipeline):
        pipe, space = build(X, 0)
        assert space
        pipe.fit(X.iloc[:300], y.iloc[:300])
        proba = pipe.predict_proba(X.iloc[300:])
        assert proba.shape == (len(X) - 300, 2)
        assert np.allclose(proba.sum(axis=1), 1)
    dummy = dummy_pipeline(X, "most_frequent", 0).fit(X, y)
    assert dummy.predict(X).sum() == 0


def test_weighted_mlp_uses_class_weight():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(200, 3))
    y = (rng.random(200) < 0.1).astype(int)
    m = WeightedMLPClassifier(hidden_layer_sizes=(4,), class_weight="balanced", random_state=0,
                              early_stopping=False, max_iter=50).fit(X, y)
    assert set(m.classes_) == {0, 1}


def test_metrics_known_values():
    y = np.array([1, 1, 0, 0])
    m = classification_metrics(y, np.array([1, 0, 0, 1]), np.array([0.9, 0.4, 0.2, 0.6]))
    assert m["tp"] == 1 and m["fn"] == 1 and m["fp"] == 1 and m["tn"] == 1
    assert m["f1_fail"] == pytest.approx(0.5)
    assert m["roc_auc"] == pytest.approx(0.75)
    ci = bootstrap_ci(y.repeat(10), np.array([1, 0, 0, 1]).repeat(10), np.array([0.9, 0.4, 0.2, 0.6]).repeat(10),
                      n_resamples=100)
    assert ci["f1_fail"][0] <= 0.5 <= ci["f1_fail"][1]


def test_subgroup_report():
    rep = subgroup_report(pd.Series(["a", "a", "b", "b"]), np.array([1, 0, 1, 0]), np.array([1, 1, 0, 0]))
    assert rep.set_index("group").loc["a", "recall_tpr"] == 1.0
    assert rep.set_index("group").loc["b", "fpr"] == 0.0
