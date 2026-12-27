# Testing

**Classificação:** referência operacional de testes e qualidade.

## Instalação das dependências de desenvolvimento

No `pyproject.toml`, `pytest`, `pytest-cov`, `pytest-mock`, `black`, `mypy` e `line-profiler` estão declarados em `[project.optional-dependencies] dev`. Em ambiente limpo, instale com:

```bash
uv sync --extra dev
```

## Comando recomendado

```bash
uv run pytest
```

No Windows, quando houver erro de permissão no diretório temporário padrão do `pytest`, use `--basetemp=.pytest-tmp`:

```bash
.\.venv\Scripts\python.exe -m pytest -q --basetemp=.pytest-tmp
```

## Escopo da suíte (24 arquivos de teste)

### `tests/` (pipeline estrutural e PEARLS — 14 arquivos)

- Pipeline estrutural (`src/processing`):
  - `test_processing_pipeline.py`
- Camada PEARLS (`src/pearls`):
  - calculadores por grupo: `test_protection.py`, `test_effective_structure.py`, `test_asset_quality.py`, `test_rates.py`, `test_liquidity.py`, `test_growth.py`
  - utilitários, grupos e pipeline: `test_loader.py`, `test_processor.py`, `test_pearls_groups.py`, `test_pipeline.py`, `test_audit.py`, `test_winsorize.py`
  - estatísticas descritivas: `test_descriptive.py`

### `tests/modeling/` (camada de modelagem — 10 arquivos)

- `test_data_loader.py`: loader e colunas preservadas
- `test_splitter.py`: holdout com embargo e walk-forward purgado
- `test_feature_reduction.py`: PCA global e por grupos PEARLS
- `test_modeling_pipeline.py`: montagem do pipeline com e sem redução
- `test_models.py`: wrappers (`logistic`, `tree`, `random_forest`, `xgboost`, `gam`)
- `test_metrics_threshold.py`: métricas e calibração de limiar
- `test_orchestration.py`: Modos A/B/C, fallback de refit e serialização de `ReductionConfig`
- `test_orchestration_artifacts.py`: geração de JSON v2 e bundles
- `test_orchestration_cli.py`: parser e roteamento da CLI
- `test_comparison.py`: consolidação `runs_to_dataframe`

## Comandos úteis

Rodar toda a suíte:

```bash
.\.venv\Scripts\python.exe -m pytest -q --basetemp=.pytest-tmp
```

Rodar apenas `src/processing`:

```bash
.\.venv\Scripts\python.exe -m pytest tests\test_processing_pipeline.py -q --basetemp=.pytest-tmp
```

Rodar apenas `src/pearls`:

```bash
.\.venv\Scripts\python.exe -m pytest tests --ignore=tests\modeling --ignore=tests\test_processing_pipeline.py -q --basetemp=.pytest-tmp
```

Rodar apenas `src/modeling`:

```bash
.\.venv\Scripts\python.exe -m pytest tests\modeling -q --basetemp=.pytest-tmp
```

## Ferramentas configuradas em `pyproject.toml`

- `pytest` (`minversion = "9.0"`, `addopts = "-ra --strict-markers --strict-config"`, `testpaths = ["tests"]`)
- `pytest-cov` (`source = ["src"]`, `branch = true`, `show_missing = true`, `skip_covered = true`)
- `black` (`line-length = 88`, `target-version = ["py312"]`)
- `mypy` (`python_version = "3.12"`, `warn_return_any = true`, `ignore_missing_imports = true`)
- `pytest-mock` e `line-profiler`

## Convenções úteis

- Use `tmp_path` para artefatos temporários.
- Dados sintéticos e stubs ficam restritos a `tests/`.
- Para modelagem, preserve `data_base` quando o teste passar por split temporal.
- Valide nomes canônicos de features a partir de `src/pearls/groups.py`.
- Warnings de `.pytest_cache` no Windows costumam ser restrição local de permissão e não indicam regressão lógica.
