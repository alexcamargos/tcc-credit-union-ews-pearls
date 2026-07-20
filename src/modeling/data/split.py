"""Utilitários de particionamento temporal para a modelagem.

Inclui holdout temporal único (:class:`PurgedWalkForwardSplit`) e vários folds
(:class:`WalkForwardPurgedSplit`) para CV sem vazamento entre treino e teste.
"""

from __future__ import annotations

from typing import Generator, List, Optional, Tuple, Union

import numpy as np
import pandas as pd
from sklearn.model_selection import BaseCrossValidator

from src.modeling.config import (
    CUTOFF_TRAIN,
    CUTOFF_TEST_START,
    DATE_COL,
    GAP_END,
    GAP_START,
    INSOLVENCY_IDENTIFICATION_QUARTERS,
    WALK_FORWARD_CV_FOLDS,
)

PeriodLike = Union[str, pd.Timestamp, pd.Period]


def parse_quarter_period(value: PeriodLike) -> pd.Period:
    """Converte string (``YYYY-Qn`` ou data), Timestamp ou Period para ``Period('Q')``."""
    if isinstance(value, pd.Period):
        return value.asfreq("Q")
    if isinstance(value, pd.Timestamp):
        return value.to_period("Q")
    s = str(value).strip()
    if "-Q" in s and len(s) <= 8:
        return pd.Period(s, freq="Q")
    return pd.Timestamp(s).to_period("Q")


def validate_purged_holdout_quarters(
    train_end: PeriodLike,
    gap_start: PeriodLike,
    gap_end: PeriodLike,
    test_start: PeriodLike,
    *,
    expected_gap_quarters: int = INSOLVENCY_IDENTIFICATION_QUARTERS,
) -> tuple[pd.Period, pd.Period, pd.Period, pd.Period]:
    """Valida ordem temporal, contiguidade e duração do gap (embargo).

    O gap deve ter exatamente ``expected_gap_quarters`` trimestres (inclusivos),
    começar no trimestre imediatamente após ``train_end`` e terminar imediatamente
    antes de ``test_start``, alinhado à janela de identificação de insolvência.
    """
    te = parse_quarter_period(train_end)
    gs = parse_quarter_period(gap_start)
    ge = parse_quarter_period(gap_end)
    ts = parse_quarter_period(test_start)

    if te >= gs:
        raise ValueError(
            f"train_end ({te}) deve ser estritamente anterior a gap_start ({gs})."
        )
    if ge >= ts:
        raise ValueError(
            f"gap_end ({ge}) deve ser estritamente anterior a test_start ({ts})."
        )

    gap_span = pd.period_range(gs, ge, freq="Q")
    if len(gap_span) != expected_gap_quarters:
        raise ValueError(
            f"O gap deve cobrir exatamente {expected_gap_quarters} trimestres "
            f"(regra de insolvência); obtido {len(gap_span)} entre {gs} e {ge}."
        )

    if gs != te + 1:
        raise ValueError(
            f"gap_start ({gs}) deve ser o trimestre seguinte a train_end ({te}), "
            f"esperado {te + 1}."
        )
    if ts != ge + 1:
        raise ValueError(
            f"test_start ({ts}) deve ser o trimestre seguinte a gap_end ({ge}), "
            f"esperado {ge + 1}."
        )

    return te, gs, ge, ts


class PurgedWalkForwardSplit(BaseCrossValidator):
    """Holdout temporal com gap explícito (embargo de trimestres).

    Treino: ``data_base`` até ``train_end`` (inclusive). Gap: de ``gap_start`` a
    ``gap_end`` (inclusive), **excluído** de treino e teste — alinhado a
    :data:`~src.modeling.config.INSOLVENCY_IDENTIFICATION_QUARTERS`. Teste: a partir de
    ``test_start`` (inclusive). As três regiões são disjuntas por construção validada
    em :func:`validate_purged_holdout_quarters`.
    """

    def __init__(
        self,
        train_end: str = CUTOFF_TRAIN,
        gap_start: str = GAP_START,
        gap_end: str = GAP_END,
        test_start: str = CUTOFF_TEST_START,
        *,
        gap_quarters: int = INSOLVENCY_IDENTIFICATION_QUARTERS,
    ) -> None:
        """Inicializa o split após validar cortes e duração do gap.

        Args:
            train_end: Último trimestre incluso no treino (ex.: ``\"2020-Q4\"`` ou data).
            gap_start: Primeiro trimestre do embargo (nem treino nem teste).
            gap_end: Último trimestre do embargo.
            test_start: Primeiro trimestre do conjunto de teste.
            gap_quarters: Número de trimestres do gap (padrão: regra de insolvência).
        """
        self.train_end = train_end
        self.gap_start = gap_start
        self.gap_end = gap_end
        self.test_start = test_start
        self.gap_quarters = gap_quarters

        (
            self._train_end_p,
            self._gap_start_p,
            self._gap_end_p,
            self._test_start_p,
        ) = validate_purged_holdout_quarters(
            train_end,
            gap_start,
            gap_end,
            test_start,
            expected_gap_quarters=gap_quarters,
        )

    def split(
        self,
        X: pd.DataFrame,
        y: pd.Series = None,
        groups: pd.Series = None,
    ) -> Generator[Tuple[np.ndarray, np.ndarray], None, None]:
        """Gera índices de treino e teste; o gap permanece fora dos dois conjuntos.

        Args:
            X: Dataset com a coluna temporal definida em `DATE_COL`.
            y: Ignorado; existe por compatibilidade com scikit-learn.
            groups: Ignorado; existe por compatibilidade com scikit-learn.

        Yields:
            Tupla com índices de treino e teste.

        Raises:
            ValueError: Se ``DATE_COL`` estiver ausente ou máscaras forem inconsistentes.
        """
        if DATE_COL not in X.columns:
            raise ValueError(f"Coluna de data '{DATE_COL}' ausente em X.")

        dates = pd.to_datetime(X[DATE_COL]).dt.to_period("Q")

        train_mask = dates <= self._train_end_p
        gap_mask = (dates >= self._gap_start_p) & (dates <= self._gap_end_p)
        test_mask = dates >= self._test_start_p

        if (
            (train_mask & gap_mask).any()
            or (gap_mask & test_mask).any()
            or (train_mask & test_mask).any()
        ):
            raise ValueError(
                "Máscaras treino/gap/teste não são disjuntas; verifique os cortes temporais."
            )

        train_indices = np.flatnonzero(np.asarray(train_mask))
        test_indices = np.flatnonzero(np.asarray(test_mask))

        yield train_indices, test_indices

    def get_n_splits(
        self, X: pd.DataFrame = None, y: pd.Series = None, groups: pd.Series = None
    ) -> int:
        """Retorna a quantidade de partições do validador.

        Args:
            X: Ignorado; existe por compatibilidade com scikit-learn.
            y: Ignorado; existe por compatibilidade com scikit-learn.
            groups: Ignorado; existe por compatibilidade com scikit-learn.

        Returns:
            Número de splits, sempre igual a 1.
        """
        return 1


FoldSpec = Tuple[str, str, str]


def validate_walk_forward_cv_fold(
    train_end: PeriodLike,
    test_start: PeriodLike,
    test_end: PeriodLike,
    *,
    expected_gap_quarters: int = INSOLVENCY_IDENTIFICATION_QUARTERS,
) -> tuple[pd.Period, pd.Period, pd.Period]:
    """Valida um fold de CV walk-forward com purge implícito fixo.

    O gap é inferido como todos os trimestres estritamente entre ``train_end`` e
    ``test_start``. Para refletir a janela de identificação de insolvência, ele deve
    conter exatamente ``expected_gap_quarters`` trimestres.
    """
    te_train = parse_quarter_period(train_end)
    ts = parse_quarter_period(test_start)
    te_test = parse_quarter_period(test_end)

    if te_train >= ts:
        raise ValueError(
            f"train_end ({te_train}) deve ser estritamente anterior a test_start ({ts})."
        )
    if ts > te_test:
        raise ValueError(
            f"test_start ({ts}) deve ser anterior ou igual a test_end ({te_test})."
        )

    gap_start = te_train + 1
    gap_end = ts - 1
    gap_span = pd.period_range(gap_start, gap_end, freq="Q")
    if len(gap_span) != expected_gap_quarters:
        raise ValueError(
            f"Fold inválido: esperado gap de {expected_gap_quarters} trimestres "
            f"entre {te_train} e {ts}; obtido {len(gap_span)}."
        )

    return te_train, ts, te_test


class WalkForwardPurgedSplit(BaseCrossValidator):
    """Vários folds temporais com treino expansivo e janela de teste explícita.

    Para cada entrada em ``folds``, o treino inclui apenas observações com
    ``data_base`` até ``train_end`` (trimestre inclusive). O teste inclui
    observações com período entre ``test_start`` e ``test_end`` (inclusive).
    Períodos estritamente entre o fim do treino e o início do teste não entram
    em nenhum dos dois conjuntos (purge implícito). O holdout principal do projeto
    usa :class:`PurgedWalkForwardSplit`, com gap explícito de quatro trimestres
    (:data:`~src.modeling.config.INSOLVENCY_IDENTIFICATION_QUARTERS`).

    Folds com treino ou teste vazios na base fornecida são omitidos.
    """

    def __init__(
        self,
        folds: Optional[List[FoldSpec]] = None,
        date_col: str = DATE_COL,
        *,
        gap_quarters: int = INSOLVENCY_IDENTIFICATION_QUARTERS,
    ) -> None:
        self.folds: List[FoldSpec] = (
            list(folds) if folds is not None else list(WALK_FORWARD_CV_FOLDS)
        )
        self.date_col = date_col
        self.gap_quarters = gap_quarters

        for train_end, test_start, test_end in self.folds:
            validate_walk_forward_cv_fold(
                train_end,
                test_start,
                test_end,
                expected_gap_quarters=self.gap_quarters,
            )

    def split(
        self,
        X: pd.DataFrame,
        y: Optional[pd.Series] = None,
        groups: Optional[pd.Series] = None,
    ) -> Generator[Tuple[np.ndarray, np.ndarray], None, None]:
        """Gera os folds temporais configurados.

        Args:
            X: Dataset com a coluna temporal configurada.
            y: Ignorado; existe por compatibilidade com scikit-learn.
            groups: Ignorado; existe por compatibilidade com scikit-learn.

        Yields:
            Tupla com índices de treino e teste para cada fold não vazio.

        Raises:
            ValueError: Se a coluna temporal estiver ausente ou houver sobreposição.
        """
        if self.date_col not in X.columns:
            raise ValueError(f"Coluna de data '{self.date_col}' ausente em X.")

        dates = pd.to_datetime(X[self.date_col]).dt.to_period("Q")

        for train_end, test_start, test_end in self.folds:
            te_train = pd.Period(train_end, freq="Q")
            ts = pd.Period(test_start, freq="Q")
            te_test = pd.Period(test_end, freq="Q")

            train_mask = dates <= te_train
            test_mask = (dates >= ts) & (dates <= te_test)

            if (train_mask & test_mask).any():
                raise ValueError(
                    f"Fold inválido: treino e teste se sobrepõem "
                    f"(train_end={train_end}, test=({test_start}, {test_end}))."
                )

            train_idx = np.flatnonzero(np.asarray(train_mask))
            test_idx = np.flatnonzero(np.asarray(test_mask))

            if train_idx.size == 0 or test_idx.size == 0:
                continue

            yield train_idx, test_idx

    def get_n_splits(
        self,
        X: Optional[pd.DataFrame] = None,
        y: Optional[pd.Series] = None,
        groups: Optional[pd.Series] = None,
    ) -> int:
        """Retorna a quantidade de folds disponíveis para o dataset informado."""
        if X is None:
            return len(self.folds)
        return sum(1 for _ in self.split(X, y, groups))
