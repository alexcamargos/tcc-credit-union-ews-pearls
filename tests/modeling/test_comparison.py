"""Testes de agregação de arquivos de resultado do orquestrador."""

import json

import pandas as pd

from src.modeling.orchestration.comparison import (
    iter_result_json_paths,
    load_result_flat,
    runs_to_dataframe,
)


def test_runs_to_dataframe_two_models(tmp_path):
    d1 = tmp_path / "logistic_mcc"
    d2 = tmp_path / "xgboost_mcc"
    d1.mkdir()
    d2.mkdir()

    (d1 / "result.json").write_text(
        json.dumps(
            {
                "scenario_id": "s1",
                "model_name": "logistic",
                "fast_mode": False,
                "threshold_metric": "mcc",
                "threshold": 0.5,
                "validation_score_at_calibration": 0.3,
                "study_best_value": 0.3,
                "n_trials": 10,
                "test_metrics": {
                    "roc_auc": 0.8,
                    "f1": 0.2,
                    "precision": 0.3,
                    "recall": 0.15,
                },
                "splits": {"n_train": 100, "n_test": 20},
                "best_params": {"C": 1.0},
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (d2 / "result.json").write_text(
        json.dumps(
            {
                "scenario_id": "s1",
                "model_name": "xgboost",
                "fast_mode": False,
                "threshold_metric": "mcc",
                "threshold": 0.4,
                "validation_score_at_calibration": 0.35,
                "study_best_value": 0.35,
                "n_trials": 20,
                "test_metrics": {
                    "roc_auc": 0.82,
                    "f1": 0.22,
                    "precision": 0.31,
                    "recall": 0.16,
                },
                "splits": {"n_train": 100, "n_test": 20},
                "best_params": {"max_depth": 3},
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    df = runs_to_dataframe(tmp_path)
    assert len(df) == 2
    assert set(df["model_name"].tolist()) == {"logistic", "xgboost"}
    assert "test_roc_auc" in df.columns
    assert df["test_roc_auc"].max() == 0.82


def test_load_result_flat_includes_path(tmp_path):
    p = tmp_path / "result.json"
    p.write_text(
        json.dumps(
            {
                "scenario_id": "x",
                "model_name": "tree",
                "test_metrics": {"roc_auc": 0.7},
                "splits": {},
            }
        ),
        encoding="utf-8",
    )
    row = load_result_flat(p)
    assert row["test_roc_auc"] == 0.7
    assert row["result_path"] == str(p.resolve())


def test_runs_to_dataframe_includes_result_metric_json(tmp_path):
    """Arquivos ``result_{métrica}.json`` entram na agregação (padrão novo)."""
    d = tmp_path / "run_a"
    d.mkdir()
    (d / "result_mcc.json").write_text(
        json.dumps(
            {
                "scenario_id": "exp_mcc",
                "model_name": "logistic",
                "fast_mode": False,
                "threshold_metric": "mcc",
                "threshold": 0.6,
                "validation_score_at_calibration": 0.2,
                "study_best_value": 0.2,
                "n_trials": 5,
                "test_metrics": {"roc_auc": 0.75, "f1": 0.1},
                "splits": {"n_train": 50, "n_test": 10},
                "best_params": {"C": 1.0},
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    df = runs_to_dataframe(tmp_path)
    assert len(df) == 1
    assert df.iloc[0]["scenario_id"] == "exp_mcc"
    assert df.iloc[0]["test_roc_auc"] == 0.75
    paths = list(iter_result_json_paths(tmp_path))
    assert len(paths) == 1
    assert paths[0].name == "result_mcc.json"


def test_runs_to_dataframe_empty_dir(tmp_path):
    empty = tmp_path / "no_json"
    empty.mkdir()
    df = runs_to_dataframe(empty)
    assert isinstance(df, pd.DataFrame)
    assert df.empty
