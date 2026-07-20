"""Leitura dos insumos estruturais do pipeline de processamento."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from loguru import logger


def load_parquet_data(path: Path) -> pd.DataFrame:
    """Carrega um parquet e normaliza tipos mínimos necessários ao pipeline.

    Args:
        path: Caminho do arquivo parquet.

    Returns:
        DataFrame carregado com ``codigo_origem`` normalizado quando existir.

    Raises:
        FileNotFoundError: Se o parquet não existir.
    """

    if not path.exists():
        raise FileNotFoundError(f"Arquivo parquet não encontrado: {path}")

    dataset = pd.read_parquet(path)
    if "codigo_origem" in dataset.columns:
        dataset["codigo_origem"] = pd.to_numeric(
            dataset["codigo_origem"],
            errors="coerce",
        ).astype("Int64")

    logger.info(f"Parquet carregado com sucesso: {path} | shape={dataset.shape}")
    return dataset


def load_csv_data(path: Path) -> pd.DataFrame:
    """Carrega um CSV usado como tabela auxiliar do pipeline.

    Args:
        path: Caminho do arquivo CSV.

    Returns:
        DataFrame carregado.

    Raises:
        FileNotFoundError: Se o CSV não existir.
    """

    if not path.exists():
        raise FileNotFoundError(f"Arquivo CSV não encontrado: {path}")

    dataset = pd.read_csv(path)
    logger.info(f"CSV carregado com sucesso: {path} | shape={dataset.shape}")
    return dataset
