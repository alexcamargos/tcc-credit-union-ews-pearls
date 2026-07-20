"""Construção versionada do dataset estrutural de modelagem.

Este módulo substitui a lógica principal do notebook 02.1 por funções Python
reprodutíveis. A entrada esperada são os arquivos estruturais já extraídos do
IF.Data/Banco Central e a tabela de cooperativas descontinuadas.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
import pandas as pd
from loguru import logger

COLUNAS_ZERO_ESTRUTURAL = [
    "conta_de_pagamento_pre_paga",
    "juros_sobre_capital",
    "depositos_outros",
]

COLUNAS_MANTER_NA = [
    "passivo_total",
    "roe",
    "roa",
    "carteira_credito",
    "lucro_liquido",
    "patrimonio_liquido",
    "captacoes",
    "passivo_exigivel",
    "ativo_total",
    "provisao_operacoes_de_credito",
    "operacoes_de_credito",
    "disponibilidades",
    "imobilizado_de_arrendamento",
    "credores_antecipacao_valor_residual",
    "provisao_arrendamento_mercantil",
    "arrendamento_mercantil_liquido_de_provisao",
    "outros_creditos_liquido_de_provisao",
    "outros_ativos_realizaveis",
    "aplicacoes_interfinanceiras_liquidez",
    "tvm_derivativos",
    "ativo_total_ajustado",
    "permanente_ajustado",
    "depositos_vista",
    "depositos_poupanca",
    "depositos_a_prazo",
    "depositos_interfinanceiros",
    "depositos",
    "captacoes_mercado_aberto",
    "letras_de_credito_imobiliario",
    "letras_de_credito_agronegocio",
    "letras_financeiras",
    "obrigacoes_titulos_e_valores_mobiliarios_exterior",
    "outros_recursos_de_aceites_e_emissao_de_titulos",
    "recursos_aceites_cambiais",
    "operacoes_de_credito_liquidas_provisao",
    "arrendamento_mercantil_a_receber",
    "obrigacoes_por_instr_financeiros_derivativos",
    "obrigacoes_emprestimos_repasses",
    "passivo_circulante_exigivel_longo_prazo",
    "outras_obrigacoes",
    "rendas_operacoes_de_arrendamento_mercantil",
    "rendas_operacoes_tvm",
    "rendas_operacoes_instrumentos_financeiros_derivativos",
    "rendas_operacoes_de_credito",
    "rendas_aplicacoes_compulsorias",
    "receitas_intermediacao_financeira",
    "despesas_captacao",
    "despesas_obrigacoes_emprestimos_repasses",
    "despesas_operacoes_arrendamento_mercantil",
    "despesas_operacoes_cambio",
    "resultado_provisao_creditos_dificil_liquidacao",
    "resultado_operacoes_cambio",
    "despesas_intermediacao_financeira",
    "resultado_intermediacao_financeira",
    "rendas_tarifas_bancarias",
    "rendas_prestacao_servicos",
    "despesas_administrativas",
    "despesas_tributarias",
    "resultado_participacoes",
    "despesas_pessoal",
    "outras_receitas_operacionais",
    "outras_despesas_operacionais",
    "resultado_operacional",
    "outras_receitas_despesas_operacionais",
    "resultado_nao_operacional",
    "resultado_antes_tributacao",
    "imposto_renda_contribuicao_social",
    "participacao_lucros",
]

COLUNAS_REFERENCIA_BLOCO_SISTEMICO = [
    "ativo_total",
    "passivo_exigivel",
    "resultado_antes_tributacao",
]

COLUNAS_DESCARTAR_SEMPRE_NULAS: list[str] = []


def merge_prefer_left(
    df_left: pd.DataFrame,
    df_right: pd.DataFrame,
    right_name: str,
    merge_keys: Sequence[str],
) -> pd.DataFrame:
    """Faz merge sem perder colunas sobrepostas.

    Colunas com o mesmo nome nos dois lados preservam o valor da esquerda
    quando ele existe e usam o valor da direita apenas como complemento.

    Args:
        df_left: Base principal.
        df_right: Base complementar.
        right_name: Sufixo usado temporariamente para colunas da direita.
        merge_keys: Chaves de junção.

    Returns:
        DataFrame combinado, sem colunas auxiliares de sufixo.
    """

    overlapping_columns = [
        column
        for column in df_right.columns
        if column in df_left.columns and column not in merge_keys
    ]
    right_suffix = f"__{right_name}"

    merged = df_left.merge(
        df_right,
        on=list(merge_keys),
        how="left",
        suffixes=("", right_suffix),
    )

    if not overlapping_columns:
        return merged

    right_columns = [f"{column}{right_suffix}" for column in overlapping_columns]
    existing_right_columns = [
        column for column in right_columns if column in merged.columns
    ]
    if not existing_right_columns:
        return merged

    existing_overlapping_columns = [
        column
        for column, right_column in zip(
            overlapping_columns, right_columns, strict=False
        )
        if right_column in merged.columns
    ]
    right_subset = merged[existing_right_columns].copy()
    right_subset.columns = existing_overlapping_columns

    merged[existing_overlapping_columns] = merged[
        existing_overlapping_columns
    ].combine_first(right_subset)
    return merged.drop(columns=existing_right_columns)


def unify_financial_statements(
    df_resumo: pd.DataFrame,
    df_bp: pd.DataFrame,
    df_dre: pd.DataFrame,
) -> pd.DataFrame:
    """Consolida resumo, balanço patrimonial e DRE em uma base única.

    Args:
        df_resumo: Resumo cadastral e financeiro por instituição/período.
        df_bp: Contas de balanço patrimonial.
        df_dre: Contas de demonstração de resultado.

    Returns:
        DataFrame financeiro unificado por ``codigo_origem`` e ``data_base``.
    """

    logger.info("Unificando bases financeiras estruturais.")
    merge_keys = ["codigo_origem", "data_base"]
    master = merge_prefer_left(df_resumo, df_bp, "bp", merge_keys)
    master = merge_prefer_left(master, df_dre, "dre", merge_keys)
    logger.info(f"Base unificada gerada com shape={master.shape}")
    return master


def create_target_variable(
    df_master: pd.DataFrame,
    df_discontinued: pd.DataFrame,
    alert_quarters: int = 4,
) -> pd.DataFrame:
    """Cria a variável alvo com janela temporal de alerta antecipado.

    A observação recebe ``target=1`` quando a instituição será descontinuada em
    até ``alert_quarters`` trimestres a partir de ``data_base``.

    Args:
        df_master: Base financeira consolidada.
        df_discontinued: Tabela com ``codigo_origem`` e ``ultima_data_base``.
        alert_quarters: Janela de antecedência usada para marcar insolvência.

    Returns:
        DataFrame com a coluna binária ``target``.
    """

    logger.info(
        f"Criando variável alvo com janela de alerta de {alert_quarters} trimestres."
    )
    modeled = df_master.copy()
    modeled["data_base"] = pd.to_datetime(modeled["data_base"], format="%Y-%m-%d")

    discontinued_clean = df_discontinued[["codigo_origem", "ultima_data_base"]].copy()
    discontinued_clean["ultima_data_base"] = pd.to_datetime(
        discontinued_clean["ultima_data_base"]
    )

    modeled = modeled.merge(discontinued_clean, on="codigo_origem", how="left")
    modeled["dias_para_descontinuacao"] = (
        modeled["ultima_data_base"] - modeled["data_base"]
    ).dt.days

    alert_window_days = alert_quarters * 92
    target_mask = (modeled["dias_para_descontinuacao"] >= 0) & (
        modeled["dias_para_descontinuacao"] <= alert_window_days
    )
    modeled["target"] = np.where(target_mask, 1, 0)

    modeled = modeled.drop(columns=["ultima_data_base", "dias_para_descontinuacao"])
    logger.info(
        f"Variável alvo criada com {int(modeled['target'].sum())} eventos positivos."
    )
    return modeled


def impute_financial_zeros(df_modeling: pd.DataFrame) -> pd.DataFrame:
    """Aplica imputação contábil seletiva.

    Apenas colunas com ausência estrutural conhecida recebem zero. Linhas sem
    bloco sistêmico de referência preservam NaN para não inventar informação.

    Args:
        df_modeling: Dataset estrutural antes da limpeza contábil.

    Returns:
        Cópia do dataset com imputações seletivas aplicadas.
    """

    logger.info("Aplicando imputação contábil seletiva.")
    cleaned = df_modeling.copy()

    zero_columns = [
        column for column in COLUNAS_ZERO_ESTRUTURAL if column in cleaned.columns
    ]
    monitored_nan_columns = [
        column for column in COLUNAS_MANTER_NA if column in cleaned.columns
    ]
    systemic_reference_columns = [
        column
        for column in COLUNAS_REFERENCIA_BLOCO_SISTEMICO
        if column in cleaned.columns
    ]

    if systemic_reference_columns:
        systemic_mask = cleaned[systemic_reference_columns].isna().all(axis=1)
    else:
        systemic_mask = pd.Series(False, index=cleaned.index)

    for column in zero_columns:
        imputation_mask = cleaned[column].isna() & ~systemic_mask
        cleaned.loc[imputation_mask, column] = 0.0

    drop_columns = [
        column
        for column in COLUNAS_DESCARTAR_SEMPRE_NULAS
        if column in cleaned.columns and cleaned[column].isna().all()
    ]
    if drop_columns:
        cleaned = cleaned.drop(columns=drop_columns)

    zero_structural_nulls = (
        int(cleaned[zero_columns].isna().sum().sum()) if zero_columns else 0
    )
    monitored_nulls = (
        int(cleaned[monitored_nan_columns].isna().sum().sum())
        if monitored_nan_columns
        else 0
    )
    logger.info(
        "Imputação concluída. "
        f"zero_estrutural={zero_structural_nulls}, "
        f"nulos_monitorados={monitored_nulls}"
    )
    return cleaned


def build_modeling_dataset(
    df_resumo: pd.DataFrame,
    df_bp: pd.DataFrame,
    df_dre: pd.DataFrame,
    df_discontinued: pd.DataFrame,
    *,
    alert_quarters: int = 4,
    drop_columns: Sequence[str] = ("nome_conglomerado",),
) -> pd.DataFrame:
    """Executa a etapa 02.1 em código Python versionado.

    Args:
        df_resumo: Resumo cadastral e financeiro por instituição/período.
        df_bp: Contas de balanço patrimonial.
        df_dre: Contas de demonstração de resultado.
        df_discontinued: Tabela de instituições descontinuadas.
        alert_quarters: Janela de antecedência da variável alvo.
        drop_columns: Colunas removidas do resultado final quando presentes.

    Returns:
        Dataset estrutural pronto para a engenharia de atributos financeiros.
    """

    modeled = unify_financial_statements(df_resumo, df_bp, df_dre)
    modeled = create_target_variable(
        modeled,
        df_discontinued,
        alert_quarters=alert_quarters,
    )
    modeled = impute_financial_zeros(modeled)

    removable_columns = [column for column in drop_columns if column in modeled.columns]
    if removable_columns:
        modeled = modeled.drop(columns=removable_columns)

    return modeled
