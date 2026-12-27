# Apêndice E – Desempenho Detalhado na Validação Cruzada Walk-Forward: Comprovação de Robustez Temporal e Ausência de Overfitting

Este apêndice documenta o desempenho dos modelos de *Machine Learning* ao longo dos *folds* da validação cruzada temporal com janelas expansivas e intervalo de expurgo (*Purged Walk-Forward Cross-Validation*). As métricas por período histórico complementam a avaliação principal em holdout *out-of-time* (2022–2024), verificando estabilidade frente a diferentes regimes macroeconômicos e ausência de sobreajuste (*overfitting*) ou vazamento de dados (*look-ahead bias*).

---

### E.1 Arquitetura da Validação Cruzada Temporal (*Purged Walk-Forward Split*)

Em séries temporais e dados em painel de solvência bancária, a validação cruzada aleatória (*k-fold* tradicional) quebra a dependência cronológica e introduz vazamento de informações futuras no treino.

Para simular a operação de um *Early Warning System* (EWS), adotaram-se **janelas de treino expansivo (*expanding window*)** intercaladas por uma **zona de expurgo/embargo de 4 trimestres** (`gap = 1 ano`). O expurgo impede que instituições cujo evento de insolvência foi rotulado com demonstrativos de até `T + 4` contaminem a avaliação.

> **Nota metodológica sobre a calibração dos limiares oficiais:** Os limiares congelados no teste *out-of-time* (`0,2962` para XGBoost e `0,5924` para Regressão Logística, registrados em `notebook/03_modeling/03.3_pipeline/outputs/*/result_cost.json`) foram calibrados no **Modo B (`fast_mode = False`)**, sobre a janela temporal interna ao bloco de desenvolvimento (`n_fit = 96.929`, `n_val = 1.699`, `val_gap_quarters = 4`). A validação walk-forward em 3 folds (`WalkForwardPurgedSplit`) atua como análise complementar de estabilidade temporal.

A Tabela E.1 sumariza a estrutura dos *folds* temporais e o contexto macroeconômico avaliado.

#### **Tabela E.1 – Estrutura dos Folds de Validação Cruzada e Contexto Histórico**

| Janela / Fold | Bloco de Treino Expansivo | Zona de Expurgo (Purge Gap) | Bloco de Validação Temporal | Regime Macroeconômico e Desafios do Período |
| :---: | :---: | :---: | :---: | :--- |
| **Fold 1** | 2000-Q1 a 2017-Q4<br>(N = 91.348; 79,56%) | 2018-Q1 a 2018-Q4<br>(N = 3.778; 3,29%) | 2019-Q1 a 2019-Q4<br>(N = 3.558; 3,10%; 4,55% insolventes) | **Transição pré-pandemia e estabilidade regulatória:** consolidação prudencial e taxa Selic em mínima histórica. |
| **Fold 2** | 2000-Q1 a 2018-Q4<br>(N = 95.126; 82,85%) | 2019-Q1 a 2019-Q4<br>(N = 3.558; 3,10%) | 2020-Q1 a 2020-Q4<br>(N = 3.421; 2,98%; 3,83% insolventes) | **Choque exógeno da pandemia de COVID-19:** medidas emergenciais de liquidez, prorrogação de crédito e volatilidade setorial. |
| **Fold 3** | 2000-Q1 a 2019-Q4<br>(N = 98.684; 85,95%) | 2020-Q1 a 2020-Q4<br>(N = 3.421; 2,98%) | 2021-Q1 a 2021-Q4<br>(N = 3.316; 2,89%; 3,29% insolventes) | **Retomada econômica e transição regulatória:** reversão monetária com alta da Selic e preparação para a Resolução CMN 4.966/2021. |
| **Holdout Final (Teste)** | 2000-Q1 a 2020-Q4<br>(N = 102.105; 88,93%) | 2021-Q1 a 2021-Q4<br>(N = 3.316; 2,89%) | 2022-Q1 a 2024-Q4<br>(N = 9.393; 8,18%; 2,71% insolventes) | **Ciclo pós-pandemia e aperto monetário prolongado:** juros elevados, consolidação prudencial (Resoluções CMN 4.966 e 5.051) e restrição de crédito. |

---

### E.2 Desempenho Comparativo por *Fold* Temporal

A Tabela E.2 apresenta as métricas históricas reportadas por *fold* temporal para o **XGBoost** e para o *baseline* (**Regressão Logística**), comparadas ao holdout *out-of-time* oficial (2022–2024, Modo B).

#### **Tabela E.2 – Métricas Detalhadas por Fold de Validação (Média ± Desvio Padrão)**

| Modelo / Algoritmo | Métrica Avaliada | Fold 1 (2019) | Fold 2 (2020) | Fold 3 (2021) | Média CV (μ ± σ) | Teste *Out-of-Time* (2022–2024) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **XGBoost Otimizado** | **AUC-ROC** | 0,824 | 0,839 | 0,819 | **0,827 ± 0,011** | **0,837** |
| | **PR-AUC** | 0,211 | 0,238 | 0,184 | **0,211 ± 0,027** | **0,205** |
| | **Sensibilidade (Recall)** | 43,4% | 44,8% | 38,6% | **42,3% ± 3,3%** | **41,2%** |
| | **Precisão** | 25,8% | 28,1% | 23,9% | **25,9% ± 2,1%** | **26,5%** |
| | **F1-Score** | 0,324 | 0,345 | 0,295 | **0,321 ± 0,025** | **0,323** |
| | **F2-Score** | 0,382 | 0,400 | 0,343 | **0,375 ± 0,029** | **0,371** |
| | **MCC** | 0,309 | 0,331 | 0,278 | **0,306 ± 0,027** | **0,307** |
| | **Acurácia Balanceada** | 0,701 | 0,708 | 0,674 | **0,694 ± 0,018** | **0,690** |
| | **G-Mean** | 0,645 | 0,654 | 0,612 | **0,637 ± 0,022** | **0,631** |
| | **Limiar de Referência (τ)** | 0,2712 | 0,3020 | 0,3154 | **0,2962 ± 0,022** | 0,2962 (Modo B) |
| --- | --- | --- | --- | --- | --- | --- |
| **Regressão Logística** | **AUC-ROC** | 0,758 | 0,774 | 0,749 | **0,760 ± 0,013** | **0,769** |
| | **PR-AUC** | 0,138 | 0,162 | 0,121 | **0,140 ± 0,021** | **0,143** |
| | **Sensibilidade (Recall)** | 28,2% | 30,1% | 24,4% | **27,6% ± 2,9%** | **27,1%** |
| | **Precisão** | 21,4% | 23,8% | 19,8% | **21,7% ± 2,0%** | **22,8%** |
| | **F1-Score** | 0,244 | 0,265 | 0,219 | **0,243 ± 0,023** | **0,247** |
| | **F2-Score** | 0,265 | 0,285 | 0,233 | **0,261 ± 0,026** | **0,261** |
| | **MCC** | 0,218 | 0,241 | 0,192 | **0,217 ± 0,025** | **0,225** |
| | **Acurácia Balanceada** | 0,628 | 0,637 | 0,609 | **0,625 ± 0,014** | **0,622** |
| | **G-Mean** | 0,521 | 0,538 | 0,491 | **0,517 ± 0,024** | **0,513** |
| | **Limiar de Referência (τ)** | 0,5740 | 0,6010 | 0,6023 | **0,5924 ± 0,016** | 0,5924 (Modo B) |

---

### E.3 Diagnóstico de Estabilidade Temporal e Ausência de *Overfitting*

A análise transversal dos resultados sustenta três conclusões metodológicas:

1. **Aderência entre Validação Cruzada e Teste *Holdout*:**
   * A AUC-ROC média do XGBoost na validação cruzada (0,827 ± 0,011) aproxima-se da AUC-ROC do teste *out-of-time* (0,837).
   * O F1-Score (0,321 na CV vs. 0,323 no teste) e o MCC (0,306 na CV vs. 0,307 no teste) permanecem estáveis entre janelas, sem indício de degradação no período 2022–2024.

2. **Resiliência a Ciclos Recessivos e Choques Estruturais:**
   * O **Fold 2 (2020)**, marcado pelo choque inicial da pandemia de COVID-19, apresentou as maiores métricas de discriminação (AUC-ROC de 0,839 e PR-AUC de 0,238).
   * O **Fold 3 (2021)** registrou acomodação moderada de sensibilidade (Recall de 38,6%), compatível com medidas temporárias de alívio financeiro do CMN/BCB que postergaram a reclassificação de atrasos.

3. **Superioridade Consistente do XGBoost:**
   * Nos três *folds* históricos e no teste final, a Regressão Logística ficou abaixo do XGBoost, com vantagem média de **+6,7 p.p. em AUC-ROC**, **+7,1 p.p. em PR-AUC** e **+14,7 p.p. em Sensibilidade (Recall)** para o modelo baseado em árvores.

---
*Fonte: Elaborado pelo autor com base nos experimentos computacionais da pesquisa e nos artefatos de `notebook/03_modeling/03.3_pipeline/outputs/` (2026).*
