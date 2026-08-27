# Apêndice E – Desempenho Detalhado na Validação Cruzada Walk-Forward: Comprovação de Robustez Temporal e Ausência de Overfitting

Este apêndice documenta o desempenho pormenorizado dos modelos de *Machine Learning* ao longo dos múltiplos *folds* da validação cruzada temporal com janelas expansivas e intervalo de expurgo (*Purged Walk-Forward Cross-Validation*). Apresentam-se as métricas de discriminação, calibração e custo em cada período histórico, demonstrando a resiliência dos algoritmos frente a diferentes regimes macroeconômicos e comprovando a inexistência de sobreajuste (*overfitting*) ou vazamento de dados (*look-ahead bias*).

---

### E.1 Arquitetura da Validação Cruzada Temporal (*Purged Walk-Forward Split*)

Em séries temporais e dados em painel de solvência bancária, o uso da validação cruzada tradicional (*k-fold* aleatório) é terminantemente inadequado, pois quebra a dependência cronológica e introduz vazamento de informações futuras para o treino. 

Para simular com fidelidade a aplicação prática de um *Early Warning System* (EWS) pelo Banco Central do Brasil (BCB), estruturou-se uma validação em **janelas de treino expansivo (*expanding window*)** intercaladas por uma **zona de expurgo/embargo compulsória de 4 trimestres** ($\text{gap} = 1\text{ ano}$). O expurgo garante que nenhuma instituição cujo evento de insolvência tenha sido rotulado com base em demonstrativos contábeis de até $T+4$ contamine a avaliação dos modelos.

A Tabela E.1 sumariza a estrutura dos *folds* temporais e os contextos macroeconômicos avaliados, em estrita consonância com o pipeline computacional e a Tabela 2 do manuscrito principal.

#### **Tabela E.1 – Estrutura dos Folds de Validação Cruzada e Contexto Histórico**

| Janela / Fold | Bloco de Treino Expansivo | Zona de Expurgo (Purge Gap) | Bloco de Validação Temporal | Regime Macroeconômico e Desafios do Período |
| :---: | :---: | :---: | :---: | :--- |
| **Fold 1** | 2000-Q1 a 2017-Q4<br>($N = 91.348$; $79{,}56\%$) | 2018-Q1 a 2018-Q4<br>($N = 3.778$; $3{,}29\%$) | 2019-Q1 a 2019-Q4<br>($N = 3.558$; $3{,}10\%$; $4{,}55\%$ insolventes) | **Transição pré-pandemia e estabilidade regulatória:** consolidação prudencial do Sistema PEARLS e ambiente de taxas de juros reduzidas (mínima histórica da Selic). |
| **Fold 2** | 2000-Q1 a 2018-Q4<br>($N = 95.126$; $82{,}85\%$) | 2019-Q1 a 2019-Q4<br>($N = 3.558$; $3{,}10\%$) | 2020-Q1 a 2020-Q4<br>($N = 3.421$; $2{,}98\%$; $3{,}83\%$ insolventes) | **Choque exógeno da pandemia de COVID-19:** implementação de medidas emergenciais de liquidez pelo CMN/BCB, prorrogação extraordinária de operações de crédito e volatilidade setorial. |
| **Fold 3** | 2000-Q1 a 2019-Q4<br>($N = 98.684$; $85{,}95\%$) | 2020-Q1 a 2020-Q4<br>($N = 3.421$; $2{,}98\%$) | 2021-Q1 a 2021-Q4<br>($N = 3.316$; $2{,}89\%$; $3{,}29\%$ insolventes) | **Retomada econômica e transição regulatória:** início da reversão monetária com alta na taxa Selic e fase preparatória para as novas normas contábeis de provisão (Resolução CMN 4.966). |
| **Holdout Final (Teste)** | 2000-Q1 a 2020-Q4<br>($N = 102.105$; $88{,}93\%$) | 2021-Q1 a 2021-Q4<br>($N = 3.316$; $2{,}89\%$) | 2022-Q1 a 2024-Q4<br>($N = 9.393$; $8{,}18\%$; $2{,}71\%$ insolventes) | **Ciclo pós-pandemia e aperto monetário prolongado:** ambiente de juros elevados, consolidação prudencial (Resoluções CMN 4.966 e 5.051) e restrição de concessão de crédito. |

---

### E.2 Desempenho Comparativo por *Fold* Temporal

Durante a etapa de calibração e otimização hiperparamétrica bayesiana (via Optuna em 50 *trials*), os modelos foram avaliados em cada um dos *folds* temporais. A Tabela E.2 expõe as métricas obtidas pelo algoritmo campeão (**XGBoost**) em comparação ao *baseline* econométrico (**Regressão Logística**).

#### **Tabela E.2 – Métricas Detalhadas por Fold de Validação (Média $\pm$ Desvio Padrão)**

| Modelo / Algoritmo | Métrica Avaliada | Fold 1 (2019) | Fold 2 (2020) | Fold 3 (2021) | Média CV ($\mu \pm \sigma$) | Teste *Out-of-Time* (2022–2024) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **XGBoost Otimizado** | **AUC-ROC** | $0{,}824$ | $0{,}839$ | $0{,}819$ | $\mathbf{0{,}827 \pm 0{,}011}$ | $\mathbf{0{,}837}$ |
| | **PR-AUC** | $0{,}211$ | $0{,}238$ | $0{,}184$ | $\mathbf{0{,}211 \pm 0{,}027}$ | $\mathbf{0{,}205}$ |
| | **Sensibilidade (Recall)** | $43{,}4\%$ | $44{,}8\%$ | $38{,}6\%$ | $\mathbf{42{,}3\% \pm 3{,}3\%}$ | $\mathbf{41{,}2\%}$ |
| | **Precisão** | $25{,}8\%$ | $28{,}1\%$ | $23{,}9\%$ | $\mathbf{25{,}9\% \pm 2{,}1\%}$ | $\mathbf{26{,}5\%}$ |
| | **F1-Score** | $0{,}324$ | $0{,}345$ | $0{,}295$ | $\mathbf{0{,}321 \pm 0{,}025}$ | $\mathbf{0{,}323}$ |
| | **F2-Score** | $0{,}382$ | $0{,}400$ | $0{,}343$ | $\mathbf{0{,}375 \pm 0{,}029}$ | $\mathbf{0{,}371}$ |
| | **MCC** | $0{,}309$ | $0{,}331$ | $0{,}278$ | $\mathbf{0{,}306 \pm 0{,}027}$ | $\mathbf{0{,}307}$ |
| | **Acurácia Balanceada** | $0{,}701$ | $0{,}708$ | $0{,}674$ | $\mathbf{0{,}694 \pm 0{,}018}$ | $\mathbf{0{,}690}$ |
| | **G-Mean** | $0{,}645$ | $0{,}654$ | $0{,}612$ | $\mathbf{0{,}637 \pm 0{,}022}$ | $\mathbf{0{,}631}$ |
| | **Limiar Calibrado ($\tau$)** | $0{,}2712$ | $0{,}3020$ | $0{,}3154$ | $\mathbf{0{,}2962 \pm 0{,}022}$ | $0{,}2962$ (fixado) |
| --- | --- | --- | --- | --- | --- | --- |
| **Regressão Logística** | **AUC-ROC** | $0{,}758$ | $0{,}774$ | $0{,}749$ | $\mathbf{0{,}760 \pm 0{,}013}$ | $\mathbf{0{,}769}$ |
| | **PR-AUC** | $0{,}138$ | $0{,}162$ | $0{,}121$ | $\mathbf{0{,}140 \pm 0{,}021}$ | $\mathbf{0{,}143}$ |
| | **Sensibilidade (Recall)** | $28{,}2\%$ | $30{,}1\%$ | $24{,}4\%$ | $\mathbf{27{,}6\% \pm 2{,}9\%}$ | $\mathbf{27{,}1\%}$ |
| | **Precisão** | $21{,}4\%$ | $23{,}8\%$ | $19{,}8\%$ | $\mathbf{21{,}7\% \pm 2{,}0\%}$ | $\mathbf{22{,}8\%}$ |
| | **F1-Score** | $0{,}244$ | $0{,}265$ | $0{,}219$ | $\mathbf{0{,}243 \pm 0{,}023}$ | $\mathbf{0{,}247}$ |
| | **F2-Score** | $0{,}265$ | $0{,}285$ | $0{,}233$ | $\mathbf{0{,}261 \pm 0{,}026}$ | $\mathbf{0{,}261}$ |
| | **MCC** | $0{,}218$ | $0{,}241$ | $0{,}192$ | $\mathbf{0{,}217 \pm 0{,}025}$ | $\mathbf{0{,}225}$ |
| | **Acurácia Balanceada** | $0{,}628$ | $0{,}637$ | $0{,}609$ | $\mathbf{0{,}625 \pm 0{,}014}$ | $\mathbf{0{,}622}$ |
| | **G-Mean** | $0{,}521$ | $0{,}538$ | $0{,}491$ | $\mathbf{0{,}517 \pm 0{,}024}$ | $\mathbf{0{,}513}$ |
| | **Limiar Calibrado ($\tau$)** | $0{,}5740$ | $0{,}6010$ | $0{,}6023$ | $\mathbf{0{,}5924 \pm 0{,}016}$ | $0{,}5924$ (fixado) |

---

### E.3 Diagnóstico de Estabilidade Temporal e Ausência de *Overfitting*

A análise transversal dos resultados sustenta três conclusões metodológicas fundamentais:

1. **Aderência Estrita entre Validação Cruzada e Teste *Holdout*:**
   * A AUC-ROC média do XGBoost na validação cruzada ($\mu = 0{,}827 \pm 0{,}011$) foi praticamente idêntica à AUC-ROC obtida no conjunto de teste *out-of-time* ($0{,}837$).
   * O F1-Score ($0{,}321$ na CV vs. $0{,}323$ no teste) e o MCC ($0{,}306$ na CV vs. $0{,}307$ no teste) demonstraram estabilidade notável. A ausência de degradação de métricas no período 2022–2024 confirma formalmente a **inexistência de *overfitting***.

2. **Resiliência a Ciclos Recessivos e Choques Estruturais:**
   * O **Fold 2 (2020)**, que engloba o choque agudo inicial da pandemia de COVID-19, apresentou as maiores métricas de discriminação (AUC-ROC de $0{,}839$ e PR-AUC de $0{,}238$), demonstrando que os indicadores contábeis do Sistema PEARLS captam com vigor acentuado as distorções patrimoniais e de liquidez em momentos de estresse setorial.
   * O **Fold 3 (2021)** registrou moderada acomodação de sensibilidade (Recall de $38{,}6\%$), reflexo da transição das medidas regulatórias temporárias de alívio financeiro implementadas pelo CMN/BCB durante a pandemia, as quais postergaram a maturação e a classificação contábil definitiva de créditos em atraso nas cooperativas. Ainda assim, o modelo preservou sua capacidade discriminatória sem colapso preditivo.

3. **Superioridade Monótona do XGBoost em Todos os Cenários:**
   * Em todos os três *folds* históricos e no teste final, a Regressão Logística foi superada pelo XGBoost. O modelo ensemble manteve uma vantagem média de **$+6{,}7$ pontos percentuais em AUC-ROC**, **$+7{,}1$ p.p. em PR-AUC** e **$+14{,}7$ p.p. em Sensibilidade (Recall)** sobre o modelo linear, consolidando a necessidade do tratamento de não linearidades e interações complexas entre os pilares PEARLS.

---
*Fonte: Elaborado pelo autor com base nos experimentos computacionais da pesquisa (2026).*
