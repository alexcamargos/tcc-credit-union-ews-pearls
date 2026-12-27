# Validação Estatística: Testes de DeLong e McNemar

Este documento consolida os testes de hipóteses pareados que comparam o **XGBoost** contra o baseline de **Regressão Logística** no conjunto de teste *out-of-time* (`2022-Q1` a `2024-Q4`, `N = 9.393` observações, `255` eventos reais de insolvência), adotando nível de significância `α = 0,05`.

---

## 1. Fontes e reprodutibilidade

* **Notebooks de validação:**
  * [04.01_delong_test_auc-roc.ipynb](../notebook/04_statistical_validation/04.01_delong_test_auc-roc.ipynb) — Teste de DeLong (Sun e Xu, 2014) sobre probabilidades contínuas (`__y_prob__`).
  * [04.02_mcnemar_test_threshold.ipynb](../notebook/04_statistical_validation/04.02_mcnemar_test_threshold.ipynb) — Teste de McNemar sobre predições binarizadas (`__y_pred__`).
* **Entradas consumidas:** `notebook/03_modeling/03.3_pipeline/outputs/{logistic_regression,xgboost}/reproducibility/<metric>/predictions/test_predictions.parquet`.

> **Nota metodológica sobre o Modo B:** No Modo B (`fast_mode = False`), o Optuna otimiza hiperparâmetros separadamente para cada `threshold_metric`. Por isso, o vetor `__y_prob__` (e portanto a AUC-ROC) varia levemente entre pastas (ex.: `cost` tem AUC XGBoost de `0,8373`, enquanto `f1` tem `0,8336`). O notebook `04.01` executou originalmente o teste sobre a pasta `f1`; abaixo reportam-se tanto o resultado original quanto o cálculo exato sobre o cenário campeão (`cost`) e os demais cenários.

---

## 2. Teste de DeLong pareado para AUC-ROC

Avalia a capacidade de ordenação probabilística independente do limiar de corte:

* **Hipótese nula (`H0`):** `AUC(XGBoost) = AUC(Logística)` (diferença não significativa).
* **Hipótese alternativa (`H1`):** `AUC(XGBoost) != AUC(Logística)`.

| Cenário (`threshold_metric`) | AUC-ROC Logística | AUC-ROC XGBoost | Diferença (Δ) | p-valor (DeLong) | Decisão (`α = 0,05`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`cost` (modelo oficial campeão)** | 0,7685 | **0,8373** | **+0,0688** | `6,8769e-07` | Rejeita `H0` |
| `f1` (executado no notebook `04.01`) | 0,7689 | **0,8336** | +0,0646 | `1,8045e-06` | Rejeita `H0` |
| `fbeta` | 0,7685 | **0,8329** | +0,0644 | `2,9139e-06` | Rejeita `H0` |
| `mcc` | 0,7685 | **0,8319** | +0,0634 | `3,8038e-06` | Rejeita `H0` |
| `balanced_accuracy` | 0,7701 | **0,8252** | +0,0551 | `1,1671e-04` | Rejeita `H0` |
| `gmean` | 0,7701 | **0,8252** | +0,0551 | `1,1671e-04` | Rejeita `H0` |
| `recall` | 0,7682 | **0,8192** | +0,0510 | `2,2942e-04` | Rejeita `H0` |

**Conclusão (DeLong):** Em todos os 7 cenários (`p < 0,00023`), rejeita-se `H0`. O ganho discriminatório do XGBoost sobre a Regressão Logística é estatisticamente significativo em toda a bateria experimental.

---

## 3. Teste de McNemar para predições binarizadas

Avalia amostras pareadas após aplicação dos limiares otimizados de cada modelo (`__y_pred__`):

* **Hipótese nula (`H0`):** as taxas marginais de discordância entre os dois classificadores são simétricas (`b = c`, onde `b` = só Logística acertou e `c` = só XGBoost acertou).
* **Hipótese alternativa (`H1`):** `b != c`.

| Cenário (`threshold_metric`) | Ambos corretos | Só Logística corret. (`b`) | Só XGBoost corret. (`c`) | Ambos errados | p-valor (McNemar) | Decisão (`α = 0,05`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `f1` | 8.911 | 160 | 74 | 248 | `2,7504e-08` | Rejeita `H0` |
| `balanced_accuracy` | 7.812 | 885 | 256 | 440 | `3,7578e-77` | Rejeita `H0` |
| `recall` | 255 | 6 | 52 | 9.080 | `3,4463e-09` | Rejeita `H0` |
| `gmean` | 7.812 | 885 | 256 | 440 | `3,7578e-77` | Rejeita `H0` |
| `mcc` | 8.915 | 162 | 76 | 240 | `3,5938e-08` | Rejeita `H0` |
| `fbeta` | 8.841 | 132 | 144 | 276 | `0,5079` | Não rejeita `H0` |
| **`cost` (modelo oficial campeão)** | 8.819 | 154 | 133 | 287 | `0,2378` | Não rejeita `H0` |

### Leitura metodológica do cenário `cost` (`p = 0,2378`)

O resultado não significativo no McNemar para `cost` **não** contradiz a superioridade prudencial do XGBoost:

1. O teste de McNemar trata **Falso Negativo e Falso Positivo com peso simétrico 1:1** (comparando apenas contagem bruta de acertos e erros).
2. No cenário `cost`, o XGBoost troca `+57` falsos positivos por `-36` falsos negativos (`b = 154`, `c = 133`). Em contagem total de erros, a diferença é pequena (`+21` erros brutos em `9.393` observações, `p = 0,2378`).
3. Sob a **função de custo assimétrica regulatória (`10·FN + 1·FP`)**, a redução de `-36` FNs economiza `360` pontos frente ao acréscimo de `57` pontos dos FPs, resultando em **queda líquida de 303 pontos (-14,47%, de 2.094 para 1.791)**.

Em conjunto, os dois testes mostram que o XGBoost oferece **ordenação probabilística significativamente superior** (DeLong `p = 6,88e-07` em `cost`) e **maior eficiência econômica sob assimetria de erro 10:1**, ainda que sem diferença estatisticamente detectável na taxa bruta simétrica de erros quando os limiares são calibrados para custo.

---

## Documentos relacionados

* Model Card do modelo campeão: [MODEL_CARD.md](MODEL_CARD.md)
* Matrizes de confusão e custo 10:1: [apendice_d_matrizes_confusao_custo_erro.md](apendice/apendice_d_matrizes_confusao_custo_erro.md)
* Estabilidade Walk-Forward CV: [apendice_e_validacao_cruzada_walk_forward.md](apendice/apendice_e_validacao_cruzada_walk_forward.md)
