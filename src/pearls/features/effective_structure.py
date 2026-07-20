"""Indicadores PEARLS do grupo E, estrutura financeira efetiva."""

import pandas as pd
from src.pearls.features.base import BaseIndicatorCalculator
from src.pearls.config import accounts
from src.pearls.config.settings import config


class EffectiveStructureCalculator(BaseIndicatorCalculator):
    """Calcula o grupo E, estrutura financeira efetiva.

    Mensura as fontes vitais de fundos da cooperativa
    e avalia como elas são aplicadas para maximizar receitas. Trata da engenharia passiva vs ativa.

    Indicadores deste grupo:
        - E1: Carteira de Empréstimos Líquida sobre o Ativo (Eficiência de intermediação primária).
        - E2: Aplicações de Liquidez sobre o Ativo.
        - E3: Investimentos de Mercado e Títulos sobre o Ativo.
        - E4: Investimentos Não Financeiros sobre o Ativo (Anulado em Brasil Geralmente).
        - E5: Concentração de Depósitos dos Associados financiando a operação.
        - E6: Capital obtido por meio de financiamentos e repasses não associados.
        - E7 Proxy: densidade do patrimônio líquido em relação ao ativo total.
        - E8 Proxy: historicamente equivalente a E7 no IF.Data; não é materializado
          no dataset final para evitar redundância perfeita.
    """

    GROUP_NAME = "E"

    def _validate_input(self) -> None:
        required = [
            accounts.OPERACOES_CREDITO_BRUTO,
            accounts.PROVISAO_OPERACOES_CREDITO,
            accounts.ATIVO_TOTAL,
            accounts.APLICACOES_INTERFINANCEIRAS,
            accounts.TVM_DERIVATIVOS,
            accounts.DEPOSITOS_TOTAL,
            accounts.DEPOSITOS_INTERFINANCEIROS,
            accounts.OBG_EMPRESTIMOS_REPASSES,
            accounts.PL_TOTAL,
        ]
        self._log_missing_columns(required)

    def calcular_e1(
        self,
        col_carteira=accounts.OPERACOES_CREDITO_BRUTO,
        col_prov=accounts.PROVISAO_OPERACOES_CREDITO,
        col_ativo=accounts.ATIVO_TOTAL,
    ) -> pd.Series:
        """Calcula o indicador E1.

        Mede o percentual do ativo focado na intermediação financeira pura (crédito livre).

        Args:
            col_carteira: Conta de carteira de crédito bruta.
            col_prov: Conta de provisões de crédito.
            col_ativo: Conta de ativo total.

        Returns:
            O indicador ``pearls_E1``.
        """
        if (
            config.USE_CREDITO_LIQUIDO_FOR_E1
            and accounts.OPERACOES_CREDITO_LIQUIDO in self.df.columns
        ):
            num = self.df[accounts.OPERACOES_CREDITO_LIQUIDO]
        else:
            # Provisão pode vir negativa em alguns datasets; usamos magnitude.
            num = self._safe_get(col_carteira) - self._safe_get(col_prov).abs()
        return self._safe_divide(num, self._safe_get(col_ativo)).rename("pearls_E1")

    def calcular_e2(
        self,
        col_aplic=accounts.APLICACOES_INTERFINANCEIRAS,
        col_ativo=accounts.ATIVO_TOTAL,
    ) -> pd.Series:
        """Calcula o indicador E2.

        Mede a proporção da cooperativa em aplicações focadas em liquidez de curtíssimo prazo no mercado.

        Args:
            col_aplic: Conta de aplicações interfinanceiras de liquidez.
            col_ativo: Conta de ativo total.

        Returns:
            O indicador ``pearls_E2``.
        """
        return self._safe_divide(
            self._safe_get(col_aplic), self._safe_get(col_ativo)
        ).rename("pearls_E2")

    def calcular_e3(
        self, col_tvm=accounts.TVM_DERIVATIVOS, col_ativo=accounts.ATIVO_TOTAL
    ) -> pd.Series:
        """Calcula o indicador E3.

        Avalia as aplicações em Títulos e Valores Mobiliários em proporção à instituição.

        Args:
            col_tvm: Conta de títulos e valores mobiliários.
            col_ativo: Conta de ativo total.

        Returns:
            O indicador ``pearls_E3``.
        """
        return self._safe_divide(
            self._safe_get(col_tvm), self._safe_get(col_ativo)
        ).rename("pearls_E3")

    def calcular_e4(self) -> pd.Series:
        """Calcula o indicador E4.

        No Brasil, investimentos diretos extrínsecos à atividade bancária tendem a ser nulos para cooperativas singulares.

        Returns:
            O indicador ``pearls_E4`` assumido estaticamente em 0.0.
        """
        return pd.Series(0.0, index=self.df.index, name="pearls_E4")

    def calcular_e5(
        self,
        col_dep=accounts.DEPOSITOS_TOTAL,
        col_dep_inter=accounts.DEPOSITOS_INTERFINANCEIROS,
        col_ativo=accounts.ATIVO_TOTAL,
    ) -> pd.Series:
        """Calcula o indicador E5.

        Avalia a proporção do passivo captada via depósitos focados em poupança ou à vista dos associados.

        Args:
            col_dep: Depósitos totais.
            col_dep_inter: Depósitos interfinanceiros.
            col_ativo: Conta de ativo total.

        Returns:
            O indicador ``pearls_E5``.
        """
        dep_membros = self._safe_get(col_dep) - self._safe_get(col_dep_inter)
        return self._safe_divide(dep_membros, self._safe_get(col_ativo)).rename(
            "pearls_E5"
        )

    def calcular_e6(
        self, col_emp=accounts.OBG_EMPRESTIMOS_REPASSES, col_ativo=accounts.ATIVO_TOTAL
    ) -> pd.Series:
        """Calcula o indicador E6.

        Mede a exposição do passivo a obrigações por repasses externos e empréstimos institucionais.

        Args:
            col_emp: Obrigações por empréstimos e repasses.
            col_ativo: Conta de ativo total.

        Returns:
            O indicador ``pearls_E6``.
        """
        return self._safe_divide(
            self._safe_get(col_emp), self._safe_get(col_ativo)
        ).rename("pearls_E6")

    def calcular_e7_proxy(
        self, col_pl=accounts.PL_TOTAL, col_ativo=accounts.ATIVO_TOTAL
    ) -> pd.Series:
        """Calcula o indicador E7 proxy.

        Usa o PL como substituto aproximado contábil ao Capital das Quotas dos Associados e Fundos Próprios.

        Args:
            col_pl: Conta de patrimônio líquido.
            col_ativo: Conta de ativo total.

        Returns:
            O indicador ``pearls_E7_proxy``.
        """
        return self._safe_divide(
            self._safe_get(col_pl), self._safe_get(col_ativo)
        ).rename("pearls_E7_proxy")

    def calcular_e8_proxy(
        self, col_pl=accounts.PL_TOTAL, col_ativo=accounts.ATIVO_TOTAL
    ) -> pd.Series:
        """Calcula o indicador E8 proxy.

        Devido à restrição granular dos dados do COSIF mensal, utiliza o PL Total como
        agrupador similar ao proxy da cota (E7).

        Args:
            col_pl: Conta de patrimônio líquido.
            col_ativo: Conta de ativo total.

        Returns:
            O indicador ``pearls_E8_proxy``.
        """
        return self.calcular_e7_proxy().rename("pearls_E8_proxy")

    def calculate(self) -> pd.DataFrame:
        """Orquestra o cálculo de todos os indicadores do grupo E.

        Returns:
            DataFrame horizontalizado contendo os indicadores
            canônicos do grupo E materializados no dataset final.
        """
        features = [
            self.calcular_e1(),
            self.calcular_e2(),
            self.calcular_e3(),
            self.calcular_e4(),
            self.calcular_e5(),
            self.calcular_e6(),
            self.calcular_e7_proxy(),
        ]
        return pd.concat(features, axis=1)
