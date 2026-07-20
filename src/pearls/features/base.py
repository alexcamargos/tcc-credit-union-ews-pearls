"""Base comum dos calculadores de indicadores PEARLS."""

from abc import ABC, abstractmethod

import numpy as np
import pandas as pd
from loguru import logger

from src.pearls.config.settings import config


class BaseIndicatorCalculator(ABC):
    """Classe base para cálculos dos indicadores PEARLS.

    Fornece métodos utilitários e de segurança para divisão e médias.
    """

    GROUP_NAME: str = ""

    def __init__(self, df: pd.DataFrame) -> None:
        # Usa referência para evitar duplicação de DataFrames grandes em memória.
        self.df = df
        self._cache: dict[str, pd.Series | float] = {}
        self._zero_series: pd.Series | None = None
        self._validate_input()

    @abstractmethod
    def _validate_input(self) -> None:
        """Verifica se as colunas necessárias estão presentes no DataFrame."""
        pass

    @abstractmethod
    def calculate(self) -> pd.DataFrame:
        """Calcula todos os indicadores do grupo e retorna DataFrame com resultados."""
        pass

    def _log_missing_columns(self, required: list[str]) -> None:
        """
        Registra no log um aviso se faltarem colunas mandatórias na base.

        Args:
            required: Lista de nomes das colunas obrigatórias.

        """
        missing = [col for col in required if col not in self.df.columns]
        if missing:
            logger.warning(
                f"[{self.GROUP_NAME}] Colunas ausentes no DataFrame: {missing}. "
                "Indicadores dependentes retornarão NaN."
            )

    @staticmethod
    def _safe_divide(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
        """Divide duas séries com tratamento de denominador inválido.

        Retorna ``np.nan`` onde o denominador é zero ou nulo
        para evitar Infinito ou erros matemáticos.

        Args:
            numerator: Série do numerador.
            denominator: Série do denominador.

        Returns:
            Resultado da divisão com NAs preservados adequadamente.
        """
        # Substituir zero por NaN no denominador evita divisão por zero.
        safe_denom = denominator.replace(0, np.nan)
        return numerator / safe_denom

    @staticmethod
    def _average_two_periods(current: pd.Series, previous: pd.Series) -> pd.Series:
        """Calcula a média entre o período atual e o anterior.

        Usado para calcular variáveis de estoque para adequação com variáveis de fluxo
        segundo o manual do PEARLS.

        Args:
            current: Valor no período T.
            previous: Valor no período T-1 (lag 1).

        Returns:
            Média aritmética simples. Retorna NaN se qualquer um dos dois for NaN.
        """
        return (current + previous) / 2.0

    def _get_average_cached(self, current_col: str, previous_col: str) -> pd.Series:
        """Calcula a média entre dois períodos com suporte a cache.

        Args:
            current_col: Nome da coluna no período T.
            previous_col: Nome da coluna no período T-1.

        Returns:
            Média calculada ou resgatada do cache.
        """
        cache_key = f"avg_{current_col}_{previous_col}"
        if cache_key not in self._cache:
            current = self._safe_get(current_col)
            previous = self._safe_get(previous_col)
            self._cache[cache_key] = (current + previous) / 2.0
        return self._cache[cache_key]

    def _safe_get(self, col: str) -> pd.Series:
        """Resgata com segurança uma coluna do DataFrame.

        Utiliza cache para evitar múltiplas buscas. Quando a coluna está ausente,
        aplica `MISSING_COLUMN_POLICY`: erro, série `NaN` ou fallback legado para zero.

        Args:
            col: Nome da coluna desejada.

        Returns:
            Série correspondente ou série substituta definida pela política configurada.
        """
        if col in self._cache:
            return self._cache[col]

        if col in self.df.columns:
            # Preserva NaNs da coluna original para não confundir dado ausente com zero real.
            # A política configurável abaixo se aplica apenas a colunas ausentes.
            res = self.df[col]
            self._cache[col] = res
            return res

        # Coluna ausente: comportamento configurável para evitar erro silencioso.
        if config.MISSING_COLUMN_POLICY == "error":
            raise KeyError(
                f"[{self.GROUP_NAME}] Coluna obrigatória ausente para cálculo PEARLS: {col}"
            )

        if config.MISSING_COLUMN_POLICY == "nan":
            return pd.Series(np.nan, index=self.df.index)

        # Política legada: fallback para zero.
        if self._zero_series is None:
            self._zero_series = pd.Series(0.0, index=self.df.index)

        return self._zero_series
