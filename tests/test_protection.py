import pytest
import pandas as pd
from src.pearls.features.protection import ProtectionCalculator
from src.pearls.config import accounts


def test_p1_calculo_basico() -> None:
    """P1 deve refletir a cobertura de inadimplência longa."""
    df = pd.DataFrame(
        {
            accounts.PROVISAO_OPERACOES_CREDITO: [100.0, 50.0],  # Provisão
            accounts.INADIMPLENTE_GT12M: [100.0, 10.0],  # Inadimplência
            "Código": [1, 2],
            "Data": ["2023-12-31", "2023-12-31"],
        }
    ).set_index(["Código", "Data"])

    calc = ProtectionCalculator(df)
    resultado = calc.calcular_p1()

    assert resultado.iloc[0] == 1.0  # 100/100
    assert resultado.iloc[1] == 5.0  # 50/100


def test_p2_calculo_basico() -> None:
    """P2 deve refletir a cobertura líquida sobre inadimplência curta."""
    df = pd.DataFrame(
        {
            accounts.PROVISAO_OPERACOES_CREDITO: [100.0],  # Provisão
            accounts.INADIMPLENTE_GT12M: [50.0],  # Inadimplência > 12m
            accounts.INADIMPLENTE_1A12M: [25.0],  # Inadimplência 1-12m
            "Código": [1],
            "Data": ["2023-12-31"],
        }
    ).set_index(["Código", "Data"])

    calc = ProtectionCalculator(df)
    resultado = calc.calcular_p2()

    assert resultado.iloc[0] == 2.0


def test_p4_proxy_calculo_basico() -> None:
    """P4 Proxy deve avaliar a variação de provisão sobre a média da carteira."""
    df = pd.DataFrame(
        {
            accounts.PROVISAO_OPERACOES_CREDITO: [120.0],  # T
            accounts.OPERACOES_CREDITO_BRUTO: [1000.0],  # T
            f"{accounts.PROVISAO_OPERACOES_CREDITO}_lag1": [100.0],  # T-1
            f"{accounts.OPERACOES_CREDITO_BRUTO}_lag1": [900.0],  # T-1
            "Código": [1],
            "Data": ["2023-12-31"],
        }
    ).set_index(["Código", "Data"])

    calc = ProtectionCalculator(df)
    resultado = calc.calcular_p4_proxy()

    # Variação provisão = 120 - 100 = 20
    # Média carteira = (1000 + 900) / 2 = 950
    # 20 / 950 = 0.02105...
    esperado = (120 - 100) / ((1000 + 900) / 2)
    assert abs(resultado.iloc[0] - esperado) < 1e-10


def test_p4_proxy_provisao_negativa_usa_magnitude() -> None:
    """P4 proxy deve usar magnitude da provisão em t e t-1."""
    df = pd.DataFrame(
        {
            accounts.PROVISAO_OPERACOES_CREDITO: [-120.0],
            accounts.OPERACOES_CREDITO_BRUTO: [1000.0],
            f"{accounts.PROVISAO_OPERACOES_CREDITO}_lag1": [-100.0],
            f"{accounts.OPERACOES_CREDITO_BRUTO}_lag1": [900.0],
            "Código": [1],
            "Data": ["2023-12-31"],
        }
    ).set_index(["Código", "Data"])

    calc = ProtectionCalculator(df)
    resultado = calc.calcular_p4_proxy()

    esperado = (120 - 100) / ((1000 + 900) / 2)
    assert abs(resultado.iloc[0] - esperado) < 1e-10


def test_p6_proxy_calculo_basico() -> None:
    """P6 Proxy deve avaliar a solvência ampliada."""
    df = pd.DataFrame(
        {
            accounts.ATIVO_TOTAL: [1000.0],
            accounts.PROVISAO_OPERACOES_CREDITO: [100.0],
            accounts.PROVISAO_ARRENDAMENTO: [0.0],
            accounts.PASSIVO_CIRCULANTE_LP: [800.0],
            accounts.DEPOSITOS_MEMBROS: [500.0],
            accounts.PL_TOTAL: [200.0],
            "Código": [1],
            "Data": ["2023-12-31"],
        }
    ).set_index(["Código", "Data"])

    calc = ProtectionCalculator(df)
    resultado = calc.calcular_p6_proxy()

    # Ativos ajustados = 1000 + (100+0) = 1100
    # Numerador = 1100 - (800 - 500) = 1100 - 300 = 800
    # Denominador = 500 + 200 = 700
    # P6 = 1.14...
    esperado = 800 / 700
    assert abs(resultado.iloc[0] - esperado) < 1e-10


def test_calculate_protection_all() -> None:
    """Deve orquestrar a geração de todos os indicadores do grupo P."""
    df = pd.DataFrame(
        {
            accounts.PROVISAO_OPERACOES_CREDITO: [10.0],
            accounts.INADIMPLENTE_GT12M: [5.0],
            accounts.INADIMPLENTE_1A12M: [5.0],
            accounts.OPERACOES_CREDITO_BRUTO: [100.0],
            f"{accounts.PROVISAO_OPERACOES_CREDITO}_lag1": [8.0],
            f"{accounts.OPERACOES_CREDITO_BRUTO}_lag1": [90.0],
            accounts.ATIVO_TOTAL: [120.0],
            accounts.PROVISAO_ARRENDAMENTO: [0.0],
            accounts.PASSIVO_CIRCULANTE_LP: [100.0],
            accounts.DEPOSITOS_MEMBROS: [50.0],
            accounts.PL_TOTAL: [20.0],
            "Código": [1],
            "Data": ["2023-12-31"],
        }
    ).set_index(["Código", "Data"])

    calc = ProtectionCalculator(df)
    resultado = calc.calculate()

    assert resultado.shape == (1, 4)
    assert "pearls_P1" in resultado.columns
    assert "pearls_P2" in resultado.columns
    assert "pearls_P4_proxy" in resultado.columns
    assert "pearls_P6_proxy" in resultado.columns
    assert not resultado.isnull().any().any()
