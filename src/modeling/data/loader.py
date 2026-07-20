"""Carregamento do dataset PEARLS para a camada de modelagem."""

import pandas as pd
from pathlib import Path

from src.modeling.config import (
    DATA_PATH,
    REGION_COL,
    STATE_COL,
    SYSTEM_COL,
    DATE_COL,
    TARGET_COL,
    PEARLS_FEATURES,
    TRACEABILITY_COLS,
)


class BaseDataLoader:
    """Carrega e filtra o dataset PEARLS usado nos experimentos."""

    def __init__(self, filepath: str | Path = DATA_PATH) -> None:
        """Inicializa o carregador.

        Args:
            filepath: Caminho local para o parquet de modelagem.
        """
        self.filepath = Path(filepath)

    def load_data(
        self,
        regions: list[str] | None = None,
        states: list[str] | None = None,
        systems: list[str] | None = None,
        only_pearls: bool = False,
    ) -> pd.DataFrame:
        """Carrega o dataset e aplica filtros opcionais de granularidade.

        Args:
            regions: Regiões a manter.
            states: Unidades da Federação a manter.
            systems: Sistemas cooperativos a manter, quando a coluna existir.
            only_pearls: Se verdadeiro, mantém apenas atributos PEARLS, alvo, data
                e colunas de rastreabilidade.

        Returns:
            Dataset filtrado e ordenado por `data_base`, quando a coluna existir.

        Raises:
            FileNotFoundError: Se o parquet informado não existir.
        """
        if not self.filepath.exists():
            raise FileNotFoundError(f"Dataset não encontrado em {self.filepath}")

        df = pd.read_parquet(self.filepath)

        if regions is not None:
            df = df[df[REGION_COL].isin(regions)]
        if states is not None:
            df = df[df[STATE_COL].isin(states)]
        if systems is not None:
            df = df[df[SYSTEM_COL].isin(systems)]

        if only_pearls:
            keep_cols = (
                TRACEABILITY_COLS
                + [DATE_COL, TARGET_COL]
                + [f for f in PEARLS_FEATURES if f in df.columns]
            )
            df = df[[c for c in keep_cols if c in df.columns]]

        # A ordenação temporal preserva a semântica dos particionamentos posteriores.
        if DATE_COL in df.columns:
            df[DATE_COL] = pd.to_datetime(df[DATE_COL])
            df = df.sort_values(by=DATE_COL).reset_index(drop=True)

        return df
