# Model Card — EWS-PEARLS (`pearls_xgboost_cost`)

Documento estruturado no formato *Model Card* (Mitchell et al., 2019) para governança, auditoria e uso responsável do modelo campeão de alerta precoce de insolvência em cooperativas de crédito singulares brasileiras.

---

## 1. Identificação e versionamento

| Campo | Valor |
| :--- | :--- |
| **Cenário / identificador** | `pearls_xgboost_cost` |
| **Algoritmo** | `GPUXGBoostClassifier` (`xgboost 3.2.0`, `tree_method="hist"`, fallback CUDA → CPU) |
| **Modo de orquestração** | Modo B (`fast_mode = False`, `use_full_train_in_optuna = False`) |
| **Otimização** | Optuna TPE, 50 trials, `random_state = 42` (melhor trial selecionado: **#32**, custo de validação = `348,0`) |
| **Hiperparâmetros campeões** | `n_estimators = 108`, `max_depth = 3`, `learning_rate = 0,0994`, `scale_pos_weight = 4,11` |
| **Métrica de calibração de limiar** | `cost` com razão assimétrica `10:1` (`10·FN + 1·FP`) |
| **Limiar operacional congelado** | `τ = 0,2962` (`0,296183`, calibrado em `X_val` com `n_fit = 96.929`, `n_val = 1.699`, `gap = 4` trimestres) |
| **Artefatos congelados** | `notebook/03_modeling/03.3_pipeline/outputs/xgboost/result_cost.json` e `reproducibility/cost/manifest.json` |
| **Hashes SHA-256 (referência)** | `uv.lock`: `142e9ce0...` · `dataset_pearls.parquet`: `1a663da5...` · `model_final.pkl`: `bf814c1a...` |
| **Baseline comparado** | `pearls_logistic_regression_cost` (`C = 0,00103`, `class_weight = "balanced"`, `τ = 0,5924`) |
| **Responsável** | Alexsander Lopes Camargos (orientação: Ricardo Theodoro — USP/ESALQ) |
| **Licença** | GPL-3.0 |

---

## 2. Uso pretendido e usos fora de escopo

### Uso pretendido

* **Finalidade:** triagem trimestral e priorização de supervisão prudencial em cooperativas de crédito singulares brasileiras (`TCB = B3S`), estimando o risco de insolvência ou incorporação de saneamento nos 12 meses subsequentes (4 trimestres).
* **Público-alvo:** equipes de monitoramento e risco do Banco Central do Brasil (BCB), Cooperativas Centrais, Confederações e Fundo Garantidor do Cooperativismo de Crédito (FGCoop).
* **Papel na decisão:** instrumento de apoio analítico (*human-in-the-loop*) acompanhado de explicações locais TreeSHAP.

### Fora de escopo

* **Não** substitui inspeção *in loco*, análise qualitativa de governança ou decisão jurídica de intervenção/liquidação.
* **Não** se aplica a Cooperativas Centrais, Confederações, bancos comerciais ou outras instituições financeiras fora do código `TCB = B3S`.
* **Não** deve ser executado diretamente sobre demonstrativos contábeis a partir de **2025-Q1** sem harmonização retroativa e retreinamento, em razão da entrada em vigor da Resolução CMN nº 4.966/2021 (convergência ao IFRS 9 e migração de perdas incorridas para perdas esperadas).
* **Não** deve ser usado para precificação individual de crédito a cooperados ou avaliação de pessoas físicas.

---

## 3. Dados, partições temporais e atributos

### Recorte amostral

* **Fonte primária:** demonstrativos trimestrais públicos do IF.Data (Banco Central do Brasil) consolidados com `cooperativas_descontinuadas.csv`.
* **Painel completo:** `2000-Q1` a `2024-Q4` (**114.814** observações instituição × trimestre).
* **Partição temporal (holdout purgado):**
  * Treino/desenvolvimento: `2000-Q1` a `2020-Q4` (**102.105** observações; 88,93%).
  * Embargo (purge gap de 4 trimestres): `2021-Q1` a `2021-Q4` (**3.316** observações; 2,89%).
  * Teste out-of-time: `2022-Q1` a `2024-Q4` (**9.393** observações; 8,18%; **255** insolvências = **2,71%**).
* **Definição do alvo (`target = 1`):** janela antecipada de 4 trimestres (368 dias) para liquidação extrajudicial, intervenção, RAET ou incorporação de saneamento com Patrimônio Líquido negativo ou Índice de Basileia abaixo do mínimo exigido.

### Engenharia e seleção de features

* **Whitelist canônica:** 36 indicadores PEARLS em `src/pearls/groups.py`.
* **Features efetivas no modelo:** **32** (30 variáveis ativas, incluindo `pearls_R11`, mais `pearls_E4` e `pearls_S4` invariantes em `0,0`).
* **Exclusão automática em treino:** 4 indicadores (`pearls_P1`, `pearls_P2`, `pearls_R2`, `pearls_R3`) permanecem 100% `NaN` (`blocked`) no IF.Data público e são descartados pelo `CleanFeaturesTransformer`.
* **Controles anti-leakage:** winsorização 1%–99% estimada exclusivamente até `2020-Q4`; imputação mediana e `StandardScaler` ajustados dentro do pipeline apenas sobre o conjunto de treino; nenhum oversampling sintético (sem SMOTE).

---

## 4. Desempenho quantitativo e validação estatística

### Holdout out-of-time (`2022-Q1` a `2024-Q4`, N = 9.393, 255 insolvências)

| Métrica | XGBoost (`τ = 0,2962`) | Logística (`τ = 0,5924`) | Diferença |
| :--- | :---: | :---: | :---: |
| **AUC-ROC** | **0,837** (0,8373) | 0,769 (0,7685) | +6,88 p.p. (DeLong `p = 6,88e-07`) |
| **PR-AUC (Average Precision)** | **0,205** (0,2050) | 0,143 (0,1427) | +43,4% (base aleatória: 0,027) |
| **Recall (Sensibilidade)** | **41,18%** (105/255) | 27,06% (69/255) | +14,12 p.p. (+36 alertas corretos) |
| **Precisão** | **26,52%** | 22,77% | +3,75 p.p. |
| **Especificidade** | 96,82% | **97,44%** | -0,62 p.p. (+57 falsos alarmes) |
| **F1-Score** | **0,323** | 0,247 | +0,076 |
| **F2-Score** | **0,371** | 0,261 | +0,110 |
| **MCC** | **0,307** | 0,225 | +0,082 |
| **Custo Total (`10·FN + 1·FP`)** | **1.791** | 2.094 | **-303 (-14,47%)** |

No teste de McNemar para o cenário `cost`, a diferença bruta de erros simétricos (1:1) não rejeita `H0` (`p = 0,2378`), pois o XGBoost troca `+57` FPs por `-36` FNs. Sob a função de custo assimétrica prudencial (`10:1`), essa troca reduz o custo total em 303 pontos. Detalhes completos dos 7 cenários em [VALIDACAO_ESTATISTICA.md](VALIDACAO_ESTATISTICA.md).

### Estabilidade temporal complementar (Walk-Forward CV, Folds 1–3)

* **AUC-ROC média:** `0,827 ± 0,011` (vs. `0,837` no holdout 2022–2024).
* **F1-Score médio:** `0,321 ± 0,025` (vs. `0,323` no holdout).
* **MCC médio:** `0,306 ± 0,027` (vs. `0,307` no holdout).

---

## 5. Explicabilidade (TreeSHAP) e faixas operacionais

### Importância global (TreeSHAP exaustivo em `X_test`, N = 9.393)

* **Pilares:** R (41,12%), E (21,51%), S (16,85%), A (8,06%), P (6,25%) e L (6,22%).
* **Top 5 variáveis:** `pearls_R12` (12,79%), `pearls_R9` (12,28%), `pearls_E3` (7,84%), `pearls_R5` (5,68%) e `pearls_E7_proxy` (5,56%).
* **Ranking completo (32 features):** [apendice_g_ranking_shap_importancia_variaveis.md](apendice/apendice_g_ranking_shap_importancia_variaveis.md).

### Faixas de atuação prudencial

| Faixa | Regra de probabilidade | Ação recomendada |
| :--- | :---: | :--- |
| **Regular** | `p < 0,20` | Monitoramento ordinário trimestral. |
| **Amarelo** | `0,20 <= p < 0,40` | Monitoramento preventivo (inclui o ponto oficial `τ = 0,2962*`; em `0,20`, Recall = 54,90% e menor custo da grade fixa = 1.777). |
| **Laranja** | `0,40 <= p < 0,70` | Supervisão especial, auditoria remota e Plano de Recuperação de Solvência. |
| **Vermelho** | `p >= 0,70` | Intervenção iminente: inspeção *in loco* e comunicação preventiva ao FGCoop (`max(p)` observado no holdout = `0,8590`). |

---

## 6. Limitações, riscos e monitoramento contínuo

* **Limitações de dados públicos:** ausência de buckets de inadimplência (`pearls_P1`, `pearls_P2`) e de abertura de `rendas_aplicacoes_interfinanceiras` (`pearls_R2`, `pearls_R3`) no IF.Data público.
* **Uso de proxies:** 8 indicadores são aproximações (`P4_proxy`, `P6_proxy`, `E7_proxy`, `A1_proxy`, `A3_proxy`, `R13_proxy`, `L2_proxy`, `S7_proxy`) e exigem interpretação cautelosa em auditorias individuais.
* **Desbalanceamento e precisão:** com prevalência de 2,71%, mesmo com AUC-ROC de 0,837 a precisão no ponto oficial é de 26,52% (cerca de 3 falsos alarmes para cada acerto), o que reforça seu uso como filtro de triagem, não decisão automática.
* **Mudança de escala setorial:** entre 2000 e 2024 o número de singulares caiu de 1.245 (pico de 1.403 em 2007) para 753, enquanto o ativo mediano saltou de `1.373,00` para `331.626,00` (R$ mil). Monitorar *drift* trimestral nas distribuições de `R12`, `R9`, `E3` e `E7_proxy`.
* **Gatilho de retreinamento:** recalibrar limiar `τ` anualmente sobre nova janela temporal purgada; retreinar toda a arquitetura após consolidação de histórico compatível com a Resolução CMN nº 4.966/2021 (IFRS 9).

---

## Documentos relacionados

* Validação inferencial (DeLong e McNemar): [VALIDACAO_ESTATISTICA.md](VALIDACAO_ESTATISTICA.md)
* Matrizes de confusão e custo 10:1: [apendice_d_matrizes_confusao_custo_erro.md](apendice/apendice_d_matrizes_confusao_custo_erro.md)
* Sensibilidade de limiar e governança: [apendice_f_sensibilidade_threshold_governanca.md](apendice/apendice_f_sensibilidade_threshold_governanca.md)
* Reprodutibilidade ponta a ponta: [REPRODUTIBILIDADE.md](REPRODUTIBILIDADE.md)
