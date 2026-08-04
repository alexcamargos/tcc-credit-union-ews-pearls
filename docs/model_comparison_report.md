# Relatório de Comparação de Modelos

**Classificação:** artefato analítico histórico.  
**Uso recomendado:** apoio à leitura dos experimentos, não fonte única para resultados finais do artigo.

## Como reproduzir a comparação

A comparação reproduzível deve partir dos artefatos gerados pela CLI oficial:

```bash
uv run orchestration
```

Para incluir `gam`, execute-o explicitamente:

```bash
uv run orchestration --models gam --gam-fast-profile
```

Cada cenário pode gravar `result_{threshold_metric}.json` quando `output_dir` é informado. Para consolidar execuções em tabela, use `runs_to_dataframe`:

```python
from pathlib import Path

from src.modeling.orchestration import runs_to_dataframe

df_runs = runs_to_dataframe(
    Path("notebook/03_modeling/03.2_pearls_orchestration/outputs")
)
print(df_runs)
```

## Critérios de leitura

- A avaliação principal usa holdout temporal out-of-time com embargo.
- O limiar de classificação deve ser calibrado em validação temporal, nunca no teste final.
- Métricas como F1, MCC, recall e custo dependem do limiar; AUC-ROC e average precision avaliam ordenação probabilística.
- Números de observações e métricas podem mudar se os dados brutos forem regenerados.

## Modelos atualmente suportados

Chaves canônicas do orquestrador:

- `logistic`
- `tree`
- `random_forest`
- `xgboost`
- `gam`

O `gam` não roda por padrão por custo computacional. Não há modelo `gan` registrado na implementação atual.

## Regras para tabelas do artigo

Ao montar a tabela final, reporte pelo menos:

- identificador do cenário (`scenario_id`)
- modelo (`model_name`)
- modo de orquestração (`orchestration_mode`)
- métrica usada para calibrar o limiar (`threshold_metric`)
- limiar calibrado
- ROC-AUC
- average precision
- F1
- recall
- precision
- MCC
- custo, quando `threshold_metric="cost"`

## Regras para SHAP

Qualquer ranking SHAP deve usar somente colunas presentes em `src/pearls/groups.py` (`PEARLS_FEATURES`). Não use nomes agregados como `pearls_E` ou `pearls_S` como se fossem features; eles representam grupos conceituais, não colunas do dataset final.

Para relatório acadêmico, apresente:

- ranking global por média de `|SHAP|`
- direção média do efeito quando aplicável
- agrupamento por letras PEARLS apenas como agregação posterior
- amostra temporal usada para explicar o modelo

## Estado deste relatório

Este arquivo substitui versões anteriores que misturavam resultados de notebooks, métricas de execuções distintas e itens pendentes. Para citação no artigo, regenere os artefatos com a CLI e congele os JSON usados na tabela final.
