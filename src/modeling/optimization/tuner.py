"""Configuração Optuna para otimização de hiperparâmetros."""

from typing import Any, Callable, Dict, Literal, Optional, Union

import numpy as np
import optuna
import pandas as pd
from optuna.samplers import TPESampler

from src.modeling.config import RANDOM_STATE
from sklearn.metrics import (
    average_precision_score,
    balanced_accuracy_score,
    confusion_matrix,
    fbeta_score,
    f1_score,
    make_scorer,
    matthews_corrcoef,
    roc_auc_score,
)
from sklearn.model_selection import BaseCrossValidator, cross_val_score

from src.modeling.data.split import WalkForwardPurgedSplit


def _gmean_binary(y_true, y_pred) -> float:
    """G-mean (raiz de TPR × TNR) para classificação binária."""
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    if cm.size != 4:
        return 0.0
    tn, fp, fn, tp = cm.ravel()
    tpr = tp / (tp + fn) if (tp + fn) else 0.0
    tnr = tn / (tn + fp) if (tn + fp) else 0.0
    return float(np.sqrt(max(tpr * tnr, 0.0)))


def _resolve_scorer(scoring: Union[str, Callable]) -> Any:
    """Resolve uma string ou callable para scorer compatível com scikit-learn.

    Args:
        scoring: Nome da métrica ou scorer customizado.

    Returns:
        Scorer compatível com scikit-learn.
    """
    if not isinstance(scoring, str):
        return scoring or make_scorer(f1_score, zero_division=0)

    scoring = scoring.lower()
    if scoring == "f1":
        return make_scorer(f1_score, zero_division=0)
    elif scoring == "f2":
        return make_scorer(fbeta_score, beta=2, zero_division=0)
    elif scoring == "fbeta":
        return make_scorer(fbeta_score, beta=2, zero_division=0)
    elif scoring == "pr_auc":
        return make_scorer(average_precision_score, response_method="predict_proba")
    elif scoring == "mcc":
        return make_scorer(matthews_corrcoef)
    elif scoring == "gmean":
        return make_scorer(_gmean_binary)
    elif scoring == "balanced_accuracy":
        return make_scorer(balanced_accuracy_score)
    elif scoring == "roc_auc":
        return make_scorer(roc_auc_score, response_method="predict_proba")
    else:
        # Permite que o scikit-learn tente resolver nomes nativos não listados acima.
        return scoring


def optimize_hyperparameters(
    model_builder: Callable[[Dict[str, Any]], Any],
    param_space: Callable[[optuna.Trial], Dict[str, Any]],
    X: pd.DataFrame,
    y: pd.Series,
    n_trials: int = 50,
    scoring: Union[str, Any] = "f1",
    cv: Optional[BaseCrossValidator] = None,
    score_aggregation: Literal["mean", "median"] = "mean",
    seed: int | None = None,
) -> optuna.Study:
    """Otimiza hiperparâmetros usando Optuna.

    Args:
        model_builder: Callable que recebe parâmetros e devolve um estimador scikit-learn.
        param_space: Callable que define o espaço de busca do Optuna.
        X: Dados de atributos.
        y: Rótulos do alvo.
        n_trials: Número de trials.
        scoring: Métrica (`f1`, `f2`, `fbeta`, `pr_auc`, `mcc`,
            `gmean`, `balanced_accuracy`, `roc_auc`) ou scorer customizado.
        cv: Validador sklearn (padrão: :class:`WalkForwardPurgedSplit` com vários folds).
        score_aggregation: Como agregar as métricas dos folds ('mean' ou 'median').
        seed: Semente do :class:`~optuna.samplers.TPESampler` (padrão: :data:`RANDOM_STATE`).

    Returns:
        Estudo Optuna concluído.
    """
    rng_seed = RANDOM_STATE if seed is None else seed
    metric_scorer = _resolve_scorer(scoring)

    cv_fold = cv if cv is not None else WalkForwardPurgedSplit()

    def aggregate(scores: np.ndarray) -> float:
        if score_aggregation == "median":
            return float(np.median(scores))
        return float(np.mean(scores))

    def objective(trial):
        """Executa um trial Optuna e devolve o score agregado."""
        params = param_space(trial)
        model = model_builder(params)

        try:
            scores = cross_val_score(
                model, X, y, cv=cv_fold, scoring=metric_scorer, error_score=0.0
            )
            return aggregate(scores)
        except Exception as e:
            import logging

            logging.warning(
                f"Trial falhou com erro: {str(e)}. Retornando -inf para impedir "
                "que o trial inválido seja selecionado como melhor."
            )
            return float("-inf")

    study = optuna.create_study(
        direction="maximize",
        sampler=TPESampler(seed=rng_seed),
    )
    study.optimize(objective, n_trials=n_trials)

    return study
