import pytest
import pandas as pd
import numpy as np
from src.pearls.features.liquidity import LiquidityCalculator
from src.pearls.config import accounts


def test_l1_calculo_basico() -> None:
    """L1 deve medir fundos líquidos sobre depósitos."""
    df = pd.DataFrame(
        {
            accounts.APLICACOES_INTERFINANCEIRAS: [100.0],  # Aplicações
            accounts.DISPONIBILIDADES: [50.0],  # Caixa
            accounts.DEPOSITOS_MEMBROS: [1000.0],
            "Código": [1],
            "Data": ["2023-12-31"],
        }
    ).set_index(["Código", "Data"])

    calc = LiquidityCalculator(df)
    resultado = calc.calcular_l1()

    # (100 + 50) / 1000 = 0.15
    assert resultado.iloc[0] == 0.15


def test_l2_proxy_calculo_basico() -> None:
    """L2 Proxy deve simular reservas obrigatórias."""
    df = pd.DataFrame(
        {
            accounts.APLICACOES_INTERFINANCEIRAS: [200.0],
            accounts.DEPOSITOS_MEMBROS: [1000.0],
            "Código": [1],
            "Data": ["2023-12-31"],
        }
    ).set_index(["Código", "Data"])

    calc = LiquidityCalculator(df)
    resultado = calc.calcular_l2_proxy(proporcao_reservas=0.1)

    # (200 * 0.1) / 1000 = 20 / 1000 = 0.02
    assert resultado.iloc[0] == 0.02


def test_l3_calculo_basico() -> None:
    """L3 deve medir ativos mortos (caixa) sobre ativos totais."""
    df = pd.DataFrame(
        {
            accounts.DISPONIBILIDADES: [10.0],
            accounts.ATIVO_TOTAL: [1000.0],
            "Código": [1],
            "Data": ["2023-12-31"],
        }
    ).set_index(["Código", "Data"])

    calc = LiquidityCalculator(df)
    resultado = calc.calcular_l3()

    assert resultado.iloc[0] == 0.01


def test_calculate_liquidity_all() -> None:
    """Deve gerar todos os indicadores do grupo L."""
    df = pd.DataFrame(
        {
            accounts.APLICACOES_INTERFINANCEIRAS: [10.0],
            accounts.DISPONIBILIDADES: [5.0],
            accounts.DEPOSITOS_MEMBROS: [100.0],
            accounts.ATIVO_TOTAL: [200.0],
            "Código": [1],
            "Data": ["2023-12-31"],
        }
    ).set_index(["Código", "Data"])

    calc = LiquidityCalculator(df)
    resultado = calc.calculate()

    assert resultado.shape == (1, 3)
    assert not resultado.isnull().any().any()
    assert "pearls_L1" in resultado.columns
    assert "pearls_L2_proxy" in resultado.columns
    assert "pearls_L3" in resultado.columns
