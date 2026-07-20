# Reprodutibilidade

**Classificação:** guia para revisores do artigo e reprodução do experimento.

## Escopo

Este guia descreve a ordem mínima para reconstruir os datasets, gerar os indicadores PEARLS e executar a modelagem documentada no repositório. A fonte operacional de verdade é o código versionado em `src/`, `main.py` e `pyproject.toml`.

## Pré-requisitos

- Python `>= 3.12`
- `uv` instalado
- Arquivos brutos em `data/raw/`

Arquivos esperados:

- `data/raw/b3s_resumo_financeiro.parquet`
- `data/raw/b3s_balanco_patrimonial.parquet`
- `data/raw/b3s_demonstracao_resultado.parquet`
- `data/raw/cooperativas_descontinuadas.csv`

## Roteiro ponta a ponta

1. Sincronize o ambiente:

```bash
uv sync
```

2. Gere os datasets estruturais:

```bash
uv run tcc-processing
```

Saídas esperadas:

- `data/intermediary/dataset_modelagem.parquet`
- `data/processed/dataset_financial_features.parquet`

3. Gere os indicadores PEARLS:

```bash
uv run python main.py
```

Saídas esperadas:

- `data/processed/dataset_pearls.parquet`
- `data/processed/pearls_indicator_status.parquet`
- `data/processed/pearls_indicator_quality.parquet`

4. Execute a orquestração de modelagem padrão:

```bash
uv run orchestration
```

Por padrão, esse comando roda `logistic`, `tree`, `random_forest` e `xgboost`. O `gam` deve ser solicitado explicitamente:

```bash
uv run orchestration --models gam --gam-fast-profile
```

5. Rode a suíte de testes:

```bash
.\.venv\Scripts\python.exe -m pytest -q --basetemp=.pytest-tmp
```

## Split temporal usado na avaliação principal

A execução padrão usa holdout temporal out-of-time com embargo:

- treino/desenvolvimento: `data_base <= 2020-Q4`
- embargo: `2021-Q1` a `2021-Q4`
- teste out-of-time: `data_base >= 2022-Q1`

O embargo evita que a janela de identificação de insolvência contamine o período de teste. A validação walk-forward com múltiplos folds é usada apenas em cenários de CV, como `--fast-mode`.

## Padrão de documentação do código

- Docstrings devem estar em português do Brasil e seguir Google style.
- Use `Args:`, `Returns:` e `Raises:` apenas quando essas seções agregarem informação.
- Não crie seção de retorno para funções que não devolvem valor.
- Comentários em código devem estar em português e existir apenas para explicar uma escolha importante, como anti-vazamento temporal, política de coluna ausente ou fallback de GPU para CPU.

## Como conferir artefatos

- Contratos dos datasets: `docs/DATA_CONTRACTS.md`
- Features PEARLS e limitações de proxy: `docs/PEARLS_PROCESSO_GERACAO_FEATURES.md`
- Modelagem e modos do orquestrador: `docs/EXPERIMENTOS_MODELOS.md`
- Problemas comuns de execução: `docs/TROUBLESHOOTING.md`
