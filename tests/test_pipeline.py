import pytest
import pandas as pd
from src.pearls.pipeline import PearlsPipeline


def test_pipeline_orchestration(mocker) -> None:
    """Verifica se o pipeline chama todos os calculadores e concatena os resultados."""
    df_base = pd.DataFrame(
        {"col1": [1, 2], "Código": [1, 2], "Data": ["2023-12-31", "2023-12-31"]}
    ).set_index(["Código", "Data"])

    # Simula todos os calculadores para retornar DataFrames simples.
    # mocker.patch intercepta a criação da classe e a chamada do método calculate.
    mock_protection = mocker.patch("src.pearls.pipeline.ProtectionCalculator")
    mock_protection.return_value.calculate.return_value = pd.DataFrame(
        {"pearls_P1": [0.1, 0.2]}, index=df_base.index
    )

    mocker.patch(
        "src.pearls.pipeline.EffectiveStructureCalculator"
    ).return_value.calculate.return_value = pd.DataFrame(
        {"pearls_E1": [0.3, 0.4]}, index=df_base.index
    )
    mocker.patch(
        "src.pearls.pipeline.AssetQualityCalculator"
    ).return_value.calculate.return_value = pd.DataFrame(
        {"pearls_A1": [0.5, 0.6]}, index=df_base.index
    )
    mocker.patch(
        "src.pearls.pipeline.RatesCalculator"
    ).return_value.calculate.return_value = pd.DataFrame(
        {"pearls_R1": [0.7, 0.8]}, index=df_base.index
    )
    mocker.patch(
        "src.pearls.pipeline.LiquidityCalculator"
    ).return_value.calculate.return_value = pd.DataFrame(
        {"pearls_L1": [0.9, 1.0]}, index=df_base.index
    )
    mocker.patch(
        "src.pearls.pipeline.GrowthCalculator"
    ).return_value.calculate.return_value = pd.DataFrame(
        {"pearls_S1": [1.1, 1.2]}, index=df_base.index
    )

    pipeline = PearlsPipeline(df_base)
    df_final = pipeline.calculate_all()

    # Deve conter a coluna original + 6 colunas dos calculadores
    assert df_final.shape == (2, 7)
    assert "col1" in df_final.columns
    assert "pearls_P1" in df_final.columns
    assert "pearls_S1" in df_final.columns
    assert df_final.index.equals(df_base.index)


def test_pipeline_calculate_subset_only_protection(mocker) -> None:
    """Somente o calculador do grupo P deve ser executado."""
    df_base = pd.DataFrame(
        {"col1": [1, 2], "Código": [1, 2], "Data": ["2023-12-31", "2023-12-31"]}
    ).set_index(["Código", "Data"])

    mock_protection = mocker.patch("src.pearls.pipeline.ProtectionCalculator")
    mock_protection.return_value.calculate.return_value = pd.DataFrame(
        {"pearls_P1": [0.1, 0.2]}, index=df_base.index
    )
    mock_eff = mocker.patch("src.pearls.pipeline.EffectiveStructureCalculator")
    mock_asset = mocker.patch("src.pearls.pipeline.AssetQualityCalculator")
    mock_rates = mocker.patch("src.pearls.pipeline.RatesCalculator")
    mock_liq = mocker.patch("src.pearls.pipeline.LiquidityCalculator")
    mock_growth = mocker.patch("src.pearls.pipeline.GrowthCalculator")

    df_final = PearlsPipeline(df_base).calculate_all(groups=["protection"])

    assert df_final.shape == (2, 2)
    assert "pearls_P1" in df_final.columns
    mock_protection.assert_called_once()
    mock_eff.assert_not_called()
    mock_asset.assert_not_called()
    mock_rates.assert_not_called()
    mock_liq.assert_not_called()
    mock_growth.assert_not_called()


def test_pipeline_initialization() -> None:
    """Verifica a inicialização simples do pipeline."""
    df = pd.DataFrame({"test": [1]})
    pipeline = PearlsPipeline(df)
    assert pipeline.df.equals(df)
