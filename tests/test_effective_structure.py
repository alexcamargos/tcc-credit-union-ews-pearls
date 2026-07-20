import pytest
import pandas as pd
from src.pearls.features.effective_structure import EffectiveStructureCalculator
from src.pearls.config import accounts


def test_e1_calculo_basico(df_base: pd.DataFrame) -> None:
    """E1 deve ser (carteira_bruta - provisão) / ativo_total."""
    calc = EffectiveStructureCalculator(df_base)
    resultado = calc.calcular_e1()

    esperado_linha_0 = (1_000_000 - 50_000) / 1_500_000
    assert abs(resultado.iloc[0] - esperado_linha_0) < 1e-10


def test_e1_sem_provisao(df_base: pd.DataFrame) -> None:
    """E1 deve funcionar quando provisão é zero."""
    df = df_base.copy()
    df[accounts.PROVISAO_OPERACOES_CREDITO] = 0
    calc = EffectiveStructureCalculator(df)
    resultado = calc.calcular_e1()

    assert not resultado.isnull().any()


def test_e1_denominador_zero() -> None:
    """E1 deve retornar NaN quando ativo_total é zero."""
    df = pd.DataFrame(
        {
            accounts.OPERACOES_CREDITO_BRUTO: [100_000],
            accounts.PROVISAO_OPERACOES_CREDITO: [5_000],
            accounts.ATIVO_TOTAL: [0],
            "Código": [1],
            "Data": ["2023-12-31"],
        }
    ).set_index(["Código", "Data"])
    calc = EffectiveStructureCalculator(df)
    resultado = calc.calcular_e1()

    assert resultado.isnull().all()


def test_e1_usa_credito_liquido_quando_coluna_existe() -> None:
    """E1 deve usar operacoes_de_credito_liquidas_provisao quando presente (config padrão)."""
    df = pd.DataFrame(
        {
            accounts.OPERACOES_CREDITO_BRUTO: [100_000],
            accounts.PROVISAO_OPERACOES_CREDITO: [5_000],
            accounts.OPERACOES_CREDITO_LIQUIDO: [99_000],
            accounts.ATIVO_TOTAL: [200_000],
            accounts.APLICACOES_INTERFINANCEIRAS: [0],
            accounts.TVM_DERIVATIVOS: [0],
            accounts.DEPOSITOS_TOTAL: [0],
            accounts.DEPOSITOS_INTERFINANCEIROS: [0],
            accounts.OBG_EMPRESTIMOS_REPASSES: [0],
            accounts.PL_TOTAL: [0],
            "Código": [1],
            "Data": ["2023-12-31"],
        }
    ).set_index(["Código", "Data"])
    calc = EffectiveStructureCalculator(df)
    resultado = calc.calcular_e1()
    assert abs(resultado.iloc[0] - (99_000 / 200_000)) < 1e-10


def test_e1_provisao_negativa_usa_magnitude() -> None:
    """E1 deve usar magnitude da provisão quando vier com sinal negativo."""
    df = pd.DataFrame(
        {
            accounts.OPERACOES_CREDITO_BRUTO: [100_000],
            accounts.PROVISAO_OPERACOES_CREDITO: [-5_000],
            accounts.ATIVO_TOTAL: [200_000],
            "Código": [1],
            "Data": ["2023-12-31"],
        }
    ).set_index(["Código", "Data"])
    calc = EffectiveStructureCalculator(df)
    resultado = calc.calcular_e1()

    esperado = (100_000 - 5_000) / 200_000
    assert abs(resultado.iloc[0] - esperado) < 1e-10
