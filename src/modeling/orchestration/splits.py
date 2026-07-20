"""Splits temporais para o orquestrador (treino/teste purgado + treino ajuste/validação)."""

from __future__ import annotations

import pandas as pd
from sklearn.model_selection import BaseCrossValidator

from src.modeling.config import INSOLVENCY_IDENTIFICATION_QUARTERS
from src.modeling.data.split import PurgedWalkForwardSplit
from src.modeling.evaluation.metrics import temporal_train_val_split_for_threshold


def purged_train_test_indices(X: pd.DataFrame) -> tuple[pd.Index, pd.Index]:
    """Índices de treino e teste segundo :class:`PurgedWalkForwardSplit`."""
    splitter = PurgedWalkForwardSplit()
    train_idx, test_idx = next(splitter.split(X))
    return X.index[train_idx], X.index[test_idx]


def build_train_val_for_orchestrator(
    X: pd.DataFrame,
    y: pd.Series,
    *,
    date_col: str,
    n_val_quarters: int,
    gap_quarters: int = INSOLVENCY_IDENTIFICATION_QUARTERS,
) -> tuple[
    pd.DataFrame,
    pd.Series,
    pd.DataFrame,
    pd.Series,
    pd.DataFrame,
    pd.Series,
    pd.DataFrame,
    pd.Series,
]:
    """Particiona ``X``, ``y`` em treino/teste (purgado) e em ajuste/validação no treino.

    Returns:
        Tupla ``(X_train, y_train, X_test, y_test, X_fit, y_fit, X_val, y_val)``.
    """
    train_ix, test_ix = purged_train_test_indices(X)
    X_train = X.loc[train_ix]
    y_train = y.loc[train_ix]
    X_test = X.loc[test_ix]
    y_test = y.loc[test_ix]

    X_fit, y_fit, X_val, y_val = temporal_train_val_split_for_threshold(
        X_train,
        y_train,
        date_col,
        n_val_quarters=n_val_quarters,
        gap_quarters=gap_quarters,
    )
    return X_train, y_train, X_test, y_test, X_fit, y_fit, X_val, y_val


def default_cv_for_fast_mode() -> BaseCrossValidator:
    """Validador CV usado no fast_mode quando o config não sobrescreve."""
    from src.modeling.data.split import WalkForwardPurgedSplit

    return WalkForwardPurgedSplit()
