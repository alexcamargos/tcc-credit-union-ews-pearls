# Getting Started

**Classificação:** onboarding operacional.

## Objetivo

Este guia cobre o fluxo mínimo para preparar o ambiente, gerar os datasets principais e chegar até a base PEARLS usada pela modelagem.

## Pré-requisitos

- Python `>= 3.12`
- `uv` instalado
- Arquivos de entrada em `data/raw/`

Arquivos esperados pelo pipeline estrutural:

- `data/raw/b3s_resumo_financeiro.parquet`
- `data/raw/b3s_balanco_patrimonial.parquet`
- `data/raw/b3s_demonstracao_resultado.parquet`
- `data/raw/cooperativas_descontinuadas.csv`

## Setup do ambiente

Sincronize o ambiente virtual do projeto (use `--extra dev` para incluir `pytest`, `black` e `mypy`):

```bash
uv sync --extra dev
```

Se preferir usar o Python já instalado no `.venv`, os exemplos abaixo assumem:

```bash
.\.venv\Scripts\python.exe
```

## Ordem recomendada de execução

### 1. Gerar datasets estruturais

```bash
uv run tcc-processing
```

Saídas geradas:

- `data/intermediary/dataset_modelagem.parquet`
- `data/processed/dataset_financial_features.parquet`

### 2. Gerar indicadores PEARLS

A winsorização temporal (`1%`–`99%` com quantis estimados até `CUTOFF_TRAIN = 2020-Q4`) vem ativada por padrão (`WINSORIZE_ENABLED=True`).

```bash
uv run python main.py
```

Opções comuns:

```bash
uv run python main.py --winsorize
uv run python main.py --no-winsorize
uv run python main.py --pearls-groups P E A
```

Saídas geradas:

- `data/processed/dataset_pearls.parquet`
- `data/processed/pearls_indicator_status.parquet`
- `data/processed/pearls_indicator_quality.parquet`

### 3. Rodar a modelagem padrão

```bash
uv run orchestration
```

Esse comando executa `logistic`, `tree`, `random_forest` e `xgboost` com holdout temporal out-of-time e embargo. Para incluir `gam`, use:

```bash
uv run orchestration --models gam --gam-fast-profile
```

### 4. Validar o estado do projeto

```bash
uv run pytest
```

No Windows, se houver restrição de escrita em `%TEMP%`, use:

```bash
.\.venv\Scripts\python.exe -m pytest -q --basetemp=.pytest-tmp
```

### 5. Visualizar o portal HTML localmente (opcional)

```bash
uv run python -m http.server 8000 --directory site
```

## Próximos passos

- Para entender a arquitetura: [ARQUITETURA.md](ARQUITETURA.md)
- Para consultar flags CLI: [CLI_REFERENCE.md](CLI_REFERENCE.md)
- Para entender os datasets gerados: [DATA_CONTRACTS.md](DATA_CONTRACTS.md)
- Para reproduzir o experimento ponta a ponta: [REPRODUTIBILIDADE.md](REPRODUTIBILIDADE.md)
- Para rodar modelagem via API: [EXPERIMENTOS_MODELOS.md](EXPERIMENTOS_MODELOS.md)
- Para detalhes da suíte de testes: [TESTING.md](TESTING.md)
- Para problemas comuns: [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- Para os apêndices do TCC: [apendice/README.md](apendice/README.md)
