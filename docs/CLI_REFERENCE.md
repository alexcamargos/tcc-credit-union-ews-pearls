# CLI Reference

**Classificação:** referência operacional.

## Escopo

O arquivo `pyproject.toml` registra **quatro** scripts de linha de comando:

1. `uv run tcc-processing` (`src.processing.pipeline:main`)
2. `uv run tcc-pearls` (`main:main`) — executa o pipeline PEARLS com configuração padrão, **sem** parser de flags
3. `uv run orchestration` (`src.modeling.orchestration.cli:main`)
4. `uv run tcc-orchestration` (`src.modeling.orchestration.cli:main`) — alias idêntico a `orchestration`

Para passar flags ao pipeline PEARLS (`--winsorize`, `--no-winsorize`, `--pearls-groups`), execute `uv run python main.py`, pois o `argparse` fica no bloco `if __name__ == "__main__":` de `main.py`.

Também está disponível a CLI utilitária de consolidação:

- `uv run python -m src.modeling.orchestration.comparison <pasta> [--csv <caminho>]`

Os scripts de análise descritiva em `scripts/` (`run_descriptive_analysis.py`, `run_statistical_summary_analysis.py`, `generate_descriptive_notebook.py`, `generate_statistical_summary_notebook.py`) não recebem flags CLI.

## 1. Pipeline estrutural

### Comando

```bash
uv run tcc-processing
```

### Flags

| Flag | Tipo | Padrão | Descrição |
| :--- | :---: | :---: | :--- |
| `--base-dir` | `str` | raiz detectada (`ProcessingPaths().base_dir`) | Diretório base contendo `data/raw/`. |
| `--alert-quarters` | `int` | `4` | Janela de antecedência em trimestres para `target = 1`. |

### Saídas

- `data/intermediary/dataset_modelagem.parquet`
- `data/processed/dataset_financial_features.parquet`

## 2. Pipeline PEARLS

### Comando base

```bash
uv run python main.py
```

### Flags disponíveis

| Flag | Descrição |
| :--- | :--- |
| `--winsorize` | Força winsorização (`1%`–`99%` com quantis estimados até `CUTOFF_TRAIN`). Mutuamente exclusiva com `--no-winsorize`. |
| `--no-winsorize` | Desativa a winsorização na saída. |
| `--pearls-groups GROUP [...]` | Restringe aos grupos informados (letras `P E A R L S` ou aliases: `protection`, `effective_financial_structure`, `effective_structure`, `effective`, `asset_quality`, `rates_of_return_and_costs`, `rates`, `liquidity`, `signs_of_growth`, `growth`). Omitir calcula todos os grupos. |

Quando nenhuma flag de winsorização é passada, vale `config.WINSORIZE_ENABLED` (padrão `True` em `src/pearls/config/settings.py`).

Exemplos:

```bash
uv run python main.py --winsorize
uv run python main.py --no-winsorize
uv run python main.py --pearls-groups P E A
uv run python main.py --pearls-groups protection liquidity
```

### Saídas

- `data/processed/dataset_pearls.parquet`
- `data/processed/pearls_indicator_status.parquet`
- `data/processed/pearls_indicator_quality.parquet`

## 3. Orquestração de modelagem

### Comando base

```bash
uv run orchestration
```

### Comportamento padrão

- roda `logistic`, `tree`, `random_forest` e `xgboost` (`--models all`)
- **não** roda `gam` por padrão (exige opt-in explícito em `--models`)
- usa `fast_mode=False` (Modo B): holdout temporal out-of-time com embargo (`2020-Q4` / embargo `2021` / teste `>= 2022-Q1`)
- calibra limiar com `f1` por padrão na CLI (na API Python `OrchestrationConfig`, o padrão é `mcc`)

### Referência completa de flags (`src/modeling/orchestration/cli.py`)

| Flag | Tipo / Opções | Padrão | Descrição |
| :--- | :---: | :---: | :--- |
| `--dataset` | `Path` | `None` (`DATA_PATH`) | Parquet de entrada. |
| `--models` | `str+` (`all`, `logistic`, `tree`, `random_forest`, `xgboost`, `gam`) | `["all"]` | Modelos a executar (`all` exclui `gam`). |
| `--threshold-metrics` | `str+` (`all`, `balanced_accuracy`, `cost`, `f1`, `fbeta`, `gmean`, `mcc`, `recall`) | `["f1"]` | Métricas de calibração de limiar. |
| `--model-threshold-metrics` | `MODEL:M1,M2 ...` | `None` | Override de métricas por modelo. |
| `--output-root` | `Path` | `notebook/03_modeling/03.2_pearls_orchestration/outputs` | Pasta raiz dos outputs. |
| `--n-trials` | `int` | `50` | Número de trials do Optuna. |
| `--random-state` | `int` | `42` | Semente aleatória. |
| `--fast-mode` | flag | `False` | Ativa Modo A (CV walk-forward no tuning). |
| `--n-val-quarters` | `int` | `2` | Trimestres finais do treino reservados à validação do limiar. |
| `--val-gap-quarters` | `int` | `None` (`4`) | Gap (purge) entre ajuste e validação temporal interna. |
| `--threshold-beta` | `float` | `2.0` | Valor de beta para `fbeta`. |
| `--cost-ratio` | `float` | `10.0` | Razão de custo FN:FP quando `threshold_metric = cost`. |
| `--gam-fast-profile` | flag | `False` | Preset rápido aplicado somente ao `gam` (redução por grupos PEARLS + busca estreita). |
| `--reduction-strategy` | `pca` | `None` | Ativa redução de dimensionalidade no pipeline. |
| `--reduction-grouping` | `global`, `pearls_groups` | `"global"` | Agrupamento da redução. |
| `--reduction-components` | `str` | `None` (`0.95` se strategy definida) | Número/fração de componentes ou mapa `P:1,E:2,default:1`. |
| `--reduction-max-features` | `str` | `None` | Máximo de variáveis antes do PCA (único ou mapa por bloco). |
| `--reduction-correlation-threshold` | `float` | `None` | Corte de correlação absoluta antes do PCA. |
| `--reduction-groups` | `str+` | `None` | Grupos PEARLS incluídos quando `grouping=pearls_groups`. |
| `--cv-scoring` | `f1`, `f2`, `fbeta`, `pr_auc`, `mcc`, `gmean`, `balanced_accuracy`, `roc_auc` | `"f1"` | Métrica de CV usada no `--fast-mode`. |
| `--score-aggregation` | `mean`, `median` | `"mean"` | Agregação dos folds no `--fast-mode`. |
| `--save-study-pickle` | flag | `False` | Grava `study.pkl` em cada pasta de modelo. |
| `--save-reproducibility-artifacts` | flag | `False` | Grava modelos ajustados, splits, predições e `manifest.json` com hashes SHA-256. |
| `--comparison-csv` | `Path` | `None` | Exporta tabela consolidada `runs_to_dataframe` em CSV. |
| `--continue-on-error` | flag | `False` | Continua combinações restantes após erro em um cenário. |

### Exemplos

```bash
uv run orchestration --models logistic xgboost --threshold-metrics f1 cost recall --save-reproducibility-artifacts
uv run orchestration --models gam --gam-fast-profile --threshold-metrics cost --n-trials 5
uv run orchestration --models all gam
```

Redução global:

```bash
uv run orchestration \
  --models gam \
  --reduction-strategy pca \
  --reduction-grouping global \
  --reduction-components 8 \
  --reduction-max-features 12 \
  --reduction-correlation-threshold 0.90
```

Redução por grupos PEARLS:

```bash
uv run orchestration \
  --models gam \
  --reduction-strategy pca \
  --reduction-grouping pearls_groups \
  --reduction-groups P E R \
  --reduction-components P:1,E:2,R:2,default:1 \
  --reduction-max-features P:2,E:3,R:4,default:2 \
  --reduction-correlation-threshold 0.90
```

Consolidação de resultados salvos:

```bash
uv run python -m src.modeling.orchestration.comparison notebook/03_modeling/03.3_pipeline/outputs --csv outputs_resumo.csv
```

## 4. Testes

Via `uv`:

```bash
uv run pytest
```

No Windows, quando houver restrição de escrita em `%TEMP%`:

```bash
.\.venv\Scripts\python.exe -m pytest -q --basetemp=.pytest-tmp
```

Apenas modelagem:

```bash
.\.venv\Scripts\python.exe -m pytest tests\modeling -q --basetemp=.pytest-tmp
```

Um arquivo específico:

```bash
.\.venv\Scripts\python.exe -m pytest tests\modeling\test_orchestration.py -q --basetemp=.pytest-tmp
```
