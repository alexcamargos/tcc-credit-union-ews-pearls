"""Auxiliares de nome de arquivo e scenario_id do orquestrador."""

from src.modeling.orchestration.artifacts import (
    effective_orchestration_scenario_id,
    orchestration_result_filename,
)


def test_orchestration_result_filename():
    assert orchestration_result_filename("f1") == "result_f1.json"
    assert (
        orchestration_result_filename("balanced_accuracy")
        == "result_balanced_accuracy.json"
    )


def test_effective_orchestration_scenario_id():
    assert (
        effective_orchestration_scenario_id("pearls_logistic_regression", "f1")
        == "pearls_logistic_regression_f1"
    )
    assert (
        effective_orchestration_scenario_id(
            "pearls_logistic_regression", "f1", use_full_train_in_optuna=True
        )
        == "pearls_logistic_regression_f1_c"
    )
