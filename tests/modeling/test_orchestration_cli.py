"""Testes do parsing e dos padrões da CLI de orquestração."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from src.modeling.orchestration import cli
from src.modeling.evaluation.metric_names import THRESHOLD_METRIC_CHOICES


def test_resolve_models_excludes_gam_from_all_by_default():
    registered = {"logistic", "tree", "random_forest", "xgboost", "gam"}
    resolved = cli._resolve_models(["all"], registered)
    assert resolved == ["logistic", "tree", "random_forest", "xgboost"]


def test_resolve_models_keeps_gam_when_explicit():
    registered = {"logistic", "tree", "random_forest", "xgboost", "gam"}
    resolved = cli._resolve_models(["all", "gam"], registered)
    assert resolved == ["logistic", "tree", "random_forest", "xgboost", "gam"]


def test_build_reduction_config_from_parser():
    parser = cli._build_parser()
    args = parser.parse_args(
        [
            "--reduction-strategy",
            "pca",
            "--reduction-grouping",
            "pearls_groups",
            "--reduction-components",
            "P:1,E:2,default:1",
            "--reduction-max-features",
            "P:2,E:3,default:2",
            "--reduction-correlation-threshold",
            "0.9",
            "--reduction-groups",
            "P",
            "E",
        ]
    )

    config = cli._build_reduction_config(args)

    assert config is not None
    assert config.enabled is True
    assert config.grouping == "pearls_groups"
    assert config.n_components == {"P": 1.0, "E": 2.0, "default": 1.0}
    assert config.max_features_to_keep == {"P": 2, "E": 3, "default": 2}
    assert config.groups == ("P", "E")


def test_parser_accepts_reproducibility_artifacts_flag():
    parser = cli._build_parser()
    args = parser.parse_args(["--save-reproducibility-artifacts"])

    assert args.save_reproducibility_artifacts is True


def test_build_reduction_config_uses_gam_fast_profile_defaults():
    parser = cli._build_parser()
    args = parser.parse_args(["--gam-fast-profile"])

    config = cli._build_reduction_config(args)

    assert config == cli.DEFAULT_GAM_FAST_REDUCTION


def test_normalize_metrics_supports_all():
    assert cli._normalize_metrics(["all"]) == sorted(THRESHOLD_METRIC_CHOICES)


def test_normalize_metrics_supports_all_mixed_with_explicit_values():
    assert cli._normalize_metrics(["mcc", "all", "cost"]) == [
        "mcc",
        "balanced_accuracy",
        "cost",
        "f1",
        "fbeta",
        "gmean",
        "recall",
    ]


def test_main_default_models_skip_gam(monkeypatch, tmp_path):
    dataset = pd.DataFrame(
        {
            "data_base": pd.to_datetime(["2020-03-31", "2020-06-30"]),
            "target": [0, 1],
            "pearls_P1": [0.1, 0.2],
        }
    )
    called_models: list[str] = []

    class FakeLoader:
        def __init__(self, dataset_path=None):
            self.dataset_path = dataset_path

        def load_data(self, only_pearls=True):
            return dataset.copy()

    monkeypatch.setattr(cli, "BaseDataLoader", FakeLoader)
    monkeypatch.setattr(
        cli,
        "list_registered_models",
        lambda: ["logistic", "tree", "random_forest", "xgboost", "gam"],
    )
    monkeypatch.setattr(
        cli,
        "run_scenario",
        lambda cfg, X, y: called_models.append(cfg.model_name)
        or {"scenario_id": cfg.scenario_id},
    )
    monkeypatch.setattr(cli, "runs_to_dataframe", lambda output_root: pd.DataFrame())
    monkeypatch.setattr(
        sys,
        "argv",
        ["orchestration", "--output-root", str(tmp_path)],
    )

    cli.main()

    assert called_models == ["logistic", "tree", "random_forest", "xgboost"]


def test_main_passes_reduction_config_and_explicit_gam(monkeypatch, tmp_path):
    dataset = pd.DataFrame(
        {
            "data_base": pd.to_datetime(["2020-03-31", "2020-06-30"]),
            "target": [0, 1],
            "pearls_P1": [0.1, 0.2],
            "pearls_P2": [0.2, 0.3],
        }
    )
    captured: list[tuple[str, object]] = []

    class FakeLoader:
        def __init__(self, dataset_path=None):
            self.dataset_path = dataset_path

        def load_data(self, only_pearls=True):
            return dataset.copy()

    monkeypatch.setattr(cli, "BaseDataLoader", FakeLoader)
    monkeypatch.setattr(
        cli,
        "list_registered_models",
        lambda: ["logistic", "tree", "random_forest", "xgboost", "gam"],
    )
    monkeypatch.setattr(
        cli,
        "run_scenario",
        lambda cfg, X, y: captured.append((cfg.model_name, cfg.reduction_config))
        or {"scenario_id": cfg.scenario_id},
    )
    monkeypatch.setattr(cli, "runs_to_dataframe", lambda output_root: pd.DataFrame())
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "orchestration",
            "--models",
            "gam",
            "--gam-fast-profile",
            "--reduction-strategy",
            "pca",
            "--reduction-grouping",
            "global",
            "--reduction-components",
            "2",
            "--output-root",
            str(tmp_path),
        ],
    )

    cli.main()

    assert len(captured) == 1
    assert captured[0][0] == "gam"
    assert captured[0][1] is not None
    assert captured[0][1].enabled is True
    assert captured[0][1].n_components == 2.0


def test_main_applies_gam_fast_profile_only_to_gam(monkeypatch, tmp_path):
    dataset = pd.DataFrame(
        {
            "data_base": pd.to_datetime(["2020-03-31", "2020-06-30"]),
            "target": [0, 1],
            "pearls_P1": [0.1, 0.2],
            "pearls_P2": [0.2, 0.3],
        }
    )
    captured: list[tuple[str, object, bool]] = []

    class FakeLoader:
        def __init__(self, dataset_path=None):
            self.dataset_path = dataset_path

        def load_data(self, only_pearls=True):
            return dataset.copy()

    monkeypatch.setattr(cli, "BaseDataLoader", FakeLoader)
    monkeypatch.setattr(
        cli,
        "list_registered_models",
        lambda: ["logistic", "tree", "random_forest", "xgboost", "gam"],
    )
    monkeypatch.setattr(
        cli,
        "run_scenario",
        lambda cfg, X, y: captured.append(
            (cfg.model_name, cfg.reduction_config, cfg.gam_fast_profile)
        )
        or {"scenario_id": cfg.scenario_id},
    )
    monkeypatch.setattr(cli, "runs_to_dataframe", lambda output_root: pd.DataFrame())
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "orchestration",
            "--models",
            "all",
            "gam",
            "--gam-fast-profile",
            "--output-root",
            str(tmp_path),
        ],
    )

    cli.main()

    assert [item[0] for item in captured] == [
        "logistic",
        "tree",
        "random_forest",
        "xgboost",
        "gam",
    ]
    for model_name, reduction_config, gam_fast_profile in captured[:-1]:
        assert model_name != "gam"
        assert reduction_config is None
        assert gam_fast_profile is False
    assert captured[-1][0] == "gam"
    assert captured[-1][1] == cli.DEFAULT_GAM_FAST_REDUCTION
    assert captured[-1][2] is True
