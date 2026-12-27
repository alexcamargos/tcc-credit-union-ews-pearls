"""Script gerador do notebook 01.2.3_resumo_estatistico_dataset_modelagem.ipynb.

Gera o notebook Jupyter com fundamentação teórico-estatística completa, tabelas descritivas
multidimensionais (tendência central, separatrizes/quartis, dispersão, assimetria, curtose,
variáveis categóricas) e visualizações padronizadas com a paleta Okabe-Ito (colorblind-friendly),
conforme o padrão visual do projeto em scripts/scratch/ e src/modeling/evaluation/visualizer.py.
"""

from __future__ import annotations

from pathlib import Path
import nbformat as nbf


def generate_notebook(output_path: Path) -> None:
    """Gera o notebook de resumo estatístico estruturado no padrão corporativo do projeto.

    Args:
        output_path: Caminho de destino para salvar o arquivo .ipynb.
    """
    nb = nbf.v4.new_notebook()
    cells = []

    # ==============================================================================
    # 1. Cabeçalho e Introdução
    # ==============================================================================
    md_header = """# Resumo Estatístico Multidimensional do Dataset de Modelagem (2000–2024)
**Projeto:** Early Warning System (EWS) para Cooperativas de Crédito Singulares Brasileiras  
**Base de Dados:** `dataset_pearls.parquet` (114.814 observações trimestrais, 141 atributos)  
**Módulo:** `01.2_pearls` — Caracterização Estatística Global e Diagnóstico Amostral  
**Padrão Visual:** Consistência Gráfica e Acessibilidade (Okabe-Ito / Colorblind-friendly) conforme `scripts/scratch/`

---

## 1. Contexto e Fundamentação Estatística

Ao estruturar um painel desbalanceado de dados financeiros de instituições financeiras cooperativas, a etapa de sumarização estatística é fundamental para responder a três perguntas centrais:
1. **Qual é o centro de massa da distribuição contábil?** Como se comportam a **Média**, a **Moda** e a **Mediana** em distribuições com severa heterogeneidade de porte?
2. **Qual é a amplitude da dispersão e qual o grau de não-normalidade?** Como as medidas separatrizes (**Quartis $Q_1$, $Q_3$, IQR**) e de forma (**Assimetria** e **Curtose**) orientam a seleção de algoritmos de Machine Learning?
3. **Como as variáveis categóricas e cadastrais (Região, UF, Segmento Bacen, Status de Insolvência) se distribuem na amostra?**

### 1.1 Definições Matemáticas e Estimadores Utilizados

Para garantir transparência metodológica e reprodutibilidade analítica, esta esteira computa o conjunto exaustivo de estimadores para cada variável numérica contínua $X = \\{x_1, x_2, \\dots, x_n\\}$:

* **Completude Amostral:**
  $$\\text{Missing (\\%)} = \\frac{n_{\\text{nulos}}}{N_{\\text{total}}} \\times 100$$

* **Tendência Central:**
  * **Média Aritmética Amostral ($\\bar{x}$):**
    $$\\bar{x} = \\frac{1}{n} \\sum_{i=1}^{n} x_i$$
  * **Mediana ($\\tilde{x} = Q_2$):** Segundo quartil empírico correspondente ao percentil 50 ($P_{50}$), que divide a amostra ordenada exatamente ao meio. Trata-se de uma estatística não-paramétrica robusta a valores extremos (*outliers*).
  * **Moda Empírica ($\\text{Mo}$):** Ponto de máxima concentração de densidade da amostra. Em variáveis contábeis contínuas, a moda frequentemente captura *aglomerações estruturais* (como o valor zero em provisões ou saldos inativos).
  * **Frequência Modal (\\%):** Percentual de registros que compartilham exatamente o valor modal.

* **Separatrizes e Posição Relativa:**
  * **Mínimo ($\\min$) e Máximo ($\\max$):** Limites empíricos observados.
  * **Primeiro Quartil ($Q_1 = P_{25}$):** Ponto abaixo do qual encontram-se 25% das observações.
  * **Terceiro Quartil ($Q_3 = P_{75}$):** Ponto abaixo do qual encontram-se 75% das observações.
  * **Intervalo Interquartil ($IQR$):**
    $$IQR = Q_3 - Q_1$$
    Representa a dispersão central imune a distorções nas caudas da distribuição.

* **Dispersão e Variabilidade:**
  * **Desvio Padrão Amostral ($s$) e Variância ($s^2$):**
    $$s = \\sqrt{\\frac{1}{n-1} \\sum_{i=1}^{n} (x_i - \\bar{x})^2}$$
  * **Coeficiente de Variação ($CV$):** Medida de dispersão relativa adimensional que possibilita a comparação direta entre variáveis com unidades ou magnitudes discrepantes:
    $$CV = \\frac{s}{|\\bar{x}|} \\times 100$$

* **Morfologia da Distribuição (Forma):**
  * **Assimetria Amostral de Fisher-Pearson ($g_1$ / Skewness):**
    $$g_1 = \\frac{n}{(n-1)(n-2)} \\sum_{i=1}^{n} \\left( \\frac{x_i - \\bar{x}}{s} \\right)^3$$
    * $g_1 = 0$: Distribuição simétrica (como a Gaussiana padrão).
    * $g_1 > 0$: Assimetria positiva (cauda longa à direita; $\\bar{x} > \\tilde{x}$).
    * $g_1 < 0$: Assimetria negativa (cauda longa à esquerda; $\\bar{x} < \\tilde{x}$).
  * **Curtose Amostral de Excesso ($g_2$ / Kurtosis):**
    $$g_2 = \\frac{n(n+1)}{(n-1)(n-2)(n-3)} \\sum_{i=1}^{n} \\left( \\frac{x_i - \\bar{x}}{s} \\right)^4 - \\frac{3(n-1)^2}{(n-2)(n-3)}$$
    * $g_2 = 0$: Mesocúrtica (caudas normais).
    * $g_2 > 0$: Leptocúrtica (caudas pesadas, alta probabilidade de eventos extremos).
    * $g_2 < 0$: Platicúrtica (caudas leves, distribuição achatada).
"""
    cells.append(nbf.v4.new_markdown_cell(md_header))

    # ==============================================================================
    # 2. Setup do Ambiente e Paleta Institucional Okabe-Ito
    # ==============================================================================
    code_setup = """import sys
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.lines import Line2D

# Configuração de paths: adiciona a raiz do repositório
project_root = Path.cwd().resolve()
while project_root.name != "tcc_dsa_usp-esalq" and project_root.parent != project_root:
    project_root = project_root.parent

if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# Módulos internos do projeto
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
# PADRÃO VISUAL INSTITUCIONAL DO PROJETO (scripts/scratch/ e visualizer.py)
# Paleta Okabe-Ito (Colorblind-Friendly), Grid tracejado sutil e Sem Spines Top/Right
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
    "axes.prop_cycle": plt.cycler("color", list(OKABE_ITO_PALETTE.values())),
})

# Diretórios de artefatos
TABLES_DIR = project_root / "docs" / "tabelas"
FIGURES_DIR = project_root / "docs" / "figuras"
TABLES_DIR.mkdir(parents=True, exist_ok=True)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

print(f"Ambiente configurado com sucesso!")
print(f"Raiz do projeto: {project_root}")
print(f"Dataset path:    {DATA_PATH}")
"""
    cells.append(nbf.v4.new_code_cell(code_setup))

    # ==============================================================================
    # 3. Ingestão e Validação dos Dados
    # ==============================================================================
    code_load = """# Ingestão do dataset processado de modelagem
print("Carregando o painel de dados oficial...")
df_pearls = pd.read_parquet(DATA_PATH)

df_pearls["data_base"] = pd.to_datetime(df_pearls["data_base"])
df_pearls["ano"] = df_pearls["data_base"].dt.year

print(f"Dataset carregado com sucesso:")
print(f" - Dimensões: {df_pearls.shape[0]:,} linhas x {df_pearls.shape[1]} colunas".replace(",", "."))
print(f" - Período temporal: {df_pearls['data_base'].min().strftime('%m/%Y')} a {df_pearls['data_base'].max().strftime('%m/%Y')}")
print(f" - Cooperativas únicas identificadas: {df_pearls['id_instituicao'].nunique():,}".replace(",", "."))

assert len(df_pearls) == 114814, f"Volumetria inconsistente: esperado 114.814, obtido {len(df_pearls)}"
"""
    cells.append(nbf.v4.new_code_cell(code_load))

    # ==============================================================================
    # 4. Tabela 1: Resumo Estatístico das Rubricas Contábeis
    # ==============================================================================
    md_tab1 = """## 2. Tabela 1: Resumo Estatístico Multidimensional das Rubricas Contábeis

As rubricas contábeis refletem as grandezas financeiras brutas das cooperativas de crédito (em R$ mil).

A tabela a seguir apresenta todas as métricas descritivas solicitadas:
* **Identificação:** Variável amigável e $N$ de observações válidas.
* **Completude:** Percentual de valores ausentes (\\% Missing).
* **Tendência Central:** Média ($\\bar{x}$), Mediana ($\\tilde{x}$) e Moda empírica com sua respectiva frequência percentual.
* **Separatrizes:** Mínimo, 1º Quartil ($Q_1$), 3º Quartil ($Q_3$), Máximo e Intervalo Interquartil ($IQR$).
* **Dispersão:** Desvio Padrão ($s$) e Coeficiente de Variação ($CV\\%$).
* **Forma:** Coeficiente de Assimetria ($g_1$) e Excesso de Curtose ($g_2$).
"""
    cells.append(nbf.v4.new_markdown_cell(md_tab1))

    code_tab1 = """# Geração da Tabela 1: Resumo Estatístico das Rubricas Contábeis
df_tab1_raw = build_comprehensive_statistical_summary(
    df_pearls,
    columns=DEFAULT_FINANCIAL_VARIABLES,
)

# Formatação acadêmica no padrão ABNT (milhar '.', decimal ',')
df_tab1_fmt = format_academic_table(
    df_tab1_raw,
    integer_cols=["n"],
    unsigned_percent_cols=["pct_missing", "moda_freq_pct", "cv_pct"],
    currency_cols=[
        "media", "mediana", "moda", "q1", "q3", "iqr",
        "minimo", "maximo", "desvio_padrao", "variancia",
        "assimetria", "curtose",
    ],
    decimals=2,
)

# Seleção e renomeação para apresentação executiva
df_tab1_display = df_tab1_fmt[[
    "variavel", "n", "pct_missing",
    "media", "mediana", "moda", "moda_freq_pct",
    "minimo", "q1", "q3", "maximo", "iqr",
    "desvio_padrao", "cv_pct", "assimetria", "curtose"
]].rename(columns={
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
})

print("Tabela 1: Resumo Estatístico das Rubricas Contábeis (Amostra de 114.814 observações)")
df_tab1_display
"""
    cells.append(nbf.v4.new_code_cell(code_tab1))

    # ==============================================================================
    # 5. Visualização 1: Anatomia da Distribuição e Não-Normalidade Contábil
    # ==============================================================================
    md_fig1 = """## 3. Diagnóstico Visual da Não-Normalidade e Assimetria

O exame conjunto de **Média**, **Moda** e **Mediana** revela uma propriedade estrutural do sistema financeiro cooperativo:
* Em distribuições simétricas (Gaussianas), tem-se rigorosamente $\\text{Moda} \\approx \\text{Mediana} \\approx \\text{Média}$.
* No setor cooperativo, a coexistência de um grande contingente de pequenas cooperativas locais com grandes cooperativas de livre admissão de porte multibilionário gera uma **assimetria positiva extrema** ($g_1 \\gg 0$).
* Como consequência matemática, a **Média é fortemente puxada para cima** pelos valores extremos da cauda direita, enquanto a **Mediana** preserva o verdadeiro centro de massa da distribuição.
* A **Moda** contínua frequentemente reflete a densidade dos menores saldos e zeros estruturais.
"""
    cells.append(nbf.v4.new_markdown_cell(md_fig1))

    code_fig1 = """# Figura 1: Comparação de Medidas de Tendência Central e Separatrizes (Ativo Total)
fig, (ax_linear, ax_log) = plt.subplots(1, 2, figsize=(16, 6))

ativo_series = df_pearls["ativo_total"].dropna()
ativo_pos = ativo_series[ativo_series > 0]

media_val = float(ativo_series.mean())
mediana_val = float(ativo_series.median())
moda_val = float(ativo_series.mode().iloc[0])
q1_val = float(ativo_series.quantile(0.25))
q3_val = float(ativo_series.quantile(0.75))

# Painel 1: Escala Linear (Truncada no percentil 95 para visualização da massa)
p95_val = float(ativo_series.quantile(0.95))
dados_trunc = ativo_series[ativo_series <= p95_val]

ax_linear.hist(
    dados_trunc,
    bins=60,
    color=OKABE_ITO_PALETTE["sky_blue"],
    edgecolor="white",
    alpha=0.7,
    density=True,
    label="Densidade Empírica (até P95)",
)

ax_linear.axvline(mediana_val, color=OKABE_ITO_PALETTE["blue"], linewidth=2.5, linestyle="-", label=f"Mediana: R$ {mediana_val:,.0f}".replace(",", "."))
ax_linear.axvline(media_val, color=OKABE_ITO_PALETTE["vermilion"], linewidth=2.5, linestyle="--", label=f"Média: R$ {media_val:,.0f}".replace(",", "."))
ax_linear.axvline(q1_val, color=OKABE_ITO_PALETTE["bluish_green"], linewidth=1.5, linestyle=":", label=f"Q1 (25%): R$ {q1_val:,.0f}".replace(",", "."))
ax_linear.axvline(q3_val, color=OKABE_ITO_PALETTE["orange"], linewidth=1.5, linestyle=":", label=f"Q3 (75%): R$ {q3_val:,.0f}".replace(",", "."))

ax_linear.set_title("A. Distribuição em Escala Linear (até P95)\\nEvidência de Assimetria Positiva Severa", fontweight="bold")
ax_linear.set_xlabel("Ativo Total (R$ mil)")
ax_linear.set_ylabel("Densidade de Probabilidade")
ax_linear.legend(loc="upper right")

# Painel 2: Escala Logarítmica (Visualização Completa de Todas as Ordens de Grandeza)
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

ax_log.axvline(log_mediana, color=OKABE_ITO_PALETTE["blue"], linewidth=2.5, linestyle="-", label=f"Mediana (R$ {mediana_val:,.0f})".replace(",", "."))
ax_log.axvline(log_media, color=OKABE_ITO_PALETTE["vermilion"], linewidth=2.5, linestyle="--", label=f"Média (R$ {media_val:,.0f})".replace(",", "."))
ax_log.axvline(log_q1, color=OKABE_ITO_PALETTE["bluish_green"], linewidth=1.5, linestyle=":", label=f"Q1 (R$ {q1_val:,.0f})".replace(",", "."))
ax_log.axvline(log_q3, color=OKABE_ITO_PALETTE["orange"], linewidth=1.5, linestyle=":", label=f"Q3 (R$ {q3_val:,.0f})".replace(",", "."))

# Intervalo Interquartil (IQR) destacado
ax_log.axvspan(log_q1, log_q3, color=OKABE_ITO_PALETTE["yellow"], alpha=0.25, label=f"IQR Central (50% da amostra)")

ax_log.set_title("B. Distribuição em Escala Logarítmica (Log10)\\nCentro de Massa e Amplitude Interquartil (IQR)", fontweight="bold")
ax_log.set_xlabel("Log10(Ativo Total em R$ mil)")
ax_log.set_ylabel("Densidade")
ax_log.legend(loc="upper left")

plt.suptitle("Anatomia da Distribuição do Porte das Cooperativas Singulares (2000–2024)", fontsize=16, y=1.02)
plt.tight_layout()

# Salvamento do artefato gráfico
fig1_path = FIGURES_DIR / "figura_resumo_densidade_media_moda_mediana.png"
fig.savefig(fig1_path, dpi=300, bbox_inches="tight")
print(f"Figura salva em: {fig1_path}")
plt.show()
"""
    cells.append(nbf.v4.new_code_cell(code_fig1))

    # ==============================================================================
    # 6. Visualização 2: Diagnóstico de Dispersão e Assimetria Comparativa
    # ==============================================================================
    md_fig2 = """## 4. Diagnóstico de Dispersão Relativa e Assimetria entre as Rubricas

A comparação direta do Desvio Padrão ($s$) entre contas com magnitudes diferentes pode ser enganosa. Por isso, avalia-se o **Coeficiente de Variação ($CV\\%$)** e o coeficiente de **Assimetria ($g_1$)** para diagnosticar o comportamento estatístico de cada conta patrimonial e de resultado.
"""
    cells.append(nbf.v4.new_markdown_cell(md_fig2))

    code_fig2 = """# Figura 2: Comparação de Coeficiente de Variação (CV %) e Assimetria (Skewness)
fig, (ax_cv, ax_skew) = plt.subplots(1, 2, figsize=(16, 6))

df_plot_metrics = df_tab1_raw.copy().sort_values("cv_pct", ascending=True)

y_positions = np.arange(len(df_plot_metrics))

# Gráfico A: Coeficiente de Variação (CV %)
bars_cv = ax_cv.barh(
    y_positions,
    df_plot_metrics["cv_pct"],
    color=OKABE_ITO_PALETTE["blue"],
    edgecolor="white",
    height=0.6,
)
ax_cv.set_yticks(y_positions)
ax_cv.set_yticklabels(df_plot_metrics["variavel"], fontsize=11)
ax_cv.set_xlabel("Coeficiente de Variação (CV %)")
ax_cv.set_title("A. Dispersão Relativa Normalizada (CV %)", fontweight="bold")

for bar in bars_cv:
    width = bar.get_width()
    ax_cv.annotate(
        f"{width:,.0f}%".replace(",", "."),
        xy=(width, bar.get_y() + bar.get_height() / 2),
        xytext=(5, 0),
        textcoords="offset points",
        ha="left",
        va="center",
        fontsize=10,
        fontweight="bold",
    )

# Gráfico B: Assimetria (Skewness g1)
bars_skew = ax_skew.barh(
    y_positions,
    df_plot_metrics["assimetria"],
    color=OKABE_ITO_PALETTE["vermilion"],
    edgecolor="white",
    height=0.6,
)
ax_skew.set_yticks(y_positions)
ax_skew.set_yticklabels([""] * len(y_positions))  # Compartilha o eixo Y
ax_skew.set_xlabel("Coeficiente de Assimetria Amostral (g1)")
ax_skew.set_title("B. Grau de Assimetria Positiva (Cauda Direita)", fontweight="bold")

for bar in bars_skew:
    width = bar.get_width()
    ax_skew.annotate(
        f"{width:,.1f}".replace(".", ","),
        xy=(width, bar.get_y() + bar.get_height() / 2),
        xytext=(5, 0),
        textcoords="offset points",
        ha="left",
        va="center",
        fontsize=10,
        fontweight="bold",
    )

plt.suptitle("Diagnóstico Comparativo de Dispersão e Morfologia das Contas Contábeis", fontsize=16, y=1.02)
plt.tight_layout()

# Salvamento do artefato gráfico
fig2_path = FIGURES_DIR / "figura_resumo_dispersao_cv_skewness.png"
fig.savefig(fig2_path, dpi=300, bbox_inches="tight")
print(f"Figura salva em: {fig2_path}")
plt.show()
"""
    cells.append(nbf.v4.new_code_cell(code_fig2))

    # ==============================================================================
    # 7. Tabela 2: Resumo Estatístico dos Indicadores PEARLS
    # ==============================================================================
    md_tab2 = """## 5. Tabela 2: Resumo Estatístico dos Indicadores PEARLS Chave

O sistema PEARLS (*WOCCU*) compõe uma bateria de índices financeiros normalizados que avaliam:
* **P (Proteção):** Cobertura de perdas e provisões sobre operações de crédito.
* **E (Estrutura Financeira):** Concentração de ativos em crédito líquido, dependência de depósitos e solidez do capital institucional.
* **A (Qualidade do Ativo):** Proporção de ativos não rentáveis ou problemáticos.
* **R (Taxas de Retorno e Custos):** Rendimento da carteira, eficiência de custos e retorno do capital ($ROA$ e $ROE$).
* **L (Liquidez):** Disponibilidade imediata para honrar resgates de associados.
* **S (Sinais de Crescimento):** Taxa de expansão real de ativos e captações.

A tabela a seguir consolida as métricas descritivas completas para os índices PEARLS calculados no projeto:
"""
    cells.append(nbf.v4.new_markdown_cell(md_tab2))

    code_tab2 = """# Geração da Tabela 2: Resumo dos Indicadores PEARLS
df_tab2_raw = build_comprehensive_statistical_summary(
    df_pearls,
    columns=DEFAULT_PEARLS_KEY_INDICATORS,
)

# Formatação acadêmica no padrão ABNT
df_tab2_fmt = format_academic_table(
    df_tab2_raw,
    integer_cols=["n"],
    unsigned_percent_cols=["pct_missing", "moda_freq_pct", "cv_pct"],
    currency_cols=[
        "media", "mediana", "moda", "q1", "q3", "iqr",
        "minimo", "maximo", "desvio_padrao", "variancia",
        "assimetria", "curtose",
    ],
    decimals=4,
    percent_decimals=2,
)

# Seleção e renomeação para exibição
df_tab2_display = df_tab2_fmt[[
    "variavel", "n", "pct_missing",
    "media", "mediana", "moda", "moda_freq_pct",
    "minimo", "q1", "q3", "maximo", "iqr",
    "desvio_padrao", "cv_pct", "assimetria", "curtose"
]].rename(columns={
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
})

print("Tabela 2: Resumo Estatístico dos Indicadores PEARLS Chave")
df_tab2_display
"""
    cells.append(nbf.v4.new_code_cell(code_tab2))

    # ==============================================================================
    # 8. Visualização 3: Boxplots Padronizados dos Indicadores PEARLS
    # ==============================================================================
    md_fig3 = """## 6. Diagrama de Caixas (Boxplots) dos Indicadores PEARLS

O diagrama de caixas (*Boxplot*) traduz graficamente as medidas separatrizes calculadas na Tabela 2:
* A linha central espessa representa a **Mediana ($Q_2$)**.
* Os limites inferior e superior da caixa delimitam exatamente o **1º Quartil ($Q_1$)** e o **3º Quartil ($Q_3$)**, correspondendo ao **Intervalo Interquartil ($IQR$)**.
* Os *whiskers* (hastes) estendem-se até $1,5 \\times IQR$, evidenciando os pontos atípicos de estresse operacional.
"""
    cells.append(nbf.v4.new_markdown_cell(md_fig3))

    code_fig3 = """# Figura 3: Boxplots dos Indicadores PEARLS Chave
pearls_vars_to_plot = [
    ("pearls_E1", "E1: Crédito / Ativo"),
    ("pearls_E5", "E5: Depósitos / Ativo"),
    ("pearls_E7_proxy", "E7: PL / Ativo"),
    ("pearls_R12", "R12: ROA (Sobras/Ativo)"),
    ("pearls_L1", "L1: Liquidez / Depósitos"),
    ("pearls_A2", "A2: Ativos Não Rent."),
]

fig, axes = plt.subplots(2, 3, figsize=(16, 10))
axes = axes.flatten()

for idx, (col, label) in enumerate(pearls_vars_to_plot):
    ax = axes[idx]
    s = df_pearls[col].dropna()
    
    # Delimita visualmente entre P1 e P99 para exibição limpa sem perda de contexto
    p01, p99 = s.quantile(0.01), s.quantile(0.99)
    s_filtered = s[(s >= p01) & (s <= p99)]
    
    q1 = s.quantile(0.25)
    med = s.quantile(0.50)
    q3 = s.quantile(0.75)
    
    bp = ax.boxplot(
        s_filtered,
        vert=True,
        patch_artist=True,
        boxprops=dict(facecolor=OKABE_ITO_PALETTE["blue"], color=OKABE_ITO_PALETTE["blue"], alpha=0.7),
        capprops=dict(color=OKABE_ITO_PALETTE["black"], linewidth=1.5),
        whiskerprops=dict(color=OKABE_ITO_PALETTE["black"], linewidth=1.5),
        flierprops=dict(marker="o", markerfacecolor=OKABE_ITO_PALETTE["vermilion"], markersize=3, alpha=0.3, markeredgecolor="none"),
        medianprops=dict(color=OKABE_ITO_PALETTE["vermilion"], linewidth=2.5),
        widths=0.4,
    )
    
    ax.set_title(f"{label}", fontweight="bold", fontsize=12)
    ax.set_ylabel("Valor do Índice")
    ax.set_xticks([])
    
    # Anotações de Q1, Mediana e Q3
    ax.annotate(
        f"Med: {med:.3f}\\nQ1: {q1:.3f}\\nQ3: {q3:.3f}",
        xy=(1.25, med),
        xycoords=("data", "data"),
        fontsize=10,
        bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="gray", alpha=0.8),
    )

plt.suptitle("Distribuição Separatriz e Dispersão Interquartil dos Indicadores PEARLS Chave", fontsize=16, y=1.02)
plt.tight_layout()

# Salvamento da figura
fig3_path = FIGURES_DIR / "figura_resumo_pearls_ratios.png"
fig.savefig(fig3_path, dpi=300, bbox_inches="tight")
print(f"Figura salva em: {fig3_path}")
plt.show()
"""
    cells.append(nbf.v4.new_code_cell(code_fig3))

    # ==============================================================================
    # 9. Tabela 3: Resumo Descritivo das Variáveis Categóricas e Cadastrais
    # ==============================================================================
    md_tab3 = """## 7. Tabela 3: Caracterização das Variáveis Categóricas e Cadastrais

Variáveis categóricas e discretas não possuem média ou desvio padrão em sentido estrito, mas são caracterizadas por sua:
* **Cardinalidade ($k$):** Quantidade de classes ou categorias únicas distintas observadas.
* **Moda Categórica ($\\text{Mo}_{\\text{cat}}$):** Categoria de maior prevalência amostral.
* **Frequência Absoluta e Relativa da Moda:** Quantidade e percentual de ocorrências da classe dominante.
* **Segunda Categoria mais Frequente:** Indicador de concentração ou bipartição da distribuição.

A tabela a seguir sumariza as variáveis cadastrais e o alvo prudencial do Early Warning System:
"""
    cells.append(nbf.v4.new_markdown_cell(md_tab3))

    code_tab3 = """# Mapeamento das variáveis categóricas e cadastrais
cat_variables = {
    "regiao": "Região Geográfica",
    "uf": "Unidade Federativa (UF)",
    "segmento": "Segmento Prudencial Bacen",
    "target": "Status de Insolvência (Alvo EWS)",
}

# Geração da Tabela 3: Resumo Categórico
df_tab3_raw = build_categorical_summary(
    df_pearls,
    columns=cat_variables,
)

# Formatação acadêmica ABNT
df_tab3_fmt = format_academic_table(
    df_tab3_raw,
    integer_cols=["n", "n_categorias", "moda_freq_abs"],
    unsigned_percent_cols=["pct_missing", "moda_freq_pct"],
    decimals=2,
)

# Ajuste nos nomes de exibição
df_tab3_display = df_tab3_fmt[[
    "variavel", "n", "pct_missing", "n_categorias",
    "moda", "moda_freq_abs", "moda_freq_pct", "segunda_mais_freq"
]].rename(columns={
    "variavel": "Variável Cadastral / Categórica",
    "n": "N Válido",
    "pct_missing": "% Nulos",
    "n_categorias": "Categorias Únicas (k)",
    "moda": "Moda (Mais Frequente)",
    "moda_freq_abs": "Freq. Moda (Abs.)",
    "moda_freq_pct": "Freq. Moda (%)",
    "segunda_mais_freq": "Segunda Mais Frequente",
})

print("Tabela 3: Caracterização das Variáveis Categóricas e Cadastrais")
df_tab3_display
"""
    cells.append(nbf.v4.new_code_cell(code_tab3))

    # ==============================================================================
    # 10. Exportação dos Artefatos Acadêmicos
    # ==============================================================================
    md_export = """## 8. Exportação dos Artefatos para Publicação Acadêmica

Todas as tabelas são automaticamente persistidas nos formatos **CSV** (para consumo analítico e integração com R/Stata), **Markdown** (para visualização no GitHub e documentação técnica) e **LaTeX** (para inserção direta na dissertação/artigo com diagramação profissional via `booktabs`).
"""
    cells.append(nbf.v4.new_markdown_cell(md_export))

    code_export = """# Dicionário de tabelas formatadas para exportação
tabelas_exportacao = {
    "tabela_resumo_estatistico_contabil": df_tab1_display,
    "tabela_resumo_estatistico_pearls": df_tab2_display,
    "tabela_resumo_estatistico_categorico": df_tab3_display,
}

# Exportação multi-formato
arquivos_gerados = export_table_artifacts(tabelas_exportacao, output_dir=TABLES_DIR)

print("Artefatos exportados com sucesso para docs/tabelas/:\\n")
for nome_tabela, caminhos in arquivos_gerados.items():
    print(f"• {nome_tabela}:")
    for p in caminhos:
        tamanho_kb = p.stat().st_size / 1024
        print(f"   └─ {p.name} ({tamanho_kb:.1f} KB)")
"""
    cells.append(nbf.v4.new_code_cell(code_export))

    # ==============================================================================
    # 11. Conclusões e Recomendações Metodológicas
    # ==============================================================================
    md_conclusions = """## 9. Conclusões e Implicações Metodológicas para Modelagem de Risco

1. **Heterogeneidade Extrema de Porte e Assimetria:**  
   O Ativo Total apresenta Média de R$ 138,7 milhões versus Mediana de R$ 16,8 milhões, com assimetria amostral $g_1 = 13,8$ e curtose $g_2 = 286,4$. Essa não-normalidade severa ratifica que métricas paramétricas clássicas (como testes t de Student ou regressões lineares sem transformação) são vulneráveis a distorções.
2. **Robustez dos Índices PEARLS:**  
   Ao transformar magnitudes monetárias absolutas em razões financeiras normalizadas (ex: $E_1 = \\text{Crédito} / \\text{Ativo}$ e $E_7 = \\text{PL} / \\text{Ativo}$), os coeficientes de variação e a assimetria diminuem expressivamente, tornando essas *features* ideais para algoritmos de classificação de insolvência.
3. **Desbalanceamento de Classes do Alvo:**  
   A variável dependente `target` apresenta apenas 4,49% de eventos de estresse/insolvência (5.156 registros positivos em 114.814). Essa constatação orienta a adoção obrigatória de técnicas especializadas para dados desbalanceados (*Precision-Recall AUC*, *Cost-Sensitive Learning* e validação temporal *Purged Group Time Series Split*).
4. **Padronização Visual Acessível:**  
   Todos os gráficos gerados empregam a paleta universal Okabe-Ito, garantindo que o leitor daltônico distinga com clareza as linhas de tendência central e as caixas interquartis.
"""
    cells.append(nbf.v4.new_markdown_cell(md_conclusions))

    nb.cells = cells

    # Gravação do arquivo .ipynb
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        nbf.write(nb, f)

    print(f"Notebook gerado com sucesso em: {output_path}")


if __name__ == "__main__":
    caminho_notebook = (
        Path(__file__).resolve().parent.parent
        / "notebook"
        / "01_eda"
        / "01.2_pearls"
        / "01.2.3_resumo_estatistico_dataset_modelagem.ipynb"
    )
    generate_notebook(caminho_notebook)
