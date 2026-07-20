import pytest
import pandas as pd
from pathlib import Path
from src.pearls.data.loader import Loader


def test_load_parquet_success(tmp_path: Path) -> None:
    """
    Testa o carregamento bem-sucedido de um arquivo parquet.

    Args:
        tmp_path (Path): Fixture do pytest para diretório temporário.
    """
    file_path = tmp_path / "test_data.parquet"
    df_input = pd.DataFrame({"col1": [1, 2], "data_base": ["2023-12-31", "2024-01-31"]})
    df_input.to_parquet(file_path)

    df_result = Loader.load_parquet(file_path)

    assert isinstance(df_result, pd.DataFrame)
    assert df_result.shape == (2, 2)
    assert pd.api.types.is_datetime64_any_dtype(df_result["data_base"])


def test_load_parquet_file_not_found() -> None:
    """Testa se FileNotFoundError é levantado quando o arquivo não existe."""
    fake_path = Path("non_existent_file.parquet")

    with pytest.raises(FileNotFoundError, match="Arquivo ausente"):
        Loader.load_parquet(fake_path)


def test_load_parquet_no_date_column(tmp_path: Path) -> None:
    """Testa o carregamento de arquivo sem a coluna de data especificada."""
    file_path = tmp_path / "test_no_date.parquet"
    df_input = pd.DataFrame({"col1": [1, 2]})
    df_input.to_parquet(file_path)

    df_result = Loader.load_parquet(file_path)

    assert "col1" in df_result.columns
    assert "data_base" not in df_result.columns
