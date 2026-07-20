# Arquitetura

**Classificação:** visão técnica do sistema.

## Visão geral

O projeto está organizado em três camadas principais:

1. `src/processing`: constrói os datasets estruturais a partir das bases brutas.
2. `src/pearls`: gera os indicadores PEARLS, aplica pós-processamento e produz artefatos de auditoria.
3. `src/modeling`: consome `dataset_pearls.parquet` para splits temporais, pipelines de ML, tuning e avaliação.

## Fluxo ponta a ponta

```text
data/raw/
  -> src/processing
  -> data/intermediary/dataset_modelagem.parquet
  -> data/processed/dataset_financial_features.parquet
  -> main.py + src/pearls
  -> data/processed/dataset_pearls.parquet
  -> src/modeling
  -> métricas, artefatos JSON e análises
```

## Módulos principais

### `src/processing`

Responsabilidade:

- carregar os insumos financeiros estruturais
- unificar resumo, balanço patrimonial e DRE
- construir `target`
- gerar o dataset estrutural e um dataset de atributos financeiros auxiliares

Entrypoint:

- `uv run tcc-processing`

Arquivos centrais:

- `src/processing/pipeline.py`
- `src/processing/build_final_dataset.py`
- `src/processing/feature_engineering.py`
- `src/processing/config.py`

### `src/pearls`

Responsabilidade:

- validar pré-requisitos do dataset de modelagem
- normalizar convenções contábeis
- criar colunas derivadas e lags
- calcular os grupos `P`, `E`, `A`, `R`, `L`, `S`
- winsorizar colunas selecionadas sem vazamento temporal
- gerar relatórios de cobertura e qualidade por indicador

Entrypoint:

- `uv run python main.py`

Arquivos centrais:

- `main.py`
- `src/pearls/pipeline.py`
- `src/pearls/groups.py`
- `src/pearls/config/settings.py`
- `src/pearls/features/*.py`
- `src/pearls/utils/winsorize.py`
- `src/pearls/utils/audit.py`

### `src/modeling`

Responsabilidade:

- carregar `dataset_pearls.parquet`
- aplicar holdout temporal out-of-time com purge para avaliação final
- limpar atributos, imputar, escalar e opcionalmente reduzir dimensionalidade
- treinar modelos
- calibrar threshold em validação temporal interna ao bloco de treino
- avaliar no holdout temporal

Arquivos centrais:

- `src/modeling/data/loader.py`
- `src/modeling/data/split.py`
- `src/modeling/pipeline/builder.py`
- `src/modeling/models/*.py`
- `src/modeling/orchestration/*.py`
- `src/modeling/evaluation/metrics.py`

## Decisões estruturais importantes

- O pipeline estrutural e o pipeline PEARLS são separados de propósito.
- `dataset_pearls.parquet` preserva colunas de rastreabilidade e data; o descarte delas acontece na fronteira do pipeline de modelagem.
- A lista canônica de indicadores PEARLS é centralizada em `src/pearls/groups.py` e reutilizada na modelagem por import.
- O holdout principal usa gap temporal explícito alinhado à janela de identificação de insolvência: treino/desenvolvimento até `2020-Q4`, embargo em `2021-Q1`-`2021-Q4` e teste out-of-time a partir de `2022-Q1`.
- A execução padrão da CLI (`uv run orchestration`) usa esse holdout no Modo B (`fast_mode=False`); a validação walk-forward de múltiplos folds fica restrita aos cenários de CV, como o `fast_mode`.

## Documentos relacionados

- Uso inicial: [GETTING_STARTED.md](GETTING_STARTED.md)
- Reprodutibilidade: [REPRODUTIBILIDADE.md](REPRODUTIBILIDADE.md)
- Contratos de dados: [DATA_CONTRACTS.md](DATA_CONTRACTS.md)
- Decisões de design: [DECISOES_DE_DESIGN.md](DECISOES_DE_DESIGN.md)
