# Especificações Técnicas — Sistema PEARLS para Cooperativas de Crédito Singulares Brasileiras

> **Classificação:** referência histórica e conceitual.  
> **Versão:** 1.0.0  
> **Data:** Abril/2026  
> **Objetivo original:** Guia de referência para implementação de Feature Engineering em Python 3.11+ utilizando dados públicos do Banco Central do Brasil (BCB) para o desenvolvimento de modelo preditivo de risco de insolvência em cooperativas de crédito singulares (TCB = B3S).  
> **Audiência:** Cientista de dados júnior / LLM de assistência ao desenvolvimento.

> **Importante:** este documento não descreve integralmente o estado atual do repositório.
> Para operação e arquitetura vigentes, use como fonte de verdade `README.md`, `main.py`,
> `src/pearls/`, `src/processing/`, `src/modeling/`, `docs/PEARLS_PROCESSO_GERACAO_FEATURES.md`
> e `pyproject.toml`.
> O padrão vigente de docstrings do projeto é Google style em português do Brasil.

---

## Índice

1. [Visão Geral do Projeto](#1-visão-geral-do-projeto)
2. [Fontes de Dados e Estrutura do BCB](#2-fontes-de-dados-e-estrutura-do-bcb)
3. [Configuração do Ambiente Python](#3-configuração-do-ambiente-python)
4. [Arquitetura de Código Recomendada](#4-arquitetura-de-código-recomendada)
5. [Convenções e Padrões de Código](#5-convenções-e-padrões-de-código)
6. [Mapeamento de Contas BCB](#6-mapeamento-de-contas-bcb)
7. [Implementação dos Indicadores PEARLS](#7-implementação-dos-indicadores-pearls)
   - [7.1 — P = Proteção](#71--p--proteção)
   - [7.2 — E = Estrutura Financeira Efetiva](#72--e--estrutura-financeira-efetiva)
   - [7.3 — A = Qualidade dos Ativos](#73--a--qualidade-dos-ativos)
   - [7.4 — R = Taxas de Retorno e Custos](#74--r--taxas-de-retorno-e-custos)
   - [7.5 — L = Liquidez](#75--l--liquidez)
   - [7.6 — S = Sinais de Crescimento](#76--s--sinais-de-crescimento)
8. [Quadro de Disponibilidade dos Indicadores](#8-quadro-de-disponibilidade-dos-indicadores)
9. [Tratamento de Casos Especiais](#9-tratamento-de-casos-especiais)
10. [Validações e Testes](#10-validações-e-testes)
11. [Guia de Uso para LLM](#11-guia-de-uso-para-llm)

---

## 1. Visão Geral do Projeto

### 1.1 Contexto

O sistema **PEARLS** (World Council of Credit Unions — WOCCU, 2009) é um conjunto padronizado de indicadores financeiros projetado especificamente para cooperativas de crédito. Cada letra corresponde a um grupo de indicadores:

| Letra | Grupo | Foco |
|---|---|---|
| **P** | Protection (Proteção) | Adequação das provisões para perdas |
| **E** | Effective Financial Structure (Estrutura Financeira Efetiva) | Composição do balanço patrimonial |
| **A** | Asset Quality (Qualidade dos Ativos) | Ativos não geradores de renda / inadimplência |
| **R** | Rates of Return and Costs (Taxas de Retorno e Custos) | Rentabilidade e custos por componente |
| **L** | Liquidity (Liquidez) | Gestão de caixa e reservas |
| **S** | Signs of Growth (Sinais de Crescimento) | Crescimento dos principais componentes |

### 1.2 Escopo do Modelo Preditivo

- **Variável-alvo (y):** Risco de insolvência da cooperativa de crédito singular (definição a ser especificada pelo responsável pela pesquisa — ex.: intervenção do BCB, liquidação extrajudicial, PROER cooperativo).
- **Universo de dados:** Cooperativas de Crédito Singulares (`TCB = B3S`) conforme cadastro do BCB.
- **Horizonte temporal:** Dados trimestrais/anuais do BCB.
- **Algoritmo:** Aprendizado de máquina supervisionado (a definir: Random Forest, XGBoost, Logistic Regression etc.).

### 1.3 Pipeline de Feature Engineering

```
Dados Brutos BCB (CSV/Parquet)
         │
         ▼
   [Leitura e Filtragem]     → Filtrar TCB = B3S
         │
         ▼
   [Merge de Fontes]         → Ativo + Passivo + DRE + Resumo
         │
         ▼
   [Limpeza e Validação]     → Tipos, nulos, outliers
         │
         ▼
   [Cálculo de Indicadores]  → Grupos P, E, A, R, L, S
         │
         ▼
   [Pós-processamento]       → Winsorização, normalização, lags
         │
         ▼
   [Feature Store / Output]  → DataFrame pronto para modelo
```

---

## 2. Fontes de Dados e Estrutura do BCB

### 2.1 Bases de Dados Disponíveis

O BCB disponibiliza quatro conjuntos de dados para instituições financeiras individuais:

| Base | Nome Técnico | Conteúdo | Arquivo BCB |
|---|---|---|---|
| **Ativo** | `ativo` | Balanço Patrimonial — Ativo | `ativo.csv` |
| **Passivo** | `passivo` | Balanço Patrimonial — Passivo e PL | `passivo.csv` |
| **DRE** | `dre` | Demonstração de Resultado do Exercício | `dre.csv` (income_statement) |
| **Resumo** | `resumo` | Agregados principais por instituição | `resumo.csv` (summary) |

### 2.2 Colunas Identificadoras Comuns a Todas as Bases

Todas as bases compartilham as seguintes colunas de identificação:

| Coluna | Tipo | Descrição |
|---|---|---|
| `Instituição Financeira` | `str` | Nome da instituição |
| `Código` | `int` | Código BCB (disponível apenas no CSV) |
| `Conglomerado` | `str` | Nome do conglomerado (pode ser nulo) |
| `TCB` | `str` | Tipo de Consolidado Bancário — **filtrar `B3S`** |
| `TC` | `int` | Tipo de Controle (1=Público, 2=Privado Nacional, 3=Estrangeiro) |
| `TI` | `int` | Tipo de Instituição — **para cooperativas singulares: TI = 9** |
| `Cidade` | `str` | Cidade sede |
| `UF` | `str` | Unidade da Federação |
| `Data` | `str/date` | Data-base do relatório (ex.: `2023-12-31`) |

### 2.3 Filtro de Universo

```python
# Filtro primário para cooperativas de crédito singulares
FILTRO_TCB = "B3S"
FILTRO_TI  = 9
```

### 2.4 Nomenclatura das Contas

As contas BCB seguem o padrão `[XXXXXXXN]` onde:
- Os 8 primeiros dígitos identificam a conta no COSIF (Plano Contábil das Instituições do Sistema Financeiro Nacional).
- Cada coluna no CSV corresponde ao saldo daquela conta na data-base.

---

## 3. Configuração do Ambiente Python

### 3.1 Versão Python

```
Documento original: Python >= 3.11
```

No repositório atual, o empacotamento exige `Python >= 3.12` conforme `pyproject.toml`.

### 3.2 Dependências Recomendadas (`pyproject.toml` ou `requirements.txt`)

```toml
# pyproject.toml (usando uv ou poetry)
[project]
name = "pearls-feature-engineering"
version = "0.1.0"
requires-python = ">=3.12"

dependencies = [
    "pandas>=2.2.0",
    "numpy>=1.26.0",
    "pyarrow>=15.0.0",        # leitura/escrita eficiente de parquet
    "pandera>=0.18.0",        # validação de schemas de DataFrame
    "pydantic>=2.6.0",        # validação de configurações e modelos de dados
    "loguru>=0.7.0",          # logging estruturado
    "rich>=13.7.0",           # output formatado no terminal
    "pytest>=8.0.0",          # testes unitários
    "pytest-cov>=4.1.0",      # cobertura de testes
    "ruff>=0.3.0",            # linting e formatação
    "mypy>=1.9.0",            # type checking
]
```

### 3.3 Configuração do Ruff (linting)

```toml
# ruff.toml ou seção [tool.ruff] no pyproject.toml
[tool.ruff]
target-version = "py311"
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "W", "I", "N", "UP", "ANN", "B", "C4", "SIM"]
```

---

## 4. Arquitetura de Código Recomendada

### 4.1 Estrutura de Diretórios

> **Nota:** a árvore abaixo é uma arquitetura recomendada/histórica e não replica
> exatamente a estrutura vigente do repositório atual.

```
pearls_feature_engineering/
│
├── pyproject.toml
├── README.md
│
├── src/
│   └── pearls/
│       ├── __init__.py
│       │
│       ├── config/
│       │   ├── __init__.py
│       │   ├── accounts.py          # Constantes: mapeamento de contas BCB
│       │   └── settings.py          # Configurações gerais (Pydantic BaseSettings)
│       │
│       ├── data/
│       │   ├── __init__.py
│       │   ├── loader.py            # Leitura e filtragem das bases BCB
│       │   ├── merger.py            # Merge das quatro bases
│       │   └── schemas.py           # Schemas Pandera para validação
│       │
│       ├── features/
│       │   ├── __init__.py
│       │   ├── base.py              # Classe base para calculadores de indicadores
│       │   ├── protection.py        # Grupo P
│       │   ├── effective_structure.py  # Grupo E
│       │   ├── asset_quality.py     # Grupo A
│       │   ├── rates.py             # Grupo R
│       │   ├── liquidity.py         # Grupo L
│       │   ├── growth.py            # Grupo S
│       │   └── pipeline.py          # Orquestrador: executa todos os grupos
│       │
│       └── utils/
│           ├── __init__.py
│           ├── safe_divide.py       # Divisão segura com tratamento de zero
│           └── winsorize.py         # Winsorização de outliers
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py                  # Fixtures compartilhadas
│   ├── test_protection.py
│   ├── test_effective_structure.py
│   ├── test_asset_quality.py
│   ├── test_rates.py
│   ├── test_liquidity.py
│   └── test_growth.py
│
├── notebooks/
│   └── 01_exploratory_analysis.ipynb
│
└── data/
    ├── raw/                         # Dados brutos BCB (não versionar dados sensíveis)
    └── processed/                   # Features calculadas
```

### 4.2 Padrão de Implementação dos Calculadores

Cada grupo PEARLS deve ser implementado como uma **classe calculadora** que segue a interface abaixo:

```python
# src/pearls/features/base.py

from abc import ABC, abstractmethod
import pandas as pd
from loguru import logger


class BaseIndicatorCalculator(ABC):
    """
    Classe base abstrata para todos os calculadores de indicadores PEARLS.
    
    Cada subclasse implementa um grupo do sistema PEARLS (P, E, A, R, L, S)
    e recebe um DataFrame com as colunas das contas BCB já mescladas.
    
    Parâmetros
    ----------
    df : pd.DataFrame
        DataFrame com as contas BCB mescladas, filtradas para B3S,
        com índice composto por ('Código', 'Data').
    
    Retorno de `calculate()`
    ------------------------
    pd.DataFrame
        DataFrame com as colunas de indicadores calculados, mantendo
        o mesmo índice composto do DataFrame de entrada.
    """

    GROUP_NAME: str = ""  # Ex.: "P", "E", "A"

    def __init__(self, df: pd.DataFrame) -> None:
        self.df = df.copy()
        self._validate_input()

    @abstractmethod
    def _validate_input(self) -> None:
        """Verifica se as colunas necessárias estão presentes no DataFrame."""
        ...

    @abstractmethod
    def calculate(self) -> pd.DataFrame:
        """Calcula todos os indicadores do grupo e retorna DataFrame com resultados."""
        ...

    def _safe_divide(
        self,
        numerator: pd.Series,
        denominator: pd.Series,
        fill_value: float = float("nan"),
    ) -> pd.Series:
        """
        Divisão segura que evita ZeroDivisionError e divisão por NaN.
        
        Retorna `fill_value` onde o denominador é zero ou NaN.
        """
        denom_safe = denominator.replace(0, float("nan"))
        result = numerator / denom_safe
        result = result.fillna(fill_value) if not pd.isna(fill_value) else result
        return result

    def _average_two_periods(
        self, series_current: pd.Series, series_previous: pd.Series
    ) -> pd.Series:
        """Calcula a média simples entre dois períodos para uso em denominadores."""
        return (series_current + series_previous) / 2

    def _log_missing_columns(self, required: list[str]) -> None:
        """Loga colunas ausentes sem interromper o processamento."""
        missing = [col for col in required if col not in self.df.columns]
        if missing:
            logger.warning(
                f"[{self.GROUP_NAME}] Colunas ausentes no DataFrame: {missing}. "
                "Indicadores dependentes serão retornados como NaN."
            )
```

---

## 5. Convenções e Padrões de Código

### 5.1 Nomenclatura

| Elemento | Convenção | Exemplo |
|---|---|---|
| Colunas de contas BCB | `c_XXXXXXXX` (prefixo `c_`) | `c_16000001` |
| Colunas de indicadores PEARLS | `pearls_P1`, `pearls_E1` etc. | `pearls_R12` |
| Colunas agregadas da DRE | `dre_a1`, `dre_b5` etc. | `dre_c` |
| Constantes de contas | `CONTA_OPERACOES_CREDITO` | em `config/accounts.py` |
| Metas dos indicadores | `META_E1_MIN`, `META_E1_MAX` | em `config/accounts.py` |

### 5.2 Type Hints

```python
# OBRIGATÓRIO em todas as funções e métodos
def calcular_e1(
    df: pd.DataFrame,
    col_carteira_bruta: str = "c_16000001",
    col_provisao: str = "c_16900008",
    col_ativo_total: str = "c_ativo_total",
) -> pd.Series:
    ...
```

### 5.3 Docstrings

Usar formato **Google docstring** em português do Brasil. Não documente `Returns` quando a função retorna `None`:

```python
def calcular_e1(df: pd.DataFrame) -> pd.Series:
    """Calcula o indicador E1: crédito líquido sobre ativo total.

    Mede a parcela do ativo total investida na carteira de crédito líquida de
    provisões. A escala operacional do projeto é decimal.

    Args:
        df: DataFrame com `c_16000001`, `c_16900008` e `c_ativo_total`.

    Returns:
        Série `pearls_E1`, com `NaN` quando os dados forem insuficientes.

    Notes:
        Fórmula: `(c_16000001 - abs(c_16900008)) / c_ativo_total`.
    """
```

### 5.4 Constantes de Contas BCB

```python
# src/pearls/config/accounts.py

# ─────────────────────────────────────────────
# ATIVO
# ─────────────────────────────────────────────
DISPONIBILIDADES                    = "c_11000006"
APLICACOES_INTERFINANCEIRAS         = "c_12000005"
TVM_DERIVATIVOS                     = "c_13000004"
RELACOES_INTERFINANCEIRAS_AT        = "c_14000003"
RELACOES_INTERDEPENDENCIAS_AT       = "c_15000002"
OPERACOES_CREDITO_BRUTO             = "c_16000001"
PROVISAO_OPERACOES_CREDITO          = "c_16900008"
OPERACOES_ARRENDAMENTO              = "c_17000000"
PROVISAO_ARRENDAMENTO               = "c_17900007"
OUTROS_CREDITOS                     = "c_18000009"
OUTROS_VALORES_BENS                 = "c_19000008"
ATIVO_CIRCULANTE_LP                 = "c_10000007"
ATIVO_PERMANENTE                    = "c_20000004"
IMOBILIZADO_ARRENDAMENTO            = "c_23000001"
CREDORES_ANT_VALOR_RESIDUAL         = "c_49908008"

# ─────────────────────────────────────────────
# PASSIVO
# ─────────────────────────────────────────────
DEPOSITOS_TOTAL                     = "c_41000007"
DEPOSITOS_VISTA                     = "c_41100000"
DEPOSITOS_POUPANCA                  = "c_41200003"
DEPOSITOS_INTERFINANCEIROS          = "c_41300006"
DEPOSITOS_SOB_AVISO                 = "c_41400009"
DEPOSITOS_PRAZO                     = "c_41500002"
DEPOSITOS_FUNDOS_PROGRAMAS          = "c_41600005"
DEPOSITOS_APE_ESPECIAIS             = "c_41700008"
DEPOSITOS_MOEDA_ESTRANGEIRA         = "c_41800001"
OUTROS_DEPOSITOS                    = "c_41900004"
CONTA_PAGAMENTO_PREPAGA             = "c_41930005"
OBG_OPERACOES_COMPROMISSADAS        = "c_42000006"
RECURSOS_ACEITES_TITULOS            = "c_43000005"
LCI                                 = "c_43235007"
LCA                                 = "c_43240009"
LETRAS_FINANCEIRAS                  = "c_43250006"
TVM_EXTERIOR                        = "c_43500000"
RELACOES_INTERFINANCEIRAS_PASS      = "c_44000004"
RELACOES_INTERDEPENDENCIAS_PASS     = "c_45000003"
OBG_EMPRESTIMOS_REPASSES            = "c_46000002"
INSTRUMENTOS_DERIVATIVOS_PASS       = "c_47000001"
OUTRAS_OBRIGACOES                   = "c_49000009"
PASSIVO_CIRCULANTE_LP               = "c_40000008"
PATRIMONIO_LIQUIDO                  = "c_60000002"

# ─────────────────────────────────────────────
# DEMONSTRAÇÃO DE RESULTADO — RECEITAS
# ─────────────────────────────────────────────
DRE_RENDAS_CREDITO_A1               = "dre_a1"   # Rendas de Operações de Crédito (agregado)
DRE_RENDAS_ARRENDAMENTO_A2          = "dre_a2"   # Rendas de Arrendamento Mercantil
DRE_RENDAS_TVM_A3                   = "dre_a3"   # Rendas de Op. com TVM
DRE_RENDAS_DERIVATIVOS_A4           = "dre_a4"   # Rendas de Instrumentos Derivativos
DRE_RESULTADO_CAMBIO_A5             = "dre_a5"   # Resultado de Câmbio
DRE_RENDAS_COMPULSORIAS_A6          = "dre_a6"   # Rendas de Aplicações Compulsórias
DRE_RECEITAS_INTERMEDIACAO_A        = "dre_a"    # Receitas de Intermediação Financeira (total)

# Conta específica dentro de a3:
RENDAS_APLICACOES_INTERFINANCEIRAS  = "c_71400000"  # Compõe exclusivamente R2

# ─────────────────────────────────────────────
# DEMONSTRAÇÃO DE RESULTADO — DESPESAS
# ─────────────────────────────────────────────
DRE_DESPESAS_CAPTACAO_B1            = "dre_b1"   # Despesas de Captação
DRE_DESP_EMPRESTIMOS_REPASSES_B2    = "dre_b2"   # Desp. Obrigações por Empréstimos e Repasses
DRE_DESP_ARRENDAMENTO_B3            = "dre_b3"   # Despesas de Arrendamento Mercantil
DRE_RESULTADO_CAMBIO_B4             = "dre_b4"   # Resultado de Câmbio (despesa)
DRE_PROVISAO_CREDITO_B5             = "dre_b5"   # Resultado de Provisão para Créditos
DRE_DESPESAS_INTERMEDIACAO_B        = "dre_b"    # Despesas de Intermediação Financeira (total)
DRE_RESULTADO_INTERMEDIACAO_C       = "dre_c"    # Resultado de Intermediação Financeira

# ─────────────────────────────────────────────
# DEMONSTRAÇÃO DE RESULTADO — OUTRAS RECEITAS/DESPESAS
# ─────────────────────────────────────────────
DRE_RENDAS_SERVICOS_D1              = "dre_d1"   # Rendas de Prestação de Serviços
DRE_TARIFAS_BANCARIAS_D2            = "dre_d2"   # Rendas de Tarifas Bancárias
DRE_DESPESAS_PESSOAL_D3             = "dre_d3"   # Despesas de Pessoal
DRE_DESPESAS_ADMINISTRATIVAS_D4     = "dre_d4"   # Despesas Administrativas
DRE_DESPESAS_TRIBUTARIAS_D5         = "dre_d5"   # Despesas Tributárias
DRE_RESULTADO_PARTICIPACOES_D6      = "dre_d6"   # Resultado de Participações
DRE_OUTRAS_RECEITAS_D7              = "dre_d7"   # Outras Receitas Operacionais
DRE_OUTRAS_DESPESAS_D8              = "dre_d8"   # Outras Despesas Operacionais
DRE_RESULTADO_OPERACIONAL_E         = "dre_e"    # Resultado Operacional
DRE_RESULTADO_NAO_OPERACIONAL_F     = "dre_f"    # Resultado Não Operacional
DRE_RESULTADO_ANTES_IR_G            = "dre_g"    # Resultado antes IR e Participações
DRE_IR_CSLL_H                       = "dre_h"    # Imposto de Renda e CSLL
DRE_PARTICIPACOES_LUCROS_I          = "dre_i"    # Participações nos Lucros
DRE_LUCRO_LIQUIDO_J                 = "dre_j"    # Lucro Líquido
DRE_JUROS_CAPITAL_PROPRIO_K         = "dre_k"    # Juros sobre Capital Próprio (cooperativas)

# Conta individual relevante:
JUROS_CAPITAL_SOCIAL_COOP           = "c_81956001"  # Usada em R7 e cálculo do Lucro Líquido

# ─────────────────────────────────────────────
# RESUMO (INSTITUIÇÕES INDIVIDUAIS)
# ─────────────────────────────────────────────
RESUMO_ATIVO_TOTAL                  = "resumo_ativo_total"
RESUMO_CARTEIRA_CREDITO             = "resumo_carteira_credito"  # c_31000000
RESUMO_PATRIMONIO_LIQUIDO           = "resumo_pl"
RESUMO_LUCRO_LIQUIDO                = "resumo_ll"
RESUMO_CAPTACOES                    = "resumo_captacoes"
RESUMO_NUM_AGENCIAS                 = "resumo_num_agencias"

# ─────────────────────────────────────────────
# COLUNAS COMPUTADAS (derivadas no merger)
# ─────────────────────────────────────────────
ATIVO_TOTAL                         = "c_ativo_total"   # c_10000007 + c_20000004
PL_TOTAL                            = "c_pl_total"      # c_60000002 + resultado_liquido
DEPOSITOS_MEMBROS                   = "c_depositos_membros"  # c_41000007 - c_41300006
OPERACOES_CREDITO_LIQUIDO           = "c_credito_liquido"    # c_16000001 - c_16900008
ATIVOS_NAO_GERADORES                = "c_ativos_nao_geradores"  # cálculo A2

# ─────────────────────────────────────────────
# METAS DOS INDICADORES PEARLS
# ─────────────────────────────────────────────
META_P1                             = 1.00     # 100%
META_P2                             = 0.35     # 35%
META_P6_MIN                         = 1.11     # 111%
META_E1_MIN, META_E1_MAX            = 0.70, 0.80
META_E2_MAX                         = 0.16
META_E3_MAX                         = 0.02
META_E4                             = 0.00
META_E5_MIN, META_E5_MAX            = 0.70, 0.80
META_E6_MAX                         = 0.05
META_E7_MAX                         = 0.20
META_E8_MIN                         = 0.10
META_A1_MAX                         = 0.05
META_A2_MAX                         = 0.05
META_A3_MIN                         = 1.00
META_R9_MAX                         = 0.10
META_R12_MIN                        = 0.01
META_L1_MIN                         = 0.15
META_L2                             = 0.10
META_L3_MAX                         = 0.01
META_S10_MIN                        = 0.15
```

---

## 6. Mapeamento de Contas BCB

### 6.1 Construção do Ativo Total

```python
# c_ativo_total = c_10000007 + c_20000004
df["c_ativo_total"] = df["c_10000007"] + df["c_20000004"]
```

### 6.2 Construção do PL Total (proxy)

```python
# PL contábil + resultado do exercício ainda não apropriado no PL
# Nota: nos dados BCB, as contas de resultado (70/80) podem ou não estar
# consolidadas em c_60000002 dependendo da data-base. Verificar no merger.
df["c_pl_total"] = (
    df["c_60000002"]
    + df.get("c_70000009", 0)   # Contas de resultado credoras
    + df.get("c_80000006", 0)   # Contas de resultado devedoras (geralmente negativo)
)
```

### 6.3 Depósitos dos Membros (excluindo interfinanceiros)

```python
# Savings deposits conforme conceito PEARLS: depósitos de associados
# Excluindo c_41300006 (Depósitos Interfinanceiros com outras IFs)
df["c_depositos_membros"] = df["c_41000007"] - df["c_41300006"].fillna(0)
```

### 6.4 Carteira de Crédito Líquida

```python
df["c_credito_liquido"] = df["c_16000001"] - df["c_16900008"].fillna(0)
```

### 6.5 Ativos Não Geradores de Renda (base para A2 e A3)

```python
# Composto por: Disponibilidades + Permanente (ex. imobilizado de arrendamento)
# + Outros Valores e Bens
df["c_ativos_nao_geradores"] = (
    df["c_11000006"]                          # Disponibilidades (caixa)
    + (df["c_20000004"] - df["c_23000001"].fillna(0))  # Permanente ajustado
    + df["c_19000008"].fillna(0)              # Outros valores e bens
)
```

---

## 7. Implementação dos Indicadores PEARLS

> **Convenção de retorno:** Todos os indicadores são calculados em forma **decimal** (0.0 a 1.0 para percentuais que vão de 0% a 100%), exceto onde explicitado. Para uso no modelo ML, recomenda-se manter a escala decimal.

---

### 7.1 — P = Proteção

#### P1 — Provisão / Inadimplência > 12 meses

```
Status: ⚠️ PARCIALMENTE CALCULÁVEL
Meta: >= 1.00 (100%)
Limitação: Saldo de inadimplentes > 12 meses requer sub-contas de [31000000]
           por nível de risco (H prolongado) não presentes nos dicionários BCB.
```

**Contas necessárias:**

| Variável | Conta BCB | Coluna no DataFrame |
|---|---|---|
| `a` = Provisão total | `c_16900008` | `PROVISAO_OPERACOES_CREDITO` |
| `b` = Saldo inadimplente > 12 meses | Sub-conta de `c_31000000` (nível H prolongado) | ❌ Não disponível |

**Fórmula:**

```
P1 = a / b
```

**Implementação Python:**

```python
def calcular_p1(
    df: pd.DataFrame,
    col_provisao: str = "c_16900008",
    col_inadimplente_12m: str = "c_inadimplente_gt12m",  # requer fonte externa
) -> pd.Series:
    """
    P1 = Provisão para Crédito / Saldo Inadimplente > 12 meses
    
    Status: Parcialmente calculável. Retorna NaN se col_inadimplente_12m
    não estiver disponível no DataFrame.
    Meta: >= 1.00 (100%)
    """
    if col_inadimplente_12m not in df.columns:
        logger.warning("P1: coluna de inadimplência > 12 meses ausente. Retornando NaN.")
        return pd.Series(float("nan"), index=df.index, name="pearls_P1")

    result = df[col_provisao] / df[col_inadimplente_12m].replace(0, float("nan"))
    return result.rename("pearls_P1")
```

---

#### P2 — Provisão Líquida / Inadimplência 1–12 meses

```
Status: ⚠️ PARCIALMENTE CALCULÁVEL
Meta: >= 0.35 (35%)
Limitação: Idem P1.
```

**Contas necessárias:**

| Variável | Conta BCB | Coluna |
|---|---|---|
| `a` = Provisão total | `c_16900008` | `PROVISAO_OPERACOES_CREDITO` |
| `b` = Saldo inadimplente > 12 meses | Sub-conta de `c_31000000` | ❌ |
| `c` = Saldo inadimplente 1–12 meses | Sub-contas de `c_31000000` (B a H) | ❌ |

**Fórmula:**

```
P2 = (a - b) / c
```

**Implementação Python:**

```python
def calcular_p2(
    df: pd.DataFrame,
    col_provisao: str = "c_16900008",
    col_inadimplente_12m: str = "c_inadimplente_gt12m",
    col_inadimplente_1a12m: str = "c_inadimplente_1a12m",
) -> pd.Series:
    """
    P2 = (Provisão Total - Saldo Inadimplente >12m) / Saldo Inadimplente 1-12m
    
    Status: Parcialmente calculável.
    Meta: >= 0.35 (35%)
    """
    cols_required = [col_provisao, col_inadimplente_12m, col_inadimplente_1a12m]
    missing = [c for c in cols_required if c not in df.columns]
    if missing:
        logger.warning(f"P2: colunas ausentes: {missing}. Retornando NaN.")
        return pd.Series(float("nan"), index=df.index, name="pearls_P2")

    numerador = df[col_provisao] - df[col_inadimplente_12m]
    denominador = df[col_inadimplente_1a12m].replace(0, float("nan"))
    return (numerador / denominador).rename("pearls_P2")
```

---

#### P3 — Charge-off Total de Inadimplentes > 12 meses (binário)

```
Status: ⚠️ PARCIALMENTE CALCULÁVEL
Meta: True (1) se saldo inadimplente > 12 meses for zero.
Limitação: Idem P1.
```

**Fórmula:**

```
P3 = 1 se saldo_inadimplente_gt12m == 0, senão 0
```

**Implementação Python:**

```python
def calcular_p3(
    df: pd.DataFrame,
    col_inadimplente_12m: str = "c_inadimplente_gt12m",
) -> pd.Series:
    """
    P3 = Indicador binário: 1 se todo o saldo inadimplente > 12 meses
    foi baixado (write-off); 0 caso contrário.
    
    Status: Parcialmente calculável.
    """
    if col_inadimplente_12m not in df.columns:
        logger.warning("P3: coluna ausente. Retornando NaN.")
        return pd.Series(float("nan"), index=df.index, name="pearls_P3")

    return (df[col_inadimplente_12m] == 0).astype(float).rename("pearls_P3")
```

---

#### P4 — Charge-offs do Período / Carteira Média

```
Status: ❌ NÃO CALCULÁVEL
Meta: Minimizar (quanto menor, melhor)
Limitação: Charge-offs mantidos em razão auxiliar extracontábil, não
           disponíveis nos dicionários BCB fornecidos.
           
Ação: EXCLUIR do conjunto de features ou substituir por proxy.
Proxy sugerida: Variação da provisão entre períodos / Carteira média.
```

**Proxy Python:**

```python
def calcular_p4_proxy(
    df: pd.DataFrame,
    col_provisao: str = "c_16900008",
    col_carteira_bruta: str = "c_16000001",
    col_provisao_ant: str = "c_16900008_lag1",
    col_carteira_ant: str = "c_16000001_lag1",
) -> pd.Series:
    """
    P4 PROXY = Variação da Provisão / Carteira Média
    
    ATENÇÃO: Esta é uma proxy. O cálculo exato do P4 requer dados de
    charge-offs do período, não disponíveis nas bases BCB públicas.
    Use com cautela e documente a limitação no modelo.
    
    Status: Proxy calculável (requer colunas de lag).
    """
    cols = [col_provisao, col_provisao_ant, col_carteira_bruta, col_carteira_ant]
    missing = [c for c in cols if c not in df.columns]
    if missing:
        return pd.Series(float("nan"), index=df.index, name="pearls_P4_proxy")

    variacao_provisao = df[col_provisao] - df[col_provisao_ant]
    carteira_media = (df[col_carteira_bruta] + df[col_carteira_ant]) / 2
    return (variacao_provisao / carteira_media.replace(0, float("nan"))).rename("pearls_P4_proxy")
```

---

#### P5 — Recuperações Acumuladas / Charge-offs Acumulados

```
Status: ❌ NÃO CALCULÁVEL
Meta: >= 0.75 (75%)
Limitação: Requer histórico acumulado de write-offs e recuperações,
           não disponível nos dicionários BCB fornecidos.
           
Ação: EXCLUIR do conjunto de features.
Proxy parcial: Usar c_71920009 (Recuperação de Créditos Baixados como
               Prejuízo da DRE) / Carteira de crédito, como proxy de
               intensidade de recuperação no período.
```

---

#### P6 — Solvência

```
Status: ⚠️ PARCIALMENTE CALCULÁVEL
Meta: >= 1.11 (111%)
Limitação: 
  - Saldo inadimplente por faixa (c e d) não disponível.
  - Capital Social (h) não separado do PL total.
  - Problem Assets (f) não discriminados.
Proxy: Utiliza PL total como proxy de (g+h) e ignora ajustes de inadimplência.
```

**Contas necessárias:**

| Var | Conta BCB | Coluna | Status |
|---|---|---|---|
| `a` | Ativo Total | `c_ativo_total` | ✅ |
| `b` | Provisão (Allowances) | `c_16900008` + `c_17900007` | ✅ |
| `c` | Saldo inadimpl. > 12m | Sub-conta `c_31000000` | ❌ |
| `d` | Saldo inadimpl. 1–12m | Sub-contas `c_31000000` | ❌ |
| `e` | Total Liabilities | `c_40000008` | ✅ |
| `f` | Problem Assets | Sub-contas de ativos em liquidação | ❌ |
| `g` | Total Savings | `c_depositos_membros` | ✅ (aprox.) |
| `h` | Total Shares (cotas) | Sub-conta de `c_60000002` | ❌ |

**Fórmula PEARLS:**

```
P6 = [(a + b) - (c + 0.35*d + e + f - g)] / (g + h)
```

**Implementação Python (proxy):**

```python
def calcular_p6_proxy(
    df: pd.DataFrame,
    col_ativo_total: str = "c_ativo_total",
    col_provisao_credito: str = "c_16900008",
    col_provisao_arrendamento: str = "c_17900007",
    col_passivo_total: str = "c_40000008",
    col_depositos_membros: str = "c_depositos_membros",
    col_pl_total: str = "c_pl_total",
) -> pd.Series:
    """
    P6 PROXY = [(Ativo + Provisões) - (Passivo - Depósitos)] / (Depósitos + PL)
    
    ATENÇÃO: Proxy conservadora. Ignora ajustes por faixa de inadimplência
    (c e d) e problem assets (f) devido à indisponibilidade de dados.
    Superestima P6. Documente esta limitação.
    
    Status: Proxy calculável.
    Meta: >= 1.11
    """
    provisoes = df[col_provisao_credito].fillna(0) + df[col_provisao_arrendamento].fillna(0)
    ativos_ajustados = df[col_ativo_total] + provisoes
    
    # Sem dados de inadimplência por faixa, omitimos (c + 0.35*d + f)
    numerador = ativos_ajustados - (df[col_passivo_total] - df[col_depositos_membros])
    denominador = df[col_depositos_membros] + df[col_pl_total]
    
    return (numerador / denominador.replace(0, float("nan"))).rename("pearls_P6_proxy")
```

---

### 7.2 — E = Estrutura Financeira Efetiva

#### E1 — Net Loans / Total Assets

```
Status: ✅ TOTALMENTE CALCULÁVEL
Meta: 0.70 a 0.80 (70%–80%)
```

**Contas:**

| Var | Conta BCB | Coluna |
|---|---|---|
| `a` | Carteira de crédito bruta | `c_16000001` |
| `b` | Provisão para crédito | `c_16900008` |
| `c` | Ativo Total | `c_ativo_total` |

**Fórmula:** `E1 = (a - b) / c`

```python
def calcular_e1(
    df: pd.DataFrame,
    col_carteira_bruta: str = "c_16000001",
    col_provisao: str = "c_16900008",
    col_ativo_total: str = "c_ativo_total",
) -> pd.Series:
    """
    E1 = (Carteira Bruta - Provisão) / Ativo Total
    
    Status: Totalmente calculável.
    Meta: entre 0.70 e 0.80
    """
    numerador = df[col_carteira_bruta] - df[col_provisao].fillna(0)
    return (numerador / df[col_ativo_total].replace(0, float("nan"))).rename("pearls_E1")
```

---

#### E2 — Liquid Investments / Total Assets

```
Status: ✅ TOTALMENTE CALCULÁVEL
Meta: <= 0.16 (máximo 16%)
```

**Contas:**

| Var | Conta BCB | Coluna |
|---|---|---|
| `a` | Aplicações Interfinanceiras de Liquidez | `c_12000005` |
| `b` | Ativo Total | `c_ativo_total` |

**Fórmula:** `E2 = a / b`

```python
def calcular_e2(
    df: pd.DataFrame,
    col_aplicacoes: str = "c_12000005",
    col_ativo_total: str = "c_ativo_total",
) -> pd.Series:
    """
    E2 = Aplicações Interfinanceiras de Liquidez / Ativo Total
    
    Status: Totalmente calculável.
    Meta: <= 0.16
    """
    return (df[col_aplicacoes].fillna(0) / df[col_ativo_total].replace(0, float("nan"))).rename("pearls_E2")
```

---

#### E3 — Financial Investments / Total Assets

```
Status: ✅ TOTALMENTE CALCULÁVEL
Meta: <= 0.02 (máximo 2% conforme Quick Key PEARLS)
```

**Contas:**

| Var | Conta BCB | Coluna |
|---|---|---|
| `a` | TVM e Instrumentos Financeiros Derivativos | `c_13000004` |
| `b` | Ativo Total | `c_ativo_total` |

**Fórmula:** `E3 = a / b`

```python
def calcular_e3(
    df: pd.DataFrame,
    col_tvm: str = "c_13000004",
    col_ativo_total: str = "c_ativo_total",
) -> pd.Series:
    """
    E3 = TVM e Instrumentos Financeiros Derivativos / Ativo Total
    
    Status: Totalmente calculável.
    Meta: <= 0.02
    Nota: Para cooperativas singulares, inclui principalmente títulos
    públicos e CDBs. Derivativos são tipicamente negligenciáveis.
    """
    return (df[col_tvm].fillna(0) / df[col_ativo_total].replace(0, float("nan"))).rename("pearls_E3")
```

---

#### E4 — Non-Financial Investments / Total Assets

```
Status: ❌ NÃO CALCULÁVEL DIRETAMENTE
Meta: 0.00 (0%)
Premissa: Para cooperativas singulares brasileiras, E4 = 0 é
          estatisticamente justificada. Implementar como constante.
```

```python
def calcular_e4(df: pd.DataFrame) -> pd.Series:
    """
    E4 = Investimentos Não-Financeiros / Ativo Total
    
    Status: Não calculável. Retorna 0.0 como premissa metodológica.
    Justificativa: Cooperativas de crédito singulares (B3S) não costumam
    deter participações em entidades não-financeiras.
    Meta: 0.00
    
    ATENÇÃO: Validar caso a caso se essa premissa se mantém para a
    amostra utilizada.
    """
    return pd.Series(0.0, index=df.index, name="pearls_E4")
```

---

#### E5 — Savings Deposits / Total Assets

```
Status: ✅ TOTALMENTE CALCULÁVEL
Meta: 0.70 a 0.80 (70%–80%)
```

**Contas:**

| Var | Conta BCB | Coluna |
|---|---|---|
| `a` | Depósitos Total - Depósitos Interfinanceiros | `c_41000007` - `c_41300006` |
| `b` | Ativo Total | `c_ativo_total` |

**Fórmula:** `E5 = (c_41000007 - c_41300006) / c_ativo_total`

```python
def calcular_e5(
    df: pd.DataFrame,
    col_depositos_total: str = "c_41000007",
    col_depositos_interfinanceiros: str = "c_41300006",
    col_ativo_total: str = "c_ativo_total",
) -> pd.Series:
    """
    E5 = Depósitos dos Membros / Ativo Total
    
    Depósitos dos Membros = Total de Depósitos - Depósitos Interfinanceiros
    (exclusão de c_41300006 pois representam captações entre IFs, não
    de associados da cooperativa)
    
    Status: Totalmente calculável.
    Meta: entre 0.70 e 0.80
    """
    depositos_membros = df[col_depositos_total] - df[col_depositos_interfinanceiros].fillna(0)
    return (depositos_membros / df[col_ativo_total].replace(0, float("nan"))).rename("pearls_E5")
```

---

#### E6 — Borrowed Funds / Total Assets

```
Status: ✅ TOTALMENTE CALCULÁVEL
Meta: <= 0.05 (máximo 5%)
```

**Contas:**

| Var | Conta BCB | Coluna |
|---|---|---|
| `a+b` | Obrigações por Empréstimos e Repasses | `c_46000002` |
| `c` | Ativo Total | `c_ativo_total` |

**Fórmula:** `E6 = c_46000002 / c_ativo_total`

```python
def calcular_e6(
    df: pd.DataFrame,
    col_emprestimos_repasses: str = "c_46000002",
    col_ativo_total: str = "c_ativo_total",
) -> pd.Series:
    """
    E6 = Obrigações por Empréstimos e Repasses / Ativo Total
    
    Inclui recursos externos (BNDES, fundos constitucionais, repasses),
    mapeados diretamente em c_46000002.
    
    Status: Totalmente calculável.
    Meta: <= 0.05
    """
    return (df[col_emprestimos_repasses].fillna(0) / df[col_ativo_total].replace(0, float("nan"))).rename("pearls_E6")
```

---

#### E7 — Member Shares / Total Assets

```
Status: ⚠️ PROXY DISPONÍVEL
Meta: <= 0.20 (máximo 20%)
Limitação: Capital Social (cotas) não separado dentro de c_60000002.
Proxy: PL total / Ativo Total (superestima E7 pois inclui reservas)
```

```python
def calcular_e7_proxy(
    df: pd.DataFrame,
    col_pl_total: str = "c_pl_total",
    col_ativo_total: str = "c_ativo_total",
) -> pd.Series:
    """
    E7 PROXY = PL Total / Ativo Total
    
    ATENÇÃO: Proxy. O PL total inclui Capital Social (cotas dos associados)
    + Reservas Legais + Sobras Retidas. Superestima E7. O valor real seria
    apenas o Capital Social (cotas), não disponível neste nível de dados.
    
    Status: Proxy calculável.
    Meta: <= 0.20 (para o Capital Social isolado)
    """
    return (df[col_pl_total] / df[col_ativo_total].replace(0, float("nan"))).rename("pearls_E7_proxy")
```

---

#### E8 — Institutional Capital / Total Assets

```
Status: ⚠️ PROXY DISPONÍVEL
Meta: >= 0.10 (mínimo 10%)
Limitação: Reservas institucionais (Fundo de Reserva, FATES) não
           separadas dentro de c_60000002.
Proxy: PL total / Ativo Total (mesma limitação de E7)
```

```python
def calcular_e8_proxy(
    df: pd.DataFrame,
    col_pl_total: str = "c_pl_total",
    col_ativo_total: str = "c_ativo_total",
) -> pd.Series:
    """
    E8 PROXY = PL Total / Ativo Total
    
    ATENÇÃO: Proxy. Capital Institucional = Fundo de Reserva + FATES +
    porção das sobras destinadas a reservas não distribuíveis.
    Não separável de c_60000002 sem dados das sub-contas.
    
    Status: Proxy calculável (idêntica a E7_proxy numericamente).
    Meta: >= 0.10
    
    IMPORTANTE para o modelo: E7_proxy e E8_proxy terão o mesmo valor,
    pois ambas usam PL total. Considere manter apenas uma delas para
    evitar multicolinearidade perfeita.
    """
    return (df[col_pl_total] / df[col_ativo_total].replace(0, float("nan"))).rename("pearls_E8_proxy")
```

---

#### E9 — Net Capital / Total Assets

```
Status: ❌ NÃO CALCULÁVEL
Meta: >= 0.10 (igual a E8)
Limitação: Combina limitações de E8 (capital institucional) e P1/P2
           (inadimplência por faixa).
Ação: EXCLUIR do conjunto de features.
```

---

### 7.3 — A = Qualidade dos Ativos

#### A1 — Total Loan Delinquency / Total Loan Portfolio

```
Status: ⚠️ PROXY DISPONÍVEL
Meta: <= 0.05 (máximo 5%)
Limitação: Saldo dos contratos inadimplentes não disponível por faixa.
Proxy: Provisão / Carteira Bruta (mede intensidade do risco de crédito,
       não o percentual de contratos em atraso).
```

**Contas:**

| Var | Conta BCB | Coluna |
|---|---|---|
| `a` proxy | Provisão para Crédito | `c_16900008` |
| `b` | Carteira Bruta | `c_16000001` |

```python
def calcular_a1_proxy(
    df: pd.DataFrame,
    col_provisao: str = "c_16900008",
    col_carteira_bruta: str = "c_16000001",
) -> pd.Series:
    """
    A1 PROXY = Provisão para Crédito / Carteira Bruta de Crédito
    
    ATENÇÃO: Proxy via índice de provisionamento. O A1 original mede
    o saldo total dos contratos inadimplentes (não apenas as parcelas
    em atraso) em relação à carteira total. Esta proxy captura a
    intensidade de provisão regulatória (Res. CMN 2.682/1999),
    correlacionada com a inadimplência real.
    
    Status: Proxy calculável.
    Meta original A1: <= 0.05
    """
    return (
        df[col_provisao].fillna(0) / df[col_carteira_bruta].replace(0, float("nan"))
    ).rename("pearls_A1_proxy")
```

---

#### A2 — Non-Earning Assets / Total Assets

```
Status: ✅ CALCULÁVEL COM BOA APROXIMAÇÃO
Meta: <= 0.05 (máximo 5%)
```

**Composição dos Non-Earning Assets:**

| Componente | Conta BCB | Coluna | Justificativa |
|---|---|---|---|
| Disponibilidades (caixa) | `c_11000006` | `DISPONIBILIDADES` | Não remunera diretamente |
| Ativo Permanente (ex. arrendamento) | `c_20000004 - c_23000001` | `PERMANENTE_AJUSTADO` | Imóveis/equip. não geram receita financeira |
| Outros Valores e Bens | `c_19000008` | `OUTROS_VALORES_BENS` | Materiais/bens recuperados |

**Fórmula:** `A2 = (c_11000006 + (c_20000004 - c_23000001) + c_19000008) / c_ativo_total`

```python
def calcular_a2(
    df: pd.DataFrame,
    col_disponibilidades: str = "c_11000006",
    col_permanente: str = "c_20000004",
    col_imob_arrendamento: str = "c_23000001",
    col_outros_valores: str = "c_19000008",
    col_ativo_total: str = "c_ativo_total",
) -> pd.Series:
    """
    A2 = Ativos Não Geradores de Renda / Ativo Total
    
    Composição dos Non-Earning Assets:
    - Disponibilidades (c_11000006): caixa e contas sem remuneração
    - Permanente ajustado (c_20000004 - c_23000001): imóveis e equipamentos
    - Outros Valores e Bens (c_19000008): materiais, bens recuperados
    
    Status: Calculável com boa aproximação.
    Meta: <= 0.05
    """
    permanente_ajustado = df[col_permanente].fillna(0) - df[col_imob_arrendamento].fillna(0)
    ativos_nao_geradores = (
        df[col_disponibilidades].fillna(0)
        + permanente_ajustado
        + df[col_outros_valores].fillna(0)
    )
    return (ativos_nao_geradores / df[col_ativo_total].replace(0, float("nan"))).rename("pearls_A2")
```

---

#### A3 — (Capital Zero-Custo) / Non-Earning Assets

```
Status: ⚠️ PROXY DISPONÍVEL
Meta: >= 1.00 (>= 100%)
```

**Contas:**

| Var | Componente | Conta BCB | Status |
|---|---|---|---|
| `a` | Capital Institucional (proxy = PL total) | `c_pl_total` | ✅ Proxy |
| `b` | Capital Transitório | Sub-conta de `c_60000002` | ❌ |
| `c` | Obrigações sem Custo | `c_44000004` + `c_45000003` | ✅ Parcial |
| `d` | Non-Earning Assets | Calculado em A2 | ✅ |

**Fórmula:** `A3 = (a + b + c) / d`

```python
def calcular_a3_proxy(
    df: pd.DataFrame,
    col_pl_total: str = "c_pl_total",
    col_relacoes_interfinanceiras: str = "c_44000004",
    col_relacoes_interdependencias: str = "c_45000003",
    col_ativos_nao_geradores: str = "c_ativos_nao_geradores",
) -> pd.Series:
    """
    A3 PROXY = (PL Total + Obrigações Sem Custo) / Ativos Não Geradores
    
    ATENÇÃO: Proxy. O numerador ideal seria Capital Institucional +
    Capital Transitório + Obrigações Sem Custo. Usa-se PL total como
    proxy do capital de custo zero. Obrigações sem custo mapeadas pelas
    relações interfinanceiras e interdependências do passivo.
    
    Status: Proxy calculável.
    Meta: >= 1.00 (100%)
    """
    obrigacoes_sem_custo = (
        df[col_relacoes_interfinanceiras].fillna(0)
        + df[col_relacoes_interdependencias].fillna(0)
    )
    numerador = df[col_pl_total] + obrigacoes_sem_custo
    return (numerador / df[col_ativos_nao_geradores].replace(0, float("nan"))).rename("pearls_A3_proxy")
```

---

### 7.4 — R = Taxas de Retorno e Custos

> **Nota sobre médias:** Todos os indicadores R que envolvem balanço patrimonial no denominador utilizam a **média de dois períodos** `(valor_t + valor_{t-1}) / 2`. Isso requer que o DataFrame contenha colunas com lag de um período, identificadas pelo sufixo `_lag1`.

---

#### R1 — Renda de Crédito / Carteira Líquida Média

```
Status: ✅ TOTALMENTE CALCULÁVEL
Meta: Taxa empreendedorial (cobre R5 + R9 + R10 e contribui para E8)
```

**Contas:**

| Var | Conta BCB / Grupo DRE | Coluna |
|---|---|---|
| `a` | Rendas de Operações de Crédito (grupo a1 DRE) | `dre_a1` |
| `b` | Prêmios de Seguro sobre Empréstimos | Não discriminado — usar 0 |
| `c` | Carteira líquida corrente | `c_credito_liquido` = `c_16000001 - c_16900008` |
| `d` | Carteira líquida ano anterior | `c_credito_liquido_lag1` |

**Fórmula:** `R1 = (a - b) / ((c + d) / 2)`

```python
def calcular_r1(
    df: pd.DataFrame,
    col_rendas_credito: str = "dre_a1",
    col_credito_liquido: str = "c_credito_liquido",
    col_credito_liquido_lag1: str = "c_credito_liquido_lag1",
) -> pd.Series:
    """
    R1 = Rendas de Operações de Crédito / Carteira Líquida Média
    
    Carteira Líquida Média = (Carteira_t + Carteira_{t-1}) / 2
    Prêmios de seguro sobre empréstimos não discriminados; assumidos = 0.
    
    Status: Totalmente calculável (requer coluna lag1).
    Meta: Taxa empreendedorial (benchmark contextual)
    """
    carteira_media = (df[col_credito_liquido] + df[col_credito_liquido_lag1]) / 2
    return (
        df[col_rendas_credito] / carteira_media.replace(0, float("nan"))
    ).rename("pearls_R1")
```

---

#### R2 — Renda de Aplicações Interfinanceiras / Média de Aplicações

```
Status: ✅ TOTALMENTE CALCULÁVEL
Meta: Maiores taxas possíveis sem risco indevido
```

**Contas:**

| Var | Conta BCB | Coluna |
|---|---|---|
| `a` | Rendas de Aplicações Interfinanceiras de Liquidez | `c_71400000` |
| `b` | Aplicações Interfinanceiras correntes | `c_12000005` |
| `c` | Aplicações Interfinanceiras anteriores | `c_12000005_lag1` |

**Fórmula:** `R2 = a / ((b + c) / 2)`

```python
def calcular_r2(
    df: pd.DataFrame,
    col_rendas_aplic: str = "c_71400000",
    col_aplicacoes: str = "c_12000005",
    col_aplicacoes_lag1: str = "c_12000005_lag1",
) -> pd.Series:
    """
    R2 = Rendas de Aplicações Interfinanceiras / Média de Aplicações
    
    Status: Totalmente calculável (requer coluna lag1).
    Meta: Taxa de mercado mais alta possível sem risco excessivo.
    """
    media = (df[col_aplicacoes] + df[col_aplicacoes_lag1]) / 2
    return (df[col_rendas_aplic].fillna(0) / media.replace(0, float("nan"))).rename("pearls_R2")
```

---

#### R3 — Renda de TVM / Média de TVM

```
Status: ✅ TOTALMENTE CALCULÁVEL
Meta: Maiores taxas possíveis sem risco indevido
```

**Contas:**

| Var | Descrição | Coluna |
|---|---|---|
| `a` | Rendas de TVM = `dre_a3 - c_71400000` | Agregado DRE |
| `b` | TVM corrente | `c_13000004` |
| `c` | TVM anterior | `c_13000004_lag1` |

**Fórmula:** `R3 = (dre_a3 - c_71400000) / ((b + c) / 2)`

```python
def calcular_r3(
    df: pd.DataFrame,
    col_rendas_tvm_total: str = "dre_a3",
    col_rendas_aplicacoes_interfinanceiras: str = "c_71400000",
    col_tvm: str = "c_13000004",
    col_tvm_lag1: str = "c_13000004_lag1",
) -> pd.Series:
    """
    R3 = Rendas de TVM (excl. aplicações interfinanceiras) / Média TVM
    
    Rendas TVM = dre_a3 - c_71400000
    (subtrai as rendas de aplicações interfinanceiras de liquidez, que compõem R2)
    
    Status: Totalmente calculável (requer coluna lag1).
    Meta: Taxa de mercado mais alta possível.
    """
    rendas_tvm = df[col_rendas_tvm_total].fillna(0) - df[col_rendas_aplicacoes_interfinanceiras].fillna(0)
    media_tvm = (df[col_tvm] + df[col_tvm_lag1]) / 2
    return (rendas_tvm / media_tvm.replace(0, float("nan"))).rename("pearls_R3")
```

---

#### R5 — Custo de Depósitos / Média de Depósitos

```
Status: ✅ CALCULÁVEL COM BOA APROXIMAÇÃO
Meta: Taxa > inflação (protege valor nominal dos depósitos)
```

**Contas:**

| Var | Conta BCB | Coluna |
|---|---|---|
| `a+b+c` | Despesas de Captação (grupo b1 DRE) | `dre_b1` |
| `d` | Depósitos membros correntes | `c_depositos_membros` |
| `e` | Depósitos membros anteriores | `c_depositos_membros_lag1` |

**Fórmula:** `R5 = |dre_b1| / ((d + e) / 2)`

```python
def calcular_r5(
    df: pd.DataFrame,
    col_desp_captacao: str = "dre_b1",
    col_depositos: str = "c_depositos_membros",
    col_depositos_lag1: str = "c_depositos_membros_lag1",
) -> pd.Series:
    """
    R5 = |Despesas de Captação| / Média de Depósitos dos Membros

    ATENÇÃO: dre_b1 agrega todos os custos de depósitos (vista, poupança,
    prazo, interfinanceiros). Para cooperativas singulares, é uma boa
    aproximação do custo médio de captação dos associados. Usa-se valor
    absoluto para neutralizar a convenção contábil de despesa negativa e
    preservar a interpretação econômica do custo.
    
    Status: Calculável com boa aproximação (requer coluna lag1).
    Meta: Taxa > inflação
    """
    media_depositos = (df[col_depositos] + df[col_depositos_lag1]) / 2
    return (
        df[col_desp_captacao].abs().fillna(0) / media_depositos.replace(0, float("nan"))
    ).rename("pearls_R5")
```

---

#### R6 — Custo de Empréstimos Externos / Média de Empréstimos Externos

```
Status: ✅ TOTALMENTE CALCULÁVEL
Meta: Custo igual ou menor que R5
```

**Contas:**

| Var | Conta BCB | Coluna |
|---|---|---|
| `a` | Despesas de Obrigações por Empréstimos e Repasses (grupo b2 DRE) | `dre_b2` |
| `b` | Obrigações correntes | `c_46000002` |
| `c` | Obrigações anteriores | `c_46000002_lag1` |

```python
def calcular_r6(
    df: pd.DataFrame,
    col_desp_emprestimos: str = "dre_b2",
    col_emprestimos: str = "c_46000002",
    col_emprestimos_lag1: str = "c_46000002_lag1",
) -> pd.Series:
    """
    R6 = |Despesas de Obrigações por Empréstimos e Repasses| / Média de Empréstimos

    Status: Totalmente calculável (requer coluna lag1).
    Meta: <= R5
    Usa-se valor absoluto para neutralizar a convenção contábil de despesa
    negativa e preservar a interpretação econômica do custo.
    """
    media = (df[col_emprestimos] + df[col_emprestimos_lag1]) / 2
    return (
        df[col_desp_emprestimos].abs().fillna(0) / media.replace(0, float("nan"))
    ).rename("pearls_R6")
```

---

#### R8 — Margem bruta (Gross Margin) / Média do Ativo Total

```
Status: ✅ TOTALMENTE CALCULÁVEL
Meta: Cobrir R9 + R10 e contribuir para crescimento de E8
```

**Nota:** margem bruta (Gross Margin) = Resultado de Intermediação Financeira (c) + Resultado de Provisão (b5)
(Re-adiciona b5 pois o gross margin é *antes* das provisões.)

**Fórmula:** `R8 = (dre_c + |dre_b5|) / ((ativo_t + ativo_{t-1}) / 2)`

```python
def calcular_r8(
    df: pd.DataFrame,
    col_resultado_intermediacao: str = "dre_c",
    col_provisao_dre: str = "dre_b5",
    col_ativo_total: str = "c_ativo_total",
    col_ativo_total_lag1: str = "c_ativo_total_lag1",
) -> pd.Series:
    """
    R8 = Margem bruta / Média do Ativo Total
    
    Margem bruta = Resultado de Intermediação Financeira (dre_c)
                 + |Resultado de Provisão para Crédito (dre_b5)|
    
    A adição de |dre_b5| reverte o efeito das provisões, pois o gross
    margin é apurado ANTES da dedução das provisões.
    
    Status: Totalmente calculável (requer coluna lag1).
    Meta: Cobrir todas as despesas operacionais e provisões.
    """
    gross_margin = df[col_resultado_intermediacao] + df[col_provisao_dre].abs()
    media_ativo = (df[col_ativo_total] + df[col_ativo_total_lag1]) / 2
    return (gross_margin / media_ativo.replace(0, float("nan"))).rename("pearls_R8")
```

---

#### R9 — Despesas Operacionais / Média do Ativo Total

```
Status: ✅ TOTALMENTE CALCULÁVEL
Meta: < 0.10 (menor que 10%)
```

**Fórmula:** `R9 = |dre_d3 + dre_d4 + dre_d5| / ((ativo_t + ativo_{t-1}) / 2)`

```python
def calcular_r9(
    df: pd.DataFrame,
    col_desp_pessoal: str = "dre_d3",
    col_desp_admin: str = "dre_d4",
    col_desp_tributarias: str = "dre_d5",
    col_ativo_total: str = "c_ativo_total",
    col_ativo_total_lag1: str = "c_ativo_total_lag1",
) -> pd.Series:
    """
    R9 = |Despesas de Pessoal + Despesas Administrativas + Despesas
          Tributárias| / Média do Ativo Total
    
    Nota: Exclui provisões para crédito (R10) e itens não recorrentes (R11),
    conforme metodologia PEARLS. Usa-se o valor absoluto do custo operacional
    agregado para neutralizar a convenção contábil de despesa negativa e
    preservar a interpretação econômica do indicador.
    
    Status: Totalmente calculável (requer coluna lag1).
    Meta: < 0.10
    """
    desp_operacionais = (
        df[col_desp_pessoal].fillna(0)
        + df[col_desp_admin].fillna(0)
        + df[col_desp_tributarias].fillna(0)
    )
    media_ativo = (df[col_ativo_total] + df[col_ativo_total_lag1]) / 2
    return (desp_operacionais.abs() / media_ativo.replace(0, float("nan"))).rename("pearls_R9")
```

---

#### R10 — Provisões / Média do Ativo Total

```
Status: ✅ TOTALMENTE CALCULÁVEL
Meta: Suficiente para cobrir 100% de inadimpl. >12m e 35% de 1-12m
```

```python
def calcular_r10(
    df: pd.DataFrame,
    col_provisao_dre: str = "dre_b5",
    col_ativo_total: str = "c_ativo_total",
    col_ativo_total_lag1: str = "c_ativo_total_lag1",
) -> pd.Series:
    """
    R10 = |Resultado de Provisão para Créditos de Difícil Liquidação| /
           Média do Ativo Total
    
    dre_b5 é tipicamente negativo (despesa de provisão). Usa-se o
    valor absoluto pois queremos medir a magnitude do custo.
    
    Status: Totalmente calculável (requer coluna lag1).
    """
    media_ativo = (df[col_ativo_total] + df[col_ativo_total_lag1]) / 2
    return (
        df[col_provisao_dre].abs() / media_ativo.replace(0, float("nan"))
    ).rename("pearls_R10")
```

---

#### R11 — Itens Não Recorrentes / Média do Ativo Total

```
Status: ✅ TOTALMENTE CALCULÁVEL
Meta: Mínimo possível (próximo de zero)
```

```python
def calcular_r11(
    df: pd.DataFrame,
    col_resultado_nao_operacional: str = "dre_f",
    col_ativo_total: str = "c_ativo_total",
    col_ativo_total_lag1: str = "c_ativo_total_lag1",
) -> pd.Series:
    """
    R11 = Resultado Não Operacional / Média do Ativo Total
    
    dre_f = Receitas Não Operacionais (c_73000006) + Despesas Não Operacionais
            (c_83000003). Pode ser positivo (ganho) ou negativo (perda).
    
    Status: Totalmente calculável (requer coluna lag1).
    Meta: Próximo de zero.
    """
    media_ativo = (df[col_ativo_total] + df[col_ativo_total_lag1]) / 2
    return (
        df[col_resultado_nao_operacional].fillna(0) / media_ativo.replace(0, float("nan"))
    ).rename("pearls_R11")
```

---

#### R12 — Net Income / Média do Ativo Total (ROA)

```
Status: ✅ TOTALMENTE CALCULÁVEL
Meta: > 0.01 (maior que 1%) e suficiente para atingir meta de E8
```

```python
def calcular_r12(
    df: pd.DataFrame,
    col_lucro_liquido: str = "dre_j",
    col_ativo_total: str = "c_ativo_total",
    col_ativo_total_lag1: str = "c_ativo_total_lag1",
) -> pd.Series:
    """
    R12 = Lucro Líquido / Média do Ativo Total (ROA)
    
    dre_j = Resultado antes IR - IR/CSLL - Participações nos Lucros
    
    Status: Totalmente calculável (requer coluna lag1).
    Meta: > 0.01
    """
    media_ativo = (df[col_ativo_total] + df[col_ativo_total_lag1]) / 2
    return (
        df[col_lucro_liquido].fillna(0) / media_ativo.replace(0, float("nan"))
    ).rename("pearls_R12")
```

---

#### R13 — Net Income / Média do Capital (ROC)

```
Status: ⚠️ PROXY DISPONÍVEL (equivale ao ROE convencional)
Meta: > taxa de inflação
```

```python
def calcular_r13_proxy(
    df: pd.DataFrame,
    col_lucro_liquido: str = "dre_j",
    col_pl_total: str = "c_pl_total",
    col_pl_total_lag1: str = "c_pl_total_lag1",
) -> pd.Series:
    """
    R13 PROXY = Lucro Líquido / Média do PL Total (ROE)
    
    ATENÇÃO: Proxy. O R13 original usa média de Capital Institucional +
    Capital Transitório. Esta versão usa o PL total, equivalendo ao ROE
    convencional. Superestima o denominador.
    
    Status: Proxy calculável (requer coluna lag1).
    Meta: > taxa de inflação do período.
    """
    media_pl = (df[col_pl_total] + df[col_pl_total_lag1]) / 2
    return (
        df[col_lucro_liquido].fillna(0) / media_pl.replace(0, float("nan"))
    ).rename("pearls_R13_proxy")
```

---

### 7.5 — L = Liquidez

#### L1 — (Liquid Investments + Liquid Assets - Short-term Payables) / Savings Deposits

```
Status: ✅ CALCULÁVEL COM BOA APROXIMAÇÃO
Meta: >= 0.15 (mínimo 15%)
Nota: Passivos < 30 dias não discriminados. Proxy omite este componente
      (equivale a resultado sem desconto de passivos correntes).
```

```python
def calcular_l1(
    df: pd.DataFrame,
    col_aplicacoes_liquidez: str = "c_12000005",
    col_disponibilidades: str = "c_11000006",
    col_depositos_membros: str = "c_depositos_membros",
) -> pd.Series:
    """
    L1 = (Aplicações Interfinanceiras de Liquidez + Disponibilidades) /
          Depósitos dos Membros
    
    ATENÇÃO: Proxy. O denominador não desconta os passivos com vencimento
    em menos de 30 dias (não discriminados em c_40000008). Esta versão
    calcula o índice de liquidez bruta, levemente otimista.
    
    Status: Calculável com boa aproximação.
    Meta: >= 0.15
    """
    ativos_liquidos = df[col_aplicacoes_liquidez].fillna(0) + df[col_disponibilidades].fillna(0)
    return (ativos_liquidos / df[col_depositos_membros].replace(0, float("nan"))).rename("pearls_L1")
```

---

#### L2 — Liquidity Reserves / Savings Deposits

```
Status: ⚠️ PARCIALMENTE CALCULÁVEL
Meta: 0.10 (10%)
Nota: Reservas compulsórias não discriminadas de outras aplicações dentro
      de c_12000005. Para cooperativas singulares, as reservas centralizadas
      na cooperativa central podem ser estimadas como proporção de c_12000005.
```

```python
def calcular_l2_proxy(
    df: pd.DataFrame,
    col_aplicacoes_liquidez: str = "c_12000005",
    col_depositos_membros: str = "c_depositos_membros",
    proporcao_reservas: float = 0.1,  # Parâmetro configurável
) -> pd.Series:
    """
    L2 PROXY = Reservas de Liquidez Estimadas / Depósitos dos Membros
    
    ATENÇÃO: Proxy. Estima as reservas compulsórias como `proporcao_reservas`
    das Aplicações Interfinanceiras. O valor padrão de 10% é arbitrário
    e deve ser calibrado com dados regulatórios específicos.
    
    Alternativa: se os dados do BCB de recolhimentos compulsórios estiverem
    disponíveis, substituir pelo valor real.
    
    Status: Proxy com alta incerteza.
    Meta: 0.10
    """
    reservas_estimadas = df[col_aplicacoes_liquidez].fillna(0) * proporcao_reservas
    return (reservas_estimadas / df[col_depositos_membros].replace(0, float("nan"))).rename("pearls_L2_proxy")
```

---

#### L3 — Non-Earning Liquid Assets / Total Assets

```
Status: ✅ TOTALMENTE CALCULÁVEL
Meta: < 0.01 (menor que 1%)
```

```python
def calcular_l3(
    df: pd.DataFrame,
    col_disponibilidades: str = "c_11000006",
    col_ativo_total: str = "c_ativo_total",
) -> pd.Series:
    """
    L3 = Disponibilidades / Ativo Total
    
    Disponibilidades (c_11000006) = caixa + contas correntes não
    remuneradas = ativos líquidos não geradores de renda por excelência.
    
    Status: Totalmente calculável.
    Meta: < 0.01
    """
    return (
        df[col_disponibilidades].fillna(0) / df[col_ativo_total].replace(0, float("nan"))
    ).rename("pearls_L3")
```

---

### 7.6 — S = Sinais de Crescimento

> **Pré-requisito:** Todos os indicadores S requerem dados de **dois períodos consecutivos**. A coluna `_lag1` deve ser criada no momento do merge, ordenando por `('Código', 'Data')` e usando `groupby('Código').shift(1)`.

**Função auxiliar de crescimento:**

```python
def _calcular_crescimento(
    serie_atual: pd.Series,
    serie_anterior: pd.Series,
    nome: str,
) -> pd.Series:
    """
    Fórmula geral de crescimento PEARLS:
    S_n = (valor_t / valor_{t-1}) - 1
    
    Retorna NaN onde valor anterior é zero ou NaN.
    """
    return (
        serie_atual / serie_anterior.replace(0, float("nan")) - 1
    ).rename(nome)
```

---

#### S1 — Crescimento em Empréstimos

```
Status: ✅ TOTALMENTE CALCULÁVEL
Meta: Dependente de E1
Fórmula: (Carteira_líquida_t / Carteira_líquida_{t-1}) - 1
```

```python
def calcular_s1(df, col="c_credito_liquido", col_lag1="c_credito_liquido_lag1"):
    return _calcular_crescimento(df[col], df[col_lag1], "pearls_S1")
```

#### S2 — Crescimento em Investimentos Líquidos

```
Status: ✅ TOTALMENTE CALCULÁVEL
Fórmula: (c_12000005_t / c_12000005_{t-1}) - 1
```

```python
def calcular_s2(df, col="c_12000005", col_lag1="c_12000005_lag1"):
    return _calcular_crescimento(df[col], df[col_lag1], "pearls_S2")
```

#### S3 — Crescimento em Investimentos Financeiros (TVM)

```
Status: ✅ TOTALMENTE CALCULÁVEL
Fórmula: (c_13000004_t / c_13000004_{t-1}) - 1
```

```python
def calcular_s3(df, col="c_13000004", col_lag1="c_13000004_lag1"):
    return _calcular_crescimento(df[col], df[col_lag1], "pearls_S3")
```

#### S4 — Crescimento em Investimentos Não-Financeiros

```
Status: ❌ NÃO CALCULÁVEL
Ação: Retornar 0.0 como premissa (vide E4).
```

```python
def calcular_s4(df: pd.DataFrame) -> pd.Series:
    return pd.Series(0.0, index=df.index, name="pearls_S4")
```

#### S5 — Crescimento em Depósitos dos Membros

```
Status: ✅ TOTALMENTE CALCULÁVEL
Fórmula: (Depósitos_membros_t / Depósitos_membros_{t-1}) - 1
```

```python
def calcular_s5(df, col="c_depositos_membros", col_lag1="c_depositos_membros_lag1"):
    return _calcular_crescimento(df[col], df[col_lag1], "pearls_S5")
```

#### S6 — Crescimento em Recursos Externos

```
Status: ✅ TOTALMENTE CALCULÁVEL
Fórmula: (c_46000002_t / c_46000002_{t-1}) - 1
```

```python
def calcular_s6(df, col="c_46000002", col_lag1="c_46000002_lag1"):
    return _calcular_crescimento(df[col], df[col_lag1], "pearls_S6")
```

#### S7 — Crescimento em Cotas dos Membros

```
Status: ⚠️ PROXY DISPONÍVEL
Proxy: Crescimento do PL total
```

```python
def calcular_s7_proxy(df, col="c_pl_total", col_lag1="c_pl_total_lag1"):
    return _calcular_crescimento(df[col], df[col_lag1], "pearls_S7_proxy")
```

#### S8 — Crescimento em Capital Institucional

```
Status: ⚠️ PROXY DISPONÍVEL (idêntica a S7_proxy numericamente)
```

```python
def calcular_s8_proxy(df, col="c_pl_total", col_lag1="c_pl_total_lag1"):
    return _calcular_crescimento(df[col], df[col_lag1], "pearls_S8_proxy")
```

#### S9 — Crescimento em Capital Institucional Líquido

```
Status: ❌ NÃO CALCULÁVEL
```

#### S10 — Crescimento em Número de Associados

```
Status: ❌ DADOS NÃO DISPONÍVEIS NOS DICIONÁRIOS BCB
Fonte alternativa necessária: relatórios anuais, Sicoob/Sicredi,
                              dados do OCB (Organização das Cooperativas Brasileiras).
```

#### S11 — Crescimento em Ativo Total

```
Status: ✅ TOTALMENTE CALCULÁVEL
Meta: > (inflação + 10%)
Fórmula: (Ativo_total_t / Ativo_total_{t-1}) - 1
```

```python
def calcular_s11(df, col="c_ativo_total", col_lag1="c_ativo_total_lag1"):
    return _calcular_crescimento(df[col], df[col_lag1], "pearls_S11")
```

---

## 8. Quadro de Disponibilidade dos Indicadores

| Indicador | Descrição Resumida | Status | Contas Principais | Limitação Principal |
|---|---|:---:|---|---|
| P1 | Provisão / Inadimpl. >12m | ⚠️ | c_16900008 | Faixa de inadimplência |
| P2 | Provisão líquida / Inadimpl. 1-12m | ⚠️ | c_16900008 | Faixa de inadimplência |
| P2X | Provisão / Padrão do usuário | ⚠️ | c_16900008 | Faixa de inadimplência |
| P3 | Charge-off >12m (binário) | ⚠️ | — | Faixa de inadimplência |
| P4 | Charge-offs / Carteira média | ❌ | c_16000001 | Razão auxiliar write-offs |
| P5 | Recuperações / Charge-offs acumulados | ❌ | c_71920009 | Histórico acumulado |
| P6 | Solvência | ⚠️ | c_ativo_total, c_40000008 | Inadimpl. faixa + capital social |
| **E1** | Net Loans / Ativo Total | ✅ | c_16000001, c_16900008 | — |
| **E2** | Liquid Investments / Ativo Total | ✅ | c_12000005 | — |
| **E3** | Financial Investments / Ativo Total | ✅ | c_13000004 | — |
| E4 | Non-Financial Inv. / Ativo Total | ❌* | — | *Premissa=0 para coop. singulares |
| **E5** | Savings Deposits / Ativo Total | ✅ | c_41000007, c_41300006 | — |
| **E6** | Borrowed Funds / Ativo Total | ✅ | c_46000002 | — |
| E7 | Member Shares / Ativo Total | ⚠️ | c_pl_total (proxy) | Capital social não separado |
| E8 | Institutional Capital / Ativo Total | ⚠️ | c_pl_total (proxy) | Reservas não separadas |
| E9 | Net Capital / Ativo Total | ❌ | — | E8 + inadimpl. faixa |
| A1 | Delinquência / Carteira | ⚠️ | c_16900008/c_16000001 (proxy) | Saldo inadimplente por faixa |
| **A2** | Non-Earning Assets / Ativo Total | ✅ | c_11000006, c_20000004 | — |
| A3 | Capital zero-custo / Non-Earning | ⚠️ | c_pl_total, c_44000004 | Capital institucional proxy |
| **R1** | Renda crédito / Carteira líquida média | ✅ | dre_a1, c_credito_liquido | — |
| **R2** | Renda aplic. / Média aplic. | ✅ | c_71400000, c_12000005 | — |
| **R3** | Renda TVM / Média TVM | ✅ | dre_a3, c_13000004 | — |
| R4 | Renda não-fin. / Não-fin. média | ❌* | — | *Premissa=0 para coop. singulares |
| **R5** | Custo depósitos / Média depósitos | ✅ | dre_b1, c_depositos_membros | Custo agregado |
| **R6** | Custo emprést. ext. / Média ext. | ✅ | dre_b2, c_46000002 | — |
| R7 | Custo cotas / Média cotas | ⚠️ | c_81956001 (num.) | Capital social proxy (den.) |
| **R8** | Margem bruta / Média Ativo | ✅ | dre_c, dre_b5 | — |
| **R9** | Desp. Operacionais / Média Ativo | ✅ | dre_d3+d4+d5 | — |
| **R10** | Provisões / Média Ativo | ✅ | dre_b5 | — |
| **R11** | Non-Recurring / Média Ativo | ✅ | dre_f | — |
| **R12** | Net Income / Média Ativo (ROA) | ✅ | dre_j | — |
| R13 | Net Income / Média Capital (ROC) | ⚠️ | dre_j, c_pl_total (proxy) | Capital institucional proxy |
| **L1** | Liquidez / Depósitos | ✅ | c_12000005, c_11000006 | Passivos <30 dias omitidos |
| L2 | Reservas / Depósitos | ⚠️ | c_12000005 (proxy) | Reservas compulsórias não discr. |
| **L3** | Non-Earning Liquid / Ativo Total | ✅ | c_11000006 | — |
| **S1** | Crescimento em Empréstimos | ✅ | c_credito_liquido + lag1 | — |
| **S2** | Crescimento em Liquid. Invest. | ✅ | c_12000005 + lag1 | — |
| **S3** | Crescimento em TVM | ✅ | c_13000004 + lag1 | — |
| S4 | Crescimento Non-Financial Inv. | ❌* | — | *Premissa=0 |
| **S5** | Crescimento em Depósitos | ✅ | c_depositos_membros + lag1 | — |
| **S6** | Crescimento em Empréstimos Ext. | ✅ | c_46000002 + lag1 | — |
| S7 | Crescimento em Cotas | ⚠️ | c_pl_total + lag1 (proxy) | Capital social proxy |
| S8 | Crescimento em Capital Inst. | ⚠️ | c_pl_total + lag1 (proxy) | Reservas proxy |
| S9 | Crescimento em Capital Inst. Liq. | ❌ | — | Combina E8 + E9 |
| S10 | Crescimento em Associados | ❌ | — | Dado não presente no BCB |
| **S11** | Crescimento em Ativo Total | ✅ | c_ativo_total + lag1 | — |

**Legenda:** ✅ Totalmente calculável | ⚠️ Proxy disponível | ❌ Não calculável | * Premissa constante

---

## 9. Tratamento de Casos Especiais

### 9.1 Divisão por Zero

```python
# REGRA: Nunca dividir por zero. Usar sempre .replace(0, float("nan"))
# ou a função _safe_divide da classe base.

# ❌ INCORRETO:
resultado = numerador / denominador

# ✅ CORRETO:
resultado = numerador / denominador.replace(0, float("nan"))
```

### 9.2 Valores Negativos no Patrimônio Líquido

Cooperativas insolventes podem apresentar PL negativo. Isso é **esperado** e não deve ser filtrado como outlier.

```python
# Indicadores que usam PL no denominador podem retornar valores negativos.
# Isso é uma informação válida sobre insolvência — NÃO filtrar.
# Exemplo: R13 < 0 com PL < 0 e LL > 0 tem interpretação invertida.
# Tratar cuidadosamente no pré-processamento.
```

### 9.3 Colunas Ausentes (Missing Columns)

```python
# Usar .get() com valor padrão ou verificação explícita:
provisao = df.get("c_16900008", pd.Series(0.0, index=df.index))

# Ou verificar e logar:
if "c_16900008" not in df.columns:
    logger.warning("Coluna c_16900008 ausente. Usando zero como substituto.")
    df["c_16900008"] = 0.0
```

### 9.4 Indicadores de Crescimento com Denominador Negativo

```python
# Crescimento com base negativa é matematicamente válido mas financeiramente
# ambíguo. Para o modelo, manter o valor calculado com flag de alerta:

s_crescimento = (serie_atual / serie_anterior.replace(0, float("nan"))) - 1

# Adicionar flag quando denominador era negativo:
flag_base_negativa = (serie_anterior < 0).astype(int)
```

### 9.5 Outliers — Winsorização

```python
# Aplicar winsorização nos percentis 1% e 99% para indicadores de
# retorno e crescimento, APÓS o cálculo dos indicadores:

from scipy.stats import mstats

def winsorize_series(s: pd.Series, limits: tuple = (0.01, 0.01)) -> pd.Series:
    """Aplica winsorização excluindo NaN."""
    non_null = s.dropna()
    winsorized = mstats.winsorize(non_null, limits=limits)
    s_copy = s.copy()
    s_copy[non_null.index] = winsorized
    return s_copy

# Indicadores que requerem winsorização obrigatória:
INDICADORES_PARA_WINSORIZACAO = [
    "pearls_R1", "pearls_R2", "pearls_R3", "pearls_R5", "pearls_R6",
    "pearls_R8", "pearls_R9", "pearls_R12", "pearls_R13_proxy",
    "pearls_S1", "pearls_S2", "pearls_S3", "pearls_S5",
    "pearls_S6", "pearls_S11",
]
```

### 9.6 Geração de Colunas com Lag (período anterior)

```python
def gerar_colunas_lag(df: pd.DataFrame, colunas: list[str], n_lags: int = 1) -> pd.DataFrame:
    """
    Gera colunas com valores defasados por n períodos.

    O DataFrame deve ter índice composto ('Código', 'Data') e estar
    ordenado por ('Código', 'Data') antes de chamar esta função.

    Args:
        df: DataFrame ordenado com MultiIndex ('Código', 'Data').
        colunas: Colunas para as quais os lags serão gerados.
        n_lags: Número de períodos de defasagem.

    Returns:
        DataFrame original com colunas de lag adicionadas.
    """
    df = df.sort_index()
    for col in colunas:
        lag_col_name = f"{col}_lag{n_lags}"
        df[lag_col_name] = df.groupby(level="Código")[col].shift(n_lags)
    return df

# Colunas que requerem lag para os indicadores R e S:
COLUNAS_QUE_PRECISAM_DE_LAG = [
    "c_ativo_total",
    "c_12000005",
    "c_13000004",
    "c_16000001",
    "c_16900008",
    "c_credito_liquido",
    "c_depositos_membros",
    "c_46000002",
    "c_pl_total",
]
```

---

## 10. Validações e Testes

### 10.1 Schema de Validação com Pandera

```python
# src/pearls/data/schemas.py
import pandera as pa
from pandera.typing import Series

class PearlsFeaturesSchema(pa.DataFrameModel):
    """Schema de validação para o DataFrame de indicadores PEARLS calculados."""
    
    # Indicadores de Estrutura — devem estar entre 0 e 1 (exceto proxies)
    pearls_E1: Series[float] = pa.Field(ge=0.0, le=1.0, nullable=True)
    pearls_E2: Series[float] = pa.Field(ge=0.0, le=1.0, nullable=True)
    pearls_E3: Series[float] = pa.Field(ge=0.0, le=1.0, nullable=True)
    pearls_E5: Series[float] = pa.Field(ge=0.0, le=1.0, nullable=True)
    pearls_E6: Series[float] = pa.Field(ge=0.0, le=1.0, nullable=True)
    
    # Indicadores de Qualidade
    pearls_A2: Series[float] = pa.Field(ge=0.0, le=1.0, nullable=True)
    pearls_L3: Series[float] = pa.Field(ge=0.0, le=1.0, nullable=True)
    
    # ROA — valores extremos acima de ±100% indicam problema nos dados
    pearls_R12: Series[float] = pa.Field(ge=-1.0, le=1.0, nullable=True)
    
    class Config:
        strict = False   # Permite colunas adicionais no DataFrame
        coerce = True    # Tenta converter tipos automaticamente
```

### 10.2 Template de Teste Unitário

```python
# tests/test_effective_structure.py
import pytest
import pandas as pd
import numpy as np
from pearls.features.effective_structure import calcular_e1


@pytest.fixture
def df_base():
    """DataFrame mínimo para testes do grupo E."""
    return pd.DataFrame({
        "Código": [1, 1, 2, 2],
        "Data": ["2022-12-31", "2023-12-31", "2022-12-31", "2023-12-31"],
        "c_16000001": [1_000_000, 1_200_000, 500_000, 600_000],  # Carteira bruta
        "c_16900008": [50_000, 60_000, 25_000, 30_000],          # Provisão
        "c_ativo_total": [1_500_000, 1_700_000, 800_000, 900_000],
    }).set_index(["Código", "Data"])


def test_e1_calculo_basico(df_base):
    """E1 deve ser (carteira_bruta - provisão) / ativo_total."""
    resultado = calcular_e1(df_base)
    esperado_linha_0 = (1_000_000 - 50_000) / 1_500_000
    assert abs(resultado.iloc[0] - esperado_linha_0) < 1e-10


def test_e1_sem_provisao(df_base):
    """E1 deve funcionar quando provisão é zero."""
    df = df_base.copy()
    df["c_16900008"] = 0
    resultado = calcular_e1(df)
    assert not resultado.isnull().any()


def test_e1_denominador_zero():
    """E1 deve retornar NaN quando ativo_total é zero."""
    df = pd.DataFrame({
        "c_16000001": [100_000],
        "c_16900008": [5_000],
        "c_ativo_total": [0],
    })
    resultado = calcular_e1(df)
    assert resultado.isnull().all()


def test_e1_dentro_meta(df_base):
    """Verificar cooperativas que atendem à meta de E1 (70%–80%)."""
    resultado = calcular_e1(df_base)
    meta_min, meta_max = 0.70, 0.80
    atende_meta = (resultado >= meta_min) & (resultado <= meta_max)
    # Não falha o teste, apenas reporta quantas atendem à meta:
    print(f"Cooperativas dentro da meta E1: {atende_meta.sum()} de {len(resultado)}")
```

### 10.3 Checklist de Qualidade por Indicador

Para cada indicador calculado, verificar:

```python
def verificar_qualidade_indicador(serie: pd.Series, nome: str) -> dict:
    """Retorna métricas de qualidade de uma série de indicadores."""
    return {
        "indicador": nome,
        "n_total": len(serie),
        "n_nulos": serie.isnull().sum(),
        "pct_nulos": serie.isnull().mean(),
        "n_zeros": (serie == 0).sum(),
        "n_negativos": (serie < 0).sum(),
        "n_acima_1": (serie > 1).sum() if nome.startswith("pearls_E") else None,
        "media": serie.mean(),
        "mediana": serie.median(),
        "desvio_padrao": serie.std(),
        "p01": serie.quantile(0.01),
        "p99": serie.quantile(0.99),
    }
```

---

## 11. Guia de Uso para LLM

> Esta seção destina-se a orientar um LLM (como o Claude) na geração de código para este projeto.

### 11.1 Contexto do Projeto

```
PROJETO: Modelo preditivo de risco de insolvência em cooperativas de crédito singulares
         brasileiras (TCB=B3S) usando indicadores PEARLS.

FONTES DE DADOS: Dados públicos do Banco Central do Brasil (BCB) — 4 bases:
                 ativo, passivo, demonstração de resultado, resumo.

LINGUAGEM: Python 3.11+
PRINCIPAIS LIBS: pandas >= 2.2, numpy >= 1.26, pandera >= 0.18, pydantic >= 2.6

CONVENÇÃO DE NOMES:
  - Contas BCB: prefixo "c_" + código (ex: c_16000001)
  - Grupos DRE já agregados: prefixo "dre_" + letra do grupo (ex: dre_a1, dre_b5)
  - Indicadores PEARLS calculados: prefixo "pearls_" + código (ex: pearls_E1)
  - Colunas derivadas: prefixo "c_" + nome descritivo (ex: c_ativo_total)
  - Colunas com lag: sufixo "_lag1" (ex: c_ativo_total_lag1)
```

### 11.2 Prompt Padrão para Geração de Código

Use o template abaixo ao solicitar geração de código para novos indicadores:

```
Implemente o indicador PEARLS [CÓDIGO] seguindo as especificações abaixo:

- Nome: [NOME DO INDICADOR]
- Fórmula: [FÓRMULA MATEMÁTICA]
- Status de disponibilidade: [✅/⚠️/❌]
- Meta: [META PEARLS]
- Contas BCB necessárias: [LISTAR CONTAS]
- Limitações conhecidas: [DESCREVER LIMITAÇÕES]

Siga o padrão de implementação definido em src/pearls/features/base.py:
1. Type hints obrigatórios em todos os parâmetros e retornos
2. Docstring Google style em português do Brasil, sem `Returns` quando o retorno for `None`
3. Divisão segura: usar .replace(0, float("nan")) no denominador
4. Nome da série retornada: "pearls_[CÓDIGO]" ou "pearls_[CÓDIGO]_proxy"
5. Se coluna necessária estiver ausente, retornar pd.Series de NaN com log
6. Incluir teste unitário em tests/test_[grupo].py com fixtures pytest
```

### 11.3 Indicadores Prioritários para o Modelo ML

Com base na disponibilidade de dados, esta é a lista recomendada de features para o modelo preditivo (em ordem de prioridade):

**Grupo 1 — Features primárias (totalmente calculáveis):**
```
E1, E2, E3, E5, E6, A2, R1, R2, R3, R5, R6, R8, R9, R10, R11, R12, L1, L3,
S1, S2, S3, S5, S6, S11
```

**Grupo 2 — Features com proxy robusta:**
```
A1_proxy, E7_proxy, E8_proxy, R7 (numerador), A3_proxy, R13_proxy, L2_proxy,
P6_proxy, S7_proxy, S8_proxy
```

**Grupo 3 — Features derivadas adicionais (não PEARLS, mas complementares):**
```
# Índice de Basileia proxy (PL / Ativos Ponderados pelo Risco)
# Tamanho: log(ativo_total)
# Tempo de existência da cooperativa
# UF / Região (variável categórica)
# Variação de provisão (proxy de P4)
```

### 11.4 Decisões de Design Importantes

| Decisão | Escolha | Justificativa |
|---|---|---|
| Escala dos indicadores | Decimal (0.0–1.0) | Compatível com scikit-learn, evita confusion com % |
| Tratamento de PL negativo | Manter (não filtrar) | Sinal importante de insolvência |
| Indicadores E4, S4 | Constante 0.0 | Premissa válida para B3S |
| S7 e S8 proxies | Idênticas numericamente | Considerar manter apenas uma |
| E7 e E8 proxies | Idênticas numericamente | Multicolinearidade perfeita — manter apenas uma |
| Lag | 1 período (trimestral ou anual) | Depende da granularidade dos dados disponíveis |
| Winsorização | Percentis 1%–99% | Após cálculo dos indicadores, antes do modelo |
| Indicadores S com denominador negativo | Flag adicional | Sinaliza inversão de interpretação |

### 11.5 Anti-padrões a Evitar

```python
# ❌ NÃO fazer — divisão sem proteção:
df["pearls_E1"] = df["c_16000001"] / df["c_ativo_total"]

# ❌ NÃO fazer — ignorar NaN na soma:
total = df["c_a"] + df["c_b"]  # NaN contamina se um for nulo

# ❌ NÃO fazer — filtrar cooperativas com PL negativo:
df = df[df["c_pl_total"] > 0]  # Remove sinais de insolvência

# ❌ NÃO fazer — usar valores em percentual (%) no lugar de decimal:
df["pearls_E1"] = ... * 100  # Quebraria compatibilidade com sklearn

# ✅ FAZER:
df["pearls_E1"] = (
    (df["c_16000001"].fillna(0) - df["c_16900008"].fillna(0))
    / df["c_ativo_total"].replace(0, float("nan"))
)
```

---

## Histórico de Versões

| Versão | Data | Alterações |
|---|---|---|
| 1.0.0 | Abril/2026 | Versão inicial com análise completa dos 44 indicadores PEARLS |

---

*Documento gerado com base na análise do Manual PEARLS (WOCCU, 2009) e dos dicionários de dados públicos do Banco Central do Brasil (BCB) — Ativo, Passivo, Demonstração de Resultado e Resumo de Instituições Individuais.*
