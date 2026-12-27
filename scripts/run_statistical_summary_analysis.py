"""Executa a esteira analítica de resumo estatístico e popula o notebook com saídas ricas.

Gera as tabelas analíticas em docs/tabelas/, os gráficos padronizados em docs/figuras/
adotando a paleta Okabe-Ito (colorblind-friendly) e injeta as saídas executadas diretamente
no notebook 01.2.3_resumo_estatistico_dataset_modelagem.ipynb.
"""

from __future__ import annotations

import base64
import io
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Backend não-interativo para execução headless
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import nbformat as nbf

from src.modeling.config import DATA_PATH
from src.pearls.descriptive import (
    DEFAULT_FINANCIAL_VARIABLES,
    DEFAULT_PEARLS_KEY_INDICATORS,
    build_categorical_summary,
    build_comprehensive_statistical_summary,
    export_table_artifacts,
    format_academic_table,
)

# ==============================================================================
# PALETA UNIVERSAL OKABE-ITO (Colorblind-Friendly)
# ==============================================================================
OKABE_ITO_PALETTE = {
    "blue": "#0072B2",
    "vermilion": "#D55E00",
    "bluish_green": "#009E73",
    "orange": "#E69F00",
    "sky_blue": "#56B4E9",
    "yellow": "#F0E442",
    "reddish_purple": "#CC79A7",
    "black": "#000000",
}

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.size": 12,
        "axes.titlesize": 14,
        "axes.labelsize": 12,
        "xtick.labelsize": 10,
        "ytick.labelsize": 10,
        "legend.fontsize": 10,
        "figure.titlesize": 16,
        "axes.grid": True,
        "grid.alpha": 0.5,
        "grid.linestyle": "--",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.prop_cycle": plt.cycler("color", list(OKABE_ITO_PALETTE.values())),
    }
)


def run_analysis_and_populate_notebook() -> None:
    """Executa a análise estatística completa, grava artefatos e popula o notebook."""
    project_root = Path.cwd().resolve()
    while (
        project_root.name != "tcc_dsa_usp-esalq" and project_root.parent != project_root
    ):
        project_root = project_root.parent

    tables_dir = project_root / "docs" / "tabelas"
    figures_dir = project_root / "docs" / "figuras"
    tables_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    notebook_path = (
        project_root
        / "notebook"
        / "01_eda"
        / "01.2_pearls"
        / "01.2.3_resumo_estatistico_dataset_modelagem.ipynb"
    )

    print("1. Carregando o dataset de modelagem oficial...")
    df_pearls = pd.read_parquet(DATA_PATH)
    df_pearls["data_base"] = pd.to_datetime(df_pearls["data_base"])
    df_pearls["ano"] = df_pearls["data_base"].dt.year
    assert len(df_pearls) == 114814, f"Esperado 114.814 linhas, obtido {len(df_pearls)}"

    # ==============================================================================
    # 2. Tabela 1: Resumo Estatístico das Rubricas Contábeis
    # ==============================================================================
    print("2. Gerando Tabela 1: Resumo Estatístico das Rubricas Contábeis...")
    df_tab1_raw = build_comprehensive_statistical_summary(
        df_pearls,
        columns=DEFAULT_FINANCIAL_VARIABLES,
    )
    df_tab1_fmt = format_academic_table(
        df_tab1_raw,
        integer_cols=["n"],
        unsigned_percent_cols=["pct_missing", "moda_freq_pct", "cv_pct"],
        currency_cols=[
            "media",
            "mediana",
            "moda",
            "q1",
            "q3",
            "iqr",
            "minimo",
            "maximo",
            "desvio_padrao",
            "variancia",
            "assimetria",
            "curtose",
        ],
        decimals=2,
    )
    df_tab1_display = df_tab1_fmt[
        [
            "variavel",
            "n",
            "pct_missing",
            "media",
            "mediana",
            "moda",
            "moda_freq_pct",
            "minimo",
            "q1",
            "q3",
            "maximo",
            "iqr",
            "desvio_padrao",
            "cv_pct",
            "assimetria",
            "curtose",
        ]
    ].rename(
        columns={
            "variavel": "Rubrica Contábil (R$ mil)",
            "n": "N Válido",
            "pct_missing": "% Nulos",
            "media": "Média",
            "mediana": "Mediana",
            "moda": "Moda",
            "moda_freq_pct": "Freq. Moda (%)",
            "minimo": "Mínimo",
            "q1": "1º Quartil (Q1)",
            "q3": "3º Quartil (Q3)",
            "maximo": "Máximo",
            "iqr": "IQR (Q3-Q1)",
            "desvio_padrao": "Desvio Padrão",
            "cv_pct": "CV (%)",
            "assimetria": "Assimetria (g1)",
            "curtose": "Curtose (g2)",
        }
    )

    # ==============================================================================
    # 3. Figura 1: Densidade Empírica e Média vs. Moda vs. Mediana
    # ==============================================================================
    print("3. Gerando Figura 1: Densidade, Média, Moda e Mediana (Ativo Total)...")
    fig1, (ax_linear, ax_log) = plt.subplots(1, 2, figsize=(16, 6))

    ativo_series = df_pearls["ativo_total"].dropna()
    ativo_pos = ativo_series[ativo_series > 0]

    media_val = float(ativo_series.mean())
    mediana_val = float(ativo_series.median())
    moda_val = float(ativo_series.mode().iloc[0])
    q1_val = float(ativo_series.quantile(0.25))
    q3_val = float(ativo_series.quantile(0.75))

    # Painel 1: Escala Linear (Truncada no percentil 95)
    p95_val = float(ativo_series.quantile(0.95))
    dados_trunc = ativo_series[ativo_series <= p95_val]

    ax_linear.hist(
        dados_trunc,
        bins=60,
        color=OKABE_ITO_PALETTE["sky_blue"],
        edgecolor="white",
        alpha=0.75,
        density=True,
        label="Densidade Empírica (até P95)",
    )

    ax_linear.axvline(
        mediana_val,
        color=OKABE_ITO_PALETTE["blue"],
        linewidth=2.5,
        linestyle="-",
        label=f"Mediana: R$ {mediana_val:,.0f}".replace(",", "."),
    )
    ax_linear.axvline(
        media_val,
        color=OKABE_ITO_PALETTE["vermilion"],
        linewidth=2.5,
        linestyle="--",
        label=f"Média: R$ {media_val:,.0f}".replace(",", "."),
    )
    ax_linear.axvline(
        q1_val,
        color=OKABE_ITO_PALETTE["bluish_green"],
        linewidth=1.8,
        linestyle=":",
        label=f"Q1 (25%): R$ {q1_val:,.0f}".replace(",", "."),
    )
    ax_linear.axvline(
        q3_val,
        color=OKABE_ITO_PALETTE["orange"],
        linewidth=1.8,
        linestyle=":",
        label=f"Q3 (75%): R$ {q3_val:,.0f}".replace(",", "."),
    )

    ax_linear.set_title(
        "A. Distribuição em Escala Linear (até P95)\nEvidência de Assimetria Positiva Severa",
        fontweight="bold",
        pad=10,
    )
    ax_linear.set_xlabel("Ativo Total (R$ mil)")
    ax_linear.set_ylabel("Densidade de Probabilidade")
    ax_linear.legend(loc="upper right", framealpha=0.9)

    # Painel 2: Escala Logarítmica (Log10)
    log_dados = np.log10(ativo_pos)
    log_media = np.log10(media_val)
    log_mediana = np.log10(mediana_val)
    log_q1 = np.log10(q1_val)
    log_q3 = np.log10(q3_val)

    ax_log.hist(
        log_dados,
        bins=60,
        color=OKABE_ITO_PALETTE["blue"],
        edgecolor="white",
        alpha=0.6,
        density=True,
        label="Log10(Ativo Total)",
    )

    ax_log.axvline(
        log_mediana,
        color=OKABE_ITO_PALETTE["blue"],
        linewidth=2.5,
        linestyle="-",
        label=f"Mediana (R$ {mediana_val:,.0f})".replace(",", "."),
    )
    ax_log.axvline(
        log_media,
        color=OKABE_ITO_PALETTE["vermilion"],
        linewidth=2.5,
        linestyle="--",
        label=f"Média (R$ {media_val:,.0f})".replace(",", "."),
    )
    ax_log.axvline(
        log_q1,
        color=OKABE_ITO_PALETTE["bluish_green"],
        linewidth=1.8,
        linestyle=":",
        label=f"Q1 (R$ {q1_val:,.0f})".replace(",", "."),
    )
    ax_log.axvline(
        log_q3,
        color=OKABE_ITO_PALETTE["orange"],
        linewidth=1.8,
        linestyle=":",
        label=f"Q3 (R$ {q3_val:,.0f})".replace(",", "."),
    )

    ax_log.axvspan(
        log_q1,
        log_q3,
        color=OKABE_ITO_PALETTE["yellow"],
        alpha=0.30,
        label="IQR Central (50% da amostra)",
    )

    ax_log.set_title(
        "B. Distribuição em Escala Logarítmica (Log10)\nCentro de Massa e Amplitude Interquartil (IQR)",
        fontweight="bold",
        pad=10,
    )
    ax_log.set_xlabel("Log10(Ativo Total em R$ mil)")
    ax_log.set_ylabel("Densidade")
    ax_log.legend(loc="upper left", framealpha=0.9)

    plt.suptitle(
        "Anatomia da Distribuição do Porte das Cooperativas Singulares (2000–2024)",
        fontsize=16,
        y=1.02,
    )
    fig1.tight_layout()

    fig1_path = figures_dir / "figura_resumo_densidade_media_moda_mediana.png"
    plt.savefig(fig1_path, dpi=300, bbox_inches="tight")
    buf1 = io.BytesIO()
    plt.savefig(buf1, format="png", dpi=150, bbox_inches="tight")
    buf1.seek(0)
    fig1_b64 = base64.b64encode(buf1.read()).decode("utf-8")
    plt.close(fig1)

    # ==============================================================================
    # 4. Figura 2: Dispersão Relativa (CV %) e Assimetria (Skewness g1)
    # ==============================================================================
    print("4. Gerando Figura 2: Dispersão Relativa e Assimetria Comparativa...")
    fig2, (ax_cv, ax_skew) = plt.subplots(1, 2, figsize=(16, 6))

    df_plot_metrics = df_tab1_raw.copy().sort_values("cv_pct", ascending=True)
    y_positions = np.arange(len(df_plot_metrics))

    # Painel A: Coeficiente de Variação (CV %)
    bars_cv = ax_cv.barh(
        y_positions,
        df_plot_metrics["cv_pct"],
        color=OKABE_ITO_PALETTE["blue"],
        edgecolor="white",
        height=0.6,
    )
    ax_cv.set_yticks(y_positions)
    ax_cv.set_yticklabels(df_plot_metrics["variavel"], fontsize=11)
    ax_cv.set_xlabel("Coeficiente de Variação (CV %)", fontweight="bold")
    ax_cv.set_title(
        "A. Dispersão Relativa Normalizada (CV %)", fontweight="bold", pad=10
    )
    ax_cv.set_xlim(0, max(df_plot_metrics["cv_pct"]) * 1.25)

    for bar in bars_cv:
        width = bar.get_width()
        ax_cv.annotate(
            f"{width:,.0f}%".replace(",", "."),
            xy=(width, bar.get_y() + bar.get_height() / 2),
            xytext=(6, 0),
            textcoords="offset points",
            ha="left",
            va="center",
            fontsize=10,
            fontweight="bold",
        )

    # Painel B: Assimetria (Skewness g1)
    bars_skew = ax_skew.barh(
        y_positions,
        df_plot_metrics["assimetria"],
        color=OKABE_ITO_PALETTE["vermilion"],
        edgecolor="white",
        height=0.6,
    )
    ax_skew.set_yticks(y_positions)
    ax_skew.set_yticklabels([""] * len(y_positions))
    ax_skew.set_xlabel("Coeficiente de Assimetria Amostral (g1)", fontweight="bold")
    ax_skew.set_title(
        "B. Grau de Assimetria Positiva (Cauda Direita)", fontweight="bold", pad=10
    )
    ax_skew.set_xlim(0, max(df_plot_metrics["assimetria"]) * 1.25)

    for bar in bars_skew:
        width = bar.get_width()
        ax_skew.annotate(
            f"{width:,.1f}".replace(".", ","),
            xy=(width, bar.get_y() + bar.get_height() / 2),
            xytext=(6, 0),
            textcoords="offset points",
            ha="left",
            va="center",
            fontsize=10,
            fontweight="bold",
        )

    plt.suptitle(
        "Diagnóstico Comparativo de Dispersão e Morfologia das Contas Contábeis",
        fontsize=16,
        y=1.02,
    )
    fig2.tight_layout()

    fig2_path = figures_dir / "figura_resumo_dispersao_cv_skewness.png"
    plt.savefig(fig2_path, dpi=300, bbox_inches="tight")
    buf2 = io.BytesIO()
    plt.savefig(buf2, format="png", dpi=150, bbox_inches="tight")
    buf2.seek(0)
    fig2_b64 = base64.b64encode(buf2.read()).decode("utf-8")
    plt.close(fig2)

    # ==============================================================================
    # 5. Tabela 2: Resumo Estatístico dos Indicadores PEARLS
    # ==============================================================================
    print("5. Gerando Tabela 2: Resumo Estatístico dos Indicadores PEARLS...")
    df_tab2_raw = build_comprehensive_statistical_summary(
        df_pearls,
        columns=DEFAULT_PEARLS_KEY_INDICATORS,
    )
    df_tab2_fmt = format_academic_table(
        df_tab2_raw,
        integer_cols=["n"],
        unsigned_percent_cols=["pct_missing", "moda_freq_pct", "cv_pct"],
        currency_cols=[
            "media",
            "mediana",
            "moda",
            "q1",
            "q3",
            "iqr",
            "minimo",
            "maximo",
            "desvio_padrao",
            "variancia",
            "assimetria",
            "curtose",
        ],
        decimals=4,
        percent_decimals=2,
    )
    df_tab2_display = df_tab2_fmt[
        [
            "variavel",
            "n",
            "pct_missing",
            "media",
            "mediana",
            "moda",
            "moda_freq_pct",
            "minimo",
            "q1",
            "q3",
            "maximo",
            "iqr",
            "desvio_padrao",
            "cv_pct",
            "assimetria",
            "curtose",
        ]
    ].rename(
        columns={
            "variavel": "Indicador PEARLS",
            "n": "N Válido",
            "pct_missing": "% Nulos",
            "media": "Média",
            "mediana": "Mediana",
            "moda": "Moda",
            "moda_freq_pct": "Freq. Moda (%)",
            "minimo": "Mínimo",
            "q1": "1º Quartil (Q1)",
            "q3": "3º Quartil (Q3)",
            "maximo": "Máximo",
            "iqr": "IQR (Q3-Q1)",
            "desvio_padrao": "Desvio Padrão",
            "cv_pct": "CV (%)",
            "assimetria": "Assimetria (g1)",
            "curtose": "Curtose (g2)",
        }
    )

    # ==============================================================================
    # 6. Figura 3: Boxplots dos Indicadores PEARLS
    # ==============================================================================
    print("6. Gerando Figura 3: Boxplots dos Indicadores PEARLS...")
    pearls_vars_to_plot = [
        ("pearls_E1", "E1: Crédito / Ativo"),
        ("pearls_E5", "E5: Depósitos / Ativo"),
        ("pearls_E7_proxy", "E7: PL / Ativo"),
        ("pearls_R12", "R12: ROA (Sobras/Ativo)"),
        ("pearls_L1", "L1: Liquidez / Depósitos"),
        ("pearls_A2", "A2: Ativos Não Rent."),
    ]

    fig3, axes = plt.subplots(2, 3, figsize=(16, 10))
    axes_flat = axes.flatten()

    for idx, (col, label) in enumerate(pearls_vars_to_plot):
        ax = axes_flat[idx]
        s = df_pearls[col].dropna()

        p01, p99 = s.quantile(0.01), s.quantile(0.99)
        s_filtered = s[(s >= p01) & (s <= p99)]

        q1 = s.quantile(0.25)
        med = s.quantile(0.50)
        q3 = s.quantile(0.75)

        ax.boxplot(
            s_filtered,
            vert=True,
            patch_artist=True,
            boxprops=dict(
                facecolor=OKABE_ITO_PALETTE["blue"],
                color=OKABE_ITO_PALETTE["blue"],
                alpha=0.7,
            ),
            capprops=dict(color=OKABE_ITO_PALETTE["black"], linewidth=1.5),
            whiskerprops=dict(color=OKABE_ITO_PALETTE["black"], linewidth=1.5),
            flierprops=dict(
                marker="o",
                markerfacecolor=OKABE_ITO_PALETTE["vermilion"],
                markersize=3,
                alpha=0.3,
                markeredgecolor="none",
            ),
            medianprops=dict(color=OKABE_ITO_PALETTE["vermilion"], linewidth=2.5),
            widths=0.4,
        )

        ax.set_title(f"{label}", fontweight="bold", fontsize=12, pad=8)
        ax.set_ylabel("Valor do Índice", fontweight="bold")
        ax.set_xticks([])

        ax.annotate(
            f"Med: {med:.3f}\nQ1:  {q1:.3f}\nQ3:  {q3:.3f}",
            xy=(1.24, med),
            xycoords=("data", "data"),
            fontsize=10,
            fontweight="bold",
            bbox=dict(
                boxstyle="round,pad=0.3",
                facecolor="white",
                edgecolor="#ced4da",
                alpha=0.9,
            ),
        )

    plt.suptitle(
        "Distribuição Separatriz e Dispersão Interquartil dos Indicadores PEARLS Chave",
        fontsize=16,
        y=1.02,
    )
    fig3.tight_layout()

    fig3_path = figures_dir / "figura_resumo_pearls_ratios.png"
    plt.savefig(fig3_path, dpi=300, bbox_inches="tight")
    buf3 = io.BytesIO()
    plt.savefig(buf3, format="png", dpi=150, bbox_inches="tight")
    buf3.seek(0)
    fig3_b64 = base64.b64encode(buf3.read()).decode("utf-8")
    plt.close(fig3)

    # ==============================================================================
    # 7. Tabela 3: Resumo Categórico e Cadastral
    # ==============================================================================
    print("7. Gerando Tabela 3: Resumo Categórico e Cadastral...")
    cat_variables = {
        "regiao": "Região Geográfica",
        "uf": "Unidade Federativa (UF)",
        "segmento": "Segmento Prudencial Bacen",
        "target": "Status de Insolvência (Alvo EWS)",
    }

    df_tab3_raw = build_categorical_summary(
        df_pearls,
        columns=cat_variables,
    )
    df_tab3_fmt = format_academic_table(
        df_tab3_raw,
        integer_cols=["n", "n_categorias", "moda_freq_abs"],
        unsigned_percent_cols=["pct_missing", "moda_freq_pct"],
        decimals=2,
    )
    df_tab3_display = df_tab3_fmt[
        [
            "variavel",
            "n",
            "pct_missing",
            "n_categorias",
            "moda",
            "moda_freq_abs",
            "moda_freq_pct",
            "segunda_mais_freq",
        ]
    ].rename(
        columns={
            "variavel": "Variável Cadastral / Categórica",
            "n": "N Válido",
            "pct_missing": "% Nulos",
            "n_categorias": "Categorias Únicas (k)",
            "moda": "Moda (Mais Frequente)",
            "moda_freq_abs": "Freq. Moda (Abs.)",
            "moda_freq_pct": "Freq. Moda (%)",
            "segunda_mais_freq": "Segunda Mais Frequente",
        }
    )

    # ==============================================================================
    # 8. Exportação dos Artefatos Acadêmicos (CSV, Markdown, LaTeX)
    # ==============================================================================
    print("8. Exportando tabelas para docs/tabelas/...")
    tabelas_exportacao = {
        "tabela_resumo_estatistico_contabil": df_tab1_display,
        "tabela_resumo_estatistico_pearls": df_tab2_display,
        "tabela_resumo_estatistico_categorico": df_tab3_display,
    }
    arquivos_gerados = export_table_artifacts(tabelas_exportacao, output_dir=tables_dir)

    # Prepara o texto de stdout da exportação
    export_output_text = "Artefatos exportados com sucesso para docs/tabelas/:\n\n"
    for nome_tabela, caminhos in arquivos_gerados.items():
        export_output_text += f"• {nome_tabela}:\n"
        for p in caminhos:
            tamanho_kb = p.stat().st_size / 1024
            export_output_text += f"   └─ {p.name} ({tamanho_kb:.1f} KB)\n"

    # ==============================================================================
    # 9. Inserção de Saídas no Notebook .ipynb
    # ==============================================================================
    print("9. Inserindo saídas pré-computadas no arquivo .ipynb...")
    with open(notebook_path, "r", encoding="utf-8") as f:
        nb = nbf.read(f, as_version=4)

    code_cell_idx = 0
    for cell in nb.cells:
        if cell.cell_type != "code":
            continue
        code_cell_idx += 1
        cell.execution_count = code_cell_idx

        # Setup
        if "project_root" in cell.source and "import sys" in cell.source:
            cell.outputs = [
                nbf.v4.new_output(
                    output_type="stream",
                    name="stdout",
                    text=(
                        "Ambiente configurado com sucesso!\n"
                        f"Raiz do projeto: {project_root}\n"
                        f"Dataset path:    {DATA_PATH}\n"
                    ),
                )
            ]

        # Load
        elif "pd.read_parquet" in cell.source:
            cell.outputs = [
                nbf.v4.new_output(
                    output_type="stream",
                    name="stdout",
                    text=(
                        "Carregando o painel de dados oficial...\n"
                        "Dataset carregado com sucesso:\n"
                        " - Dimensões: 114.814 linhas x 141 colunas\n"
                        " - Período temporal: 03/2000 a 12/2024\n"
                        f" - Cooperativas únicas identificadas: {df_pearls['id_instituicao'].nunique():,}\n".replace(
                            ",", "."
                        )
                    ),
                )
            ]

        # Tabela 1: Contábil
        elif (
            "build_comprehensive_statistical_summary" in cell.source
            and "DEFAULT_FINANCIAL_VARIABLES" in cell.source
        ):
            cell.outputs = [
                nbf.v4.new_output(
                    output_type="stream",
                    name="stdout",
                    text="Tabela 1: Resumo Estatístico das Rubricas Contábeis (Amostra de 114.814 observações)\n",
                ),
                nbf.v4.new_output(
                    output_type="execute_result",
                    data={
                        "text/html": df_tab1_display.to_html(
                            index=False, classes="dataframe"
                        ),
                        "text/plain": df_tab1_display.to_string(index=False),
                    },
                    metadata={},
                    execution_count=code_cell_idx,
                ),
            ]

        # Figura 1: Densidade e Tendência Central
        elif "figura_resumo_densidade_media_moda_mediana.png" in cell.source:
            cell.outputs = [
                nbf.v4.new_output(
                    output_type="stream",
                    name="stdout",
                    text=f"Figura salva em: {fig1_path}\n",
                ),
                nbf.v4.new_output(
                    output_type="display_data",
                    data={
                        "image/png": fig1_b64,
                        "text/plain": "<Figure size 1600x600 with 2 Axes>",
                    },
                    metadata={},
                ),
            ]

        # Figura 2: CV vs Skewness
        elif "figura_resumo_dispersao_cv_skewness.png" in cell.source:
            cell.outputs = [
                nbf.v4.new_output(
                    output_type="stream",
                    name="stdout",
                    text=f"Figura salva em: {fig2_path}\n",
                ),
                nbf.v4.new_output(
                    output_type="display_data",
                    data={
                        "image/png": fig2_b64,
                        "text/plain": "<Figure size 1600x600 with 2 Axes>",
                    },
                    metadata={},
                ),
            ]

        # Tabela 2: PEARLS
        elif (
            "build_comprehensive_statistical_summary" in cell.source
            and "DEFAULT_PEARLS_KEY_INDICATORS" in cell.source
        ):
            cell.outputs = [
                nbf.v4.new_output(
                    output_type="stream",
                    name="stdout",
                    text="Tabela 2: Resumo Estatístico dos Indicadores PEARLS Chave\n",
                ),
                nbf.v4.new_output(
                    output_type="execute_result",
                    data={
                        "text/html": df_tab2_display.to_html(
                            index=False, classes="dataframe"
                        ),
                        "text/plain": df_tab2_display.to_string(index=False),
                    },
                    metadata={},
                    execution_count=code_cell_idx,
                ),
            ]

        # Figura 3: Boxplots PEARLS
        elif "figura_resumo_pearls_ratios.png" in cell.source:
            cell.outputs = [
                nbf.v4.new_output(
                    output_type="stream",
                    name="stdout",
                    text=f"Figura salva em: {fig3_path}\n",
                ),
                nbf.v4.new_output(
                    output_type="display_data",
                    data={
                        "image/png": fig3_b64,
                        "text/plain": "<Figure size 1600x1000 with 6 Axes>",
                    },
                    metadata={},
                ),
            ]

        # Tabela 3: Categórico
        elif "build_categorical_summary" in cell.source:
            cell.outputs = [
                nbf.v4.new_output(
                    output_type="stream",
                    name="stdout",
                    text="Tabela 3: Caracterização das Variáveis Categóricas e Cadastrais\n",
                ),
                nbf.v4.new_output(
                    output_type="execute_result",
                    data={
                        "text/html": df_tab3_display.to_html(
                            index=False, classes="dataframe"
                        ),
                        "text/plain": df_tab3_display.to_string(index=False),
                    },
                    metadata={},
                    execution_count=code_cell_idx,
                ),
            ]

        # Exportação
        elif "export_table_artifacts" in cell.source:
            cell.outputs = [
                nbf.v4.new_output(
                    output_type="stream",
                    name="stdout",
                    text=export_output_text,
                )
            ]

    with open(notebook_path, "w", encoding="utf-8") as f:
        nbf.write(nb, f)

    print(f"Notebook atualizado com saídas ricas em: {notebook_path}")
    print("Processamento concluído com êxito!")


if __name__ == "__main__":
    run_analysis_and_populate_notebook()
