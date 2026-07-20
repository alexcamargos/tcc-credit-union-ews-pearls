import pytest
import pandas as pd
import numpy as np
from src.pearls.features.asset_quality import AssetQualityCalculator
from src.pearls.config import accounts


def test_a1_proxy_calculo_basico() -> None:
    """A1 Proxy deve refletir a inadimplência técnica (provisão/carteira)."""
    df = pd.DataFrame(
        {
            accounts.PROVISAO_OPERACOES_CREDITO: [10.0, 0.0],
            accounts.OPERACOES_CREDITO_BRUTO: [100.0, 100.0],
            "Código": [1, 2],
            "Data": ["2023-12-31", "2023-12-31"],
        }
    ).set_index(["Código", "Data"])

    calc = AssetQualityCalculator(df)
    resultado = calc.calcular_a1_proxy()

    assert resultado.iloc[0] == 0.1
    assert resultado.iloc[1] == 0.0


def test_a2_calculo_basico() -> None:
    """A2 deve medir ativos não geradores sobre ativos totais."""
    df = pd.DataFrame(
        {
            accounts.DISPONIBILIDADES: [50.0],  # Disponibilidades
            accounts.ATIVO_PERMANENTE: [100.0],  # Permanente
            accounts.IMOBILIZADO_ARRENDAMENTO: [10.0],  # Arrendamento (redutora)
            accounts.OUTROS_VALORES_BENS: [20.0],  # Outros
            accounts.ATIVO_TOTAL: [1000.0],
            "Código": [1],
            "Data": ["2023-12-31"],
        }
    ).set_index(["Código", "Data"])

    calc = AssetQualityCalculator(df)
    resultado = calc.calcular_a2()

    # `permanente_ajustado` já é líquido no dataset de modelagem.
    # Ativos NG = 50 + 100 + 20 = 170
    # A2 = 170 / 1000 = 0.17
    assert resultado.iloc[0] == 0.17


def test_a3_proxy_calculo_basico() -> None:
    """A3 Proxy deve medir fontes de custo zero sobre ativos não geradores."""
    df = pd.DataFrame(
        {
            accounts.PL_TOTAL: [200.0],
            accounts.RELACOES_INTERFINANCEIRAS_PASS: [30.0],  # Rel. Fin.
            accounts.RELACOES_INTERDEPENDENCIAS_PASS: [20.0],  # Rel. Dep.
            accounts.ATIVOS_NAO_GERADORES: [100.0],
            "Código": [1],
            "Data": ["2023-12-31"],
        }
    ).set_index(["Código", "Data"])

    calc = AssetQualityCalculator(df)
    resultado = calc.calcular_a3_proxy()

    # Numerador = 200 + (30 + 20) = 250
    # A3 = 250 / 100 = 2.5
    assert resultado.iloc[0] == 2.5


def test_safe_get_missing_column_policy_nan() -> None:
    """_safe_get deve retornar NaN quando a política é `nan`."""
    df = pd.DataFrame(
        {
            "Código": [1],
            "Data": ["2023-12-31"],
        }
    ).set_index(["Código", "Data"])

    calc = AssetQualityCalculator(df)
    val = calc._safe_get("coluna_que_nao_existe")

    assert val.isna().all()
    assert len(val) == 1
