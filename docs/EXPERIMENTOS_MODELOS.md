# Experimentos de Modelos

**Classificação:** guia operacional de modelagem.

## Escopo

Este documento cobre:

- uso da CLI oficial de orquestração
- uso da API Python de modelagem
- redução de dimensionalidade no pipeline

Em geral, a CLI deve ser preferida para execuções operacionais reproduzíveis. A API Python continua útil para integração fina, notebooks e cenários experimentais específicos.

## CLI oficial

### Comando base

```bash
uv run orchestration
```

### Comportamento padrão

- roda `logistic`, `tree`, `random_forest` e `xgboost`
- não roda `gam` automaticamente
- `gam` só roda se for passado explicitamente em `--models`
- usa `fast_mode=False`, isto é, Modo B do orquestrador
- usa holdout out-of-time com embargo para avaliação final, não validação cruzada walk-forward
- calibra hiperparâmetros e limiar em validação temporal interna ao bloco de treino
- usa `f1` como métrica de threshold por padrão, salvo override em `--threshold-metrics`

### Particionamento temporal padrão

Nos experimentos finais da CLI padrão, o projeto usa um holdout temporal out-of-time com purge:

- treino/desenvolvimento: observações com `data_base <= 2020-Q4`
- embargo/purge: observações de `2021-Q1` a `2021-Q4`, excluídas de treino e teste
- teste out-of-time: observações com `data_base >= 2022-Q1`

Com o `dataset_pearls.parquet` atual, essa divisão gera 102.105 observações de treino/desenvolvimento, 3.316 observações no embargo e 9.393 observações no teste final. O `WalkForwardPurgedSplit` existe para validação cruzada temporal em cenários específicos, especialmente no `fast_mode`; ele não descreve a avaliação final da execução padrão.

### Exemplos rápidos

Rodar todos os modelos padrão:

```bash
uv run orchestration
uv run orchestration --models all
```

Rodar apenas `gam`:

```bash
uv run orchestration --models gam
```

Rodar `gam` com preset rápido:

```bash
uv run orchestration --models gam --threshold-metrics cost --n-trials 5 --gam-fast-profile
```

Rodar modelos padrão e incluir `gam` explicitamente:

```bash
uv run orchestration --models all gam
```

### Redução de dimensionalidade via CLI

Redução global:

```bash
uv run orchestration \
  --models logistic xgboost \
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

Preset rápido do `gam`:

```bash
uv run orchestration --models gam --gam-fast-profile
```

Esse preset aplica:

- redução por grupos `P/E/A/R/L/S`
- filtro por correlação absoluta `0.90`
- limite de variáveis por grupo antes do PCA
- PCA por grupo com poucos componentes
- espaço de hiperparâmetros do `GAM` mais estreito

## API Python

Este documento cobre o uso da API Python de modelagem para:

- carregar `dataset_pearls.parquet`
- selecionar indicadores PEARLS
- executar tuning e calibração de threshold
- salvar artefatos JSON de experimento

## Modelos disponíveis no orquestrador

Chaves registradas em `src/modeling/orchestration/registry.py`:

- `logistic`
- `tree`
- `random_forest`
- `xgboost`
- `gam`

## Fluxo mínimo via API

```python
from pathlib import Path

from src.modeling.config import TARGET_COL
from src.modeling.data.loader import BaseDataLoader
from src.modeling.orchestration import OrchestrationConfig, run_scenario

df = BaseDataLoader().load_data(only_pearls=True)

X = df.drop(columns=[TARGET_COL])
y = df[TARGET_COL]

config = OrchestrationConfig(
    scenario_id="baseline_logistic",
    model_name="logistic",
    n_trials=20,
    threshold_metric="mcc",
    output_dir=Path("notebook/03_modeling/03.2_pearls_orchestration/outputs/logistic_regression"),
)

result = run_scenario(config, X, y)
print(result["scenario_id"])  # ex.: "baseline_logistic_mcc"
print(result["test_metrics"])
```

*Observação sobre defaults e sufixos:* na **CLI**, `--threshold-metrics` usa `["f1"]` por padrão; na **API Python** (`OrchestrationConfig`), `threshold_metric` usa **`"mcc"`** por padrão (`n_trials=50`, `random_state=42`, `n_val_quarters=2`, `val_gap_quarters=4`, `threshold_beta=2.0`, `cost_ratio=10.0`, `cv_scoring="f1"`, `score_aggregation="mean"`, `save_study_pickle=False`, `save_reproducibility_artifacts=False`). O campo `result["scenario_id"]` recebe automaticamente o sufixo `_{threshold_metric}` (e `_c` no Modo C). Além disso, `gam_fast_profile=True` na API Python apenas estreita o espaço de hiperparâmetros do `GAM`; a injeção automática de `DEFAULT_GAM_FAST_REDUCTION` ocorre somente via CLI (`src/modeling/orchestration/cli.py`).

Exemplo com redução por grupos PEARLS:

```python
from pathlib import Path

from src.modeling.config import TARGET_COL
from src.modeling.data.loader import BaseDataLoader
from src.modeling.features.reduction import ReductionConfig
from src.modeling.orchestration import OrchestrationConfig, run_scenario

df = BaseDataLoader().load_data(only_pearls=True)

X = df.drop(columns=[TARGET_COL])
y = df[TARGET_COL]

config = OrchestrationConfig(
    scenario_id="gam_grouped_pca",
    model_name="gam",
    n_trials=5,
    threshold_metric="cost",
    gam_fast_profile=True,
    reduction_config=ReductionConfig(
        enabled=True,
        strategy="pca",
        grouping="pearls_groups",
        n_components={"P": 1, "E": 2, "R": 2, "default": 1},
        max_features_to_keep={"P": 2, "E": 3, "R": 4, "default": 2},
        correlation_threshold=0.90,
        groups=("P", "E", "R"),
    ),
    output_dir=Path("notebook/03_modeling/03.2_pearls_orchestration/outputs/gam"),
)

result = run_scenario(config, X, y)
print(result["best_params"])
```

## Importante sobre `X`

Não remova `data_base` antes de chamar `run_scenario`. O orquestrador precisa dessa coluna para:

- holdout temporal out-of-time com purge
- separação treino/validação temporal para calibração de threshold

O descarte de `data_base` e colunas de rastreabilidade ocorre dentro do pipeline de modelagem, via `CleanFeaturesTransformer`.

## Modos do orquestrador

### Modo B

Padrão e usado por `uv run orchestration` quando `--fast-mode` não é informado:

- `fast_mode=False`
- `use_full_train_in_optuna=False`

Cada trial ajusta em `X_fit` e pontua na validação temporal `X_val`. Depois, o modelo final é reajustado no bloco de treino/desenvolvimento completo (`X_train`) e avaliado no teste out-of-time (`X_test`). O conjunto de teste não entra no tuning nem na calibração de threshold.

### Modo A

Fast mode:

- `fast_mode=True`

Usa CV com `WalkForwardPurgedSplit` ou um validador sobrescrito em `cv_override` durante o tuning. O threshold é calibrado apenas depois do melhor trial. Este é o modo em que a validação walk-forward de múltiplos folds aparece na orquestração; não é o modo padrão da CLI.

### Modo C

Experimental:

- `fast_mode=False`
- `use_full_train_in_optuna=True`

Mais custoso e explicitamente não recomendado como avaliação principal.

## Métricas relevantes

### Para calibração de threshold

Valores válidos em `threshold_metric`:

- `f1`
- `fbeta`
- `recall`
- `mcc`
- `gmean`
- `balanced_accuracy`
- `cost`

### Para o `fast_mode`

Valores válidos em `cv_scoring`:

- `f1`
- `f2`
- `fbeta`
- `pr_auc`
- `mcc`
- `gmean`
- `balanced_accuracy`
- `roc_auc`

## Artefatos de saída

Quando `output_dir` é informado, o orquestrador salva:

- `result_{threshold_metric}.json` (`RESULT_SCHEMA_VERSION = "2"`)
- opcionalmente `study.pkl` se `save_study_pickle=True`
- opcionalmente o bundle em `reproducibility/{threshold_metric}/` se `save_reproducibility_artifacts=True` (`models/model_final.pkl`, `models/model_for_threshold.pkl`, `data/{X,y}_{train,fit,val,test}.parquet`, `predictions/{validation,test}_predictions.parquet` e `manifest.json` com hashes SHA-256)

Os resultados oficiais congelados usados nos Apêndices D–G encontram-se em `notebook/03_modeling/03.3_pipeline/outputs/` (e os testes estatísticos de DeLong e McNemar em `notebook/04_statistical_validation/`).

Campos do `result_{threshold_metric}.json`:

- `result_schema_version`, `generated_at_utc`
- `scenario_id`, `model_name`, `orchestration_mode`, `fast_mode`, `use_full_train_in_optuna`
- `best_params`, `study_best_value`, `selected_trial_number`, `selected_trial_value`, `study_best_value_note`
- `threshold_metric`, `threshold`, `validation_score_at_calibration`, `test_metrics`
- `n_trials`, `random_state`, `gam_fast_profile`, `reduction_config`
- `splits` (`n_train`, `n_test`, `n_fit`, `n_val`)
- `reproducibility_artifacts`

## Comparação de resultados

O pacote expõe `runs_to_dataframe` (e a CLI `uv run python -m src.modeling.orchestration.comparison <pasta> [--csv <caminho>]`, ou `--comparison-csv` direto em `uv run orchestration`) para consolidar diretórios de resultados em tabela.

Exemplo:

```python
from pathlib import Path
from src.modeling.orchestration import runs_to_dataframe

df_runs = runs_to_dataframe(
    Path("notebook/03_modeling/03.2_pearls_orchestration/outputs")
)
print(df_runs.head())
```

## Boas práticas

- Use `only_pearls=True` para evitar vazar colunas irrelevantes da base expandida.
- Compare modelos sob o mesmo `threshold_metric`.
- Preserve o holdout temporal; não reotimize threshold no teste.
- Trate `result_{metric}.json` como artefato de experimento reproduzível.
- Para `gam`, prefira `--gam-fast-profile` ou redução explícita por grupos PEARLS.
