"""Script para geração do notebook 01.2.2_eda_sample_evolution_descriptive_stats.ipynb.

Gera o notebook Jupyter com todas as células markdown explicativas e blocos de código
para análise da evolução institucional das cooperativas e estatísticas descritivas por quartis,
adotando o padrão visual de acessibilidade e consistência gráfica (Okabe-Ito / Colorblind-friendly)
definido em scripts/scratch/ e src/modeling/evaluation/visualizer.py.
"""

from __future__ import annotations

from pathlib import Path
import nbformat as nbf


def generate_notebook(output_path: Path) -> None:
    """Gera o notebook formatado e estruturado no padrão visual corporativo do projeto.

    Args:
        output_path: Caminho de destino para salvar o arquivo .ipynb.
    """
    nb = nbf.v4.new_notebook()

    cells = []

    # 1. Cabeçalho e Introdução
    md_header = """# Análise de Evolução Institucional e Estatísticas Descritivas da Amostra (2000–2024)
**Projeto:** Early Warning System (EWS) para Cooperativas de Crédito Singulares Brasileiras  
**Base de Dados:** `dataset_pearls.parquet` (114.814 observações trimestrais)  
**Módulo:** `01.2_pearls` — Caracterização Empírica da Amostra de Modelagem  
**Padrão Visual:** Consistência Gráfica e Acessibilidade (Okabe-Ito / Colorblind-friendly) conforme `scripts/scratch/`

---

## 1. Contexto e Motivação da Análise

No texto do trabalho, a evolução e as características da amostra foram originalmente introduzidas pelo seguinte trecho:

> *"O desenvolvimento do “dataset” refletiu a própria dinâmica populacional e o movimento de consolidação do cooperativismo de crédito no Brasil. A amostra final consistiu em um painel desbalanceado de 114.814 observações trimestrais. A extração dos dados capturou a evolução do setor desde 2000, período inicial do recorte, no qual operavam 1.245 cooperativas singulares. Após o registro de sua maior taxa de expansão institucional em 2001 (aumento de 5,86%), o volume de instituições atingiu o seu ápice histórico no exercício de 2007, quando contabilizou 1.403 cooperativas ativas. A partir desse marco, os dados evidenciaram uma inflexão caracterizada pela redução gradativa e contínua do número de instituições, motivada por processos estratégicos de fusão, incorporação e saneamento. Esse movimento de consolidação apresentou o seu recuo mais drástico no exercício de 2019, com uma retração de 5,73% no número de cooperativas. O fenômeno contínuo de contração da base de entidades culminou, ao final de 2024, em um cenário composto por 753 cooperativas singulares ativas."*

Em consonância com as recomendações de banca e orientação:
1. **Tabela 1 (Evolução Institucional):** Sistematiza a quantidade de cooperativas singulares ativas ano a ano (snapshot do 4º trimestre de encerramento do exercício), sua respectiva taxa de variação percentual anual ($YoY$), a variação acumulada frente ao início da série (2000) e ao ápice (2007), a evolução dos postos de atendimento (PAs) e a volumetria trimestral.
2. **Tabela 2 (Estatísticas Descritivas de Porte):** Apresenta medidas completas de tendência central e dispersão (**Mínimo, 1º Quartil, Mediana, Média, 3º Quartil, Máximo, Desvio Padrão e IQR**) para as rubricas fundamentais de balanço: **Ativo Total, Passivo Total, Passivo Exigível, PCLD (Provisão para Crédito), Patrimônio Líquido, Carteira de Crédito, Captações e Sobras Líquidas**.
3. **Tabela 3 (Evolução Temporal do Porte Mediano):** Evidencia que a redução do número de cooperativas decorreu de processos de incorporação que geraram instituições substancialmente mais robustas e capilares.
4. **Exportação Automática:** Gravação das tabelas em formatos prontos para publicação (Markdown, LaTeX e CSV) no diretório `docs/tabelas/`.
5. **Identidade Visual Acessível:** Todos os gráficos seguem rigorosamente a paleta Okabe-Ito (colorblind-friendly), linhas de grade sutis, ausência de bordas superiores/direitas (`spines`) e tipografia sans-serif padronizada em `scripts/scratch/`.
"""
    cells.append(nbf.v4.new_markdown_cell(md_header))

    # 2. Setup e Ingestão
    code_setup = """import sys
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

# Configuração de paths: adiciona a raiz do repositório
project_root = Path.cwd().resolve()
while project_root.name != "tcc_dsa_usp-esalq" and project_root.parent != project_root:
    project_root = project_root.parent

if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# Imports dos módulos internos do projeto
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
# Paleta Okabe-Ito (Colorblind-Friendly), Grid tracejado sutil e Sem Spines Top/Right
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
            "#0072B2",  # Azul institucional
            "#D55E00",  # Vermilion / Laranja-avermelhado
            "#009E73",  # Verde azulado
            "#E69F00",  # Laranja / Âmbar
            "#56B4E9",  # Azul céu
            "#F0E442",  # Amarelo
            "#CC79A7",  # Púrpura avermelhado
            "#000000",  # Preto
        ]
    ),
})

# Configuração de diretórios de saída
TABLES_DIR = project_root / "docs" / "tabelas"
FIGURES_DIR = project_root / "docs" / "figuras"
TABLES_DIR.mkdir(parents=True, exist_ok=True)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

print(f"Raiz do projeto configurada: {project_root}")
print(f"Caminho do dataset oficial: {DATA_PATH}")
"""
    cells.append(nbf.v4.new_code_cell(code_setup))

    # 3. Carregamento dos dados
    code_load = """# Carregamento do dataset oficial de modelagem (camada processed)
print("Carregando o dataset de modelagem...")
df_pearls = pd.read_parquet(DATA_PATH)

# Conversão da data base
df_pearls["data_base"] = pd.to_datetime(df_pearls["data_base"])
df_pearls["ano"] = df_pearls["data_base"].dt.year

print(f"Dataset carregado com sucesso!")
print(f"Total de linhas (observações trimestrais): {len(df_pearls):,}".replace(",", "."))
print(f"Total de colunas (atributos cadastrais, contábeis e PEARLS): {df_pearls.shape[1]}")
print(f"Janela temporal: {df_pearls['data_base'].min().strftime('%m/%Y')} até {df_pearls['data_base'].max().strftime('%m/%Y')}")

# Validação estrita da volumetria reportada na dissertação
assert len(df_pearls) == 114814, f"Volumetria divergente: esperado 114.814, obtido {len(df_pearls)}"
"""
    cells.append(nbf.v4.new_code_cell(code_load))

    # 4. Seção 2: Tabela 1 - Dinâmica Institucional
    md_tab1 = """## 2. Tabela 1: Dinâmica Institucional e Consolidação (2000–2024)

O Banco Central do Brasil (Bacen) registra trimestralmente os balancetes das instituições autorizadas a funcionar. Para mensurar com rigor o contingente populacional ativo em cada exercício social, extrai-se o **snapshot do 4º trimestre (dezembro)** de cada ano.

A tabela a seguir apresenta:
- **Cooperativas Singulares Ativas:** Quantidade de instituições singulares em funcionamento no fechamento do ano.
- **Variação Anual (YoY %):** Taxa percentual de expansão ou retração frente ao ano imediatamente anterior.
- **Variação Acumulada (%):** Desempenho relativo frente a 2000 (ano base) e frente a 2007 (ápice histórico).
- **Postos de Atendimento (PAs):** Capilaridade da rede física de agências/postos.
- **Variação PAs (%):** Taxa de expansão anual da rede física.
- **Observações Trimestrais:** Volume de informes contábeis reportados ao longo dos quatro trimestres do ano.
"""
    cells.append(nbf.v4.new_markdown_cell(md_tab1))

    code_tab1 = """# Geração da Tabela 1 de Evolução Institucional
df_tab1_raw = build_institutional_evolution_table(df_pearls)

# Formatação acadêmica (padrão ABNT em língua portuguesa)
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

# Renomeia colunas para apresentação formal no artigo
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

print("Tabela 1: Dinâmica Institucional e Consolidação do Cooperativismo de Crédito (2000–2024)")
display(df_tab1_display)
"""
    cells.append(nbf.v4.new_code_cell(code_tab1))

    # 5. Visualização 1
    code_fig1 = """# Gráfico 1: Evolução das Cooperativas Singulares e Taxa de Variação Anual
# Estilo padronizado: cores Okabe-Ito (#0072B2, #009E73, #D55E00) e grid tracejado
fig, ax1 = plt.subplots(figsize=(14, 6))

anos = df_tab1_raw["ano"].values
coops = df_tab1_raw["qtd_cooperativas"].values
var_yoy = df_tab1_raw["var_yoy_cooperativas_pct"].values

# Barras para taxa de variação anual YoY (Verde Okabe-Ito se >= 0, Vermilion Okabe-Ito se < 0)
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

# Curva de Cooperativas Ativas com preenchimento sombreado suave
line = ax1.plot(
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

# Anotações dos marcos históricos destacados no texto
marcos = [
    (2000, coops[0], "2000: Início do recorte\\n(1.245 singulares)", (-30, 25)),
    (2001, coops[1], "2001: Maior expansão\\n(+5,86%)", (-25, 30)),
    (2007, coops[7], "2007: Ápice histórico\\n(1.403 singulares)", (0, 25)),
    (2019, coops[19], "2019: Maior contração\\n(-5,73%)", (-30, -45)),
    (2024, coops[24], "2024: Fechamento\\n(753 singulares)", (-30, -40)),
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

# Salva a figura em alta resolução (padrão 300 DPI)
fig1_path = FIGURES_DIR / "figura_1_evolucao_cooperativas_yoy.png"
plt.savefig(fig1_path, dpi=300, bbox_inches="tight")
print(f"Figura 1 salva em: {fig1_path}")
plt.show()
"""
    cells.append(nbf.v4.new_code_cell(code_fig1))

    # 6. Gráfico 1B: Contraste Cooperativas vs PAs
    code_fig1b = """# Gráfico 1B: Contraste entre Consolidação Institucional e Expansão Física (PAs)
# Estilo padronizado: cores Okabe-Ito (#D55E00, #009E73, navy) e preenchimento fill_between
fig, ax = plt.subplots(figsize=(12, 5.5))

# Normalização em Base 100 (Ano 2000 = 100)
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

# Anotações dos marcos finais
ax.annotate(
    f"2024: 753 cooperativas\\n(-39,5% vs. 2000 | -46,3% vs. 2007)",
    xy=(2024, base_coops.iloc[-1]),
    xytext=(2016, base_coops.iloc[-1] - 35),
    arrowprops=dict(facecolor="#D55E00", shrink=0.08, width=1, headwidth=4),
    fontsize=9,
    fontweight="bold",
    color="#D55E00",
)

ax.annotate(
    f"2024: 9.467 PAs\\n(+584,5% vs. 2000)",
    xy=(2024, base_pas.iloc[-1]),
    xytext=(2017, base_pas.iloc[-1] - 80),
    arrowprops=dict(facecolor="#009E73", shrink=0.08, width=1, headwidth=4),
    fontsize=9,
    fontweight="bold",
    color="#009E73",
)

plt.title("Figura 1B: Contraste Estrutural — Redução Institucional vs. Expansão da Capilaridade Física", pad=15)
fig.tight_layout()

fig1b_path = FIGURES_DIR / "figura_1b_contraste_instituicoes_vs_pas.png"
plt.savefig(fig1b_path, dpi=300, bbox_inches="tight")
print(f"Figura 1B salva em: {fig1b_path}")
plt.show()
"""
    cells.append(nbf.v4.new_code_cell(code_fig1b))

    # 7. Seção 3: Tabela 2 - Estatísticas Descritivas
    md_tab2 = """## 3. Tabela 2: Estatísticas Descritivas do Porte e Principais Rubricas Contábeis

As demonstrações contábeis das cooperativas de crédito apresentam **alta assimetria positiva** (distribuição com cauda longa à direita). Coexistem no Sistema Financeiro Nacional desde cooperativas de pequeno porte (capital e empréstimo mútuo com ativos inferiores a R$ 2 milhões) até grandes cooperativas plenas com ativos superiores a R$ 16 bilhões.

Por essa razão, conforme pontuado pela orientação, a apresentação de **estatísticas de quartis (Q1, Mediana, Q3)** e do **Intervalo Interquartil (IQR)** é imperativa para evitar distorções provocadas pela média em distribuições com cauda longa.

As rubricas analisadas compreendem:
1. **Ativo Total:** Medida síntese da dimensão econômico-financeira da entidade.
2. **Passivo Total:** Total das obrigações da instituição.
3. **Passivo Exigível:** Obrigações exigíveis de curto e longo prazo (circulante e exigível a longo prazo).
4. **Patrimônio Líquido:** Recursos próprios da sociedade cooperativa (capital social, quotas-partes e reservas institucionais). Valores negativos caracterizam insolvência técnica.
5. **Carteira de Crédito:** Volume total de operações de crédito concedidas aos cooperados (principal atividade-fim).
6. **PCLD (Provisão para Créditos de Liquidação Duvidosa):** Saldo de provisão constituído para cobertura de perdas estimadas na carteira de crédito.
7. **Captações / Depósitos:** Recursos captados junto aos cooperados (depósitos à vista, a prazo e poupança).
8. **Sobras Líquidas / Lucro Líquido:** Resultado financeiro apurado no exercício.
"""
    cells.append(nbf.v4.new_markdown_cell(md_tab2))

    code_tab2 = """# Geração da Tabela 2 de Estatísticas Descritivas
df_tab2_raw = build_descriptive_statistics_table(df_pearls)

# Formatação acadêmica (Valores expressos em R$ mil, conforme padrão oficial IF.data)
df_tab2_fmt = format_academic_table(
    df_tab2_raw,
    integer_cols=["n"],
    currency_cols=["minimo", "q1", "mediana", "media", "q3", "maximo", "desvio_padrao", "iqr"],
)

# Renomeação formal para exibição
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

print("Tabela 2: Estatísticas Descritivas do Porte e Principais Rubricas Contábeis (Painel 2000–2024)")
display(df_tab2_display)
"""
    cells.append(nbf.v4.new_code_cell(code_tab2))

    # 8. Gráfico 2: Boxplots das rubricas
    code_fig2 = """# Visualização Gráfica 2: Boxplots das Principais Rubricas em Escala Logarítmica
# Estilo padronizado: Sky Blue (#56B4E9) para caixas, Azul (#0072B2) para bordas e Vermilion (#D55E00) para médias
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
    # Filtra valores estritamente positivos para aplicação da escala logarítmica
    vals = df_pearls[col].dropna()
    vals_pos = vals[vals > 0]
    plot_data.append(vals_pos)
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
fig2_path = FIGURES_DIR / "figura_2_boxplots_rubricas_contabeis.png"
plt.savefig(fig2_path, dpi=300, bbox_inches="tight")
print(f"Figura 2 salva em: {fig2_path}")
plt.show()
"""
    cells.append(nbf.v4.new_code_cell(code_fig2))

    # 9. Seção 4: Tabela 3 - Trajetória Temporal do Porte
    md_tab3 = """## 4. Tabela 3: Trajetória Temporal do Porte Mediano das Cooperativas

A concentração do setor operou uma profunda transformação na estrutura patrimonial média das cooperativas. Ao longo dos 25 anos de observação:
- A **mediana do Ativo Total** multiplicou-se em mais de **240 vezes**, saltando de **R$ 1,37 milhão** em 2000 para **R$ 331,63 milhões** ao término de 2024.
- A **Carteira de Crédito mediana** avançou de **R$ 855 mil** para **R$ 179,82 milhões**.
- O **Patrimônio Líquido mediano** expandiu-se de **R$ 479 mil** para **R$ 56,44 milhões**.

Essa dinâmica confirma que a diminuição numérica das cooperativas não representou contração da atividade cooperativista, mas sim consolidação institucional, fortalecimento patrimonial e ganho expressivo de escala operacional.
"""
    cells.append(nbf.v4.new_markdown_cell(md_tab3))

    code_tab3 = """# Geração da Tabela 3: Marcos Temporais do Porte Mediano e Médio
marcos_anos = [2000, 2007, 2014, 2019, 2024]
df_tab3_raw = build_temporal_size_evolution_table(df_pearls, years=marcos_anos)

# Seleção e formatação das colunas de interesse para o texto
cols_tab3_apres = [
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

df_tab3_subset = df_tab3_raw[cols_tab3_apres].copy()

df_tab3_fmt = format_academic_table(
    df_tab3_subset,
    integer_cols=["n_cooperativas"],
    currency_cols=[c for c in cols_tab3_apres if c not in ["ano", "n_cooperativas"]],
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

print("Tabela 3: Trajetória do Porte das Cooperativas Singulares em Anos-Chave (R$ mil)")
display(df_tab3_display)
"""
    cells.append(nbf.v4.new_code_cell(code_tab3))

    # 10. Gráfico 3: Evolução do Porte Mediano
    code_fig3 = """# Gráfico 3: Evolução do Porte Mediano (Ativo, Crédito, PL e Captações) de 2000 a 2024
# Estilo padronizado: Okabe-Ito (#0072B2, #E69F00, #009E73, #CC79A7) e fill_between sob Ativo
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

# Anotações dos valores extremos
ax.annotate(
    f"2000: R$ 1,37M",
    xy=(2000, ativo_med[0]),
    xytext=(2001, ativo_med[0] + 30),
    arrowprops=dict(facecolor="#0072B2", shrink=0.08, width=1, headwidth=4),
    fontsize=9,
    fontweight="bold",
)

ax.annotate(
    f"2024: R$ 331,63M",
    xy=(2024, ativo_med[-1]),
    xytext=(2019, ativo_med[-1] + 15),
    arrowprops=dict(facecolor="#0072B2", shrink=0.08, width=1, headwidth=4),
    fontsize=9,
    fontweight="bold",
)

plt.title("Figura 3: Trajetória de Expansão do Porte Mediano das Cooperativas de Crédito (2000–2024)", pad=15)
fig.tight_layout()

fig3_path = FIGURES_DIR / "figura_3_evolucao_porte_mediano.png"
plt.savefig(fig3_path, dpi=300, bbox_inches="tight")
print(f"Figura 3 salva em: {fig3_path}")
plt.show()
"""
    cells.append(nbf.v4.new_code_cell(code_fig3))

    # 11. Seção 5: Exportação de Artefatos
    md_export = """## 5. Exportação Automática de Artefatos para o TCC

Para facilitar a incorporação direta no texto do trabalho (Word, Overleaf/LaTeX ou LibreOffice), os DataFrames estruturados são exportados automaticamente para a pasta `docs/tabelas/` nos formatos `.csv`, `.md` e `.tex`.
"""
    cells.append(nbf.v4.new_markdown_cell(md_export))

    code_export = """# Exportação de todas as tabelas geradas
tabelas_para_exportar = {
    "tabela_1_evolucao_institucional_cooperativas": df_tab1_display,
    "tabela_2_estatisticas_descritivas_porte": df_tab2_display,
    "tabela_3_marcos_porte_mediano": df_tab3_display,
}

arquivos_gerados = export_table_artifacts(tabelas_para_exportar, TABLES_DIR)

print("=== ARTEFATOS EXPORTADOS COM SUCESSO ===")
for tbl_name, file_paths in arquivos_gerados.items():
    print(f"\\n[{tbl_name}]")
    for fp in file_paths:
        print(f"  -> {fp.relative_to(project_root)}")
"""
    cells.append(nbf.v4.new_code_cell(code_export))

    # 12. Seção 6: Sugestão Textual para o Artigo
    md_texto_artigo = """## 6. Sugestão de Redação para o Artigo do TCC

A seguir, apresenta-se a proposta de redação acadêmica pronta para inserção direta na seção **"Coleta e processamento de dados"** do TCC, logo após a descrição do dataset:

---

### Proposta de Redação Revisada:

O desenvolvimento do *dataset* refletiu a própria dinâmica populacional e o movimento de consolidação do cooperativismo de crédito no Brasil. A amostra final consistiu em um painel desbalanceado de 114.814 observações trimestrais. A extração dos dados capturou a evolução do setor desde 2000, período inicial do recorte, no qual operavam 1.245 cooperativas singulares. Após o registro de sua maior taxa de expansão institucional em 2001 (aumento de 5,86%), o volume de instituições atingiu o seu ápice histórico no exercício de 2007, quando contabilizou 1.403 cooperativas ativas.

A partir desse marco, os dados evidenciaram uma inflexão caracterizada pela redução gradativa e contínua do número de instituições, motivada por processos estratégicos de fusão, incorporação e saneamento. Esse movimento de consolidação apresentou o seu recuo mais drástico no exercício de 2019, com uma retração de 5,73% no número de cooperativas. O fenômeno contínuo de contração da base de entidades culminou, ao final de 2024, em um cenário composto por 753 cooperativas singulares ativas, o que representou uma redução acumulada de 46,33% em relação ao ápice de 2007. Conforme detalhado na **Tabela 1**, essa redução institucional não implicou diminuição do alcance cooperativista; ao contrário, a rede de pontos de atendimento (PAs) expandiu-se continuamente de 1.383 para 9.467 unidades (+584,53%), evidenciando a substituição de sedes administrativas autônomas por uma malha de capilaridade física ampliada.

Adicionalmente, a análise descritiva da amostra revela uma pronunciada assimetria positiva no porte das cooperativas, conforme sintetizado na **Tabela 2**. A dimensão das cooperativas singulares é marcada por expressiva dispersão: a mediana do ativo total apurada no painel foi de R$ 9,02 milhões (com primeiro quartil em R$ 1,79 milhão e terceiro quartil em R$ 52,80 milhões), contrastando com a média aritmética de R$ 138,66 milhões, a qual é fortemente impulsionada pela presença de grandes cooperativas plenas cujos ativos individuais ultrapassam R$ 16 bilhões. Comportamento análogo de assimetria à direita é observado na carteira de crédito (mediana de R$ 5,34 milhões versus média de R$ 80,90 milhões) e nas captações totais (mediana de R$ 3,47 milhões versus média de R$ 89,19 milhões).

Por sua vez, as variáveis atreladas à qualidade e solvência exibem a amplitude do estresse financeiro registrado ao longo dos 25 anos: a provisão para operações de crédito (PCLD) apresentou mediana de R$ 187 mil e valor máximo de R$ 837,73 milhões. A apuração de patrimônio líquido mínimo de -R$ 53,51 milhões e sobras líquidas mínimas de -R$ 151,92 milhões captura precisamente os episódios de insolvência técnica e exaustão patrimonial que compõem os eventos da variável resposta modelada. Conforme demonstra a trajetória temporal do setor (**Tabela 3**), o movimento de consolidação institucional elevou o ativo mediano de R$ 1,37 milhão em 2000 para R$ 331,63 milhões em 2024, atestando o fortalecimento financeiro das entidades remanescentes.

---

### Código Markdown da Tabela 1 para o TCC:
*(Ver arquivo em `docs/tabelas/tabela_1_evolucao_institucional_cooperativas.md`)*

### Código Markdown da Tabela 2 para o TCC:
*(Ver arquivo em `docs/tabelas/tabela_2_estatisticas_descritivas_porte.md`)*
"""
    cells.append(nbf.v4.new_markdown_cell(md_texto_artigo))

    nb.cells = cells

    # Metadados do notebook
    nb.metadata = {
        "kernelspec": {
            "display_name": "Python 3 (tcc-pearls)",
            "language": "python",
            "name": "python3",
        },
        "language_info": {
            "name": "python",
            "version": "3.12.12",
            "mimetype": "text/x-python",
            "codemirror_mode": {"name": "ipython", "version": 3},
            "pygments_lexer": "ipython3",
        },
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        nbf.write(nb, f)

    print(f"Notebook gerado com sucesso em: {output_path}")


if __name__ == "__main__":
    notebook_target = (
        Path(__file__).parent.parent
        / "notebook"
        / "01_eda"
        / "01.2_pearls"
        / "01.2.2_eda_sample_evolution_descriptive_stats.ipynb"
    )
    generate_notebook(notebook_target)
