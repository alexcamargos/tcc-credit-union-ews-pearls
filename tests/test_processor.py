import pytest
import pandas as pd
from src.pearls.data.processor import DataProcessor


def test_create_lags_success() -> None:
    """
    Testa a criação de defasagens (lags) para colunas específicas por instituição.
    """
    df = pd.DataFrame(
        {
            "cnpj_agrupado": ["A", "A", "B", "B"],
            "data_base": ["2023-01-31", "2023-02-28", "2023-01-31", "2023-02-28"],
            "valor": [100, 200, 1000, 2000],
        }
    )

    df_result = DataProcessor.create_lags(
        df, columns_to_lag=["valor"], group_col="cnpj_agrupado"
    )

    assert "valor" in df_result.columns
    assert "valor_lag1" in df_result.columns
    # Primeiro registro de cada grupo deve ser NaN
    assert pd.isna(df_result.iloc[0]["valor_lag1"])
    assert pd.isna(df_result.iloc[2]["valor_lag1"])
    # Segundo registro deve ter o valor transposto
    assert df_result.iloc[1]["valor_lag1"] == 100
    assert df_result.iloc[3]["valor_lag1"] == 1000


def test_create_lags_sorting_independence() -> None:
    """Testa se a função ordena corretamente antes de calcular o lag."""
    df = pd.DataFrame(
        {
            "cnpj_agrupado": ["A", "A"],
            "data_base": ["2023-02-28", "2023-01-31"],
            "valor": [200, 100],
        }
    )

    df_result = DataProcessor.create_lags(df, columns_to_lag=["valor"])

    assert df_result.iloc[0]["data_base"] == "2023-01-31"
    assert df_result.iloc[1]["data_base"] == "2023-02-28"
    assert df_result.iloc[1]["valor_lag1"] == 100


def test_create_lags_missing_columns() -> None:
    """Testa o comportamento quando as colunas para o lag não existem no DF."""
    df = pd.DataFrame({"cnpj_agrupado": ["A"], "data_base": ["2023-01-31"]})

    df_result = DataProcessor.create_lags(df, columns_to_lag=["col_inexistente"])

    assert "col_inexistente_lag1" not in df_result.columns
    assert df_result.shape == (1, 2)
