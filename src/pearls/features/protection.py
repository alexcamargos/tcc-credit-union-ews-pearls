"""Indicadores PEARLS do grupo P, proteção."""

import pandas as pd
from src.pearls.features.base import BaseIndicatorCalculator
from src.pearls.config import accounts


class ProtectionCalculator(BaseIndicatorCalculator):
    """Calcula o grupo P, proteção.

    Mede o grau de proteção dos depósitos dos associados e recursos institucionais.
    Crucial para avaliar a segurança da cooperativa frente a perdas e empréstimos não pagos, focando na
    suficiência das provisões geradas.

    Indicadores deste grupo:
        - P1: Cobertura de Provisões sobre Inadimplência Longa (> 12 Meses).
        - P2: Cobertura de Provisões Residuais sobre Inadimplência Curta (1 a 12 Meses).
        - P4 Proxy: Estimativa de baixas por perdas (write-offs) baseada na variação da PDD em relação à carteira.
        - P6 Proxy: Margem de Solvência ampliada (cobertura do patrimônio perante os depósitos da entidade).
    """

    GROUP_NAME = "P"

    def _validate_input(self) -> None:
        required = [
            accounts.PROVISAO_OPERACOES_CREDITO,
            accounts.OPERACOES_CREDITO_BRUTO,
            accounts.ATIVO_TOTAL,
            accounts.PASSIVO_CIRCULANTE_LP,
            accounts.DEPOSITOS_MEMBROS,
            accounts.PL_TOTAL,
        ]
        self._log_missing_columns(required)

    def calcular_p1(
        self,
        col_provisao: str = accounts.PROVISAO_OPERACOES_CREDITO,
        col_inadimplente_12m: str = accounts.INADIMPLENTE_GT12M,
    ) -> pd.Series:
        """Calcula o indicador P1.

        Provisão para perdas dividida por inadimplência superior a 12 meses.

        Representa a cobertura de perdas de empréstimos vencidos a mais de 12 meses,
        usando a provisão efetivamente constituída pela instituição.

        Args:
            col_provisao: Conta referente à provisão.
            col_inadimplente_12m: Conta referente à inadimplência superior a 12 meses.

        Returns:
            O indicador ``pearls_P1``.
        """
        if col_inadimplente_12m not in self.df.columns:
            return pd.Series(float("nan"), index=self.df.index, name="pearls_P1")
        return self._safe_divide(
            self._safe_get(col_provisao).abs(),
            self.df[col_inadimplente_12m],
        ).rename("pearls_P1")

    def calcular_p2(
        self,
        col_provisao: str = accounts.PROVISAO_OPERACOES_CREDITO,
        col_inadimplente_12m: str = accounts.INADIMPLENTE_GT12M,
        col_inadimplente_1a12m: str = accounts.INADIMPLENTE_1A12M,
    ) -> pd.Series:
        """Calcula o indicador P2.

        Provisão líquida dividida pela inadimplência de 1 a 12 meses.

        Mede a suficiência de provisões restantes para cobrir a carteira em atraso recente.

        Args:
            col_provisao: Conta de provisões.
            col_inadimplente_12m: Conta de inadimplência superior a 12 meses.
            col_inadimplente_1a12m: Conta de inadimplência de 1 a 12 meses.

        Returns:
            O indicador ``pearls_P2``.
        """
        cols = [col_provisao, col_inadimplente_12m, col_inadimplente_1a12m]
        if not all(c in self.df.columns for c in cols):
            return pd.Series(float("nan"), index=self.df.index, name="pearls_P2")
        numerador = self.df[col_provisao].abs() - self.df[col_inadimplente_12m]
        return self._safe_divide(numerador, self.df[col_inadimplente_1a12m]).rename(
            "pearls_P2"
        )

    def calcular_p4_proxy(
        self,
        col_provisao: str = accounts.PROVISAO_OPERACOES_CREDITO,
        col_carteira_bruta: str = accounts.OPERACOES_CREDITO_BRUTO,
        col_provisao_ant: str = f"{accounts.PROVISAO_OPERACOES_CREDITO}_lag1",
        col_carteira_ant: str = f"{accounts.OPERACOES_CREDITO_BRUTO}_lag1",
    ) -> pd.Series:
        """Calcula o indicador P4 proxy.

        No Brasil, as baixas reais por perda podem não estar discriminadas diretamente nos saldos.
        Utiliza-se a variação nas provisões sobre a média da carteira bruta.

        Args:
            col_provisao: Provisão de crédito atual.
            col_carteira_bruta: Carteira bruta atual.
            col_provisao_ant: Provisão de crédito no período T-1.
            col_carteira_ant: Carteira bruta no período T-1.

        Returns:
            O indicador proxy ``pearls_P4_proxy``.
        """
        cols = [col_provisao, col_carteira_bruta, col_provisao_ant, col_carteira_ant]
        if not all(c in self.df.columns for c in cols):
            return pd.Series(float("nan"), index=self.df.index, name="pearls_P4_proxy")

        variacao_provisao = (
            self._safe_get(col_provisao).abs() - self._safe_get(col_provisao_ant).abs()
        )
        carteira_media = self._get_average_cached(col_carteira_bruta, col_carteira_ant)
        return self._safe_divide(variacao_provisao, carteira_media).rename(
            "pearls_P4_proxy"
        )

    def calcular_p6_proxy(
        self,
        col_ativo_total: str = accounts.ATIVO_TOTAL,
        col_provisao_credito: str = accounts.PROVISAO_OPERACOES_CREDITO,
        col_provisao_arrendamento: str = accounts.PROVISAO_ARRENDAMENTO,
        col_passivo_total: str = accounts.PASSIVO_CIRCULANTE_LP,
        col_depositos_membros: str = accounts.DEPOSITOS_MEMBROS,
        col_pl_total: str = accounts.PL_TOTAL,
    ) -> pd.Series:
        """Calcula o indicador P6 proxy.

        Usa uma margem de solvência ampliada para relacionar recursos próprios
        livres ao volume de depósitos e patrimônio líquido.

        Expressa os fundos próprios não comprometidos relativos ao volume total de depósitos na instituição.

        Args:
            col_ativo_total: Ativo total.
            col_provisao_credito: Provisão de operações de crédito.
            col_provisao_arrendamento: Provisão de arrendamento mercantil.
            col_passivo_total: Passivo total exigível.
            col_depositos_membros: Depósitos dos membros.
            col_pl_total: Patrimônio líquido total.

        Returns:
            O indicador ``pearls_P6_proxy``.
        """
        provisoes = self._safe_get(col_provisao_credito) + self._safe_get(
            col_provisao_arrendamento
        )
        ativos_ajustados = self._safe_get(col_ativo_total) + provisoes

        numerador = ativos_ajustados - (
            self._safe_get(col_passivo_total) - self._safe_get(col_depositos_membros)
        )
        denominador = self._safe_get(col_depositos_membros) + self._safe_get(
            col_pl_total
        )

        return self._safe_divide(numerador, denominador).rename("pearls_P6_proxy")

    def calculate(self) -> pd.DataFrame:
        """Orquestra o cálculo de todos os indicadores do grupo P.

        Returns:
            DataFrame horizontalizado contendo os indicadores ``pearls_P*``.
        """
        features = [
            self.calcular_p1(),
            self.calcular_p2(),
            self.calcular_p4_proxy(),
            self.calcular_p6_proxy(),
        ]
        return pd.concat(features, axis=1)
