import pytest
import pandas as pd
import numpy as np
from src.pearls.features.growth import GrowthCalculator
from src.pearls.config import accounts


def test_calcular_crescimento_util() -> None:
    """O utilitário de crescimento deve calcular (atual/anterior - 1)."""
    df = pd.DataFrame({"atual": [110.0], "anterior": [100.0]})
    calc = GrowthCalculator(df)

    res = calc._calcular_crescimento(df["atual"], df["anterior"], "test_G1")

    assert res.iloc[0] == pytest.approx(0.1)


def test_s1_loans_growth() -> None:
    """S1 deve medir o crescimento do crédito líquido."""
    df = pd.DataFrame(
        {
            accounts.OPERACOES_CREDITO_LIQUIDO: [120.0],
            f"{accounts.OPERACOES_CREDITO_LIQUIDO}_lag1": [100.0],
            "Código": [1],
            "Data": ["2023-12-31"],
        }
    ).set_index(["Código", "Data"])

    calc = GrowthCalculator(df)
    res = calc.calcular_s1()

    assert res.iloc[0] == pytest.approx(0.2)


def test_s11_assets_growth() -> None:
    """S11 deve medir o crescimento do ativo total."""
    df = pd.DataFrame(
        {
            accounts.ATIVO_TOTAL: [1050.0],
            f"{accounts.ATIVO_TOTAL}_lag1": [1000.0],
            "Código": [1],
            "Data": ["2023-12-31"],
        }
    ).set_index(["Código", "Data"])

    calc = GrowthCalculator(df)
    res = calc.calcular_s11()

    assert res.iloc[0] == pytest.approx(0.05)


def test_growth_zero_division() -> None:
    """Crescimento deve ser NaN ou Inf se anterior for zero."""
    df = pd.DataFrame(
        {
            accounts.ATIVO_TOTAL: [100.0],
            f"{accounts.ATIVO_TOTAL}_lag1": [0.0],
            "Código": [1],
            "Data": ["2023-12-31"],
        }
    ).set_index(["Código", "Data"])

    calc = GrowthCalculator(df)
    res = calc.calcular_s11()

    assert np.isnan(res.iloc[0])


def test_calculate_growth_all() -> None:
    """Deve gerar os indicadores canônicos materializados do grupo S."""
    df = pd.DataFrame(
        {
            accounts.OPERACOES_CREDITO_LIQUIDO: [10.0],
            f"{accounts.OPERACOES_CREDITO_LIQUIDO}_lag1": [9.0],
            accounts.APLICACOES_INTERFINANCEIRAS: [10.0],
            f"{accounts.APLICACOES_INTERFINANCEIRAS}_lag1": [9.0],
            accounts.TVM_DERIVATIVOS: [10.0],
            f"{accounts.TVM_DERIVATIVOS}_lag1": [9.0],
            accounts.DEPOSITOS_MEMBROS: [10.0],
            f"{accounts.DEPOSITOS_MEMBROS}_lag1": [9.0],
            accounts.OBG_EMPRESTIMOS_REPASSES: [10.0],
            f"{accounts.OBG_EMPRESTIMOS_REPASSES}_lag1": [9.0],
            accounts.PL_TOTAL: [10.0],
            f"{accounts.PL_TOTAL}_lag1": [9.0],
            accounts.ATIVO_TOTAL: [10.0],
            f"{accounts.ATIVO_TOTAL}_lag1": [9.0],
            "Código": [1],
            "Data": ["2023-12-31"],
        }
    ).set_index(["Código", "Data"])

    calc = GrowthCalculator(df)
    res = calc.calculate()

    assert res.shape == (1, 8)
    assert not res.isnull().any().any()
    assert "pearls_S1" in res.columns
    assert "pearls_S11" in res.columns
    assert "pearls_S8_proxy" not in res.columns
