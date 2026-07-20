"""Indicadores PEARLS do grupo A, qualidade dos ativos."""

import pandas as pd
from src.pearls.features.base import BaseIndicatorCalculator
from src.pearls.config import accounts


class AssetQualityCalculator(BaseIndicatorCalculator):
    """Calcula o grupo A, qualidade dos ativos.

    Avalia a qualidade dos ativos e a parcela de recursos
    que não gera renda diretamente para a cooperativa.

    Indicadores deste grupo:
        - A1 Proxy: intensidade de provisionamento sobre a carteira bruta.
        - A2: proporção de ativos não geradores de renda.
        - A3 Proxy: cobertura dos ativos não geradores por fontes sem custo explícito.
    """

    GROUP_NAME = "A"

    def _validate_input(self) -> None:
        required = [
            accounts.PROVISAO_OPERACOES_CREDITO,
            accounts.OPERACOES_CREDITO_BRUTO,
            accounts.DISPONIBILIDADES,
            accounts.ATIVO_PERMANENTE,
            accounts.IMOBILIZADO_ARRENDAMENTO,
            accounts.OUTROS_VALORES_BENS,
            accounts.ATIVO_TOTAL,
            accounts.PL_TOTAL,
            accounts.RELACOES_INTERFINANCEIRAS_PASS,
            accounts.RELACOES_INTERDEPENDENCIAS_PASS,
            accounts.ATIVOS_NAO_GERADORES,
        ]
        self._log_missing_columns(required)

    def calcular_a1_proxy(
        self,
        prov=accounts.PROVISAO_OPERACOES_CREDITO,
        cart=accounts.OPERACOES_CREDITO_BRUTO,
    ) -> pd.Series:
        """Calcula o indicador A1 proxy.

        Mensura o percentual de atrasos e inadimplência percebida na carteira de crédito frente à totalidade concedida.

        Args:
            prov: Conta de provisões de crédito.
            cart: Conta de carteira de crédito bruta.

        Returns:
            O indicador ``pearls_A1_proxy``.
        """
        return self._safe_divide(
            self._safe_get(prov).abs(), self._safe_get(cart)
        ).rename("pearls_A1_proxy")

    def calcular_a2(
        self,
        disp=accounts.DISPONIBILIDADES,
        perm=accounts.ATIVO_PERMANENTE,
        outros=accounts.OUTROS_VALORES_BENS,
        ativo=accounts.ATIVO_TOTAL,
    ) -> pd.Series:
        """Calcula o indicador A2.

        Avalia a porcentagem dos ativos totais da cooperativa que não geram renda de intermediação,
        incluindo ativos imobilizados, caixas e contas a receber não operacionais.

        Args:
            disp: Conta de disponibilidades.
            perm: Conta de ativo permanente ajustado.
            outros: Outros ativos realizáveis não geradores de renda.
            ativo: Conta de ativo total.

        Returns:
            O indicador ``pearls_A2``.
        """
        # `permanente_ajustado` no dataset de modelagem já é líquido/ajustado.
        ativos_ng = self._safe_get(disp) + self._safe_get(perm) + self._safe_get(outros)
        return self._safe_divide(ativos_ng, self._safe_get(ativo)).rename("pearls_A2")

    def calcular_a3_proxy(
        self,
        pl=accounts.PL_TOTAL,
        rel_fin=accounts.RELACOES_INTERFINANCEIRAS_PASS,
        rel_dep=accounts.RELACOES_INTERDEPENDENCIAS_PASS,
        ativos_ng=accounts.ATIVOS_NAO_GERADORES,
    ) -> pd.Series:
        """Calcula o indicador A3 proxy.

        Verifica se a cooperativa financia seus ativos não rentáveis com fontes que também não possuem custos de atração de capital (juros nulos).

        Args:
            pl: Conta de patrimônio líquido.
            rel_fin: Relações interfinanceiras no passivo.
            rel_dep: Relações de interdependências no passivo.
            ativos_ng: Coluna pré-calculada de ativos não geradores.

        Returns:
            O indicador ``pearls_A3_proxy``.
        """
        obrig_sc = self._safe_get(rel_fin) + self._safe_get(rel_dep)
        return self._safe_divide(
            self._safe_get(pl) + obrig_sc, self._safe_get(ativos_ng)
        ).rename("pearls_A3_proxy")

    def calculate(self) -> pd.DataFrame:
        """Orquestra o cálculo de todos os indicadores do grupo A.

        Returns:
            DataFrame horizontalizado contendo os indicadores ``pearls_A*``.
        """
        features = [
            self.calcular_a1_proxy(),
            self.calcular_a2(),
            self.calcular_a3_proxy(),
        ]
        return pd.concat(features, axis=1)
