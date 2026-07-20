# Data Contracts

**Classificação:** contrato de dados operacional.

## Princípios

- Os caminhos abaixo são parte do fluxo oficial do projeto.
- Os datasets têm granularidade de instituição por `data_base`.
- `dataset_pearls.parquet` estende `dataset_modelagem.parquet`; ele não é uma base independente desde a origem.

## 1. `dataset_modelagem.parquet`

**Caminho:** `data/intermediary/dataset_modelagem.parquet`  
**Origem:** `uv run tcc-processing`

### Função

Base estrutural unificada para feature engineering e construção do alvo.

### Fontes upstream

- `b3s_resumo_financeiro.parquet`
- `b3s_balanco_patrimonial.parquet`
- `b3s_demonstracao_resultado.parquet`
- `cooperativas_descontinuadas.csv`

### Colunas-chave esperadas

- Identificação e tempo:
  - `codigo_origem`
  - `id_instituicao`
  - `id_data`
  - `data_base`
- Rastreabilidade:
  - `nome_instituicao`
  - `uf`
  - `regiao`
  - `cidade`
  - `tcb`
- Financeiras centrais:
  - `ativo_total`
  - `operacoes_de_credito`
  - `provisao_operacoes_de_credito`
  - `depositos`
  - `depositos_interfinanceiros`
  - `passivo_circulante_exigivel_longo_prazo`
  - `patrimonio_liquido`
- Alvo:
  - `target`

### Garantias mínimas

- O pipeline tenta manter uma linha por (`id_instituicao`, `data_base`).
- O `target` representa uma janela antecipada de alerta baseada em descontinuação.

## 2. `dataset_financial_features.parquet`

**Caminho:** `data/processed/dataset_financial_features.parquet`  
**Origem:** `uv run tcc-processing`

### Função

Base auxiliar de atributos financeiros não-PEARLS para exploração e linhas de base.

### Estrutura

Inclui:

- colunas básicas de identificação (`BASIC_COLUMNS`)
- métricas base (`roe`, `roa`, `lucro_liquido`)
- indicadores derivados definidos em `FEATURE_SPECS`
- versões log-transformadas de colunas selecionadas
- `target`

### Observações

- Esta base não substitui `dataset_pearls.parquet` na modelagem PEARLS.
- É útil para baselines, EDA e comparação com o conjunto PEARLS.

## 3. `dataset_pearls.parquet`

**Caminho:** `data/processed/dataset_pearls.parquet`  
**Origem:** `uv run python main.py`

### Função

Base oficial para modelagem com indicadores PEARLS.

### Estrutura

Inclui:

- colunas originais herdadas de `dataset_modelagem.parquet`
- colunas derivadas auxiliares, como `depositos_membros` e lags `_lag1`
- indicadores `pearls_*`

### Features PEARLS materializadas

Os nomes canônicos vivem em `src/pearls/groups.py`. No estado atual são 36 colunas:

- `P`: `pearls_P1`, `pearls_P2`, `pearls_P4_proxy`, `pearls_P6_proxy`
- `E`: `pearls_E1`, `pearls_E2`, `pearls_E3`, `pearls_E4`, `pearls_E5`, `pearls_E6`, `pearls_E7_proxy`
- `A`: `pearls_A1_proxy`, `pearls_A2`, `pearls_A3_proxy`
- `R`: `pearls_R1`, `pearls_R2`, `pearls_R3`, `pearls_R5`, `pearls_R6`, `pearls_R8`, `pearls_R9`, `pearls_R10`, `pearls_R11`, `pearls_R12`, `pearls_R13_proxy`
- `L`: `pearls_L1`, `pearls_L2_proxy`, `pearls_L3`
- `S`: `pearls_S1`, `pearls_S2`, `pearls_S3`, `pearls_S4`, `pearls_S5`, `pearls_S6`, `pearls_S7_proxy`, `pearls_S11`

### Colunas de rastreabilidade preservadas para modelagem

O loader da modelagem preserva:

- `id_instituicao`
- `codigo_origem`
- `id_data`
- `nome_instituicao`
- `nome_instituicao_historico`
- `tipo_instituicao`
- `uf`
- `regiao`
- `cidade`
- `data_base`
- `target`

## 4. Artefatos de auditoria PEARLS

### `pearls_indicator_status.parquet`

Status por indicador:

- `ok`
- `partial`
- `blocked`

### `pearls_indicator_quality.parquet`

Estatísticas numéricas por indicador:

- percentuais de nulos, zeros e negativos
- percentis (`p01`, `p50`, `p99`)
- média e desvio padrão

## Regras de compatibilidade

- Mudanças em nomes de colunas de entrada devem ser refletidas em `src/pearls/config/accounts.py`.
- Mudanças na whitelist de features devem partir de `src/pearls/groups.py`.
- Mudanças em granularidade temporal devem ser avaliadas também em `src/modeling/data/split.py`.
