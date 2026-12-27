# Reprodutibilidade

**Classificação:** guia para revisores do artigo e reprodução do experimento.

## Escopo

Este guia descreve a ordem mínima para reconstruir os datasets, gerar os indicadores PEARLS, executar a modelagem com artefatos auditáveis e conferir as análises descritivas e estatísticas. A fonte operacional de verdade é o código versionado em `src/`, `main.py` e `pyproject.toml`.

## Pré-requisitos

- Python `>= 3.12`
- Astral `uv` instalado
- Arquivos brutos em `data/raw/`:
  - `data/raw/b3s_resumo_financeiro.parquet`
  - `data/raw/b3s_balanco_patrimonial.parquet`
  - `data/raw/b3s_demonstracao_resultado.parquet`
  - `data/raw/cooperativas_descontinuadas.csv`

## Roteiro ponta a ponta

1. Sincronize o ambiente (incluindo ferramentas de teste sob o extra `dev`):

```bash
uv sync --extra dev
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

4. Execute a orquestração de modelagem com congelamento de artefatos (`seed = 42`, `n_trials = 50`, `cost_ratio = 10.0`):

```bash
uv run orchestration --models logistic xgboost --threshold-metrics f1 cost recall --save-reproducibility-artifacts
```

A flag `--save-reproducibility-artifacts` grava em `<output_dir>/reproducibility/<metric>/`: modelos ajustados (`model_final.pkl`, `model_for_threshold.pkl`), splits completos (`X`/`y` de `train`, `fit`, `val`, `test`), predições completas de validação/teste e `manifest.json` com versões de pacotes, variáveis de ambiente e hashes SHA-256 de `uv.lock`, `dataset_pearls.parquet` e de cada arquivo salvo.

Para rodar o `gam` (opt-in):

```bash
uv run orchestration --models gam --gam-fast-profile
```

5. Regenere tabelas e figuras descritivas (opcional):

```bash
uv run python scripts/run_descriptive_analysis.py
uv run python scripts/run_statistical_summary_analysis.py
```

6. Execute os testes estatísticos complementares (DeLong e McNemar) nos notebooks de `notebook/04_statistical_validation/`.

7. Rode a suíte de testes:

```bash
uv run pytest
```

No Windows, se houver restrição em `%TEMP%`:

```bash
.\.venv\Scripts\python.exe -m pytest -q --basetemp=.pytest-tmp
```

## Split temporal usado na avaliação principal

A execução padrão usa holdout temporal out-of-time com embargo (Modo B, `fast_mode=False`):

- treino/desenvolvimento: `data_base <= 2020-Q4` (102.105 observações)
- embargo: `2021-Q1` a `2021-Q4` (3.316 observações excluídas)
- teste out-of-time: `data_base >= 2022-Q1` (9.393 observações; 255 insolvências)

O embargo evita que a janela de identificação de insolvência (4 trimestres) contamine o período de teste. A validação walk-forward com múltiplos folds (`WalkForwardPurgedSplit`) é usada apenas em cenários de CV, como `--fast-mode`.

## Padrão de documentação do código

- Docstrings devem estar em português do Brasil e seguir Google style.
- Use `Args:`, `Returns:` e `Raises:` apenas quando aplicáveis.
- Não crie seção de retorno vazia para funções que não devolvem valor.
- Comentários em código devem estar em português e explicar apenas escolhas relevantes, como anti-vazamento temporal, política de coluna ausente ou fallback de GPU para CPU.

## Como conferir artefatos

- Contratos dos datasets e bundles: [DATA_CONTRACTS.md](DATA_CONTRACTS.md)
- Referência CLI completa: [CLI_REFERENCE.md](CLI_REFERENCE.md)
- Features PEARLS e limitações de proxy: [PEARLS_PROCESSO_GERACAO_FEATURES.md](PEARLS_PROCESSO_GERACAO_FEATURES.md)
- Modelagem e modos do orquestrador: [EXPERIMENTOS_MODELOS.md](EXPERIMENTOS_MODELOS.md)
- Suíte de testes e qualidade: [TESTING.md](TESTING.md)
- Problemas comuns de execução: [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- Apêndices do TCC (A–G): [apendice/README.md](apendice/README.md)
