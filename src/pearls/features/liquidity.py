"""Indicadores PEARLS do grupo L, liquidez."""

import pandas as pd
from src.pearls.features.base import BaseIndicatorCalculator
from src.pearls.config import accounts
from src.pearls.config.settings import config


class LiquidityCalculator(BaseIndicatorCalculator):
    """Calcula o grupo L, liquidez.

    Avalia a capacidade de honrar retiradas e obrigações de
    curto prazo sem manter excesso de recursos improdutivos.

    Indicadores deste grupo:
        - L1: recursos líquidos sobre depósitos dos membros.
        - L2 Proxy: aproximação de reservas de liquidez sobre depósitos dos membros.
        - L3: disponibilidades sobre ativo total.
    """

    GROUP_NAME = "L"

    def _validate_input(self) -> None:
        required = [
            accounts.APLICACOES_INTERFINANCEIRAS,
            accounts.DISPONIBILIDADES,
            accounts.DEPOSITOS_MEMBROS,
            accounts.ATIVO_TOTAL,
        ]
        self._log_missing_columns(required)

    def calcular_l1(self) -> pd.Series:
        """Calcula o indicador L1.

        Avalia a proporção dos depósitos dos membros que pode ser coberta por
        aplicações interfinanceiras de liquidez e disponibilidades.

        Returns:
            O indicador ``pearls_L1``.
        """
        ativos_liq = self._safe_get(
            accounts.APLICACOES_INTERFINANCEIRAS
        ) + self._safe_get(accounts.DISPONIBILIDADES)
        return self._safe_divide(
            ativos_liq, self._safe_get(accounts.DEPOSITOS_MEMBROS)
        ).rename("pearls_L1")

    def calcular_l2_proxy(self, proporcao_reservas: float | None = None) -> pd.Series:
        """Calcula o indicador L2 proxy.

        Aproxima reservas de liquidez a partir de uma fração das aplicações
        interfinanceiras, pois o IF.Data não detalha o recolhimento compulsório.

        Args:
            proporcao_reservas: Fração assumida; quando ausente, usa
                `config.L2_RESERVAS_FRACAO`.

        Returns:
            O indicador ``pearls_L2_proxy``.
        """
        frac = (
            config.L2_RESERVAS_FRACAO
            if proporcao_reservas is None
            else proporcao_reservas
        )
        reservas_est = self._safe_get(accounts.APLICACOES_INTERFINANCEIRAS) * frac
        return self._safe_divide(
            reservas_est, self._safe_get(accounts.DEPOSITOS_MEMBROS)
        ).rename("pearls_L2_proxy")

    def calcular_l3(self) -> pd.Series:
        """Calcula o indicador L3.

        Mede a proporção de disponibilidades no ativo total.

        Returns:
            O indicador ``pearls_L3``.
        """
        return self._safe_divide(
            self._safe_get(accounts.DISPONIBILIDADES),
            self._safe_get(accounts.ATIVO_TOTAL),
        ).rename("pearls_L3")

    def calculate(self) -> pd.DataFrame:
        """Orquestra o cálculo de todos os indicadores do grupo L.

        Returns:
            DataFrame horizontalizado contendo os indicadores ``pearls_L*``.
        """
        features = [
            self.calcular_l1(),
            self.calcular_l2_proxy(),
            self.calcular_l3(),
        ]
        return pd.concat(features, axis=1)
