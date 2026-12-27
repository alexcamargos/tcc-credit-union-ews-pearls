"""Testes do orquestrador (modo B padrão e fast_mode)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from unittest.mock import patch

import numpy as np
import optuna
import pandas as pd
import pytest
from pydantic import ValidationError
from sklearn.model_selection import StratifiedKFold

from src.modeling.config import DATE_COL
from src.modeling.evaluation.metrics import evaluate_test_with_calibrated_threshold
from src.modeling.orchestration import (
    OrchestrationConfig,
    load_reproducibility_bundle,
    list_registered_models,
    run_scenario,
)
from src.modeling.orchestration.registry import RegisteredModel, get_registered_model
from src.modeling.orchestration.runner import _resolve_param_space_fn
from src.modeling.orchestration.splits import build_train_val_for_orchestrator


def _synthetic_pearls_like_frame(
    *, n_train: int, n_test: int
) -> tuple[pd.DataFrame, pd.Series]:
    """Dados sintéticos com colunas PEARLS + datas compatíveis com PurgedWalkForwardSplit."""
    rng = np.random.default_rng(42)
    train_periods = pd.period_range("2018-Q1", "2020-Q4", freq="Q")
    test_periods = pd.period_range("2022-Q1", "2023-Q4", freq="Q")
    train_dates = rng.choice(train_periods.to_timestamp(how="start"), size=n_train)
    test_dates = rng.choice(test_periods.to_timestamp(how="start"), size=n_test)

    def _block(dates: np.ndarray) -> pd.DataFrame:
        n = len(dates)
        return pd.DataFrame(
            {
                DATE_COL: dates,
                "pearls_P1": rng.normal(size=n),
                "pearls_P2": rng.normal(size=n),
                "pearls_E1": rng.normal(size=n),
            }
        )

    X_train = _block(train_dates)
    X_test = _block(test_dates)
    X = pd.concat([X_train, X_test], axis=0, ignore_index=True)
    y = pd.Series(rng.integers(0, 2, size=len(X)), index=X.index)
    if y.nunique() < 2:
        y.iloc[: len(y) // 2] = 0
        y.iloc[len(y) // 2 :] = 1
    return X, y


def test_list_registered_models_includes_core():
    names = list_registered_models()
    assert "logistic" in names
    assert "random_forest" in names
    assert "xgboost" in names


def test_run_scenario_joint_mode_smoke(tmp_path):
    """Modo B: objetivo = métrica de limiar na validação temporal."""
    X, y = _synthetic_pearls_like_frame(n_train=80, n_test=40)
    cfg = OrchestrationConfig(
        scenario_id="test_joint",
        model_name="logistic",
        n_trials=2,
        fast_mode=False,
        threshold_metric="f1",
        output_dir=tmp_path,
    )
    out = run_scenario(cfg, X, y)
    assert out["model_name"] == "logistic"
    assert out["fast_mode"] is False
    assert out["orchestration_mode"] == "B"
    assert out["use_full_train_in_optuna"] is False
    assert out.get("result_schema_version") == "2"
    assert out["scenario_id"] == "test_joint_f1"
    assert "threshold" in out
    assert "test_metrics" in out
    assert "roc_auc" in out["test_metrics"]
    assert "average_precision" in out["test_metrics"]
    assert "optimization_metric_on_test" in out["test_metrics"]
    assert (tmp_path / "result_f1.json").is_file()
    loaded = json.loads((tmp_path / "result_f1.json").read_text(encoding="utf-8"))
    assert loaded["scenario_id"] == "test_joint_f1"


def test_run_scenario_saves_reproducibility_artifacts(tmp_path):
    X, y = _synthetic_pearls_like_frame(n_train=80, n_test=40)
    cfg = OrchestrationConfig(
        scenario_id="test_repro",
        model_name="logistic",
        n_trials=1,
        fast_mode=False,
        threshold_metric="f1",
        output_dir=tmp_path,
        save_reproducibility_artifacts=True,
    )

    out = run_scenario(cfg, X, y)

    artifacts = out["reproducibility_artifacts"]
    assert artifacts is not None
    bundle_dir = Path(artifacts["bundle_dir"])
    assert bundle_dir.is_dir()

    model_path = tmp_path / artifacts["paths"]["model_final"]
    assert model_path.is_file()

    for key in (
        "model_for_threshold",
        "X_train",
        "y_train",
        "X_fit",
        "y_fit",
        "X_val",
        "y_val",
        "X_test",
        "y_test",
        "validation_predictions",
        "test_predictions",
        "manifest",
    ):
        assert (tmp_path / artifacts["paths"][key]).is_file()

    manifest = json.loads(
        (tmp_path / artifacts["paths"]["manifest"]).read_text(encoding="utf-8")
    )
    assert manifest["run"]["scenario_id"] == out["scenario_id"]
    assert manifest["run"]["threshold_metric"] == "f1"
    assert "reproducibility/f1/models/model_final.pkl" in manifest["files_sha256"]

    test_predictions = pd.read_parquet(
        tmp_path / artifacts["paths"]["test_predictions"]
    )
    assert {"__target__", "__y_prob__", "__threshold__", "__y_pred__"}.issubset(
        test_predictions.columns
    )

    loaded_bundle = load_reproducibility_bundle(bundle_dir)
    assert hasattr(loaded_bundle["model_final"], "predict_proba")
    assert loaded_bundle["X_test"].shape[0] == out["splits"]["n_test"]
    assert loaded_bundle["y_test"].shape[0] == out["splits"]["n_test"]


def test_run_scenario_fast_mode_with_cv_override(tmp_path):
    """Modo A: CV com validador simples; limiar após o melhor trial."""
    X, y = _synthetic_pearls_like_frame(n_train=80, n_test=40)
    cfg = OrchestrationConfig(
        scenario_id="test_fast",
        model_name="logistic",
        n_trials=2,
        fast_mode=True,
        cv_scoring="f1",
        cv_override=StratifiedKFold(n_splits=2, shuffle=True, random_state=42),
        threshold_metric="mcc",
        output_dir=tmp_path,
    )
    out = run_scenario(cfg, X, y)
    assert out["fast_mode"] is True
    assert out["orchestration_mode"] == "A"
    assert out["use_full_train_in_optuna"] is False
    assert out["scenario_id"] == "test_fast_mcc"
    assert out["test_metrics"]["threshold"] == out["threshold"]
    assert (tmp_path / "result_mcc.json").is_file()


def test_orchestration_config_rejects_unknown_threshold_metric():
    with pytest.raises(ValidationError):
        OrchestrationConfig(model_name="logistic", threshold_metric="auc_pr")


def test_orchestration_config_rejects_mode_c_with_fast_mode():
    with pytest.raises(ValidationError, match="incompatível"):
        OrchestrationConfig(
            model_name="logistic",
            fast_mode=True,
            use_full_train_in_optuna=True,
        )


def test_orchestration_config_requires_output_dir_for_reproducibility_artifacts():
    with pytest.raises(ValidationError, match="requer output_dir"):
        OrchestrationConfig(
            model_name="logistic",
            save_reproducibility_artifacts=True,
        )


def test_run_scenario_mode_c_smoke(tmp_path, caplog):
    """Modo C segue disponível, mas deve sinalizar que é experimental."""
    X, y = _synthetic_pearls_like_frame(n_train=80, n_test=40)
    cfg = OrchestrationConfig(
        scenario_id="test_mode_c",
        model_name="logistic",
        n_trials=2,
        fast_mode=False,
        use_full_train_in_optuna=True,
        threshold_metric="f1",
        output_dir=tmp_path,
    )
    out = run_scenario(cfg, X, y)
    assert out["orchestration_mode"] == "C"
    assert out["use_full_train_in_optuna"] is True
    assert out["scenario_id"] == "test_mode_c_f1_c"
    assert (tmp_path / "result_f1.json").is_file()
    assert "experimental e não recomendada" in caplog.text


def test_run_scenario_unknown_model_raises():
    X, y = _synthetic_pearls_like_frame(n_train=20, n_test=10)
    cfg = OrchestrationConfig(
        scenario_id="bad",
        model_name="nao_existe",
        n_trials=1,
    )
    with pytest.raises(KeyError, match="desconhecido"):
        run_scenario(cfg, X, y)


def test_run_scenario_calibration_uses_fit_model_for_val_and_full_train_for_test():
    """Val usa modelo ajustado em X_fit; teste usa modelo final ajustado em X_train."""
    X, y = _synthetic_pearls_like_frame(n_train=80, n_test=40)
    cfg = OrchestrationConfig(
        scenario_id="test_align",
        model_name="logistic",
        n_trials=1,
        fast_mode=False,
        threshold_metric="f1",
    )
    captured: dict[str, np.ndarray] = {}

    def _wrap_eval(
        y_val: Any,
        y_probs_val: Any,
        y_test: Any,
        y_probs_test: Any,
        metric: str = "mcc",
        *,
        beta: float = 2.0,
        cost_ratio: float = 10.0,
    ) -> dict[str, Any]:
        captured["y_probs_val"] = np.asarray(y_probs_val, dtype=float).copy()
        captured["y_probs_test"] = np.asarray(y_probs_test, dtype=float).copy()
        return evaluate_test_with_calibrated_threshold(
            y_val,
            y_probs_val,
            y_test,
            y_probs_test,
            metric=metric,
            beta=beta,
            cost_ratio=cost_ratio,
        )

    with patch(
        "src.modeling.orchestration.runner.evaluate_test_with_calibrated_threshold",
        side_effect=_wrap_eval,
    ):
        out = run_scenario(cfg, X, y)

    assert out["orchestration_mode"] == "B"
    assert out["use_full_train_in_optuna"] is False

    X_train, y_train, _X_test, _y_test, X_fit, y_fit, X_val, _y_val = (
        build_train_val_for_orchestrator(
            X,
            y,
            date_col=cfg.date_col,
            n_val_quarters=cfg.n_val_quarters,
        )
    )
    reg = get_registered_model("logistic")
    model_val = reg.build(out["best_params"])
    model_val.fit(X_fit, y_fit)
    assert np.allclose(
        model_val.predict_proba(X_val)[:, 1],
        captured["y_probs_val"],
        rtol=1e-5,
        atol=1e-8,
    )

    model_test = reg.build(out["best_params"])
    model_test.fit(X_train, y_train)
    assert np.allclose(
        model_test.predict_proba(_X_test)[:, 1],
        captured["y_probs_test"],
        rtol=1e-5,
        atol=1e-8,
    )


def test_run_scenario_falls_back_when_best_trial_breaks_on_final_refit():
    X, y = _synthetic_pearls_like_frame(n_train=80, n_test=40)
    cfg = OrchestrationConfig(
        scenario_id="test_gam_fallback",
        model_name="logistic",
        n_trials=2,
        fast_mode=False,
        threshold_metric="f1",
    )

    class FakeStudy:
        def __init__(self):
            dist_splines = optuna.distributions.IntDistribution(5, 25)
            dist_lam = optuna.distributions.FloatDistribution(0.5, 10.0, log=True)
            self.trials = [
                optuna.trial.create_trial(
                    params={"n_splines": 8, "lam": 6.8},
                    distributions={"n_splines": dist_splines, "lam": dist_lam},
                    value=0.90,
                ),
                optuna.trial.create_trial(
                    params={"n_splines": 6, "lam": 7.5},
                    distributions={"n_splines": dist_splines, "lam": dist_lam},
                    value=0.85,
                ),
            ]
            self.trials[0]._number = 0
            self.trials[1]._number = 1
            self.best_trial = self.trials[0]
            self.best_value = float(self.best_trial.value)

        @property
        def best_params(self):
            return dict(self.best_trial.params)

        def optimize(self, objective, n_trials):
            return None

    class FakePipeline:
        fit_calls_by_spline: dict[int, int] = {}

        def __init__(self, params):
            self.params = dict(params or {})
            self.was_fit = False

        def fit(self, X_fit, y_fit):
            spline = self.params["n_splines"]
            FakePipeline.fit_calls_by_spline[spline] = (
                FakePipeline.fit_calls_by_spline.get(spline, 0) + 1
            )
            if spline == 8 and FakePipeline.fit_calls_by_spline[spline] >= 2:
                raise RuntimeError("forced final refit failure")
            self.was_fit = True
            return self

        def predict_proba(self, X_pred):
            assert self.was_fit is True
            return np.tile(np.array([[0.4, 0.6]]), (len(X_pred), 1))

    reg = RegisteredModel(
        key="gam",
        build=lambda params=None: FakePipeline(params),
        param_space=lambda trial: {},
    )

    with (
        patch(
            "src.modeling.orchestration.runner.get_registered_model",
            return_value=reg,
        ),
        patch(
            "src.modeling.orchestration.runner.optuna.create_study",
            return_value=FakeStudy(),
        ),
    ):
        out = run_scenario(cfg, X, y)

    assert out["best_params"] == {"n_splines": 6, "lam": 7.5}
    assert out["selected_trial_number"] == 1
    assert out["selected_trial_value"] == pytest.approx(0.85)


def test_resolve_param_space_fn_uses_fast_profile_for_gam(monkeypatch):
    reg = RegisteredModel(
        key="gam",
        build=lambda params=None: params,
        param_space=lambda trial: {"default": True},
    )
    cfg = OrchestrationConfig(
        model_name="gam",
        gam_fast_profile=True,
    )
    sentinel = object()

    monkeypatch.setattr("src.modeling.models.gam.get_fast_param_space", sentinel)

    assert _resolve_param_space_fn(reg, cfg) is sentinel


def test_run_scenario_serializes_reduction_config_dataclass(tmp_path):
    """Garante que `run_scenario` serializa `ReductionConfig` (dataclass) em JSON."""
    from src.modeling.features.reduction import ReductionConfig
    from src.modeling.orchestration.artifacts import orchestration_result_filename

    X, y = _synthetic_pearls_like_frame(n_train=80, n_test=40)
    reduction_cfg = ReductionConfig(
        enabled=True,
        strategy="pca",
        grouping="pearls_groups",
        n_components={"P": 1, "E": 1, "default": 1},
        max_features_to_keep={"P": 2, "E": 2, "default": 2},
        correlation_threshold=0.90,
    )
    cfg = OrchestrationConfig(
        scenario_id="test_reduction_serial",
        model_name="logistic",
        n_trials=1,
        fast_mode=False,
        threshold_metric="f1",
        reduction_config=reduction_cfg,
        output_dir=tmp_path,
    )

    out = run_scenario(cfg, X, y)

    assert isinstance(out["reduction_config"], dict)
    assert out["reduction_config"]["enabled"] is True
    assert out["reduction_config"]["strategy"] == "pca"
    assert out["reduction_config"]["grouping"] == "pearls_groups"
    assert out["reduction_config"]["correlation_threshold"] == pytest.approx(0.90)
    assert out["reduction_config"]["n_components"] == {"P": 1, "E": 1, "default": 1}

    result_path = tmp_path / orchestration_result_filename("f1")
    assert result_path.is_file()
    saved = json.loads(result_path.read_text(encoding="utf-8"))
    assert saved["reduction_config"] == out["reduction_config"]
