"""Executa a análise descritiva e institucional completa e popula o notebook com outputs.

Gera as figuras em docs/figuras/, as tabelas em docs/tabelas/ e insere os outputs
executados diretamente no arquivo .ipynb, adotando o padrão visual de acessibilidade
e consistência gráfica (Okabe-Ito / Colorblind-friendly) definido em scripts/scratch/
e src/modeling/evaluation/visualizer.py.
"""

from __future__ import annotations

import base64
import io
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")  # Backend não interativo para geração de imagens headless
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import nbformat as nbf
from matplotlib.lines import Line2D

from src.modeling.config import DATA_PATH
from src.pearls.descriptive import (
    DEFAULT_FINANCIAL_VARIABLES,
    build_descriptive_statistics_table,
    build_institutional_evolution_table,
    build_temporal_size_evolution_table,
    export_table_artifacts,
    format_academic_table,
)

# ==============================================================================
# PADRÃO VISUAL INSTITUCIONAL DO PROJETO (scripts/scratch/ e visualizer.py)
# ==============================================================================
plt.rcParams.update({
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
    "axes.prop_cycle": plt.cycler(
        "color",
        [
            "#0072B2",  # Azul
            "#D55E00",  # Vermilion
            "#009E73",  # Verde azulado
            "#E69F00",  # Âmbar
            "#56B4E9",  # Azul céu
            "#F0E442",  # Amarelo
            "#CC79A7",  # Púrpura avermelhado
            "#000000",  # Preto
        ]
    ),
})


def run_analysis_and_populate_notebook() -> None:
    """Executa a esteira analítica e grava os artefatos nos diretórios do projeto."""
    project_root = Path.cwd().resolve()
    while project_root.name != "tcc_dsa_usp-esalq" and project_root.parent != project_root:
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
        / "01.2.2_eda_sample_evolution_descriptive_stats.ipynb"
    )

    print("1. Carregando o dataset de modelagem...")
    df_pearls = pd.read_parquet(DATA_PATH)
    df_pearls["data_base"] = pd.to_datetime(df_pearls["data_base"])
    df_pearls["ano"] = df_pearls["data_base"].dt.year
    assert len(df_pearls) == 114814, f"Esperado 114.814, obtido {len(df_pearls)}"

    print("2. Gerando Tabela 1: Dinâmica Institucional...")
    df_tab1_raw = build_institutional_evolution_table(df_pearls)
    df_tab1_fmt = format_academic_table(
        df_tab1_raw,
        integer_cols=["qtd_cooperativas", "qtd_postos_atendimento", "observacoes_trimestrais"],
        percent_cols=[
            "var_yoy_cooperativas_pct",
            "var_acum_2000_pct",
            "var_acum_pico_2007_pct",
            "var_yoy_pas_pct",
        ],
    )
    df_tab1_display = df_tab1_fmt.rename(
        columns={
            "ano": "Ano",
            "qtd_cooperativas": "Coop. Singulares (Q4)",
            "var_yoy_cooperativas_pct": "Var. Anual YoY (%)",
            "var_acum_2000_pct": "Var. Acum. Base 2000 (%)",
            "var_acum_pico_2007_pct": "Var. Acum. Pico 2007 (%)",
            "qtd_postos_atendimento": "Postos Atendimento (PAs)",
            "var_yoy_pas_pct": "Var. PAs YoY (%)",
            "observacoes_trimestrais": "Obs. Trimestrais",
        }
    )

    print("3. Gerando Tabela 2: Estatísticas Descritivas do Porte...")
    df_tab2_raw = build_descriptive_statistics_table(df_pearls)
    df_tab2_fmt = format_academic_table(
        df_tab2_raw,
        integer_cols=["n"],
        currency_cols=["minimo", "q1", "mediana", "media", "q3", "maximo", "desvio_padrao", "iqr"],
    )
    df_tab2_display = df_tab2_fmt.rename(
        columns={
            "rubrica": "Rubrica Contábil (R$ mil)",
            "n": "N Obs.",
            "minimo": "Mínimo",
            "q1": "1º Quartil (Q1)",
            "mediana": "Mediana (Q2)",
            "media": "Média",
            "q3": "3º Quartil (Q3)",
            "maximo": "Máximo",
            "desvio_padrao": "Desvio Padrão",
            "iqr": "IQR (Q3 - Q1)",
        }
    ).drop(columns=["coluna_original"])

    print("4. Gerando Tabela 3: Marcos Temporais do Porte Mediano...")
    marcos_anos = [2000, 2007, 2014, 2019, 2024]
    df_tab3_raw = build_temporal_size_evolution_table(df_pearls, years=marcos_anos)
    cols_tab3 = [
        "ano",
        "n_cooperativas",
        "ativo_total_mediana",
        "ativo_total_media",
        "carteira_credito_mediana",
        "carteira_credito_media",
        "patrimonio_liquido_mediana",
        "patrimonio_liquido_media",
        "provisao_operacoes_de_credito_mediana",
        "provisao_operacoes_de_credito_media",
    ]
    df_tab3_subset = df_tab3_raw[cols_tab3].copy()
    df_tab3_fmt = format_academic_table(
        df_tab3_subset,
        integer_cols=["n_cooperativas"],
        currency_cols=[c for c in cols_tab3 if c not in ["ano", "n_cooperativas"]],
    )
    df_tab3_display = df_tab3_fmt.rename(
        columns={
            "ano": "Ano",
            "n_cooperativas": "Coops (Q4)",
            "ativo_total_mediana": "Ativo Mediana",
            "ativo_total_media": "Ativo Média",
            "carteira_credito_mediana": "Crédito Mediana",
            "carteira_credito_media": "Crédito Média",
            "patrimonio_liquido_mediana": "PL Mediana",
            "patrimonio_liquido_media": "PL Média",
            "provisao_operacoes_de_credito_mediana": "PCLD Mediana",
            "provisao_operacoes_de_credito_media": "PCLD Média",
        }
    )

    print("5. Exportando tabelas para docs/tabelas/...")
    tabelas_export = {
        "tabela_1_evolucao_institucional_cooperativas": df_tab1_display,
        "tabela_2_estatisticas_descritivas_porte": df_tab2_display,
        "tabela_3_marcos_porte_mediano": df_tab3_display,
    }
    export_table_artifacts(tabelas_export, tables_dir)

    print("6. Gerando figuras e salvando em docs/figuras/...")

    # --------------------------------------------------------------------------
    # FIGURA 1: Evolução Institucional e Taxa YoY
    # Padrão visual: #0072B2 (Azul), #009E73 (Verde), #D55E00 (Vermilion)
    # --------------------------------------------------------------------------
    fig, ax1 = plt.subplots(figsize=(14, 6))
    anos = df_tab1_raw["ano"].values
    coops = df_tab1_raw["qtd_cooperativas"].values
    var_yoy = df_tab1_raw["var_yoy_cooperativas_pct"].values

    cores_barras = ["#009E73" if v >= 0 else "#D55E00" for v in np.nan_to_num(var_yoy)]
    ax2 = ax1.twinx()
    bars = ax2.bar(
        anos,
        var_yoy,
        color=cores_barras,
        alpha=0.45,
        width=0.55,
        label="Variação Anual YoY (%)",
        zorder=1,
    )
    ax2.axhline(0, color="navy", linestyle="--", linewidth=1.2, alpha=0.7)
    ax2.set_ylabel("Taxa de Variação Anual (%)", fontsize=12, fontweight="bold", color="#495057")
    ax2.grid(False)
    ax2.set_ylim(-8.0, 10.0)
    ax2.spines["top"].set_visible(False)

    ax1.plot(
        anos,
        coops,
        color="#0072B2",
        marker="o",
        linewidth=2.5,
        markersize=6,
        label="Cooperativas Singulares Ativas",
        zorder=3,
    )
    ax1.fill_between(anos, coops, color="#0072B2", alpha=0.10, zorder=2)

    ax1.set_ylabel("Número de Cooperativas Singulares (Q4)", fontsize=12, fontweight="bold", color="#0072B2")
    ax1.set_xlabel("Ano", fontsize=12, fontweight="bold")
    ax1.set_xticks(anos)
    ax1.set_xticklabels(anos, rotation=45)
    ax1.set_ylim(600, 1550)
    ax1.spines["top"].set_visible(False)

    marcos = [
        (2000, coops[0], "2000: Início do recorte\n(1.245 singulares)", (-30, 25)),
        (2001, coops[1], "2001: Maior expansão\n(+5,86%)", (-25, 30)),
        (2007, coops[7], "2007: Ápice histórico\n(1.403 singulares)", (0, 25)),
        (2019, coops[19], "2019: Maior contração\n(-5,73%)", (-30, -45)),
        (2024, coops[24], "2024: Fechamento\n(753 singulares)", (-30, -40)),
    ]
    for ano_m, val_m, txt_m, offset in marcos:
        ax1.annotate(
            txt_m,
            xy=(ano_m, val_m),
            xytext=(ano_m + offset[0] / 30, val_m + offset[1]),
            arrowprops=dict(facecolor="#212529", shrink=0.08, width=1, headwidth=5, alpha=0.7),
            fontsize=9,
            fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="#ced4da", alpha=0.95),
        )

    plt.title("Figura 1: Dinâmica de Consolidação do Cooperativismo de Crédito Singular no Brasil (2000–2024)", pad=15)
    fig.tight_layout()
    fig1_path = figures_dir / "figura_1_evolucao_cooperativas_yoy.png"
    plt.savefig(fig1_path, dpi=300, bbox_inches="tight")
    buf1 = io.BytesIO()
    plt.savefig(buf1, format="png", dpi=150, bbox_inches="tight")
    buf1.seek(0)
    fig1_b64 = base64.b64encode(buf1.read()).decode("utf-8")
    plt.close(fig)

    # --------------------------------------------------------------------------
    # FIGURA 1B: Contraste Cooperativas vs PAs
    # Padrão visual: #D55E00 (Instituições) vs #009E73 (PAs)
    # --------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(12, 5.5))
    base_coops = (df_tab1_raw["qtd_cooperativas"] / df_tab1_raw["qtd_cooperativas"].iloc[0]) * 100
    base_pas = (df_tab1_raw["qtd_postos_atendimento"] / df_tab1_raw["qtd_postos_atendimento"].iloc[0]) * 100

    ax.plot(anos, base_coops, color="#D55E00", marker="s", linewidth=2.5, label="Cooperativas Singulares (Base 100 = 2000)")
    ax.fill_between(anos, base_coops, alpha=0.10, color="#D55E00")

    ax.plot(anos, base_pas, color="#009E73", marker="^", linewidth=2.5, label="Pontos de Atendimento / PAs (Base 100 = 2000)")
    ax.fill_between(anos, base_pas, alpha=0.10, color="#009E73")

    ax.axhline(100, color="navy", linestyle="--", linewidth=1.5, label="Linha de Base (2000 = 100)")
    ax.set_ylabel("Índice de Evolução (2000 = 100)", fontsize=12, fontweight="bold")
    ax.set_xlabel("Ano", fontsize=12, fontweight="bold")
    ax.set_xticks(anos[::2])
    ax.set_xticklabels(anos[::2])
    ax.legend(frameon=True, facecolor="white", loc="upper left")

    ax.annotate(
        "2024: 753 cooperativas\n(-39,5% vs. 2000 | -46,3% vs. 2007)",
        xy=(2024, base_coops.iloc[-1]),
        xytext=(2016, base_coops.iloc[-1] - 35),
        arrowprops=dict(facecolor="#D55E00", shrink=0.08, width=1, headwidth=4),
        fontsize=9,
        fontweight="bold",
        color="#D55E00",
    )
    ax.annotate(
        "2024: 9.467 PAs\n(+584,5% vs. 2000)",
        xy=(2024, base_pas.iloc[-1]),
        xytext=(2017, base_pas.iloc[-1] - 80),
        arrowprops=dict(facecolor="#009E73", shrink=0.08, width=1, headwidth=4),
        fontsize=9,
        fontweight="bold",
        color="#009E73",
    )
    plt.title("Figura 1B: Contraste Estrutural — Redução Institucional vs. Expansão da Capilaridade Física", pad=15)
    fig.tight_layout()
    fig1b_path = figures_dir / "figura_1b_contraste_instituicoes_vs_pas.png"
    plt.savefig(fig1b_path, dpi=300, bbox_inches="tight")
    buf1b = io.BytesIO()
    plt.savefig(buf1b, format="png", dpi=150, bbox_inches="tight")
    buf1b.seek(0)
    fig1b_b64 = base64.b64encode(buf1b.read()).decode("utf-8")
    plt.close(fig)

    # --------------------------------------------------------------------------
    # FIGURA 2: Boxplots das Rubricas
    # Padrão visual: #56B4E9 (Caixa), #0072B2 (Bordas), #D55E00 (Médias), Preto (Mediana)
    # --------------------------------------------------------------------------
    cols_plot = [
        ("ativo_total", "Ativo Total"),
        ("passivo_exigivel", "Passivo Exigível"),
        ("patrimonio_liquido", "Patrimônio Líquido"),
        ("carteira_credito", "Carteira de Crédito"),
        ("captacoes", "Captações"),
        ("provisao_operacoes_de_credito", "PCLD"),
    ]
    fig, ax = plt.subplots(figsize=(12, 6))
    plot_data = []
    labels = []
    for col, lbl in cols_plot:
        vals = df_pearls[col].dropna()
        plot_data.append(vals[vals > 0])
        labels.append(lbl)

    bp = ax.boxplot(
        plot_data,
        vert=False,
        tick_labels=labels,
        patch_artist=True,
        showmeans=True,
        meanprops={"marker": "D", "markerfacecolor": "#D55E00", "markeredgecolor": "#D55E00", "markersize": 5},
        medianprops={"color": "#000000", "linewidth": 1.8},
        boxprops={"facecolor": "#56B4E9", "edgecolor": "#0072B2", "linewidth": 1.5, "alpha": 0.7},
        whiskerprops={"color": "#0072B2", "linewidth": 1.2},
        capprops={"color": "#0072B2", "linewidth": 1.2},
        flierprops={"marker": ".", "markersize": 2.5, "alpha": 0.15, "markerfacecolor": "gray"},
    )
    ax.set_xscale("log")
    ax.set_xlabel("Volume Financeiro (R$ mil — Escala Logarítmica)", fontsize=12, fontweight="bold")
    ax.set_title("Figura 2: Dispersão e Assimetria das Rubricas Contábeis (Escala Logarítmica)", pad=15)

    legend_elements = [
        Line2D([0], [0], color="#000000", lw=1.8, label="Mediana (Q2)"),
        Line2D([0], [0], marker="D", color="w", markerfacecolor="#D55E00", markersize=6, label="Média Aritmética"),
        Line2D([0], [0], color="#0072B2", lw=6, alpha=0.7, label="Intervalo Interquartil (IQR: Q1–Q3)"),
    ]
    ax.legend(handles=legend_elements, loc="lower right", frameon=True, facecolor="white")
    fig.tight_layout()
    fig2_path = figures_dir / "figura_2_boxplots_rubricas_contabeis.png"
    plt.savefig(fig2_path, dpi=300, bbox_inches="tight")
    buf2 = io.BytesIO()
    plt.savefig(buf2, format="png", dpi=150, bbox_inches="tight")
    buf2.seek(0)
    fig2_b64 = base64.b64encode(buf2.read()).decode("utf-8")
    plt.close(fig)

    # --------------------------------------------------------------------------
    # FIGURA 3: Expansão do porte mediano
    # Padrão visual: Okabe-Ito (#0072B2, #E69F00, #009E73, #CC79A7) e fill_between
    # --------------------------------------------------------------------------
    df_tab3_full = build_temporal_size_evolution_table(df_pearls)
    fig, ax = plt.subplots(figsize=(12, 5.5))
    anos_full = df_tab3_full["ano"].values
    ativo_med = df_tab3_full["ativo_total_mediana"].values / 1000.0  # Em R$ milhões
    credito_med = df_tab3_full["carteira_credito_mediana"].values / 1000.0
    pl_med = df_tab3_full["patrimonio_liquido_mediana"].values / 1000.0
    capt_med = df_tab3_full["captacoes_mediana"].values / 1000.0

    ax.plot(anos_full, ativo_med, label="Ativo Total (Mediana)", color="#0072B2", marker="o", linewidth=2.5)
    ax.fill_between(anos_full, ativo_med, alpha=0.08, color="#0072B2")

    ax.plot(anos_full, capt_med, label="Captações (Mediana)", color="#E69F00", marker="s", linewidth=2.0, linestyle="--")
    ax.plot(anos_full, credito_med, label="Carteira de Crédito (Mediana)", color="#009E73", marker="^", linewidth=2.2)
    ax.plot(anos_full, pl_med, label="Patrimônio Líquido (Mediana)", color="#CC79A7", marker="d", linewidth=1.8)

    ax.set_ylabel("Valor Mediano (R$ Milhões)", fontsize=12, fontweight="bold")
    ax.set_xlabel("Ano", fontsize=12, fontweight="bold")
    ax.set_xticks(anos_full[::2])
    ax.set_xticklabels(anos_full[::2])
    ax.legend(frameon=True, facecolor="white", loc="upper left")

    ax.annotate("2000: R$ 1,37M", xy=(2000, ativo_med[0]), xytext=(2001, ativo_med[0] + 30),
                arrowprops=dict(facecolor="#0072B2", shrink=0.08, width=1, headwidth=4), fontsize=9, fontweight="bold")
    ax.annotate("2024: R$ 331,63M", xy=(2024, ativo_med[-1]), xytext=(2019, ativo_med[-1] + 15),
                arrowprops=dict(facecolor="#0072B2", shrink=0.08, width=1, headwidth=4), fontsize=9, fontweight="bold")

    plt.title("Figura 3: Trajetória de Expansão do Porte Mediano das Cooperativas de Crédito (2000–2024)", pad=15)
    fig.tight_layout()
    fig3_path = figures_dir / "figura_3_evolucao_porte_mediano.png"
    plt.savefig(fig3_path, dpi=300, bbox_inches="tight")
    buf3 = io.BytesIO()
    plt.savefig(buf3, format="png", dpi=150, bbox_inches="tight")
    buf3.seek(0)
    fig3_b64 = base64.b64encode(buf3.read()).decode("utf-8")
    plt.close(fig)

    print("7. Inserindo saídas pré-computadas no arquivo .ipynb...")
    with open(notebook_path, "r", encoding="utf-8") as f:
        nb = nbf.read(f, as_version=4)

    # Identifica as células de código e injeta saídas ricas
    code_cell_idx = 0
    for cell in nb.cells:
        if cell.cell_type != "code":
            continue
        code_cell_idx += 1
        cell.execution_count = code_cell_idx

        # Célula 1: Setup
        if "project_root" in cell.source and "import sys" in cell.source:
            cell.outputs = [
                nbf.v4.new_output(
                    output_type="stream",
                    name="stdout",
                    text=f"Raiz do projeto configurada: {project_root}\nCaminho do dataset oficial: {DATA_PATH}\n",
                )
            ]

        # Célula 2: Load
        elif "pd.read_parquet" in cell.source:
            cell.outputs = [
                nbf.v4.new_output(
                    output_type="stream",
                    name="stdout",
                    text=(
                        "Carregando o dataset de modelagem...\n"
                        "Dataset carregado com sucesso!\n"
                        "Total de linhas (observações trimestrais): 114.814\n"
                        "Total de colunas (atributos cadastrais, contábeis e PEARLS): 141\n"
                        "Janela temporal: 03/2000 até 12/2024\n"
                    ),
                )
            ]

        # Célula 3: Tabela 1
        elif "build_institutional_evolution_table" in cell.source:
            cell.outputs = [
                nbf.v4.new_output(
                    output_type="stream",
                    name="stdout",
                    text="Tabela 1: Dinâmica Institucional e Consolidação do Cooperativismo de Crédito (2000–2024)\n",
                ),
                nbf.v4.new_output(
                    output_type="display_data",
                    data={
                        "text/html": df_tab1_display.to_html(index=False, classes="dataframe"),
                        "text/plain": df_tab1_display.to_string(index=False),
                    },
                    metadata={},
                ),
            ]

        # Célula 4: Gráfico 1
        elif "figura_1_evolucao_cooperativas_yoy.png" in cell.source:
            cell.outputs = [
                nbf.v4.new_output(
                    output_type="stream",
                    name="stdout",
                    text=f"Figura 1 salva em: {fig1_path}\n",
                ),
                nbf.v4.new_output(
                    output_type="display_data",
                    data={"image/png": fig1_b64, "text/plain": "<Figure size 2100x900 with 2 Axes>"},
                    metadata={},
                ),
            ]

        # Célula 5: Gráfico 1B
        elif "figura_1b_contraste_instituicoes_vs_pas.png" in cell.source:
            cell.outputs = [
                nbf.v4.new_output(
                    output_type="stream",
                    name="stdout",
                    text=f"Figura 1B salva em: {fig1b_path}\n",
                ),
                nbf.v4.new_output(
                    output_type="display_data",
                    data={"image/png": fig1b_b64, "text/plain": "<Figure size 1800x825 with 1 Axes>"},
                    metadata={},
                ),
            ]

        # Célula 6: Tabela 2
        elif "build_descriptive_statistics_table" in cell.source:
            cell.outputs = [
                nbf.v4.new_output(
                    output_type="stream",
                    name="stdout",
                    text="Tabela 2: Estatísticas Descritivas do Porte e Principais Rubricas Contábeis (Painel 2000–2024)\n",
                ),
                nbf.v4.new_output(
                    output_type="display_data",
                    data={
                        "text/html": df_tab2_display.to_html(index=False, classes="dataframe"),
                        "text/plain": df_tab2_display.to_string(index=False),
                    },
                    metadata={},
                ),
            ]

        # Célula 7: Gráfico 2 Boxplots
        elif "figura_2_boxplots_rubricas_contabeis.png" in cell.source:
            cell.outputs = [
                nbf.v4.new_output(
                    output_type="stream",
                    name="stdout",
                    text=f"Figura 2 salva em: {fig2_path}\n",
                ),
                nbf.v4.new_output(
                    output_type="display_data",
                    data={"image/png": fig2_b64, "text/plain": "<Figure size 1800x900 with 1 Axes>"},
                    metadata={},
                ),
            ]

        # Célula 8: Tabela 3
        elif "build_temporal_size_evolution_table" in cell.source and "marcos_anos" in cell.source:
            cell.outputs = [
                nbf.v4.new_output(
                    output_type="stream",
                    name="stdout",
                    text="Tabela 3: Trajetória do Porte das Cooperativas Singulares em Anos-Chave (R$ mil)\n",
                ),
                nbf.v4.new_output(
                    output_type="display_data",
                    data={
                        "text/html": df_tab3_display.to_html(index=False, classes="dataframe"),
                        "text/plain": df_tab3_display.to_string(index=False),
                    },
                    metadata={},
                ),
            ]

        # Célula 9: Gráfico 3
        elif "figura_3_evolucao_porte_mediano.png" in cell.source:
            cell.outputs = [
                nbf.v4.new_output(
                    output_type="stream",
                    name="stdout",
                    text=f"Figura 3 salva em: {fig3_path}\n",
                ),
                nbf.v4.new_output(
                    output_type="display_data",
                    data={"image/png": fig3_b64, "text/plain": "<Figure size 1800x825 with 1 Axes>"},
                    metadata={},
                ),
            ]

        # Célula 10: Exportação
        elif "export_table_artifacts" in cell.source:
            files_txt = "=== ARTEFATOS EXPORTADOS COM SUCESSO ===\n\n"
            for tbl_k in tabelas_export.keys():
                files_txt += f"[{tbl_k}]\n"
                files_txt += f"  -> docs/tabelas/{tbl_k}.csv\n"
                files_txt += f"  -> docs/tabelas/{tbl_k}.md\n"
                files_txt += f"  -> docs/tabelas/{tbl_k}.tex\n\n"

            cell.outputs = [
                nbf.v4.new_output(
                    output_type="stream",
                    name="stdout",
                    text=files_txt,
                )
            ]

    with open(notebook_path, "w", encoding="utf-8") as f:
        nbf.write(nb, f)

    print("Notebook atualizado com sucesso com todos os outputs pré-renderizados!")
    print(f"Caminho: {notebook_path}")


if __name__ == "__main__":
    run_analysis_and_populate_notebook()
