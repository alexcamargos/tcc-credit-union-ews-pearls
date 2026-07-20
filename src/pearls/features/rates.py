"""Indicadores PEARLS do grupo R, retornos e custos."""

import pandas as pd
from src.pearls.features.base import BaseIndicatorCalculator
from src.pearls.config import accounts


class RatesCalculator(BaseIndicatorCalculator):
    """Calcula o grupo R, retornos e custos.

    Mede retornos, custos e eficiência
    operacional a partir de fluxos da DRE divididos por estoques médios.

    Indicadores deste grupo:
        - R1: Retorno sobre Crédito.
        - R2: Retorno sobre Aplicações.
        - R3: Retorno sobre Investimentos TVM.
        - R5: Custo de captação sobre depósitos dos membros.
        - R6: Custo de obrigações por empréstimos e repasses.
        - R8: Margem Bruta de Intermediação.
        - R9: Custo operacional agregado.
        - R10: Custo de provisionamento.
        - R11: Resultado não operacional sobre ativo médio.
        - R12: ROA.
        - R13 Proxy: ROE usando o PL consolidado.
    """

    GROUP_NAME = "R"

    def _validate_input(self) -> None:
        required = [
            accounts.DRE_RENDAS_CREDITO_A1,
            accounts.OPERACOES_CREDITO_LIQUIDO,
            f"{accounts.OPERACOES_CREDITO_LIQUIDO}_lag1",
            accounts.APLICACOES_INTERFINANCEIRAS,
            f"{accounts.APLICACOES_INTERFINANCEIRAS}_lag1",
            accounts.DRE_RENDAS_TVM_A3,
            accounts.TVM_DERIVATIVOS,
            f"{accounts.TVM_DERIVATIVOS}_lag1",
            accounts.DRE_DESPESAS_CAPTACAO_B1,
            accounts.DEPOSITOS_MEMBROS,
            f"{accounts.DEPOSITOS_MEMBROS}_lag1",
            accounts.DRE_DESP_EMPRESTIMOS_REPASSES_B2,
            accounts.OBG_EMPRESTIMOS_REPASSES,
            f"{accounts.OBG_EMPRESTIMOS_REPASSES}_lag1",
            accounts.DRE_RESULTADO_INTERMEDIACAO_C,
            accounts.DRE_PROVISAO_CREDITO_B5,
            accounts.ATIVO_TOTAL,
            f"{accounts.ATIVO_TOTAL}_lag1",
            accounts.DRE_DESPESAS_PESSOAL_D3,
            accounts.DRE_DESPESAS_ADMINISTRATIVAS_D4,
            accounts.DRE_DESPESAS_TRIBUTARIAS_D5,
            accounts.DRE_RESULTADO_NAO_OPERACIONAL_F,
            accounts.DRE_LUCRO_LIQUIDO_J,
            accounts.PL_TOTAL,
            f"{accounts.PL_TOTAL}_lag1",
        ]
        self._log_missing_columns(required)

    def calcular_r1(self) -> pd.Series:
        """Calcula o indicador R1.

        Mensura o rendimento da carteira de crédito líquida sobre seu estoque médio.

        Returns:
            O indicador ``pearls_R1``.
        """
        media = self._get_average_cached(
            accounts.OPERACOES_CREDITO_LIQUIDO,
            f"{accounts.OPERACOES_CREDITO_LIQUIDO}_lag1",
        )
        return self._safe_divide(
            self._safe_get(accounts.DRE_RENDAS_CREDITO_A1), media
        ).rename("pearls_R1")

    def calcular_r2(self) -> pd.Series:
        """Calcula o indicador R2.

        Mede o rendimento das aplicações interfinanceiras sobre seu estoque médio.

        Returns:
            O indicador ``pearls_R2``.
        """
        media = self._get_average_cached(
            accounts.APLICACOES_INTERFINANCEIRAS,
            f"{accounts.APLICACOES_INTERFINANCEIRAS}_lag1",
        )
        return self._safe_divide(
            self._safe_get(accounts.RENDAS_APLICACOES_INTERFINANCEIRAS), media
        ).rename("pearls_R2")

    def calcular_r3(self) -> pd.Series:
        """Calcula o indicador R3.

        Mede o rendimento de TVM e derivativos, descontando rendas já usadas em R2.

        Returns:
            O indicador ``pearls_R3``.
        """
        rendas = self._safe_get(accounts.DRE_RENDAS_TVM_A3) - self._safe_get(
            accounts.RENDAS_APLICACOES_INTERFINANCEIRAS
        )
        media = self._get_average_cached(
            accounts.TVM_DERIVATIVOS, f"{accounts.TVM_DERIVATIVOS}_lag1"
        )
        return self._safe_divide(rendas, media).rename("pearls_R3")

    def calcular_r5(self) -> pd.Series:
        """Calcula o indicador R5.

        Indica o custo monetário das captações sobre os depósitos base da cooperativa de crédito.
        Como a despesa pode vir com sinal contábil negativo no DRE, o cálculo usa sua
        magnitude positiva para preservar a interpretação econômica do indicador.

        Returns:
            O indicador ``pearls_R5``.
        """
        media = self._get_average_cached(
            accounts.DEPOSITOS_MEMBROS, f"{accounts.DEPOSITOS_MEMBROS}_lag1"
        )
        return self._safe_divide(
            self._safe_get(accounts.DRE_DESPESAS_CAPTACAO_B1).abs(), media
        ).rename("pearls_R5")

    def calcular_r6(self) -> pd.Series:
        """Calcula o indicador R6.

        Mede o custo associado a empréstimos, repasses e outras obrigações de captação institucional.
        Como a despesa pode vir com sinal contábil negativo no DRE, o cálculo usa sua
        magnitude positiva para preservar a interpretação econômica do indicador.

        Returns:
            O indicador ``pearls_R6``.
        """
        media = self._get_average_cached(
            accounts.OBG_EMPRESTIMOS_REPASSES,
            f"{accounts.OBG_EMPRESTIMOS_REPASSES}_lag1",
        )
        return self._safe_divide(
            self._safe_get(accounts.DRE_DESP_EMPRESTIMOS_REPASSES_B2).abs(), media
        ).rename("pearls_R6")

    def calcular_r8(self) -> pd.Series:
        """Calcula o indicador R8.

        Avalia a proporção do resultado de intermediação financeira ajustado por
        provisões sobre o ativo médio.

        Returns:
            O indicador ``pearls_R8``.
        """
        gross_margin = (
            self._safe_get(accounts.DRE_RESULTADO_INTERMEDIACAO_C)
            + self._safe_get(accounts.DRE_PROVISAO_CREDITO_B5).abs()
        )
        media_ativo = self._get_average_cached(
            accounts.ATIVO_TOTAL, f"{accounts.ATIVO_TOTAL}_lag1"
        )
        return self._safe_divide(gross_margin, media_ativo).rename("pearls_R8")

    def calcular_r9(self) -> pd.Series:
        """Calcula o indicador R9.

        Medida de eficiência operacional. Representa quanto do ativo médio é
        consumido por despesas de pessoal, administrativas e tributárias.
        Como as contas de despesa podem vir com sinal contábil negativo no DRE, o cálculo usa a
        magnitude positiva do custo operacional agregado para preservar a interpretação econômica.

        Returns:
            O indicador ``pearls_R9``.
        """
        desp = (
            self._safe_get(accounts.DRE_DESPESAS_PESSOAL_D3)
            + self._safe_get(accounts.DRE_DESPESAS_ADMINISTRATIVAS_D4)
            + self._safe_get(accounts.DRE_DESPESAS_TRIBUTARIAS_D5)
        ).abs()
        media_ativo = self._get_average_cached(
            accounts.ATIVO_TOTAL, f"{accounts.ATIVO_TOTAL}_lag1"
        )
        return self._safe_divide(desp, media_ativo).rename("pearls_R9")

    def calcular_r10(self) -> pd.Series:
        """Calcula o indicador R10.

        Mede o peso da constituição de provisões no DRE sobre o ativo médio.

        Returns:
            O indicador ``pearls_R10``.
        """
        media_ativo = self._get_average_cached(
            accounts.ATIVO_TOTAL, f"{accounts.ATIVO_TOTAL}_lag1"
        )
        return self._safe_divide(
            self._safe_get(accounts.DRE_PROVISAO_CREDITO_B5).abs(), media_ativo
        ).rename("pearls_R10")

    def calcular_r11(self) -> pd.Series:
        """Calcula o indicador R11.

        Mede o resultado não operacional sobre o ativo médio.

        Returns:
            O indicador ``pearls_R11``.
        """
        media_ativo = self._get_average_cached(
            accounts.ATIVO_TOTAL, f"{accounts.ATIVO_TOTAL}_lag1"
        )
        return self._safe_divide(
            self._safe_get(accounts.DRE_RESULTADO_NAO_OPERACIONAL_F), media_ativo
        ).rename("pearls_R11")

    def calcular_r12(self) -> pd.Series:
        """Calcula o indicador R12.

        Indicador ROA: lucro líquido dividido pelo ativo médio.

        Returns:
            O indicador ``pearls_R12``.
        """
        media_ativo = self._get_average_cached(
            accounts.ATIVO_TOTAL, f"{accounts.ATIVO_TOTAL}_lag1"
        )
        return self._safe_divide(
            self._safe_get(accounts.DRE_LUCRO_LIQUIDO_J), media_ativo
        ).rename("pearls_R12")

    def calcular_r13_proxy(self) -> pd.Series:
        """Calcula o indicador R13 proxy.

        Usa o patrimônio líquido total como proxy para retorno sobre capital.

        Returns:
            O indicador ``pearls_R13_proxy``.
        """
        media_pl = self._get_average_cached(
            accounts.PL_TOTAL, f"{accounts.PL_TOTAL}_lag1"
        )
        return self._safe_divide(
            self._safe_get(accounts.DRE_LUCRO_LIQUIDO_J), media_pl
        ).rename("pearls_R13_proxy")

    def calculate(self) -> pd.DataFrame:
        """Orquestra o cálculo de todos os indicadores do grupo R.

        Returns:
            DataFrame horizontalizado contendo os indicadores ``pearls_R*``.
        """
        features = [
            self.calcular_r1(),
            self.calcular_r2(),
            self.calcular_r3(),
            self.calcular_r5(),
            self.calcular_r6(),
            self.calcular_r8(),
            self.calcular_r9(),
            self.calcular_r10(),
            self.calcular_r11(),
            self.calcular_r12(),
            self.calcular_r13_proxy(),
        ]
        return pd.concat(features, axis=1)
