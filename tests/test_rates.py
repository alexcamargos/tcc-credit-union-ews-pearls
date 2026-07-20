import pytest
import pandas as pd
import numpy as np
from src.pearls.features.rates import RatesCalculator
from src.pearls.config import accounts


@pytest.fixture
def df_rates() -> pd.DataFrame:
    """Fixture com colunas necessárias para o grupo R."""
    return pd.DataFrame(
        {
            accounts.DRE_RENDAS_CREDITO_A1: [100.0],
            accounts.OPERACOES_CREDITO_LIQUIDO: [1000.0],
            f"{accounts.OPERACOES_CREDITO_LIQUIDO}_lag1": [900.0],
            accounts.RENDAS_APLICACOES_INTERFINANCEIRAS: [50.0],
            accounts.APLICACOES_INTERFINANCEIRAS: [500.0],
            f"{accounts.APLICACOES_INTERFINANCEIRAS}_lag1": [400.0],
            accounts.DRE_RENDAS_TVM_A3: [80.0],
            accounts.TVM_DERIVATIVOS: [300.0],
            f"{accounts.TVM_DERIVATIVOS}_lag1": [300.0],
            accounts.DRE_DESPESAS_CAPTACAO_B1: [20.0],
            accounts.DEPOSITOS_MEMBROS: [2000.0],
            f"{accounts.DEPOSITOS_MEMBROS}_lag1": [1800.0],
            accounts.DRE_DESP_EMPRESTIMOS_REPASSES_B2: [10.0],
            accounts.OBG_EMPRESTIMOS_REPASSES: [500.0],
            f"{accounts.OBG_EMPRESTIMOS_REPASSES}_lag1": [500.0],
            accounts.DRE_RESULTADO_INTERMEDIACAO_C: [150.0],
            accounts.DRE_PROVISAO_CREDITO_B5: [-10.0],
            accounts.ATIVO_TOTAL: [5000.0],
            f"{accounts.ATIVO_TOTAL}_lag1": [4800.0],
            accounts.DRE_DESPESAS_PESSOAL_D3: [30.0],
            accounts.DRE_DESPESAS_ADMINISTRATIVAS_D4: [20.0],
            accounts.DRE_DESPESAS_TRIBUTARIAS_D5: [5.0],
            accounts.DRE_RESULTADO_NAO_OPERACIONAL_F: [5.0],
            accounts.DRE_LUCRO_LIQUIDO_J: [80.0],
            accounts.PL_TOTAL: [1000.0],
            f"{accounts.PL_TOTAL}_lag1": [950.0],
            "Código": [1],
            "Data": ["2023-12-31"],
        }
    ).set_index(["Código", "Data"])


def test_r1_calculo_basico(df_rates: pd.DataFrame) -> None:
    """R1 deve medir o retorno sobre a média do crédito líquido."""
    calc = RatesCalculator(df_rates)
    res = calc.calcular_r1()

    # Média = (1000 + 900) / 2 = 950
    # R1 = 100 / 950
    esperado = 100 / 950
    assert abs(res.iloc[0] - esperado) < 1e-10


def test_r5_despesa_negativa_usa_magnitude(df_rates: pd.DataFrame) -> None:
    """R5 deve usar magnitude positiva da despesa de captação."""
    df = df_rates.copy()
    df[accounts.DRE_DESPESAS_CAPTACAO_B1] = [-20.0]

    calc = RatesCalculator(df)
    res = calc.calcular_r5()

    esperado = 20 / 1900
    assert abs(res.iloc[0] - esperado) < 1e-10


def test_r6_despesa_negativa_usa_magnitude(df_rates: pd.DataFrame) -> None:
    """R6 deve usar magnitude positiva da despesa com empréstimos e repasses."""
    df = df_rates.copy()
    df[accounts.DRE_DESP_EMPRESTIMOS_REPASSES_B2] = [-10.0]

    calc = RatesCalculator(df)
    res = calc.calcular_r6()

    esperado = 10 / 500
    assert abs(res.iloc[0] - esperado) < 1e-10


def test_r8_calculo_basico(df_rates: pd.DataFrame) -> None:
    """R8 deve medir a margem bruta (revertendo PDD) sobre o ativo médio."""
    calc = RatesCalculator(df_rates)
    res = calc.calcular_r8()

    # Margem bruta = 150 + abs(-10) = 160
    # Média Ativo = (5000 + 4800) / 2 = 4900
    esperado = 160 / 4900
    assert abs(res.iloc[0] - esperado) < 1e-10


def test_r9_custo_operacional_agregado_usa_magnitude(df_rates: pd.DataFrame) -> None:
    """R9 deve usar magnitude positiva do custo operacional agregado."""
    df = df_rates.copy()
    df[accounts.DRE_DESPESAS_PESSOAL_D3] = [-30.0]
    df[accounts.DRE_DESPESAS_ADMINISTRATIVAS_D4] = [-20.0]
    df[accounts.DRE_DESPESAS_TRIBUTARIAS_D5] = [-5.0]

    calc = RatesCalculator(df)
    res = calc.calcular_r9()

    esperado = 55 / 4900
    assert abs(res.iloc[0] - esperado) < 1e-10


def test_r12_roa(df_rates: pd.DataFrame) -> None:
    """R12 deve ser o ROA clássico."""
    calc = RatesCalculator(df_rates)
    res = calc.calcular_r12()

    # ROA = 80 / 4900
    esperado = 80 / 4900
    assert abs(res.iloc[0] - esperado) < 1e-10


def test_r13_proxy_roe(df_rates: pd.DataFrame) -> None:
    """R13 deve ser o ROE proxy."""
    calc = RatesCalculator(df_rates)
    res = calc.calcular_r13_proxy()

    # Média PL = (1000 + 950) / 2 = 975
    # ROE = 80 / 975
    esperado = 80 / 975
    assert abs(res.iloc[0] - esperado) < 1e-10


def test_calculate_rates_all(df_rates: pd.DataFrame) -> None:
    """Deve gerar todos os 11 indicadores do grupo R."""
    calc = RatesCalculator(df_rates)
    res = calc.calculate()

    assert res.shape == (1, 11)
    assert not res.isnull().any().any()
    assert "pearls_R1" in res.columns
    assert "pearls_R13_proxy" in res.columns
