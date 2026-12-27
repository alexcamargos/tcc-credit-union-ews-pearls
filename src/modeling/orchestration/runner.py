"""Orquestrador: tuning Optuna + calibração de limiar (modos A / B / C)."""

from __future__ import annotations

import logging
import pickle
from dataclasses import asdict
from datetime import datetime, timezone
from typing import Any

import numpy as np
import optuna
import pandas as pd
from optuna.samplers import TPESampler
from optuna.trial import TrialState

from src.modeling.evaluation.metric_names import RESULT_SCHEMA_VERSION
from src.modeling.evaluation.metrics import (
    evaluate_test_with_calibrated_threshold,
    optimize_threshold,
)
from src.modeling.optimization.tuner import optimize_hyperparameters
from src.modeling.orchestration.artifacts import (
    effective_orchestration_scenario_id,
    orchestration_result_filename,
    save_orchestration_json,
)
from src.modeling.orchestration.config import OrchestrationConfig
from src.modeling.orchestration.registry import RegisteredModel, get_registered_model
from src.modeling.orchestration.reproducibility import save_reproducibility_bundle
from src.modeling.orchestration.splits import (
    build_train_val_for_orchestrator,
    default_cv_for_fast_mode,
)

logger = logging.getLogger(__name__)


def _build_model(
    reg: RegisteredModel,
    params: dict[str, Any],
    reduction_config,
):
    """Constrói pipelines mantendo compatibilidade com builders antigos."""
    try:
        return reg.build(params, reduction_config=reduction_config)
    except TypeError as exc:
        if "reduction_config" not in str(exc):
            raise
        return reg.build(params)


def _resolve_param_space_fn(
    reg: RegisteredModel,
    config: OrchestrationConfig,
):
    """Resolve a função de espaço de busca Optuna para o cenário atual."""
    if config.gam_fast_profile and reg.key == "gam":
        from src.modeling.models import gam

        return gam.get_fast_param_space
    return reg.param_space


def _params_with_random_state(
    reg: RegisteredModel,
    params: dict[str, Any],
    random_state: int,
) -> dict[str, Any]:
    """Inclui ``random_state`` nos hiperparâmetros para estimadores que o suportam.

    O wrapper GAM (:mod:`src.modeling.models.gam`) não expõe ``random_state``; não mesclamos.
    """
    out = dict(params)
    if reg.key != "gam":
        out["random_state"] = random_state
    return out


def _orchestration_mode_label(config: OrchestrationConfig) -> str:
    """Retorna o rótulo A, B ou C do modo de orquestração."""
    if config.fast_mode:
        return "A"
    if config.use_full_train_in_optuna:
        return "C"
    return "B"


def _threshold_objective_value(
    metric: str,
    raw_score: float,
) -> float:
    """Converte métrica de ``optimize_threshold`` em valor a maximizar no Optuna."""
    if metric == "cost":
        # A métrica de custo é minimizada; o Optuna maximiza o negativo.
        return -float(raw_score)
    v = float(raw_score)
    if np.isnan(v) or np.isinf(v):
        return 0.0
    return v


def _iter_ranked_trial_params(
    study: optuna.Study,
    reg: RegisteredModel,
    random_state: int,
):
    """Itera trials completos, finitos e ordenados do melhor para o pior."""
    ranked_trials = sorted(
        (
            trial
            for trial in study.trials
            if trial.state == TrialState.COMPLETE
            and trial.value is not None
            and np.isfinite(float(trial.value))
        ),
        key=lambda trial: float(trial.value),
        reverse=True,
    )
    for trial in ranked_trials:
        yield trial, _params_with_random_state(
            reg,
            dict(trial.params),
            random_state,
        )


def _fit_best_stable_models(
    *,
    study: optuna.Study,
    reg: RegisteredModel,
    random_state: int,
    X_fit: pd.DataFrame,
    y_fit: pd.Series,
    X_train: pd.DataFrame,
    y_train: pd.Series,
    reduction_config,
):
    """Seleciona o melhor trial que refita nos modelos de calibração e teste."""
    last_error: Exception | None = None

    for trial, params in _iter_ranked_trial_params(study, reg, random_state):
        try:
            model_for_threshold = _build_model(reg, params, reduction_config)
            model_for_threshold.fit(X_fit, y_fit)

            model_final = _build_model(reg, params, reduction_config)
            model_final.fit(X_train, y_train)

            if trial.number != study.best_trial.number:
                logger.warning(
                    "Melhor trial do Optuna não refitou com segurança; usando trial %s "
                    "no lugar do trial %s para o modelo final.",
                    trial.number,
                    study.best_trial.number,
                )
            return params, model_for_threshold, model_final, trial
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            logger.warning(
                "Ignorando trial %s durante refit final: %s",
                trial.number,
                exc,
            )

    if last_error is not None:
        raise RuntimeError(
            "Nenhum trial válido conseguiu ajustar o modelo de calibração e o "
            f"modelo final. Último erro: {last_error}"
        ) from last_error
    raise RuntimeError(
        "Nenhum trial válido com score finito foi encontrado para refit final."
    )


def run_scenario(
    config: OrchestrationConfig,
    X: pd.DataFrame,
    y: pd.Series,
) -> dict[str, Any]:
    """Executa um cenário completo: splits → Optuna → limiar na validação → métricas no teste.

    - **Modo B** (``fast_mode=False``, ``use_full_train_in_optuna=False``, padrão): cada trial
      ajusta em ``(X_fit, y_fit)`` e maximiza a métrica de limiar em ``(X_val, y_val)``.
    - **Modo C** (``fast_mode=False``, ``use_full_train_in_optuna=True``): cada trial ajusta em
      ``(X_train, y_train)`` (mesmo volume do modelo final) e maximiza a mesma métrica em
      ``(X_val, y_val)``; mais custoso e **experimental/não recomendado** para a avaliação
      principal, pois a validação do tuning deixa de ser estritamente fora da amostra.
      Incompatível com modo A.
    - **Modo A** (``fast_mode=True``): Optuna maximiza métrica de CV em ``(X_fit, y_fit)`` com
      limiar implícito; depois calibra-se o limiar na validação temporal.

    Após o estudo, o **limiar** usa ``predict_proba(X_val)`` de um modelo treinado
    apenas em ``(X_fit, y_fit)``, preservando ``X_val`` como bloco de calibração
    fora da amostra. A avaliação final no teste usa um novo modelo treinado em
    ``(X_train, y_train)`` completo.

    O conjunto de teste nunca entra na escolha de hiperparâmetros nem do limiar.
    """
    reg = get_registered_model(config.model_name)
    (
        X_train,
        y_train,
        X_test,
        y_test,
        X_fit,
        y_fit,
        X_val,
        y_val,
    ) = build_train_val_for_orchestrator(
        X,
        y,
        date_col=config.date_col,
        n_val_quarters=config.n_val_quarters,
        gap_quarters=config.val_gap_quarters,
    )

    if config.fast_mode:
        cv = (
            config.cv_override
            if config.cv_override is not None
            else default_cv_for_fast_mode()
        )
        param_space_fn = _resolve_param_space_fn(reg, config)
        study = optimize_hyperparameters(
            model_builder=lambda params: _build_model(
                reg, params, config.reduction_config
            ),
            param_space=param_space_fn,
            X=X_fit,
            y=y_fit,
            n_trials=config.n_trials,
            scoring=config.cv_scoring,
            cv=cv,
            score_aggregation=config.score_aggregation,
            seed=config.random_state,
        )
    else:
        if config.use_full_train_in_optuna:
            logger.warning(
                "Modo C ativado (use_full_train_in_optuna=True): configuração "
                "experimental e não recomendada para a avaliação principal, "
                "pois X_val fica contido em X_train durante o tuning."
            )
        X_tune, y_tune = (
            (X_train, y_train) if config.use_full_train_in_optuna else (X_fit, y_fit)
        )
        param_space_fn = _resolve_param_space_fn(reg, config)

        def objective(trial: optuna.Trial) -> float:
            params = param_space_fn(trial)
            model = _build_model(
                reg,
                _params_with_random_state(reg, params, config.random_state),
                config.reduction_config,
            )
            try:
                model.fit(X_tune, y_tune)
                y_probs = model.predict_proba(X_val)[:, 1]
                _, val_score = optimize_threshold(
                    y_val,
                    y_probs,
                    metric=config.threshold_metric,
                    beta=config.threshold_beta,
                    cost_ratio=config.cost_ratio,
                )
                return _threshold_objective_value(config.threshold_metric, val_score)
            except Exception as e:
                logger.warning("Trial falhou: %s", e)
                return float("-inf")

        study = optuna.create_study(
            direction="maximize",
            sampler=TPESampler(seed=config.random_state),
        )
        study.optimize(objective, n_trials=config.n_trials)

    best_params, model_for_threshold, model_final, selected_trial = (
        _fit_best_stable_models(
            study=study,
            reg=reg,
            random_state=config.random_state,
            X_fit=X_fit,
            y_fit=y_fit,
            X_train=X_train,
            y_train=y_train,
            reduction_config=config.reduction_config,
        )
    )
    y_probs_val = model_for_threshold.predict_proba(X_val)[:, 1]

    y_probs_test = model_final.predict_proba(X_test)[:, 1]

    test_block = evaluate_test_with_calibrated_threshold(
        y_val,
        y_probs_val,
        y_test,
        y_probs_test,
        metric=config.threshold_metric,
        beta=config.threshold_beta,
        cost_ratio=config.cost_ratio,
    )

    scenario_id_out = effective_orchestration_scenario_id(
        config.scenario_id,
        config.threshold_metric,
        use_full_train_in_optuna=config.use_full_train_in_optuna,
    )
    mode_label = _orchestration_mode_label(config)

    result: dict[str, Any] = {
        "result_schema_version": RESULT_SCHEMA_VERSION,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "scenario_id": scenario_id_out,
        "orchestration_mode": mode_label,
        "use_full_train_in_optuna": config.use_full_train_in_optuna,
        "model_name": config.model_name,
        "fast_mode": config.fast_mode,
        "best_params": best_params,
        "study_best_value": study.best_value,
        "selected_trial_number": selected_trial.number,
        "selected_trial_value": float(selected_trial.value),
        "study_best_value_note": (
            "Para threshold_metric='cost', o Optuna maximiza -custo (valores mais altos são melhores)."
            if not config.fast_mode and config.threshold_metric == "cost"
            else None
        ),
        "threshold_metric": config.threshold_metric,
        "threshold": test_block["threshold"],
        "validation_score_at_calibration": test_block[
            "validation_score_at_calibration"
        ],
        "test_metrics": test_block["test_metrics"],
        "n_trials": config.n_trials,
        "random_state": config.random_state,
        "gam_fast_profile": config.gam_fast_profile,
        "reduction_config": (
            asdict(config.reduction_config)
            if config.reduction_config is not None
            else None
        ),
        "splits": {
            "n_train": int(len(X_train)),
            "n_test": int(len(X_test)),
            "n_fit": int(len(X_fit)),
            "n_val": int(len(X_val)),
        },
        "reproducibility_artifacts": None,
    }

    if config.output_dir is not None:
        config.output_dir.mkdir(parents=True, exist_ok=True)
        if config.save_reproducibility_artifacts:
            result["reproducibility_artifacts"] = save_reproducibility_bundle(
                output_dir=config.output_dir,
                result=result,
                model_for_threshold=model_for_threshold,
                model_final=model_final,
                X_train=X_train,
                y_train=y_train,
                X_test=X_test,
                y_test=y_test,
                X_fit=X_fit,
                y_fit=y_fit,
                X_val=X_val,
                y_val=y_val,
                y_probs_val=y_probs_val,
                y_probs_test=y_probs_test,
                threshold=float(test_block["threshold"]),
            )
        out = config.output_dir / orchestration_result_filename(config.threshold_metric)
        save_orchestration_json(out, result)
        if config.save_study_pickle:
            pkl = config.output_dir / "study.pkl"
            pkl.write_bytes(pickle.dumps(study))

    return result
