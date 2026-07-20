"""Engenharia de atributos financeiros estruturais.

As funções deste módulo materializam a etapa 02.2 do processamento, criando
indicadores contábeis auxiliares e transformações logarítmicas usadas como
insumos intermediários antes dos indicadores PEARLS.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

import numpy as np
import pandas as pd
from loguru import logger

BASIC_COLUMNS = [
    "id_instituicao",
    "id_data",
    "codigo_origem",
    "nome_instituicao",
    "nome_instituicao_historico",
    "tipo_instituicao",
    "tipo_relatorio_bcb",
    "segmento",
    "cidade",
    "uf",
    "regiao",
    "tipo_de_controle",
    "tcb",
    "consolidado_bancario",
    "data_base",
]

BASE_FEATURES = ["roe", "roa", "lucro_liquido"]
LOG_TRANSFORM_COLUMNS = [
    "ativo_total",
    "patrimonio_liquido",
    "carteira_credito",
    "provisao_operacoes_de_credito",
]

FEATURE_SPECS: dict[str, tuple[list[str], list[str]]] = {
    "proxy_basileia": (["patrimonio_liquido"], ["ativo_total_ajustado"]),
    "limite_imobilizacao": (["permanente_ajustado"], ["patrimonio_liquido"]),
    "indice_alavancagem": (["passivo_exigivel"], ["patrimonio_liquido"]),
    "indice_centralizacao_financeira": (
        ["aplicacoes_interfinanceiras_liquidez"],
        ["captacoes"],
    ),
    "indice_liquidez_imediata": (["disponibilidades"], ["passivo_exigivel"]),
    "indice_liquidez_ampla": (
        ["disponibilidades", "aplicacoes_interfinanceiras_liquidez"],
        ["passivo_exigivel"],
    ),
    "cobertura_pdd": (["provisao_operacoes_de_credito"], ["carteira_credito"]),
    "impacto_inadimplencia": (
        ["resultado_provisao_creditos_dificil_liquidacao"],
        ["carteira_credito"],
    ),
    "indice_eficiencia": (
        ["despesas_administrativas", "despesas_pessoal"],
        ["receitas_intermediacao_financeira"],
    ),
    "margem_liquida": (["lucro_liquido"], ["receitas_intermediacao_financeira"]),
    "margem_juros_liquida_nim": (
        ["resultado_intermediacao_financeira"],
        ["ativo_total_ajustado"],
    ),
    "custo_captacao": (["despesas_captacao"], ["captacoes"]),
    "retorno_carteira": (["rendas_operacoes_de_credito"], ["carteira_credito"]),
    "loan_to_deposit_ratio": (["carteira_credito"], ["depositos"]),
    "risco_fuga_capital": (["depositos_vista"], ["captacoes"]),
    "cobertura_despesas_por_servicos": (
        ["rendas_prestacao_servicos", "rendas_tarifas_bancarias"],
        ["despesas_administrativas", "despesas_pessoal"],
    ),
    "apetite_risco_credito": (["carteira_credito"], ["ativo_total_ajustado"]),
}


def create_financial_indicator(
    df: pd.DataFrame,
    indicator_name: str,
    numerator_columns: Sequence[str],
    denominator_columns: Sequence[str],
) -> pd.Series:
    """Calcula um indicador financeiro com divisão segura.

    Args:
        df: Dataset estrutural de entrada.
        indicator_name: Nome da série calculada.
        numerator_columns: Colunas somadas no numerador.
        denominator_columns: Colunas somadas no denominador.

    Returns:
        Série do indicador, alinhada ao índice de ``df``.

    Raises:
        ValueError: Se alguma coluna exigida não existir em ``df``.
    """

    all_columns = list(numerator_columns) + list(denominator_columns)
    missing_columns = [column for column in all_columns if column not in df.columns]
    if missing_columns:
        raise ValueError(
            f"As seguintes colunas não foram encontradas no DataFrame: {missing_columns}"
        )

    numerator = df[list(numerator_columns)].astype(float).sum(axis=1)
    denominator = df[list(denominator_columns)].astype(float).sum(axis=1)
    indicator = np.where(denominator == 0, np.nan, numerator / denominator)
    return pd.Series(indicator, name=indicator_name, index=df.index)


def append_financial_indicators(
    df: pd.DataFrame,
    specs: Mapping[str, tuple[Sequence[str], Sequence[str]]] = FEATURE_SPECS,
) -> pd.DataFrame:
    """Adiciona ao DataFrame os indicadores financeiros configurados.

    Args:
        df: Dataset estrutural.
        specs: Mapa ``nome -> (numeradores, denominadores)``.

    Returns:
        DataFrame com as colunas originais e os indicadores calculados.
    """

    new_columns = {
        name: create_financial_indicator(
            df, name, numerator_columns, denominator_columns
        )
        for name, (numerator_columns, denominator_columns) in specs.items()
    }
    return pd.concat([df, pd.DataFrame(new_columns)], axis=1)


def append_log_features(
    df: pd.DataFrame,
    columns: Sequence[str] = LOG_TRANSFORM_COLUMNS,
) -> pd.DataFrame:
    """Cria atributos em escala log para colunas selecionadas.

    Valores negativos são truncados em zero antes de ``log1p``, pois a
    transformação é usada apenas para escala de magnitudes patrimoniais.

    Args:
        df: Dataset estrutural.
        columns: Colunas numéricas transformadas.

    Returns:
        DataFrame com colunas ``*_log`` adicionais.

    Raises:
        ValueError: Se alguma coluna exigida não existir.
    """

    enriched = df.copy()
    missing_columns = [column for column in columns if column not in enriched.columns]
    if missing_columns:
        raise ValueError(
            f"Não foi possível criar atributos log. Colunas ausentes: {missing_columns}"
        )

    for column in columns:
        cleaned_values = np.maximum(enriched[column].astype(float), 0)
        enriched[f"{column}_log"] = np.log1p(cleaned_values)

    return enriched


def replace_infinite_with_nan(df: pd.DataFrame) -> pd.DataFrame:
    """Substitui infinitos por NaN e valida a saída numérica final.

    Args:
        df: Dataset com indicadores numéricos.

    Returns:
        DataFrame sem valores infinitos.

    Raises:
        ValueError: Se ainda houver infinito após a substituição.
    """

    cleaned = df.replace([np.inf, -np.inf], np.nan)
    numeric_df = cleaned.select_dtypes(include=[np.number])
    numeric_array = numeric_df.apply(pd.to_numeric, errors="coerce").to_numpy(
        dtype="float64",
        na_value=np.nan,
    )
    if np.isinf(numeric_array).any():
        raise ValueError("Ainda existem valores infinitos no dataset final.")
    return cleaned


def build_financial_feature_dataset(df_modeling: pd.DataFrame) -> pd.DataFrame:
    """Executa a etapa 02.2 em código Python versionado.

    Args:
        df_modeling: Dataset estrutural produzido pela etapa 02.1.

    Returns:
        Dataset de atributos financeiros selecionados para processamento posterior.

    Raises:
        ValueError: Se colunas obrigatórias do contrato de saída estiverem ausentes.
    """

    logger.info("Iniciando geração do dataset de atributos financeiros.")
    enriched = append_financial_indicators(df_modeling)
    enriched = append_log_features(enriched)

    feature_columns = (
        BASIC_COLUMNS
        + BASE_FEATURES
        + list(FEATURE_SPECS.keys())
        + [f"{column}_log" for column in LOG_TRANSFORM_COLUMNS]
        + ["target"]
    )
    missing_columns = [
        column for column in feature_columns if column not in enriched.columns
    ]
    if missing_columns:
        raise ValueError(
            f"Não foi possível montar o dataset final de atributos. Colunas ausentes: {missing_columns}"
        )

    dataset = enriched[feature_columns].copy()
    dataset = replace_infinite_with_nan(dataset)
    logger.info(f"Dataset de atributos financeiros gerado com shape={dataset.shape}")
    return dataset
