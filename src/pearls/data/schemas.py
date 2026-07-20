"""Schemas mínimos de validação da camada PEARLS."""

import pandera as pa
from pandera.typing import Series


class PearlsBaseSchema(pa.DataFrameModel):
    """Schema base para validação dos dados logo após a leitura do parquet.

    Valida a existência das chaves primárias. A validação das colunas de contas
    é feita dinamicamente pelos calculadores de indicadores.
    """

    cnpj_agrupado: Series[str] = pa.Field(coerce=True)
    data_base: Series["datetime64[ns]"]

    class Config:
        coerce = True
        strict = False  # Permite outras colunas no dataset.
