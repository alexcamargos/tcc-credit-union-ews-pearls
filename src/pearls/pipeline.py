from __future__ import annotations

from typing import Iterable

import sys

import pandas as pd
from loguru import logger

from src.pearls.groups import PEARLS_GROUP_ORDER, normalize_pearls_groups

from .features.asset_quality import AssetQualityCalculator
from .features.effective_structure import EffectiveStructureCalculator
from .features.growth import GrowthCalculator
from .features.liquidity import LiquidityCalculator
from .features.protection import ProtectionCalculator
from .features.rates import RatesCalculator

# Nomes das classes no módulo atual: usados com getattr em tempo de execução para
# que testes possam substituir ``src.pearls.pipeline.ProtectionCalculator`` etc.
_CALCULATOR_NAME_BY_GROUP: dict[str, str] = {
    "P": "ProtectionCalculator",
    "E": "EffectiveStructureCalculator",
    "A": "AssetQualityCalculator",
    "R": "RatesCalculator",
    "L": "LiquidityCalculator",
    "S": "GrowthCalculator",
}


class PearlsPipeline:
    """Orquestrador para calcular os indicadores do sistema PEARLS."""

    def __init__(self, df: pd.DataFrame) -> None:
        """Inicializa o orquestrador do pipeline PEARLS.

        Args:
            df: DataFrame base do qual os indicadores serão extraídos.
        """
        self.df = df

    def calculate_all(self, groups: Iterable[str] | None = None) -> pd.DataFrame:
        """Processa os indicadores PEARLS e concatena o resultado.

        Args:
            groups: Grupos a calcular (letras P/E/A/R/L/S ou aliases, ex.: ``liquidity``,
                ``protection``). ``None`` calcula todos na ordem canônica.

        Returns:
            Dataset de entrada com os indicadores PEARLS solicitados.
        """
        if groups is None:
            selected = list(PEARLS_GROUP_ORDER)
        else:
            selected = normalize_pearls_groups(groups)
            if not selected:
                raise ValueError(
                    "Nenhum grupo PEARLS válido. Informe letras P/E/A/R/L/S ou aliases "
                    "(ex.: protection, liquidity)."
                )

        logger.info("Iniciando cálculo dos indicadores PEARLS...")
        logger.info(f"Grupos selecionados: {selected}")

        results: list[pd.DataFrame] = [self.df]
        pipe_mod = sys.modules[__name__]
        for g in selected:
            name = _CALCULATOR_NAME_BY_GROUP[g]
            calc_cls = getattr(pipe_mod, name)
            calc = calc_cls(self.df)
            logger.info(f"Calculando grupo {calc.GROUP_NAME}...")
            results.append(calc.calculate())

        final_df = pd.concat(results, axis=1)

        logger.info("Cálculo dos indicadores PEARLS concluído.")
        return final_df
