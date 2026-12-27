# Data Contracts

**Classificação:** contrato de dados operacional.

## Princípios

- Os caminhos abaixo fazem parte do fluxo oficial do projeto.
- Os datasets respeitam a granularidade instituição × trimestre (`id_instituicao`, `data_base`).
- `dataset_pearls.parquet` estende `dataset_modelagem.parquet`; `dataset_financial_features.parquet` é uma ramificação paralela auxiliar.
- O painel histórico cobre `2000-Q1` a `2024-Q4` para cooperativas de crédito singulares (`TCB = B3S`), totalizando **114.814 observações** na extração de referência. O recorte termina em 2024 devido à entrada em vigor da Resolução CMN nº 4.966/2021 (alinhamento ao IFRS 9 em 1º de janeiro de 2025).

## 1. `dataset_modelagem.parquet`

**Caminho:** `data/intermediary/dataset_modelagem.parquet`  
**Origem:** `uv run tcc-processing` (`src/processing/pipeline.py`)

### Fontes upstream (`data/raw/`)

- `b3s_resumo_financeiro.parquet`
- `b3s_balanco_patrimonial.parquet`
- `b3s_demonstracao_resultado.parquet`
- `cooperativas_descontinuadas.csv` (`codigo_origem`, `ultima_data_base`)

### Regras de consolidação, alvo e imputação (`src/processing/build_final_dataset.py`)

- Merge `resumo <- bp <- dre` por `("codigo_origem", "data_base")`, preservando valores não nulos da esquerda (`merge_prefer_left`).
- Remoção padrão da coluna `nome_conglomerado`.
- Variável alvo (`target`): janela antecipada `alert_window_days = alert_quarters * 92` (padrão `4 * 92 = 368` dias). Recebe `1` quando `0 <= (ultima_data_base - data_base) <= alert_window_days`, e `0` caso contrário.
- Imputação seletiva de zeros (`impute_financial_zeros`): apenas **3 colunas de zero estrutural** (`conta_de_pagamento_pre_paga`, `juros_sobre_capital`, `depositos_outros`) recebem `0.0` (quando o bloco sistêmico não está todo nulo). Outras **67 rubricas** (`COLUNAS_MANTER_NA`) preservam `NaN`.

### Colunas-chave esperadas

- Identificação e tempo: `codigo_origem`, `id_instituicao`, `id_data`, `data_base`
- Rastreabilidade: `nome_instituicao`, `uf`, `regiao`, `cidade`, `tcb`
- Financeiras centrais: `ativo_total`, `operacoes_de_credito`, `provisao_operacoes_de_credito`, `depositos`, `depositos_interfinanceiros`, `passivo_circulante_exigivel_longo_prazo`, `patrimonio_liquido`
- Alvo: `target`

## 2. `dataset_financial_features.parquet`

**Caminho:** `data/processed/dataset_financial_features.parquet`  
**Origem:** `uv run tcc-processing` (`src/processing/feature_engineering.py`)

Base auxiliar não-PEARLS com **40 colunas**:

- 15 colunas de identificação (`BASIC_COLUMNS`)
- 3 métricas base (`roe`, `roa`, `lucro_liquido`)
- 17 indicadores derivados definidos em `FEATURE_SPECS`
- 4 colunas em log (`log1p(max(x, 0))`): `ativo_total_log`, `patrimonio_liquido_log`, `carteira_credito_log`, `provisao_operacoes_de_credito_log`
- `target` (infinitos substituídos por `NaN`)

## 3. `dataset_pearls.parquet`

**Caminho:** `data/processed/dataset_pearls.parquet`  
**Origem:** `uv run python main.py`

### Estrutura gerada pelo código vigente

- Colunas originais herdadas de `dataset_modelagem.parquet`
- Colunas derivadas: `operacoes_de_credito_liquidas_provisao`, `depositos_membros`, `ativos_nao_geradores`, `relacoes_interfinanceiras_passivo` e `relacoes_interdependencias_passivo` (`NaN` quando ausentes)
- 9 colunas defasadas (`_lag1`): `ativo_total`, `aplicacoes_interfinanceiras_liquidez`, `tvm_derivativos`, `operacoes_de_credito`, `provisao_operacoes_de_credito`, `operacoes_de_credito_liquidas_provisao`, `depositos_membros`, `obrigacoes_emprestimos_repasses`, `patrimonio_liquido`
- **36 features PEARLS canônicas** (`src/pearls/groups.py`):
  - `P` (4): `pearls_P1`, `pearls_P2`, `pearls_P4_proxy`, `pearls_P6_proxy`
  - `E` (7): `pearls_E1`, `pearls_E2`, `pearls_E3`, `pearls_E4`, `pearls_E5`, `pearls_E6`, `pearls_E7_proxy`
  - `A` (3): `pearls_A1_proxy`, `pearls_A2`, `pearls_A3_proxy`
  - `R` (11): `pearls_R1`, `pearls_R2`, `pearls_R3`, `pearls_R5`, `pearls_R6`, `pearls_R8`, `pearls_R9`, `pearls_R10`, `pearls_R11`, `pearls_R12`, `pearls_R13_proxy`
  - `L` (3): `pearls_L1`, `pearls_L2_proxy`, `pearls_L3`
  - `S` (8): `pearls_S1`, `pearls_S2`, `pearls_S3`, `pearls_S4`, `pearls_S5`, `pearls_S6`, `pearls_S7_proxy`, `pearls_S11`

*Observação:* o arquivo `src/pearls/data/schemas.py` mantém `PearlsBaseSchema` (Pandera) com a chave legada `cnpj_agrupado`, mas não é invocado por `main.py`; a validação ativa ocorre em `validar_pre_requisitos()` sobre `("id_instituicao", "data_base")`. Na regeneração mais antiga presente em disco, `pearls_E8_proxy` e `pearls_S8_proxy` ainda podem aparecer até que `uv run python main.py` seja executado novamente.

### Colunas de rastreabilidade preservadas para modelagem

O `BaseDataLoader` (`src/modeling/data/loader.py`) preserva:

- `id_instituicao`, `codigo_origem`, `id_data`
- `nome_instituicao`, `nome_instituicao_historico`, `tipo_instituicao`
- `uf`, `regiao`, `cidade`
- `data_base`, `target`

## 4. Artefatos de auditoria PEARLS (`src/pearls/utils/audit.py`)

### `data/processed/pearls_indicator_status.parquet` (8 colunas)

`indicator`, `group`, `is_proxy`, `status` (`ok` / `partial` / `blocked`), `n_rows`, `n_non_null`, `n_null`, `null_pct`.

### `data/processed/pearls_indicator_quality.parquet` (16 colunas)

Todas as 8 colunas de `status` mais: `n_finite`, `pct_negative`, `pct_zero`, `p01`, `p50`, `p99`, `mean`, `std`.

## 5. Artefatos de modelagem e reprodutibilidade

### `result_{threshold_metric}.json` (`RESULT_SCHEMA_VERSION = "2"`)

Gravado em `output_dir` pelo orquestrador com: `result_schema_version`, `generated_at_utc`, `scenario_id`, `orchestration_mode` (`A`/`B`/`C`), `use_full_train_in_optuna`, `model_name`, `fast_mode`, `best_params`, `study_best_value`, `selected_trial_number`, `selected_trial_value`, `study_best_value_note`, `threshold_metric`, `threshold`, `validation_score_at_calibration`, `test_metrics`, `n_trials`, `random_state`, `gam_fast_profile`, `reduction_config`, `splits` (`n_train`, `n_test`, `n_fit`, `n_val`) e `reproducibility_artifacts`.

### Bundle `reproducibility/{threshold_metric}/` (opt-in)

Ativado por `--save-reproducibility-artifacts` (`save_reproducibility_artifacts=True`):

- `models/model_final.pkl`, `models/model_for_threshold.pkl`
- `data/{X,y}_{train,test,fit,val}.parquet`
- `predictions/{validation,test}_predictions.parquet` (colunas de `X` + `__target__`, `__y_prob__`, `__threshold__`, `__y_pred__`)
- `manifest.json` (`ARTIFACT_SCHEMA_VERSION = "1"`): versões de pacotes, variáveis de ambiente, `xgboost_extra_params` e hashes SHA-256 de `uv.lock`, `dataset_pearls.parquet` e de cada arquivo salvo.

## Regras de compatibilidade

- Mudanças em nomes de colunas de entrada devem ser refletidas em `src/pearls/config/accounts.py`.
- Mudanças na whitelist de features devem partir de `src/pearls/groups.py`.
- Mudanças em granularidade temporal devem ser avaliadas também em `src/modeling/data/split.py`.
