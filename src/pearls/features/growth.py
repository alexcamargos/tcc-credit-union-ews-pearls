"""Indicadores PEARLS do grupo S, sinais de crescimento."""

import pandas as pd
from src.pearls.features.base import BaseIndicatorCalculator
from src.pearls.config import accounts


class GrowthCalculator(BaseIndicatorCalculator):
    """Calcula o grupo S, sinais de crescimento.

    Mede variações entre ``t`` e ``t-1`` em saldos
    patrimoniais relevantes para crescimento ou contração da cooperativa.

    Indicadores deste grupo:
        - S1: crescimento da carteira de crédito líquida.
        - S2: crescimento das aplicações interfinanceiras.
        - S3: crescimento de TVM e derivativos.
        - S4: crescimento de investimentos não financeiros, assumido como zero.
        - S5: crescimento dos depósitos dos membros.
        - S6: crescimento das obrigações por empréstimos e repasses.
        - S7 Proxy: crescimento do patrimônio líquido.
        - S8 Proxy: historicamente equivalente a S7 no IF.Data; não é materializado
          no dataset final para evitar redundância perfeita.
        - S11: crescimento do ativo total.
    """

    GROUP_NAME = "S"

    def _validate_input(self) -> None:
        required = [
            accounts.OPERACOES_CREDITO_LIQUIDO,
            f"{accounts.OPERACOES_CREDITO_LIQUIDO}_lag1",
            accounts.APLICACOES_INTERFINANCEIRAS,
            f"{accounts.APLICACOES_INTERFINANCEIRAS}_lag1",
            accounts.TVM_DERIVATIVOS,
            f"{accounts.TVM_DERIVATIVOS}_lag1",
            accounts.DEPOSITOS_MEMBROS,
            f"{accounts.DEPOSITOS_MEMBROS}_lag1",
            accounts.OBG_EMPRESTIMOS_REPASSES,
            f"{accounts.OBG_EMPRESTIMOS_REPASSES}_lag1",
            accounts.PL_TOTAL,
            f"{accounts.PL_TOTAL}_lag1",
            accounts.ATIVO_TOTAL,
            f"{accounts.ATIVO_TOTAL}_lag1",
        ]
        self._log_missing_columns(required)

    def _calcular_crescimento(
        self, atual: pd.Series, anterior: pd.Series, nome: str
    ) -> pd.Series:
        """
        Utilitário base para os indicadores de crescimento do grupo S.

        Args:
            atual: Conta no período corrente.
            anterior: Conta defasada da mesma rubrica.
            nome: Nome da série de saída.

        Returns:
            Taxa de crescimento em escala decimal.
        """
        return (self._safe_divide(atual, anterior) - 1).rename(nome)

    def calcular_s1(self) -> pd.Series:
        """Calcula o indicador S1, crescimento da carteira de crédito líquida.

        Returns:
            O indicador ``pearls_S1``.
        """
        return self._calcular_crescimento(
            self._safe_get(accounts.OPERACOES_CREDITO_LIQUIDO),
            self._safe_get(f"{accounts.OPERACOES_CREDITO_LIQUIDO}_lag1"),
            "pearls_S1",
        )

    def calcular_s2(self) -> pd.Series:
        """Calcula o indicador S2, crescimento das aplicações interfinanceiras.

        Returns:
            O indicador ``pearls_S2``.
        """
        return self._calcular_crescimento(
            self._safe_get(accounts.APLICACOES_INTERFINANCEIRAS),
            self._safe_get(f"{accounts.APLICACOES_INTERFINANCEIRAS}_lag1"),
            "pearls_S2",
        )

    def calcular_s3(self) -> pd.Series:
        """Calcula o indicador S3, crescimento de TVM e derivativos.

        Returns:
            O indicador ``pearls_S3``.
        """
        return self._calcular_crescimento(
            self._safe_get(accounts.TVM_DERIVATIVOS),
            self._safe_get(f"{accounts.TVM_DERIVATIVOS}_lag1"),
            "pearls_S3",
        )

    def calcular_s4(self) -> pd.Series:
        """Calcula o indicador S4, crescimento de investimentos não financeiros.

        Assumido como zero porque a base pública não materializa investimentos
        não financeiros compatíveis com o indicador original.

        Returns:
            O indicador ``pearls_S4``.
        """
        return pd.Series(0.0, index=self.df.index, name="pearls_S4")

    def calcular_s5(self) -> pd.Series:
        """Calcula o indicador S5, crescimento dos depósitos dos membros.

        Returns:
            O indicador ``pearls_S5``.
        """
        return self._calcular_crescimento(
            self._safe_get(accounts.DEPOSITOS_MEMBROS),
            self._safe_get(f"{accounts.DEPOSITOS_MEMBROS}_lag1"),
            "pearls_S5",
        )

    def calcular_s6(self) -> pd.Series:
        """Calcula o indicador S6, crescimento de empréstimos e repasses.

        Mede crescimento em obrigações por empréstimos e repasses.

        Returns:
            O indicador ``pearls_S6``.
        """
        return self._calcular_crescimento(
            self._safe_get(accounts.OBG_EMPRESTIMOS_REPASSES),
            self._safe_get(f"{accounts.OBG_EMPRESTIMOS_REPASSES}_lag1"),
            "pearls_S6",
        )

    def calcular_s7_proxy(self) -> pd.Series:
        """Calcula o indicador S7 proxy.

        Usa o patrimônio líquido como proxy de crescimento de capital dos membros.

        Returns:
            O indicador ``pearls_S7_proxy``.
        """
        return self._calcular_crescimento(
            self._safe_get(accounts.PL_TOTAL),
            self._safe_get(f"{accounts.PL_TOTAL}_lag1"),
            "pearls_S7_proxy",
        )

    def calcular_s8_proxy(self) -> pd.Series:
        """Calcula o indicador S8 proxy.

        Mantido como alias histórico de S7 proxy e fora da whitelist final.

        Returns:
            O indicador ``pearls_S8_proxy``.
        """
        return self.calcular_s7_proxy().rename("pearls_S8_proxy")

    def calcular_s11(self) -> pd.Series:
        """Calcula o indicador S11.

        Mede a variação do ativo total entre dois períodos consecutivos.

        Returns:
            O indicador ``pearls_S11``.
        """
        return self._calcular_crescimento(
            self._safe_get(accounts.ATIVO_TOTAL),
            self._safe_get(f"{accounts.ATIVO_TOTAL}_lag1"),
            "pearls_S11",
        )

    def calculate(self) -> pd.DataFrame:
        """Orquestra o cálculo de todos os indicadores do grupo S.

        Returns:
            DataFrame horizontalizado com os indicadores canônicos do
            grupo S materializados no dataset final.
        """
        features = [
            self.calcular_s1(),
            self.calcular_s2(),
            self.calcular_s3(),
            self.calcular_s4(),
            self.calcular_s5(),
            self.calcular_s6(),
            self.calcular_s7_proxy(),
            self.calcular_s11(),
        ]
        return pd.concat(features, axis=1)
