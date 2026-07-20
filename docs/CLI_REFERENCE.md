# CLI Reference

**Classificação:** referência operacional.

## Escopo

O projeto expõe três entradas de linha de comando oficiais:

1. `uv run tcc-processing`
2. `uv run python main.py`
3. `uv run orchestration`

A camada de modelagem possui CLI pública dedicada em `uv run orchestration`. A API Python permanece disponível para notebooks e cenários experimentais específicos.

## 1. Pipeline estrutural

### Comando

```bash
uv run tcc-processing
```

### Flags

```bash
uv run tcc-processing --base-dir .
uv run tcc-processing --alert-quarters 4
```

### O que faz

- carrega os arquivos em `data/raw/`
- gera `data/intermediary/dataset_modelagem.parquet`
- gera `data/processed/dataset_financial_features.parquet`

### Implementação

- Script registrado em `pyproject.toml`
- Entrypoint real: `src.processing.pipeline:main`

## 2. Pipeline PEARLS

### Comando base

```bash
uv run python main.py
```

### Flags disponíveis

Winsorização explícita:

```bash
uv run python main.py --winsorize
uv run python main.py --no-winsorize
```

Cálculo parcial por grupos:

```bash
uv run python main.py --pearls-groups P E A
uv run python main.py --pearls-groups protection liquidity
```

### O que faz

- lê `data/intermediary/dataset_modelagem.parquet`
- valida colunas mínimas
- normaliza sinal de provisões
- cria colunas derivadas e lags
- calcula grupos PEARLS
- opcionalmente winsoriza colunas selecionadas
- salva dataset final e relatórios de auditoria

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

- roda os modelos `logistic`, `tree`, `random_forest` e `xgboost`
- **não** roda `gam` por padrão
- para incluir `gam`, ele deve ser informado explicitamente em `--models`
- usa `fast_mode=False` (Modo B)
- usa holdout temporal out-of-time com embargo para avaliação final
- não usa validação cruzada walk-forward por padrão
- usa `f1` como métrica de calibração de threshold por padrão

### Split temporal da execução padrão

`uv run orchestration` usa os cortes definidos em `src/modeling/config.py`:

- treino/desenvolvimento até `2020-Q4`
- embargo/purge de `2021-Q1` a `2021-Q4`
- teste out-of-time a partir de `2022-Q1`

Na versão do dataset usada nos experimentos documentados, isso correspondeu a 102.105 observações no treino/desenvolvimento, 3.316 observações excluídas no embargo e 9.393 observações no teste final. Recalcule esses números sempre que os dados forem regenerados. A validação walk-forward de múltiplos folds (`WalkForwardPurgedSplit`) só é usada quando `--fast-mode` é ativado ou quando um validador de CV é passado explicitamente pelo código.

### Exemplos

Rodar todos os modelos padrão, exceto `gam`:

```bash
uv run orchestration
uv run orchestration --models all
```

Rodar somente `gam`:

```bash
uv run orchestration --models gam
uv run orchestration --models gam --gam-fast-profile
```

Rodar todos os modelos padrão e incluir `gam` explicitamente:

```bash
uv run orchestration --models all gam
```

### Flags úteis

Métricas e escopo:

```bash
uv run orchestration --threshold-metrics f1 mcc cost
uv run orchestration --models logistic xgboost
uv run orchestration --n-trials 10
```

Redução global:

```bash
uv run orchestration ^
  --models gam ^
  --reduction-strategy pca ^
  --reduction-grouping global ^
  --reduction-components 8 ^
  --reduction-max-features 12 ^
  --reduction-correlation-threshold 0.90
```

Redução por grupos PEARLS:

```bash
uv run orchestration ^
  --models gam ^
  --reduction-strategy pca ^
  --reduction-grouping pearls_groups ^
  --reduction-groups P E R ^
  --reduction-components P:1,E:2,R:2,default:1 ^
  --reduction-max-features P:2,E:3,R:4,default:2 ^
  --reduction-correlation-threshold 0.90
```

Preset rápido para `gam`:

```bash
uv run orchestration --models gam --gam-fast-profile
```

Esse preset aplica, por padrão:

- redução por grupos `P/E/A/R/L/S`
- filtro por correlação absoluta `0.90`
- limite de variáveis por grupo antes do PCA
- PCA por grupo com poucos componentes
- espaço de hiperparâmetros do `gam` mais estreito

### Observações

- `--reduction-components` aceita valor único, como `8` ou `0.95`, ou mapa por bloco, como `P:1,E:2,default:1`
- `--reduction-max-features` aceita valor único ou mapa por bloco
- `grouping=pearls_groups` usa os grupos canônicos `P/E/A/R/L/S` e preserva `other` para colunas fora desses grupos

## 4. Testes

### Comando recomendado no Windows

```bash
.\.venv\Scripts\python.exe -m pytest -q --basetemp=.pytest-tmp
```

### Comandos úteis

Rodar tudo:

```bash
.\.venv\Scripts\python.exe -m pytest -q --basetemp=.pytest-tmp
```

Rodar apenas modelagem:

```bash
.\.venv\Scripts\python.exe -m pytest tests\modeling -q --basetemp=.pytest-tmp
```

Rodar um teste específico:

```bash
.\.venv\Scripts\python.exe -m pytest tests\modeling\test_orchestration.py -q --basetemp=.pytest-tmp
```
