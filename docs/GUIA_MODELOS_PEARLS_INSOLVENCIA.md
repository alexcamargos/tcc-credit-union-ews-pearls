# Guia metodológico: modelos com indicadores PEARLS para predição de insolvência

**Classificação:** documento metodológico de modelagem.  
**Propósito:** apoiar a **análise final** e a **implementação futura** de algoritmos de classificação (em especial **regressão logística** e **XGBoost**) sobre o painel trimestral de cooperativas, usando os indicadores PEARLS já calculados no projeto.  
**Escopo:** procedimento, expectativas de resultado, desbalanceamento, uso dos preditores diante de correlação e roteiro de evolução de modelos. **Não substitui** notebooks de EDA nem o dicionário de features; integra-os.

**Nota terminológica:** *XGBoost* implementa **gradient boosting em árvores** (classificação com função de perda logística ou similar), não “regressão logística XGBoost”. No texto, **regressão logística** e **XGBoost** são duas famílias distintas de modelo, ambas adequadas ao problema binário `target` (0 = saudável, 1 = insolvente).

---

## 1. O que já está consolidado no repositório

### 1.1 Dados e variáveis

- **Dataset modelado:** `data/processed/dataset_pearls.parquet` (caminho em `src/modeling/config.py`: `DATA_PATH`).
- **Alvo:** coluna `target` (`TARGET_COL`).
- **Tempo:** `data_base` em trimestres (`DATE_COL`); ordenação temporal é assumida no carregador (`src/modeling/data/loader.py`).
- **Preditores canônicos:** lista `PEARLS_FEATURES` em `src/pearls/groups.py` — **36 indicadores materializados** nos grupos P, E, A, R, L, S.  
  - `pearls_E8_proxy` e `pearls_S8_proxy` permanecem apenas como aliases históricos conceituais e **não** entram no dataset final nem na whitelist do modelo por redundância com E7/S7 (mesma base de PL).
- **Pipeline de features:** `PearlsPipeline` (`src/pearls/pipeline.py`) calcula indicadores por grupo; a whitelist de modelagem segue `PEARLS_FEATURES`.

### 1.2 O que os notebooks de EDA cobrem (`notebook/01_eda`)

- **`01.2.1_ead_pearls_features.ipynb`:** qualidade (faltantes, duplicidade), distribuições e comparação **Saudável × Insolvente**, dinâmica trimestral e **heatmaps de correlação por grupo PEARLS** (`plot_correlation_pearls_por_grupo`). Isso é a base empírica para tratar **multicolinearidade local** (dentro de P, E, A, R, L, S).
- **`01.2_eda_pca_coop_system.ipynb` (baseline financeiro):** PCA exploratório em variáveis agregadas — útil como **intuição** de dimensões (estrutura, rentabilidade etc.), com ressalva explícita no notebook: ajuste de escalas/PCA para **produção** deve respeitar **apenas janelas de treino** e validação temporal (não usar o fit exploratório como especificação final).

### 1.3 Baseline de modelagem já executada (`notebook/03_modeling/03.1_baseline`)

Os notebooks de baseline e a execução padrão do orquestrador usam **holdout temporal out-of-time com embargo**: **treino/desenvolvimento até 2020-Q4**, **lacuna (gap) em 2021** e **teste a partir de 2022-Q1**. O gap evita vazamento quando o horizonte do alvo antecipa eventos que entrariam no período de teste. A expressão **walk-forward** deve ser reservada aos cenários de validação cruzada temporal com múltiplos folds (`WalkForwardPurgedSplit`), não ao holdout final padrão.

Ordens de grandeza **já observadas** nos relatórios salvos (valores exatos podem variar se os dados forem regenerados):

| Abordagem (baseline) | Métrica típica citada | Comentário |
|------------------------|------------------------|------------|
| Regressão logística (dados brutos / engineered conforme notebook) | AUC-ROC ≈ **0,83** | `class_weight='balanced'` destacado no notebook |
| XGBoost + Optuna + `scale_pos_weight` | AUC-ROC no teste ≈ **0,85** (ótimo de estudo ~0,84 em CV) | Desbalanceamento ~20:1 mencionado no fluxo |

Esses números são **referência de sanidade**, não garantia para o modelo só com PEARLS: o objetivo do próximo passo é repetir a **disciplina temporal** e as **métricas**, trocando ou restringindo o conjunto de features para os **indicadores PEARLS**.

---

## 2. O que esperar ao usar regressão logística e XGBoost com indicadores PEARLS

### 2.1 Regressão logística

- **Papel:** baseline interpretável (sinais dos coeficientes, odds ratios), rápida, estável em amostras moderadas.
- **Premissas práticas:** relação aproximadamente linear no espaço das features (após transformações); **escala** importa — o projeto já prevê pipeline com imputação mediana + `StandardScaler` (`src/modeling/pipeline/builder.py`).
- **Multicolinearidade:** coeficientes podem ficar **instáveis** ou trocar sinal se duas features forem quase redundantes; **regularização** (`C` em sklearn) e/ou **redução de features** ajudam.
- **Resultados esperados:** AUC-ROC **competitiva** se os sinais PEARLS forem preditivos no tempo, frequentemente **ligeiramente inferior** a métodos em árvore se existirem **efeitos não lineares e interações** não modeladas na logística.

### 2.2 XGBoost (classificação)

- **Papel:** captura não linearidades, interações e diferentes escalas com menos engenharia manual.
- **Escalamento:** árvores são invariantes a transformações afins monotônicas por feature; o `StandardScaler` no `build_pipeline` é **opcional** do ponto de vista puramente algorítmico, mas manter um pipeline único pode simplificar comparação — decida uma política e mantenha-na entre experimentos.
- **Hiperparâmetros:** profundidade, taxa de aprendizado, número de árvores, subsample, regularização (`lambda`, `alpha`) — o wrapper `GPUXGBoostClassifier` (`src/modeling/models/xgboost_wrapper.py`) já expõe padrões e espaço sugerido para Optuna.
- **Resultados esperados:** em problemas financeiros panelizados, costuma haver **ganho modesto a moderado** de AUC-ROC sobre a logística **se** não houver overfitting forte no tempo; exige mais cuidado com **calibração** das probabilidades e com **explicabilidade** (SHAP nos notebooks PEARLS).

### 2.3 Métricas que devem guiar o trabalho

O módulo `src/modeling/evaluation/metrics.py` já formaliza o que o projeto considera relevante:

- **AUC-ROC:** discriminação **independente de limiar** — boa métrica primária para comparar modelos e folds.
- **Precision–Recall e limiar:** em classes raras, a **curva PR** e o **limiar ótimo** (função `optimize_threshold`) são tão ou mais importantes que a acurácia bruta. Calibrar o limiar em **validação temporal** (`temporal_train_val_split_for_threshold`), **nunca** no conjunto de teste final.
- **F-beta, MCC, custo assimétrico:** úteis quando o custo de **falso negativo** (não flagrar insolvência) difere do de **falso positivo** — alinhado a política de supervisão.

**Expectativa realista:** com forte desbalanceamento, modelos bem ajustados podem ter **AUC-ROC alta** e ainda assim **baixa precisão** na classe positiva para limiar 0,5 — por isso o **threshold** e a **PR-AUC** devem entrar no relatório final.

---

## 3. Estratégia para alto desbalanceamento (saudável vs insolvente)

### 3.1 Diagnóstico

- Quantificar **prevalência** por trimestre e no agregado (já visualizado nos EDA por classe).
- Reportar **matriz de confusão** e **curvas ROC e PR** no holdout temporal.

### 3.2 Estratégias recomendadas (em ordem de aderência ao que o projeto já usa)

1. **Pesos de classe / `scale_pos_weight` (preferido como primeira linha)**  
   - Regressão logística: `class_weight='balanced'` (baseline) ou pesos customizados proporcionais ao custo de negócio.  
   - XGBoost: `scale_pos_weight ≈ n_negativos / n_positivos` (baseline no notebook XGBoost ~ ordem 20:1).  
   - Vantagem: não inventa exemplos; compatível com validação temporal.

2. **Calibração do limiar de decisão**  
   - Maximizar F1, F2 (ênfase em recall), MCC ou custo (`optimize_threshold`), usando **validação** dentro do treino temporal.  
   - O teste só recebe o limiar **fixo** exportado da validação (`evaluate_test_with_calibrated_threshold`).

3. **Métricas de otimização alinhadas à classe minoritária**  
   - Para tuning com Optuna (`src/modeling/optimization/tuner.py`): além de ROC, considerar **PR-AUC** (`average_precision`), **F-beta**, **MCC**, conforme o objetivo de política.

4. **Reamostragem (SMOTE, undersampling)** — **uso cauteloso**  
   - Se aplicada, **somente dentro do treino** de cada fold, **depois** do corte temporal, e idealmente **por grupo** (entidade) para não criar vazamento entre períodos.  
   - Em painéis financeiros, costuma-se preferir **pesos** e **custos** a SMOTE para evitar artefatos no espaço de features.

5. **Ensemble de modelos com thresholds diferentes** — fase avançada; só após baseline sólido.

### 3.3 O que não fazer

- Otimizar o limiar **no conjunto de teste**.  
- Embaralhar linhas ignorando **tempo** e **entidade** ao validar.  
- Comparar apenas **acurácia** global.

---

## 4. Correlação entre indicadores PEARLS: por que incomoda e como proceder

### 4.1 Origem do problema

- Muitos indicadores **compartilham denominadores** (ex.: ativo total, crédito) ou medem **facetos da mesma dimensão** (vários R’s de rentabilidade; vários S’s de crescimento).  
- O EDA por grupo mostra **blocos correlacionados** — isso não invalida o uso, mas exige **estratégia**.

### 4.2 Roteiros práticos

| Roteiro | Ideia | Bom para |
|--------|--------|----------|
| **A. Modelar por grupo + agregar** | Treinar submodelos ou analisar importância por P, E, A, R, L, S e depois combinar features reduzidas | Entender qual “letra” domina antes de fundir tudo |
| **B. Filtrar por correlação** | Na amostra de **treino**, calcular \|corr\| > corte (ex. 0,85–0,95); manter um representante por cluster (maior IV ou maior \|corr com target\|) | Regressão logística, interpretabilidade |
| **C. Regularização** | L2 (ridge) na logística; `reg_lambda` / `reg_alpha` no XGBoost | Manter muitas features com coeficientes encolhidos |
| **D. PCA ou compressão** | `PCAReducer` já existe (`src/modeling/features/reduction.py`) | Reduz variância compartilhada; **custo:** interpretação por componente |
| **E. Seleção encorpada** | L1 na logística, importância de árvore + refit | Sparse + preditivo |
| **F. Deixar árvore decidir** | XGBoost lida melhor com redundância que a logística, mas **não elimina** necessidade de validação temporal nem de tuning | Baseline forte com SHAP para redundância factual |

### 4.3 Multicolinearidade e interpretação da logística

- Use **VIF** ou condicionamento **apenas nas features finais** do treino, após imputação.  
- Coeficientes com **grande intervalo de confiança** ou sinais contraintuitivos frequentemente indicam **conflito** entre preditores correlacionados — reduzir o conjunto ou regularizar.

---

## 5. Usar todos os 36 indicadores ou omitir alguns?

### 5.1 Quando faz sentido usar **todos**

- Primeiro modelo **XGBoost** de referência com validação temporal e regularização moderada: costuma absorver redundância.  
- Análise **SHAP** global para ver quais letras e quais códigos dominam.

### 5.2 Quando faz sentido **reduzir**

- **Regressão logística** final para regulatório ou tese: preferir conjunto **menor e estável** (regra prática: ordem de 10–20 features após seleção, dependendo da amostra).  
- Se dois indicadores têm **definição quase idêntica** no seu recorte (ex. proxies que duplicam informação de denominador), omitir um reduz ruído nos coeficientes.  
- Se a amostra de insolventes for **muito pequena**, o risco de **overfitting** aumenta — **nested CV temporal** ou penalização forte torna-se obrigatória; menos features ajudam.

### 5.3 Recomendação processual

1. **Modelo 1:** todos os PEARLS elegíveis + pipeline padrão + pesos + split temporal.  
2. **Modelo 2:** mesma coisa + seleção por importância/SHAP + correlação no treino.  
3. **Modelo 3:** regressão logística no subconjunto escolhido + comparação de **calibração** e **estabilidade** dos coeficientes entre folds (`WalkForwardPurgedSplit` em `src/modeling/data/split.py`).

Não é necessário que o “melhor” modelo sob AUC seja o mesmo escolhido para **explicabilidade** — documente o trade-off.

---

## 6. Procedimento recomendado (checklist para implementação futura)

1. **Carregar** `dataset_pearls.parquet` via `BaseDataLoader` com `only_pearls=True` quando for só modelar (`src/modeling/data/loader.py`). Nesse modo, o loader mantém os indicadores PEARLS, o alvo, `data_base` e colunas de rastreabilidade como `id_instituicao` e `codigo_origem`; essas chaves devem ser excluídas apenas na fronteira de treino do modelo.  
2. **Aplicar** o holdout out-of-time implementado por `PurgedWalkForwardSplit` para a avaliação final, ou folds `WalkForwardPurgedSplit` apenas quando o objetivo for validação cruzada temporal/`fast_mode`, conforme `src/modeling/config.py` (datas de corte e folds já definidos).  
3. **Pré-processar:** `CleanFeaturesTransformer` → imputação mediana → escalonamento (→ PCA opcional).  
4. **Treinar** logística (`InsolvencyLogisticRegression`) e/ou XGBoost (`GPUXGBoostClassifier`) com política de desbalanceamento escolhida.  
5. **Validar:** ROC, PR, métricas no limiar calibrado na validação; repetir por fold temporal para **estabilidade**.  
6. **Teste único:** conjunto pós-2022 (ou política equivalente), **sem** tuning no teste.  
7. **Explicar:** SHAP (notebooks PEARLS já indicam o caminho) alinhado aos grupos do `PEARLS_GROUPS`.

---

## 7. Lista de algoritmos: do modelo inicial ao modelo “ótimo”

Ordem sugerida de **complexidade crescente** e **custo computacional**. O “ótimo” aqui significa **melhor equilíbrio validado no tempo** entre discriminação, calibração e interpretação — não um único número.

1. **Regressão logística** (L2, `class_weight` balanceado) — baseline interpretável.  
2. **Regressão logística** com seleção L1 ou elastic net — esparsidade e menos correlação efetiva.  
3. **Árvore de decisão** (profundidade limitada) — baseline não linear extremamente interpretável; útil para regras simples.  
4. **Random Forest** — ensembles bagging, robustez a ruído, baseline de importância de variáveis.  
5. **Gradient Boosting** — no código atual, o candidato implementado é `xgboost`; LightGBM e CatBoost ficam como alternativas futuras fora da CLI vigente.  
6. **GAM / splines penalizados** (há scaffolding em `src/modeling/models/gam.py` e notebooks) — interpretabilidade parcialmente não paramétrica.  
7. **Stacking / blending** de logística + boosting — ganhos frequentemente modestos; exige validação temporal cuidadosa.  
8. **Modelos de probabilidade calibrados** (Platt / isotônica na validação) — se a **probabilidade** for produto (não só o rank).  
9. **Abordagens específicas de classe rara** (se ainda houver falha de recall): **cost-sensitive learning** refinado, **focal loss** (implementações em boosting custom), ou **ensemble com objetivo F-beta**.

---

## 8. Referências internas rápidas

| Tema | Onde está no projeto |
|------|----------------------|
| Lista de indicadores PEARLS | `src/pearls/groups.py` |
| Split temporal / purge | `src/modeling/data/split.py`, `src/modeling/config.py` |
| Pipeline (limpeza, impute, scale, PCA opcional) | `src/modeling/pipeline/builder.py` |
| Métricas e limiar | `src/modeling/evaluation/metrics.py` |
| Tuning Optuna | `src/modeling/optimization/tuner.py` |
| Geração do parquet / PEARLS | `main.py`, `src/pearls/pipeline.py` |

---

*Documento elaborado para suportar a fase de análise final antes da implementação definitiva dos preditores; revisar números de baseline, prevalências e a whitelist canônica sempre que o dataset for atualizado.*
