"""Configurações do pipeline PEARLS baseadas em Pydantic."""

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configurações gerais para o ambiente de engenharia de atributos."""

    # Caminhos são resolvidos a partir da raiz do projeto detectada no ambiente.
    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent.parent
    DATA_RAW_PARQUET: Path = (
        BASE_DIR / "data" / "intermediary" / "dataset_modelagem.parquet"
    )
    DATA_OUTPUT_PARQUET: Path = (
        BASE_DIR / "data" / "processed" / "dataset_pearls.parquet"
    )
    DATA_INDICATOR_STATUS_PARQUET: Path = (
        BASE_DIR / "data" / "processed" / "pearls_indicator_status.parquet"
    )
    DATA_INDICATOR_QUALITY_PARQUET: Path = (
        BASE_DIR / "data" / "processed" / "pearls_indicator_quality.parquet"
    )

    # Filtro da instituição
    TARGET_TCB: str = "B3S"

    # Winsorização no ETL: use False para desativar; quando True, os quantis são
    # estimados só no período de treino (ver winsorize_dataframe).
    WINSORIZE_ENABLED: bool = True

    # Segurança e governança do cálculo PEARLS
    # Quando True, valida pré-condições mínimas do dataset antes do cálculo.
    STRICT_MODE: bool = True
    # Política para coluna ausente nos calculadores:
    # - "nan": retorna série NaN (recomendado)
    # - "zero": fallback legado com zeros
    # - "error": lança exceção
    MISSING_COLUMN_POLICY: str = "nan"

    # Convenção contábil de provisões:
    # alguns datasets trazem provisão em saldo negativo.
    # Quando True, normaliza para positivo no pré-processamento.
    NORMALIZE_PROVISION_SIGN: bool = True

    # Crédito líquido: após normalizar provisão, preferir coluna IF.Data se consistente.
    CREDITO_LIQUIDO_MEDIAN_ABS_DIFF_TOL: float = 1.0

    # E1: usar `operacoes_de_credito_liquidas_provisao` como numerador (alinhado ao passo acima).
    USE_CREDITO_LIQUIDO_FOR_E1: bool = True

    # L2 proxy: fração das aplicações interfinanceiras como proxy de reserva (IF.Data não detalha compulsório).
    L2_RESERVAS_FRACAO: float = 0.1

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )


config = Settings()
