"""Carregamento de parquets usados pelo pipeline PEARLS."""

from pathlib import Path

import pandas as pd
from loguru import logger


class Loader:
    """Carrega datasets parquet e normaliza tipos mínimos."""

    @staticmethod
    def load_parquet(filepath: Path) -> pd.DataFrame:
        """Carrega um arquivo parquet local.

        Args:
            filepath: Caminho local para o arquivo parquet.

        Returns:
            DataFrame carregado do parquet.

        Raises:
            FileNotFoundError: Se o arquivo informado não existir.
        """
        if not filepath.exists():
            logger.error(f"Arquivo não encontrado: {filepath}")
            raise FileNotFoundError(f"Arquivo ausente: {filepath}")

        logger.info(f"Carregando dados de {filepath}")
        df = pd.read_parquet(filepath, engine="pyarrow")
        logger.info(f"DataFrame carregado com shape {df.shape}")

        # Otimizações gerais de memória (downcast) focando no datetime
        if "data_base" in df.columns:
            df["data_base"] = pd.to_datetime(df["data_base"])

        return df
