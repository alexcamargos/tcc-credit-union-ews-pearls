"""Testes de calibração de threshold (validação vs teste)."""

import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import confusion_matrix, matthews_corrcoef

from src.modeling.evaluation.metrics import (
    calibrated_threshold_label,
    compute_threshold_metric_curves,
    evaluate_test_with_calibrated_threshold,
    optimize_threshold,
    temporal_train_val_split_for_threshold,
)


def test_compute_threshold_metric_curves_mcc_peak_matches_optimize():
    rng = np.random.default_rng(42)
    y_true = rng.integers(0, 2, size=300)
    y_probs = rng.random(size=300)
    t_opt, mcc_opt = optimize_threshold(y_true, y_probs, metric="mcc")
    curves = compute_threshold_metric_curves(y_true, y_probs)
    j = int(np.abs(curves["thresholds"] - t_opt).argmin())
    assert np.isclose(curves["mcc"][j], mcc_opt, rtol=1e-5)
    ib = int(np.argmax(curves["mcc"]))
    assert np.isclose(curves["thresholds"][ib], t_opt, rtol=1e-6)


def test_optimize_threshold_mcc_matches_direct_confusion_search():
    y_true = np.array([0, 0, 1, 1, 1, 0, 1, 0])
    y_probs = np.array([0.05, 0.2, 0.25, 0.55, 0.8, 0.6, 0.7, 0.1])

    candidates = np.concatenate(
        ([np.nextafter(float(np.max(y_probs)), float("inf"))], np.unique(y_probs))
    )
    scores = []
    for threshold in candidates:
        y_pred = (y_probs >= threshold).astype(int)
        scores.append(matthews_corrcoef(y_true, y_pred))

    best_idx = int(np.argmax(scores))
    threshold, score = optimize_threshold(y_true, y_probs, metric="mcc")
    assert np.isclose(threshold, candidates[best_idx], rtol=1e-9, atol=0.0)
    assert np.isclose(score, scores[best_idx], rtol=1e-9, atol=0.0)


def test_optimize_threshold_cost_matches_direct_confusion_search():
    y_true = np.array([0, 0, 1, 1, 0, 1, 0, 1])
    y_probs = np.array([0.1, 0.3, 0.35, 0.4, 0.6, 0.65, 0.8, 0.9])
    cost_ratio = 3.0

    candidates = np.concatenate(
        ([np.nextafter(float(np.max(y_probs)), float("inf"))], np.unique(y_probs))
    )
    costs = []
    for threshold in candidates:
        y_pred = (y_probs >= threshold).astype(int)
        tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
        costs.append(cost_ratio * fn + fp)

    best_idx = int(np.argmin(costs))
    threshold, score = optimize_threshold(
        y_true, y_probs, metric="cost", cost_ratio=cost_ratio
    )
    assert np.isclose(threshold, candidates[best_idx], rtol=1e-9, atol=0.0)
    assert np.isclose(score, costs[best_idx], rtol=1e-9, atol=0.0)


def test_calibrated_threshold_label_with_and_without_metric():
    assert "MCC" in calibrated_threshold_label(0.5, "mcc", decimals=2)
    assert "0.50" in calibrated_threshold_label(0.5, "mcc", decimals=2)
    assert "Limiar de classificação" in calibrated_threshold_label(0.5, None)


def test_temporal_split_reserves_last_quarters_with_gap():
    dates = pd.period_range("2019-Q1", "2021-Q2", freq="Q").to_timestamp()
    X = pd.DataFrame({"data_base": dates, "f": np.arange(len(dates))})
    y = pd.Series([0, 1] * (len(dates) // 2), index=X.index)
    X_fit, y_fit, X_val, y_val = temporal_train_val_split_for_threshold(
        X, y, "data_base", n_val_quarters=2
    )
    assert len(X_val) == 2
    assert X_val["data_base"].dt.to_period("Q").min() == pd.Period("2021-Q1", "Q")
    assert X_val["data_base"].dt.to_period("Q").max() == pd.Period("2021-Q2", "Q")
    assert X_fit["data_base"].dt.to_period("Q").max() == pd.Period("2019-Q4", "Q")
    fit_quarters = set(X_fit["data_base"].dt.to_period("Q"))
    assert pd.Period("2020-Q1", "Q") not in fit_quarters
    assert pd.Period("2020-Q4", "Q") not in fit_quarters


def test_evaluate_test_uses_val_threshold_only():
    """Threshold escolhido só com val; métricas no teste usam esse corte fixo."""
    rng = np.random.default_rng(42)
    y_val = rng.integers(0, 2, size=80)
    y_probs_val = rng.random(size=80)
    y_test = rng.integers(0, 2, size=40)
    y_probs_test = rng.random(size=40)
    out = evaluate_test_with_calibrated_threshold(
        y_val, y_probs_val, y_test, y_probs_test, metric="f1"
    )
    assert "threshold" in out and "test_metrics" in out
    th = out["threshold"]
    preds = (y_probs_test >= th).astype(int)
    from sklearn.metrics import f1_score

    assert f1_score(y_test, preds, zero_division=0) == out["test_metrics"]["f1"]
    assert out["test_metrics"]["optimization_metric_name"] == "f1"
    assert (
        out["test_metrics"]["optimization_metric_on_test"] == out["test_metrics"]["f1"]
    )


def test_not_enough_quarters_raises():
    X = pd.DataFrame(
        {
            "data_base": [pd.Timestamp("2020-03-31"), pd.Timestamp("2020-06-30")],
            "f": [1.0, 2.0],
        }
    )
    y = pd.Series([0, 1])
    with pytest.raises(ValueError, match="trimestre"):
        temporal_train_val_split_for_threshold(X, y, "data_base", n_val_quarters=4)
