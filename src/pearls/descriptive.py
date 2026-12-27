"""Módulo de cálculo e formatação de estatísticas descritivas e evolução institucional.

Fornece funções para construir tabelas analíticas para artigos acadêmicos e TCC,
incluindo a dinâmica histórica de consolidação das cooperativas de crédito (2000-2024),
estatísticas descritivas completas (tendência central, quartis, dispersão, assimetria, curtose),
resumos categóricos e exportação de artefatos em formatos acadêmicos (Markdown, LaTeX, CSV, Excel).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

DEFAULT_FINANCIAL_VARIABLES: dict[str, str] = {
    "ativo_total": "Ativo Total",
    "passivo_total": "Passivo Total",
    "passivo_exigivel": "Passivo Exigível",
    "patrimonio_liquido": "Patrimônio Líquido",
    "carteira_credito": "Carteira de Crédito",
    "provisao_operacoes_de_credito": "PCLD (Provisão Crédito)",
    "captacoes": "Captações / Depósitos",
    "lucro_liquido": "Sobras / Lucro Líquido",
}

DEFAULT_PEARLS_KEY_INDICATORS: dict[str, str] = {
    "pearls_P4_proxy": "P4 (Est. Baixas / Carteira Média)",
    "pearls_E1": "E1 (Crédito Líquido / Ativo Total)",
    "pearls_E5": "E5 (Depósitos dos Membros / Ativo Total)",
    "pearls_E7_proxy": "E7 (Patrimônio Líquido / Ativo Total)",
    "pearls_A2": "A2 (Ativos Não Rentáveis / Ativo)",
    "pearls_R1": "R1 (Receitas Crédito / Carteira Média)",
    "pearls_R12": "R12 (ROA - Sobras / Ativo Médio)",
    "pearls_R13_proxy": "R13 (ROE - Sobras / PL Médio)",
    "pearls_L1": "L1 (Liquidez / Depósitos dos Membros)",
    "pearls_S11": "S11 (Crescimento do Ativo Total)",
}


def build_institutional_evolution_table(
    df: pd.DataFrame,
    date_col: str = "data_base",
    entity_col: str = "id_instituicao",
    pa_col: str = "quantidade_postos_atendimento",
) -> pd.DataFrame:
    """Constrói a tabela de evolução institucional anual do sistema cooperativo.

    Para cada ano da série, extrai o snapshot do último trimestre disponível
    (fechamento do exercício contábil, tipicamente 4º trimestre / dezembro) para
    apurar a quantidade de cooperativas singulares ativas e pontos de atendimento,
    calculando variações ano a ano (YoY) e variações acumuladas em relação a marcos.

    Args:
        df: DataFrame com o painel de dados das cooperativas.
        date_col: Nome da coluna que armazena a data base trimestral.
        entity_col: Nome da coluna identificadora da instituição cooperativa.
        pa_col: Nome da coluna de postos de atendimento (PAs).

    Returns:
        pd.DataFrame: Tabela anual com colunas:
            - ano: Ano de referência (2000 a 2024).
            - qtd_cooperativas: Quantidade de cooperativas singulares ativas no Q4.
            - var_yoy_cooperativas_pct: Taxa de variação anual no número de instituições (%).
            - var_acum_2000_pct: Variação acumulada em relação ao ano inicial (2000) (%).
            - var_acum_pico_2007_pct: Variação acumulada em relação ao ápice histórico (2007) (%).
            - qtd_postos_atendimento: Total de pontos de atendimento ativos no Q4.
            - var_yoy_pas_pct: Taxa de variação anual nos postos de atendimento (%).
            - observacoes_trimestrais: Total de observações trimestrais registradas no ano.

    Raises:
        ValueError: Se o DataFrame de entrada estiver vazio ou se as colunas essenciais
            não forem encontradas.
    """
    if df.empty:
        raise ValueError("O DataFrame fornecido está vazio.")

    required_cols = [date_col, entity_col]
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise ValueError(f"Colunas obrigatórias ausentes no DataFrame: {missing}")

    data = df.copy()
    data[date_col] = pd.to_datetime(data[date_col])
    data["_ano"] = data[date_col].dt.year

    max_dates_per_year = data.groupby("_ano")[date_col].max().to_dict()

    years = sorted(data["_ano"].unique())
    rows: list[dict[str, Any]] = []

    has_pa = pa_col in data.columns

    for year in years:
        df_year = data[data["_ano"] == year]
        last_date = max_dates_per_year[year]
        df_q_last = df_year[df_year[date_col] == last_date]

        qtd_coops = int(df_q_last[entity_col].nunique())
        total_obs = len(df_year)

        qtd_pas = (
            float(df_q_last[pa_col].sum())
            if has_pa and not df_q_last[pa_col].isna().all()
            else np.nan
        )

        rows.append(
            {
                "ano": int(year),
                "qtd_cooperativas": qtd_coops,
                "qtd_postos_atendimento": qtd_pas,
                "observacoes_trimestrais": total_obs,
            }
        )

    res = pd.DataFrame(rows)

    res["var_yoy_cooperativas_pct"] = res["qtd_cooperativas"].pct_change() * 100.0

    if has_pa:
        res["var_yoy_pas_pct"] = res["qtd_postos_atendimento"].pct_change() * 100.0
    else:
        res["var_yoy_pas_pct"] = np.nan

    base_2000 = res["qtd_cooperativas"].iloc[0]
    res["var_acum_2000_pct"] = ((res["qtd_cooperativas"] / base_2000) - 1.0) * 100.0

    peak_2007_series = res.loc[res["ano"] == 2007, "qtd_cooperativas"]
    if not peak_2007_series.empty:
        peak_2007 = peak_2007_series.iloc[0]
        res["var_acum_pico_2007_pct"] = (
            (res["qtd_cooperativas"] / peak_2007) - 1.0
        ) * 100.0
    else:
        res["var_acum_pico_2007_pct"] = np.nan

    cols_order = [
        "ano",
        "qtd_cooperativas",
        "var_yoy_cooperativas_pct",
        "var_acum_2000_pct",
        "var_acum_pico_2007_pct",
        "qtd_postos_atendimento",
        "var_yoy_pas_pct",
        "observacoes_trimestrais",
    ]
    return res[cols_order]


def build_descriptive_statistics_table(
    df: pd.DataFrame,
    variables: dict[str, str] | None = None,
) -> pd.DataFrame:
    """Calcula estatísticas descritivas completas para rubricas contábeis.

    Computa métricas de posição e dispersão, incluindo Mínimo, 1º Quartil (Q1),
    Mediana (Q2), Média, 3º Quartil (Q3), Máximo, Desvio Padrão e Intervalo
    Interquartil (IQR).

    Args:
        df: DataFrame com os dados contábeis.
        variables: Dicionário mapeando o nome da coluna original para o rótulo
            descritivo legível. Se None, utiliza DEFAULT_FINANCIAL_VARIABLES.

    Returns:
        pd.DataFrame: Tabela contendo as estatísticas calculadas por rubrica contábil.

    Raises:
        ValueError: Se nenhuma das variáveis especificadas estiver presente no DataFrame.
    """
    if df.empty:
        raise ValueError("O DataFrame fornecido está vazio.")

    target_vars = variables if variables is not None else DEFAULT_FINANCIAL_VARIABLES
    available_vars = {k: v for k, v in target_vars.items() if k in df.columns}

    if not available_vars:
        raise ValueError(
            f"Nenhuma das variáveis solicitadas foi encontrada. "
            f"Variáveis procuradas: {list(target_vars.keys())}"
        )

    records: list[dict[str, Any]] = []

    for col, label in available_vars.items():
        s = df[col].dropna()
        if s.empty:
            records.append(
                {
                    "rubrica": label,
                    "coluna_original": col,
                    "n": 0,
                    "minimo": np.nan,
                    "q1": np.nan,
                    "mediana": np.nan,
                    "media": np.nan,
                    "q3": np.nan,
                    "maximo": np.nan,
                    "desvio_padrao": np.nan,
                    "iqr": np.nan,
                }
            )
            continue

        q1 = float(s.quantile(0.25))
        mediana = float(s.quantile(0.50))
        q3 = float(s.quantile(0.75))
        iqr = q3 - q1

        records.append(
            {
                "rubrica": label,
                "coluna_original": col,
                "n": int(len(s)),
                "minimo": float(s.min()),
                "q1": q1,
                "mediana": mediana,
                "media": float(s.mean()),
                "q3": q3,
                "maximo": float(s.max()),
                "desvio_padrao": float(s.std()),
                "iqr": float(iqr),
            }
        )

    return pd.DataFrame(records)


def build_comprehensive_statistical_summary(
    df: pd.DataFrame,
    columns: list[str] | dict[str, str] | None = None,
) -> pd.DataFrame:
    """Constrói um resumo estatístico aprofundado para atributos numéricos.

    Computa medidas completas de:
    - Completude: N válido e % Missing.
    - Tendência Central: Média, Mediana, Moda empírica e Frequência da Moda (%).
    - Separatrizes e Posição: Mínimo, 1º Quartil (Q1), 3º Quartil (Q3), Máximo e IQR.
    - Dispersão: Desvio Padrão, Variância e Coeficiente de Variação (CV = std / |mean|).
    - Forma da Distribuição: Assimetria (Skewness) e Curtose de excesso (Kurtosis).

    Args:
        df: DataFrame contendo os dados numéricos.
        columns: Lista de nomes de colunas ou dicionário mapeando nome original para
            rótulo descritivo amigável. Se None, utiliza todas as colunas numéricas.

    Returns:
        pd.DataFrame: Tabela analítica estruturada por atributo contendo:
            - variavel: Rótulo amigável da variável.
            - coluna_original: Nome original no dataset.
            - n: Contagem de valores válidos.
            - pct_missing: Percentual de valores nulos (%).
            - media: Média aritmética.
            - moda: Valor modal empírico (mais frequente).
            - moda_freq_pct: Percentual de observações com o valor modal (%).
            - mediana: Mediana (percentil 50).
            - q1: Primeiro quartil (percentil 25).
            - q3: Terceiro quartil (percentil 75).
            - iqr: Intervalo interquartil (Q3 - Q1).
            - minimo: Valor mínimo.
            - maximo: Valor máximo.
            - desvio_padrao: Desvio padrão amostral.
            - variancia: Variância amostral.
            - cv_pct: Coeficiente de variação (std / |mean| * 100) (%).
            - assimetria: Coeficiente de assimetria amostral (Skewness).
            - curtose: Coeficiente de excesso de curtose (Kurtosis).

    Raises:
        ValueError: Se o DataFrame estiver vazio ou sem colunas numéricas válidas.
    """
    if df.empty:
        raise ValueError("O DataFrame fornecido está vazio.")

    total_rows = len(df)

    if columns is None:
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        var_map = {c: c for c in numeric_cols}
    elif isinstance(columns, list):
        var_map = {c: c for c in columns if c in df.columns}
    elif isinstance(columns, dict):
        var_map = {k: v for k, v in columns.items() if k in df.columns}
    else:
        raise ValueError(
            "O argumento 'columns' deve ser uma lista, um dicionário ou None."
        )

    if not var_map:
        raise ValueError("Nenhuma coluna numérica válida foi encontrada no DataFrame.")

    records: list[dict[str, Any]] = []

    for col, label in var_map.items():
        s = df[col].dropna()
        n_val = int(len(s))
        missing_count = total_rows - n_val
        pct_missing = (missing_count / total_rows) * 100.0

        if n_val == 0:
            records.append(
                {
                    "variavel": label,
                    "coluna_original": col,
                    "n": 0,
                    "pct_missing": pct_missing,
                    "media": np.nan,
                    "moda": np.nan,
                    "moda_freq_pct": np.nan,
                    "mediana": np.nan,
                    "q1": np.nan,
                    "q3": np.nan,
                    "iqr": np.nan,
                    "minimo": np.nan,
                    "maximo": np.nan,
                    "desvio_padrao": np.nan,
                    "variancia": np.nan,
                    "cv_pct": np.nan,
                    "assimetria": np.nan,
                    "curtose": np.nan,
                }
            )
            continue

        mean_val = float(s.mean())
        median_val = float(s.median())
        q1_val = float(s.quantile(0.25))
        q3_val = float(s.quantile(0.75))
        iqr_val = q3_val - q1_val
        min_val = float(s.min())
        max_val = float(s.max())
        std_val = float(s.std())
        var_val = float(s.var())

        # Coeficiente de variação em percentual
        cv_pct = (std_val / abs(mean_val) * 100.0) if mean_val != 0 else np.nan

        # Moda empírica e sua frequência
        mode_series = s.mode()
        if not mode_series.empty:
            mode_val = float(mode_series.iloc[0])
            mode_count = int((s == mode_val).sum())
            mode_freq_pct = (mode_count / n_val) * 100.0
        else:
            mode_val = np.nan
            mode_freq_pct = np.nan

        # Medidas de forma
        skew_val = float(s.skew()) if n_val >= 3 else np.nan
        kurt_val = float(s.kurtosis()) if n_val >= 4 else np.nan

        records.append(
            {
                "variavel": label,
                "coluna_original": col,
                "n": n_val,
                "pct_missing": pct_missing,
                "media": mean_val,
                "moda": mode_val,
                "moda_freq_pct": mode_freq_pct,
                "mediana": median_val,
                "q1": q1_val,
                "q3": q3_val,
                "iqr": iqr_val,
                "minimo": min_val,
                "maximo": max_val,
                "desvio_padrao": std_val,
                "variancia": var_val,
                "cv_pct": cv_pct,
                "assimetria": skew_val,
                "curtose": kurt_val,
            }
        )

    return pd.DataFrame(records)


def build_categorical_summary(
    df: pd.DataFrame,
    columns: list[str] | dict[str, str] | None = None,
) -> pd.DataFrame:
    """Constrói o resumo estatístico para atributos categóricos ou discretos.

    Computa:
    - N válido e % Missing.
    - Quantidade de categorias únicas (cardinalidade).
    - Moda (categoria mais frequente).
    - Frequência absoluta da moda.
    - Frequência relativa da moda (%).
    - Segunda categoria mais frequente (quando existir).

    Args:
        df: DataFrame com variáveis categóricas ou discretas.
        columns: Lista de colunas ou dicionário de mapeamento. Se None, seleciona
            as colunas do tipo object/category/string.

    Returns:
        pd.DataFrame: Tabela de caracterização das variáveis categóricas.

    Raises:
        ValueError: Se o DataFrame estiver vazio ou sem colunas categóricas.
    """
    if df.empty:
        raise ValueError("O DataFrame fornecido está vazio.")

    total_rows = len(df)

    if columns is None:
        cat_cols = df.select_dtypes(
            include=["object", "category", "string"]
        ).columns.tolist()
        var_map = {c: c for c in cat_cols}
    elif isinstance(columns, list):
        var_map = {c: c for c in columns if c in df.columns}
    elif isinstance(columns, dict):
        var_map = {k: v for k, v in columns.items() if k in df.columns}
    else:
        raise ValueError(
            "O argumento 'columns' deve ser uma lista, um dicionário ou None."
        )

    if not var_map:
        raise ValueError(
            "Nenhuma coluna categórica válida foi encontrada no DataFrame."
        )

    records: list[dict[str, Any]] = []

    for col, label in var_map.items():
        s = df[col].dropna()
        n_val = int(len(s))
        missing_count = total_rows - n_val
        pct_missing = (missing_count / total_rows) * 100.0
        n_unique = int(s.nunique())

        if n_val == 0:
            records.append(
                {
                    "variavel": label,
                    "coluna_original": col,
                    "n": 0,
                    "pct_missing": pct_missing,
                    "n_categorias": 0,
                    "moda": "-",
                    "moda_freq_abs": 0,
                    "moda_freq_pct": 0.0,
                    "segunda_mais_freq": "-",
                }
            )
            continue

        vc = s.value_counts()
        mode_cat = str(vc.index[0])
        mode_abs = int(vc.iloc[0])
        mode_pct = (mode_abs / n_val) * 100.0

        second_cat = str(vc.index[1]) if len(vc) > 1 else "-"

        records.append(
            {
                "variavel": label,
                "coluna_original": col,
                "n": n_val,
                "pct_missing": pct_missing,
                "n_categorias": n_unique,
                "moda": mode_cat,
                "moda_freq_abs": mode_abs,
                "moda_freq_pct": mode_pct,
                "segunda_mais_freq": second_cat,
            }
        )

    return pd.DataFrame(records)


def build_temporal_size_evolution_table(
    df: pd.DataFrame,
    variables: dict[str, str] | None = None,
    years: list[int] | None = None,
    date_col: str = "data_base",
) -> pd.DataFrame:
    """Calcula a trajetória temporal das medianas e médias das principais rubricas.

    Args:
        df: DataFrame com o painel contábil.
        variables: Mapeamento de colunas contábeis para rótulos. Se None, utiliza
            as rubricas chave (Ativo Total, Carteira de Crédito, PL, PCLD, Captações).
        years: Lista de anos específicos para filtrar. Se None, calcula para todos
            os anos da série.
        date_col: Nome da coluna de data base.

    Returns:
        pd.DataFrame: Tabela contendo a evolução temporal anual por rubrica (mediana e média).

    Raises:
        ValueError: Se o DataFrame estiver vazio ou sem a coluna de data.
    """
    if df.empty:
        raise ValueError("O DataFrame fornecido está vazio.")

    if date_col not in df.columns:
        raise ValueError(f"Coluna de data '{date_col}' não encontrada no DataFrame.")

    target_vars = variables if variables is not None else DEFAULT_FINANCIAL_VARIABLES
    available_vars = {k: v for k, v in target_vars.items() if k in df.columns}

    data = df.copy()
    data[date_col] = pd.to_datetime(data[date_col])
    data["_ano"] = data[date_col].dt.year

    max_dates_per_year = data.groupby("_ano")[date_col].max().to_dict()

    selected_years = sorted(data["_ano"].unique())
    if years is not None:
        selected_years = [y for y in selected_years if y in years]

    rows: list[dict[str, Any]] = []

    for year in selected_years:
        last_date = max_dates_per_year[year]
        df_snapshot = data[(data["_ano"] == year) & (data[date_col] == last_date)]

        row_dict: dict[str, Any] = {
            "ano": int(year),
            "n_cooperativas": len(df_snapshot),
        }

        for col, label in available_vars.items():
            vals = df_snapshot[col].dropna()
            row_dict[f"{col}_mediana"] = (
                float(vals.median()) if not vals.empty else np.nan
            )
            row_dict[f"{col}_media"] = float(vals.mean()) if not vals.empty else np.nan

        rows.append(row_dict)

    return pd.DataFrame(rows)


def format_academic_number(
    val: float | int | None,
    is_currency: bool = False,
    is_percent: bool = False,
    is_integer: bool = False,
    signed: bool = True,
    decimals: int = 2,
) -> str:
    """Formata um número individual no padrão acadêmico em língua portuguesa.

    Aplica separador de milhar com ponto ('.') e separador decimal com vírgula (',').

    Args:
        val: Valor numérico a ser formatado.
        is_currency: Se verdadeiro, formata como valor monetário com casas decimais.
        is_percent: Se verdadeiro, adiciona o símbolo '%' e controle de sinal (+/-).
        is_integer: Se verdadeiro, formata como número inteiro com separador de milhar.
        signed: Se verdadeiro e is_percent=True, adiciona sinal explícito '+' para positivos.
        decimals: Quantidade de casas decimais.

    Returns:
        str: String formatada ou '-' para valores nulos/NaN.
    """
    if val is None or pd.isna(val):
        return "-"

    if is_integer:
        int_val = int(round(val))
        return f"{int_val:,}".replace(",", ".")

    if is_percent:
        if signed:
            sign = "+" if val > 0 else ("-" if val < 0 else "")
        else:
            sign = "-" if val < 0 else ""
        abs_val = abs(val)
        fmt_val = f"{abs_val:.{decimals}f}"
        parts = fmt_val.split(".")
        integer_part = f"{int(parts[0]):,}".replace(",", ".")
        decimal_part = parts[1]
        return f"{sign}{integer_part},{decimal_part}%"

    sign = "-" if val < 0 else ""
    abs_val = abs(val)
    fmt_val = f"{abs_val:.{decimals}f}"
    parts = fmt_val.split(".")
    integer_part = f"{int(parts[0]):,}".replace(",", ".")
    decimal_part = parts[1]
    return f"{sign}{integer_part},{decimal_part}"


def format_academic_table(
    df: pd.DataFrame,
    currency_cols: list[str] | None = None,
    percent_cols: list[str] | None = None,
    unsigned_percent_cols: list[str] | None = None,
    integer_cols: list[str] | None = None,
    decimals: int = 2,
    percent_decimals: int | None = None,
) -> pd.DataFrame:
    """Aplica formatação acadêmica completa em um DataFrame.

    Args:
        df: DataFrame original com dados numéricos.
        currency_cols: Lista de colunas a formatar com casas decimais padrão.
        percent_cols: Lista de colunas a formatar como percentual assinado (ex: +5,86%).
        unsigned_percent_cols: Lista de colunas a formatar como percentual não assinado (ex: 5,86%).
        integer_cols: Lista de colunas a formatar como inteiros com separador de milhar.
        decimals: Número de casas decimais para valores contínuos e monetários.
        percent_decimals: Número de casas decimais para percentuais (se None, usa decimals).

    Returns:
        pd.DataFrame: Novo DataFrame com as colunas formatadas para exibição.
    """
    curr = set(currency_cols or [])
    pct = set(percent_cols or [])
    unsigned_pct = set(unsigned_percent_cols or [])
    integ = set(integer_cols or [])
    p_dec = percent_decimals if percent_decimals is not None else decimals

    formatted_df = df.copy()

    for col in formatted_df.columns:
        if col in integ:
            formatted_df[col] = formatted_df[col].apply(
                lambda x: format_academic_number(x, is_integer=True)
            )
        elif col in unsigned_pct:
            formatted_df[col] = formatted_df[col].apply(
                lambda x: format_academic_number(
                    x, is_percent=True, signed=False, decimals=p_dec
                )
            )
        elif col in pct:
            formatted_df[col] = formatted_df[col].apply(
                lambda x: format_academic_number(
                    x, is_percent=True, signed=True, decimals=p_dec
                )
            )
        elif col in curr:
            formatted_df[col] = formatted_df[col].apply(
                lambda x: format_academic_number(x, is_currency=True, decimals=decimals)
            )

    return formatted_df


def dataframe_to_markdown_string(df: pd.DataFrame) -> str:
    """Converte um DataFrame para tabela em Markdown sem dependência de bibliotecas externas.

    Args:
        df: DataFrame a ser convertido.

    Returns:
        str: Conteúdo em formato de tabela Markdown (GitHub Flavored Markdown).
    """
    headers = [str(c) for c in df.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for _, row in df.iterrows():
        cells = [str(val) if not pd.isna(val) else "-" for val in row]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def dataframe_to_latex_string(df: pd.DataFrame) -> str:
    """Converte um DataFrame para tabela LaTeX em formato tabular/booktabs sem dependência de Jinja2.

    Args:
        df: DataFrame a ser convertido.

    Returns:
        str: Conteúdo da tabela em sintaxe LaTeX.
    """
    headers = [str(c).replace("_", "\\_") for c in df.columns]
    col_align = "l" + "r" * (len(headers) - 1)
    lines = [
        f"\\begin{{tabular}}{{{col_align}}}",
        "\\toprule",
        " & ".join(headers) + " \\\\",
        "\\midrule",
    ]
    for _, row in df.iterrows():
        cells = [
            str(val).replace("_", "\\_") if not pd.isna(val) else "-" for val in row
        ]
        lines.append(" & ".join(cells) + " \\\\")
    lines.append("\\bottomrule")
    lines.append("\\end{tabular}\n")
    return "\n".join(lines)


def export_table_artifacts(
    tables: dict[str, pd.DataFrame],
    output_dir: Path | str,
) -> dict[str, list[Path]]:
    """Exporta um conjunto de tabelas para formatos acadêmicos (.csv, .md, .tex, .xlsx).

    Args:
        tables: Dicionário relacionando o identificador da tabela (ex: 'tabela_1_evolucao')
            ao respectivo DataFrame (com dados numéricos ou formatados).
        output_dir: Diretório onde os arquivos serão armazenados.

    Returns:
        dict[str, list[Path]]: Dicionário mapeando cada chave de tabela à lista de
            caminhos de arquivos gerados.

    Raises:
        OSError: Se houver erro na criação do diretório ou escrita dos arquivos.
    """
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    generated: dict[str, list[Path]] = {}

    for name, df in tables.items():
        file_list: list[Path] = []

        # 1. CSV
        csv_file = out_path / f"{name}.csv"
        df.to_csv(csv_file, index=False, encoding="utf-8-sig")
        file_list.append(csv_file)

        # 2. Markdown (autocontido sem tabulate)
        md_file = out_path / f"{name}.md"
        with open(md_file, "w", encoding="utf-8") as f:
            f.write(dataframe_to_markdown_string(df))
        file_list.append(md_file)

        # 3. LaTeX (autocontido sem Jinja2)
        tex_file = out_path / f"{name}.tex"
        with open(tex_file, "w", encoding="utf-8") as f:
            f.write(dataframe_to_latex_string(df))
        file_list.append(tex_file)

        # 4. Excel (se biblioteca disponível)
        try:
            xlsx_file = out_path / f"{name}.xlsx"
            df.to_excel(xlsx_file, index=False)
            file_list.append(xlsx_file)
        except Exception:
            pass

        generated[name] = file_list

    return generated
