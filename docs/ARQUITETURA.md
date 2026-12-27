# Arquitetura

**Classificação:** visão técnica do sistema.

## Visão geral

O projeto está organizado em três camadas principais em `src/`:

1. `src/processing`: constrói os datasets estruturais a partir das bases brutas.
2. `src/pearls`: gera os indicadores PEARLS, aplica pós-processamento, produz artefatos de auditoria e consolida estatísticas descritivas.
3. `src/modeling`: consome `dataset_pearls.parquet` para splits temporais, pipelines de ML, tuning e avaliação.

## Fluxo ponta a ponta

```text
data/raw/
  -> src/processing (uv run tcc-processing)
     ├── data/intermediary/dataset_modelagem.parquet
     └── data/processed/dataset_financial_features.parquet   (ramo auxiliar não-PEARLS)

data/intermediary/dataset_modelagem.parquet
  -> main.py + src/pearls (uv run python main.py)
     ├── data/processed/dataset_pearls.parquet
     ├── data/processed/pearls_indicator_status.parquet
     └── data/processed/pearls_indicator_quality.parquet

data/processed/dataset_pearls.parquet
  -> src/modeling (uv run orchestration)
     ├── result_{threshold_metric}.json
     └── reproducibility/{threshold_metric}/   (opt-in: --save-reproducibility-artifacts)
```

## Módulos principais

### `src/processing`

Responsabilidade:

- carregar os insumos financeiros estruturais
- unificar resumo, balanço patrimonial e DRE
- construir `target` (janela de 4 trimestres / 368 dias)
- gerar o dataset estrutural e o dataset auxiliar de atributos financeiros

Entrypoint:

- `uv run tcc-processing`

Arquivos centrais:

- `src/processing/pipeline.py`
- `src/processing/build_final_dataset.py`
- `src/processing/feature_engineering.py`
- `src/processing/io.py`
- `src/processing/config.py`

### `src/pearls`

Responsabilidade:

- validar pré-requisitos do dataset de modelagem
- normalizar convenções contábeis
- criar colunas derivadas e lags `_lag1`
- calcular os 36 indicadores canônicos dos grupos `P`, `E`, `A`, `R`, `L`, `S`
- winsorizar colunas selecionadas sem vazamento temporal
- gerar relatórios de cobertura e qualidade por indicador
- gerar tabelas acadêmicas de evolução institucional e estatísticas descritivas

Entrypoints:

- `uv run python main.py` (CLI completa com flags)
- `uv run tcc-pearls` (executa `main:main` com os valores padrão, sem parser de flags)

Arquivos centrais:

- `main.py`
- `src/pearls/pipeline.py`
- `src/pearls/groups.py`
- `src/pearls/descriptive.py`
- `src/pearls/config/settings.py`
- `src/pearls/config/accounts.py`
- `src/pearls/data/loader.py`
- `src/pearls/data/processor.py`
- `src/pearls/data/schemas.py`
- `src/pearls/features/*.py`
- `src/pearls/utils/winsorize.py`
- `src/pearls/utils/audit.py`

### `src/modeling`

Responsabilidade:

- carregar `dataset_pearls.parquet`
- aplicar holdout temporal out-of-time com purge para avaliação final
- limpar atributos, imputar, escalar e opcionalmente reduzir dimensionalidade
- treinar modelos (`logistic`, `tree`, `random_forest`, `xgboost` e `gam` opt-in)
- calibrar threshold em validação temporal interna ao bloco de treino
- avaliar no holdout temporal e salvar artefatos reproduzíveis

Entrypoints:

- `uv run orchestration`
- `uv run tcc-orchestration` (alias equivalente)

Arquivos centrais:

- `src/modeling/config.py`
- `src/modeling/data/loader.py`
- `src/modeling/data/split.py`
- `src/modeling/features/reduction.py`
- `src/modeling/pipeline/builder.py`
- `src/modeling/models/*.py`
- `src/modeling/optimization/tuner.py`
- `src/modeling/orchestration/*.py` (inclui `reproducibility.py`, `comparison.py`, `cli.py`, `runner.py`)
- `src/modeling/evaluation/metric_names.py`
- `src/modeling/evaluation/metrics.py`
- `src/modeling/evaluation/visualizer.py`

## Demais camadas do repositório

- `scripts/`: automação da geração e execução dos notebooks descritivos (`generate_descriptive_notebook.py`, `run_descriptive_analysis.py`, `generate_statistical_summary_notebook.py`, `run_statistical_summary_analysis.py`) e utilitários em `scripts/scratch/`.
- `notebook/`: notebooks organizados em `01_eda/` (baseline e análises PEARLS `01.2.1`–`01.2.3`), `02_processing/` (referência legada), `03_modeling/` (incluindo `03.3_pipeline/`) e `04_statistical_validation/` (testes DeLong e McNemar).
- `docs/`: documentação operacional, metodológica, apêndices A–G (`docs/apendice/`), figuras e tabelas exportadas (`docs/figuras/`, `docs/tabelas/`).
- `site/`: portal HTML/CSS/JS estático com diagramas SVG nativos, publicado automaticamente no GitHub Pages via `.github/workflows/pages.yml`.

## Decisões estruturais importantes

- O pipeline estrutural e o pipeline PEARLS são separados de propósito.
- `dataset_pearls.parquet` preserva colunas de rastreabilidade e data; o descarte delas acontece na fronteira do pipeline de modelagem (`CleanFeaturesTransformer`).
- A lista canônica de indicadores PEARLS é centralizada em `src/pearls/groups.py` e reutilizada na modelagem por import.
- O holdout principal usa gap temporal explícito alinhado à janela de identificação de insolvência: treino/desenvolvimento até `2020-Q4`, embargo em `2021-Q1`-`2021-Q4` e teste out-of-time a partir de `2022-Q1`.
- A execução padrão da CLI (`uv run orchestration`) usa esse holdout no Modo B (`fast_mode=False`); a validação walk-forward de múltiplos folds fica restrita aos cenários de CV, como o `--fast-mode`.

## Documentos relacionados

- Índice geral da documentação: [README.md](README.md)
- Uso inicial: [GETTING_STARTED.md](GETTING_STARTED.md)
- Referência CLI: [CLI_REFERENCE.md](CLI_REFERENCE.md)
- Experimentos de modelos: [EXPERIMENTOS_MODELOS.md](EXPERIMENTOS_MODELOS.md)
- Model Card do modelo campeão: [MODEL_CARD.md](MODEL_CARD.md)
- Validação estatística (DeLong e McNemar): [VALIDACAO_ESTATISTICA.md](VALIDACAO_ESTATISTICA.md)
- Reprodutibilidade: [REPRODUTIBILIDADE.md](REPRODUTIBILIDADE.md)
- Contratos de dados: [DATA_CONTRACTS.md](DATA_CONTRACTS.md)
- Testes: [TESTING.md](TESTING.md)
- Diagnóstico de problemas: [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- Decisões de design: [DECISOES_DE_DESIGN.md](DECISOES_DE_DESIGN.md)
- Apêndices do TCC: [apendice/README.md](apendice/README.md)
