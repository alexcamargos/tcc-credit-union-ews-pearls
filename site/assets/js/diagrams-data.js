/* Auto-generated from docs/diagramas/pearls-ews-dataflow/*.candidate.json
 * Full-fidelity standalone payload for the native SVG diagram engine (site/).
 */
window.EWS_DIAGRAMS = {
  "dataflow": {
    "diagram_type": "dataflow",
    "stages": [
      {
        "label": "Fontes (IF.Data)"
      },
      {
        "label": "Base Estrutural"
      },
      {
        "label": "Features PEARLS"
      },
      {
        "label": "Modelagem & Split"
      },
      {
        "label": "Comportamento & XAI"
      }
    ],
    "nodes": [
      {
        "id": "ifdata_cosif",
        "type": "external",
        "icon": "globe",
        "label": "IF.Data BCB",
        "sublabel": "Resumo, BP e DRE",
        "tag": "B3S 2000-2024",
        "stage": 0,
        "sources": [
          {
            "path": "src/processing/config.py",
            "line": 35,
            "end_line": 38,
            "label": "ProcessingPaths"
          },
          {
            "path": "docs/DATA_CONTRACTS.md",
            "line": 20,
            "end_line": 26,
            "label": "Fontes upstream"
          }
        ],
        "detail": "Consome `b3s_resumo_financeiro.parquet`, `b3s_balanco_patrimonial.parquet` e `b3s_demonstracao_resultado.parquet` com 114.814 observações trimestrais de cooperativas singulares (TCB B3S) entre 2000-Q1 e 2024-Q4.",
        "explanation": "Painel longitudinal público do Banco Central (COSIF) restrito a cooperativas de crédito singulares (TCB B3S), excluindo centrais e confederações. A amostra acompanha a consolidação do setor: 1.245 singulares em 2000, pico de 1.403 em 2007 e 753 ativas em 2024. Registros a partir de 2025 são excluídos para evitar quebra estrutural (concept drift) trazida pela Resolução CMN 4.966/2021 (IFRS 9)."
      },
      {
        "id": "descontinuadas",
        "type": "external",
        "icon": "flag",
        "label": "Descontinuadas",
        "sublabel": "CSV de eventos",
        "tag": "alvo Y",
        "stage": 0,
        "sources": [
          {
            "path": "src/processing/config.py",
            "line": 38,
            "end_line": 38,
            "label": "discontinued_path"
          },
          {
            "path": "src/processing/build_final_dataset.py",
            "line": 187,
            "end_line": 232,
            "label": "create_target_variable"
          }
        ],
        "detail": "Tabela `cooperativas_descontinuadas.csv` com `codigo_origem` e `ultima_data_base`, usada para rotular eventos de insolvência ou saneamento em janela antecipada.",
        "explanation": "Como o IF.Data não possui marcador direto de falência, o rótulo Y=1 representa um constructo composto de consolidação sob estresse financeiro: liquidação extrajudicial, intervenção, RAET, patrimônio líquido negativo persistente ou incorporação com interrupção definitiva dos balancetes."
      },
      {
        "id": "proc_pipeline",
        "type": "backend",
        "icon": "tool",
        "label": "Pipeline Estrutural",
        "sublabel": "Merge + Alvo 4T",
        "tag": "tcc-processing",
        "stage": 1,
        "sources": [
          {
            "path": "src/processing/pipeline.py",
            "line": 15,
            "end_line": 62,
            "label": "run_processing_pipeline"
          },
          {
            "path": "src/processing/build_final_dataset.py",
            "line": 163,
            "end_line": 293,
            "label": "unify & impute"
          }
        ],
        "detail": "Executa `unify_financial_statements` por `codigo_origem` e `data_base`, gera `target` via `create_target_variable` (lead time de 4 trimestres = 368 dias) e aplica `impute_financial_zeros` apenas em 3 contas de zero estrutural, mantendo NaN nas 68 rubricas monitoradas.",
        "explanation": "Substitui os notebooks legados em código Python reproduzível (`uv run tcc-processing`). Preserva valores omissos como NaN para não inventar zeros contábeis artificiais. Também materializa a base auxiliar `dataset_financial_features.parquet` para comparações exploratórias."
      },
      {
        "id": "ds_modelagem",
        "type": "database",
        "icon": "database",
        "label": "Base Modelagem",
        "sublabel": "dataset_modelagem",
        "tag": "intermediary",
        "stage": 1,
        "sources": [
          {
            "path": "src/processing/config.py",
            "line": 39,
            "end_line": 39,
            "label": "modeling_output_path"
          },
          {
            "path": "docs/DATA_CONTRACTS.md",
            "line": 11,
            "end_line": 55,
            "label": "Contrato intermediário"
          }
        ],
        "detail": "Parquet em `data/intermediary/dataset_modelagem.parquet` com granularidade única por (`id_instituicao`, `data_base`), contas COSIF unificadas, metadados cadastrais e variável binária `target`.",
        "explanation": "Camada intermediária estável que desacopla a consolidação das demonstrações financeiras do cálculo metodológico do Sistema PEARLS, garantindo rastreabilidade por cooperativa e trimestre."
      },
      {
        "id": "pearls_engine",
        "type": "backend",
        "icon": "filter",
        "label": "Motor PEARLS",
        "sublabel": "6 pilares + Lags",
        "tag": "36 features",
        "stage": 2,
        "sources": [
          {
            "path": "main.py",
            "line": 27,
            "end_line": 171,
            "label": "Pré-processamento"
          },
          {
            "path": "src/pearls/data/processor.py",
            "line": 11,
            "end_line": 55,
            "label": "create_lags"
          },
          {
            "path": "src/pearls/pipeline.py",
            "line": 31,
            "end_line": 77,
            "label": "PearlsPipeline"
          }
        ],
        "detail": "Valida chaves em `validar_pre_requisitos`, normaliza sinal de provisões em `normalizar_convencoes_contabeis`, cria derivadas em `garantir_colunas_derivadas`, gera lags `_lag1` por entidade e calcula os 36 indicadores em `PearlsPipeline` via `calculate_all` nos grupos P(4), E(7), A(3), R(11), L(3) e S(8).",
        "explanation": "Traduz rubricas COSIF para indicadores WOCCU PEARLS usando médias de dois trimestres (t e t-1) nos denominadores de taxas (R) e variações trimestrais no crescimento (S). Divisões por zero retornam NaN (nunca infinito). Proxies recebem sufixo _proxy e redundâncias perfeitas (E8/S8) são omitidas."
      },
      {
        "id": "winsor_guard",
        "type": "security",
        "icon": "lock",
        "label": "Guarda Anti-Leakage",
        "sublabel": "Winsor 1%-99%",
        "tag": "<= 2020-Q4",
        "stage": 2,
        "sources": [
          {
            "path": "src/pearls/utils/winsorize.py",
            "line": 59,
            "end_line": 117,
            "label": "winsorize_dataframe"
          },
          {
            "path": "main.py",
            "line": 239,
            "end_line": 306,
            "label": "aplicar_winsorizacao"
          }
        ],
        "detail": "Executa `winsorize_dataframe` em 15 indicadores R e S com `limits=(0.01, 0.01)`, estimando quantis estritamente até `CUTOFF_TRAIN` (2020-Q4) para impedir vazamento estatístico do futuro.",
        "explanation": "Controla valores extremos gerados por denominadores próximos de zero em razões de retorno e crescimento sem olhar para o período de embargo (2021) nem para o conjunto de teste (2022-2024). Os mesmos limites de corte ajustados no treino são aplicados a toda a série."
      },
      {
        "id": "ds_pearls",
        "type": "database",
        "icon": "database",
        "label": "Base PEARLS",
        "sublabel": "dataset_pearls",
        "tag": "processed",
        "stage": 2,
        "sources": [
          {
            "path": "main.py",
            "line": 322,
            "end_line": 341,
            "label": "Saídas PEARLS"
          },
          {
            "path": "src/pearls/utils/audit.py",
            "line": 7,
            "end_line": 109,
            "label": "Relatórios de auditoria"
          },
          {
            "path": "docs/DATA_CONTRACTS.md",
            "line": 80,
            "end_line": 90,
            "label": "Contrato PEARLS"
          }
        ],
        "detail": "Persiste `dataset_pearls.parquet` junto aos artefatos de auditoria `build_indicator_status_report` (ok/partial/blocked) e `build_indicator_quality_report` (p01, p50, p99, nulos e sinais).",
        "explanation": "Base oficial consumida pelo `BaseDataLoader` na camada de modelagem. Mantém chaves de rastreabilidade (`id_instituicao`, `data_base`, UF, região) que só são removidas na fronteira de ajuste do estimador."
      },
      {
        "id": "temporal_split",
        "type": "security",
        "icon": "calendar",
        "label": "Split Purgado",
        "sublabel": "Embargo 2021 (4T)",
        "tag": "out-of-time",
        "stage": 3,
        "sources": [
          {
            "path": "src/modeling/data/split.py",
            "line": 89,
            "end_line": 177,
            "label": "PurgedWalkForwardSplit"
          },
          {
            "path": "src/modeling/config.py",
            "line": 22,
            "end_line": 38,
            "label": "Cortes e Folds CV"
          },
          {
            "path": "src/modeling/orchestration/splits.py",
            "line": 20,
            "end_line": 55,
            "label": "build_train_val"
          }
        ],
        "detail": "`PurgedWalkForwardSplit` separa Treino até `2020-Q4` (102.105 obs.), descarta o Embargo `2021-Q1` a `2021-Q4` (3.316 obs.) e isola Teste a partir de `2022-Q1` (9.393 obs.). `WALK_FORWARD_CV_FOLDS` define 3 folds expansivos (2019, 2020 e 2021).",
        "explanation": "O gap obrigatório de 4 trimestres espelha exatamente a janela de antecipação da insolvência (12 meses), bloqueando sobreposição entre rótulos do fim do treino e observações do início do teste. Internamente, o treino ainda é dividido em ajuste (X_fit) e validação temporal purgada (X_val) para calibração de limiar."
      },
      {
        "id": "ml_pipeline",
        "type": "backend",
        "icon": "ai",
        "label": "Pipeline & Optuna",
        "sublabel": "XGBoost vs Logística",
        "tag": "50 trials TPE",
        "stage": 3,
        "sources": [
          {
            "path": "src/modeling/pipeline/builder.py",
            "line": 84,
            "end_line": 126,
            "label": "build_pipeline"
          },
          {
            "path": "src/modeling/orchestration/runner.py",
            "line": 175,
            "end_line": 302,
            "label": "run_scenario"
          },
          {
            "path": "src/modeling/models/xgboost_wrapper.py",
            "line": 30,
            "end_line": 125,
            "label": "GPUXGBoostClassifier"
          }
        ],
        "detail": "`build_pipeline` encadeia `CleanFeaturesTransformer`, `SimpleImputer` (mediana), `StandardScaler`, redução opcional e o estimador. `run_scenario` otimiza hiperparâmetros via Optuna TPE (50 trials, semente 42) com aprendizado sensível ao custo (`scale_pos_weight`) sem SMOTE.",
        "explanation": "O registro oficial suporta logistic, tree, random_forest, xgboost e gam (opt-in). O modelo campeão XGBoost converge para árvores rasas e conservadoras (max_depth=3, learning_rate=0,0994, n_estimators=108, scale_pos_weight=4,11), capturando interações não lineares entre pilares PEARLS sem overfitting e superando a Regressão Logística em todos os 3 folds de CV (AUC média 0,827 +/- 0,011 vs 0,760 +/- 0,013)."
      },
      {
        "id": "threshold_eval",
        "type": "backend",
        "icon": "chart",
        "label": "Calibração 10:1",
        "sublabel": "Teste 2022-2024",
        "tag": "AUC 0,837",
        "stage": 4,
        "sources": [
          {
            "path": "src/modeling/evaluation/metrics.py",
            "line": 108,
            "end_line": 155,
            "label": "optimize_threshold"
          },
          {
            "path": "src/modeling/evaluation/metrics.py",
            "line": 283,
            "end_line": 312,
            "label": "evaluate_test"
          },
          {
            "path": "docs/apendice/apendice_d_matrizes_confusao_custo_erro.md",
            "line": 14,
            "end_line": 74,
            "label": "Matrizes e Custo"
          }
        ],
        "detail": "`optimize_threshold` calibra o limiar fora do teste minimizando o custo assimétrico 10*FN + 1*FP (XGBoost tau=0,2962; Logística tau=0,5924). No holdout 2022-2024 (255 insolvências em 9.393 obs.), o XGBoost atinge AUC-ROC 0,837 vs 0,769, PR-AUC 0,205 vs 0,143, Recall 41,2% vs 27,1% e Custo 1.791 vs 2.094 (-14,5%).",
        "explanation": "A ausência de queda entre a CV walk-forward (AUC 0,827; F1 0,321; MCC 0,306) e o teste out-of-time (AUC 0,837; F1 0,323; MCC 0,307) comprova generalização robusta mesmo sob aperto monetário pós-pandemia. O XGBoost antecipa +36 insolvências reais (+52,2% em VP) exigindo apenas +4,75 auditorias extras/trimestre no país."
      },
      {
        "id": "xai_shap",
        "type": "backend",
        "icon": "brain",
        "label": "Explicabilidade XAI",
        "sublabel": "Pilar R lidera 41%",
        "tag": "TreeSHAP",
        "stage": 4,
        "sources": [
          {
            "path": "docs/apendice/apendice_g_ranking_shap_importancia_variaveis.md",
            "line": 26,
            "end_line": 97,
            "label": "Ranking SHAP Global"
          }
        ],
        "detail": "TreeSHAP exaustivo nas 9.393 observações de teste mostra predominância de Retorno e Custos (R: 41,12%), Estrutura (E: 21,51%) e Crescimento (S: 16,85%), liderados por `pearls_R12` (12,79%) e `pearls_R9` (12,28%), enquanto Liquidez (L: 6,22%) tem baixo peso isolado.",
        "explanation": "O comportamento econômico aprendido confirma que a insolvência decorre da erosão contínua de sobras (ROA negativo em R12) e dreno de despesas administrativas (R9), agravados por descapitalização (E7_proxy, S7_proxy) e custo de captação (R5, R6). Liquidez (L) pesa pouco pois Centrais e Confederações atuam como colchão sistêmico. Em auditoria local (ex.: Comlurb, risco 84,93%), o waterfall isola os gatilhos exatos de cada singular."
      },
      {
        "id": "ews_gov",
        "type": "frontend",
        "icon": "bell",
        "label": "Governança EWS",
        "sublabel": "4 faixas de alerta",
        "tag": "BCB / FGCoop",
        "stage": 4,
        "sources": [
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 15,
            "end_line": 87,
            "label": "Sensibilidade e Faixas"
          }
        ],
        "detail": "Converte a probabilidade contínua de risco em 4 níveis de prontidão: Regular (< 0,20), Alerta Amarelo (0,20 a 0,40), Alerta Laranja (0,40 a 0,70) e Alerta Vermelho (>= 0,70).",
        "explanation": "Permite calibrar a atuação prudencial conforme a capacidade operacional de fiscalização: tau=0,20 captura 80,8% das quebras em varredura ampla; tau=0,2962 é o ponto oficial de menor custo 10:1; tau>=0,70 foca intervenção imediata e provisionamento no FGCoop com precisão de 38,1% a 61,1%."
      }
    ],
    "flows": [
      {
        "id": "cosif_to_proc",
        "from": "ifdata_cosif",
        "to": "proc_pipeline",
        "label": "COSIF B3S",
        "classification": "114.814 obs",
        "variant": "emphasis",
        "citations": [
          {
            "path": "src/processing/pipeline.py",
            "line": 33,
            "end_line": 44,
            "label": "Leitura parquets"
          }
        ],
        "detail": "Carrega `df_resumo`, `df_bp` e `df_dre` via `load_parquet_data` e consolida o painel trimestral 2000-2024.",
        "payload": {
          "summary": "3 demonstrações contábeis IF.Data (TCB B3S, 2000-Q1 a 2024-Q4)",
          "sample": {
            "arquivos": [
              "b3s_resumo_financeiro.parquet",
              "b3s_balanco_patrimonial.parquet",
              "b3s_demonstracao_resultado.parquet"
            ],
            "observacoes_totais": 114814,
            "cooperativas_ativas": "1.245 (2000) -> 1.403 (2007) -> 753 (2024)"
          }
        }
      },
      {
        "id": "disc_to_proc",
        "from": "descontinuadas",
        "to": "proc_pipeline",
        "label": "datas fim",
        "classification": "alvo Y=1",
        "variant": "default",
        "citations": [
          {
            "path": "src/processing/pipeline.py",
            "line": 36,
            "end_line": 44,
            "label": "CSV descontinuadas"
          },
          {
            "path": "src/processing/build_final_dataset.py",
            "line": 217,
            "end_line": 226,
            "label": "Janela 4 trimestres"
          }
        ],
        "detail": "Cruza `df_discontinued` por `codigo_origem` e marca `target` = 1 quando a descontinuação ocorre em até `alert_quarters` = 4 trimestres."
      },
      {
        "id": "proc_to_modelagem",
        "from": "proc_pipeline",
        "to": "ds_modelagem",
        "label": "merge + Y 4T",
        "classification": "parquet",
        "variant": "emphasis",
        "citations": [
          {
            "path": "src/processing/pipeline.py",
            "line": 45,
            "end_line": 47,
            "label": "Gravação parquet"
          },
          {
            "path": "docs/DATA_CONTRACTS.md",
            "line": 11,
            "end_line": 16,
            "label": "Caminho intermediário"
          }
        ],
        "detail": "Grava `modeling_df` em `data/intermediary/dataset_modelagem.parquet` com imputação seletiva e preservação de NaNs."
      },
      {
        "id": "modelagem_to_pearls",
        "from": "ds_modelagem",
        "to": "pearls_engine",
        "label": "painel limpo",
        "classification": "NaN mantido",
        "variant": "emphasis",
        "citations": [
          {
            "path": "main.py",
            "line": 219,
            "end_line": 320,
            "label": "Encadeamento ELT"
          }
        ],
        "detail": "`Loader.load_parquet` lê a base intermediária e alimenta o encadeamento `validar_pre_requisitos` -> derivadas -> lags -> `PearlsPipeline`."
      },
      {
        "id": "pearls_to_winsor",
        "from": "pearls_engine",
        "to": "winsor_guard",
        "label": "36 índices",
        "classification": "P-E-A-R-L-S",
        "variant": "security",
        "citations": [
          {
            "path": "main.py",
            "line": 239,
            "end_line": 318,
            "label": "Winsorização R/S"
          }
        ],
        "detail": "Entrega os 36 indicadores PEARLS calculados para recortar 15 taxas/crescimentos em `indicadores_winsorizar` com quantis restritos ao treino.",
        "payload": {
          "summary": "36 indicadores canônicos PEARLS distribuídos em 6 pilares",
          "sample": {
            "P_Protecao": 4,
            "E_Estrutura": 7,
            "A_Qualidade_Ativos": 3,
            "R_Retornos_Custos": 11,
            "L_Liquidez": 3,
            "S_Crescimento": 8,
            "winsorizados_1_99": 15
          }
        }
      },
      {
        "id": "winsor_to_ds_pearls",
        "from": "winsor_guard",
        "to": "ds_pearls",
        "label": "base + audit",
        "classification": "parquet",
        "variant": "emphasis",
        "citations": [
          {
            "path": "main.py",
            "line": 328,
            "end_line": 340,
            "label": "Persistência e auditoria"
          }
        ],
        "detail": "Salva `df_final` reordenado e emite `status_df` e `quality_df` com cobertura e percentis de cada indicador."
      },
      {
        "id": "ds_pearls_to_split",
        "from": "ds_pearls",
        "to": "temporal_split",
        "label": "PEARLS + data",
        "classification": "only_pearls",
        "variant": "security",
        "citations": [
          {
            "path": "src/modeling/data/loader.py",
            "line": 18,
            "end_line": 76,
            "label": "BaseDataLoader"
          }
        ],
        "detail": "`BaseDataLoader` executa `load_data` carregando `PEARLS_FEATURES`, `DATE_COL`, `TARGET_COL` e rastreabilidade em ordem cronológica estrita."
      },
      {
        "id": "split_to_ml",
        "from": "temporal_split",
        "to": "ml_pipeline",
        "label": "treino / val",
        "classification": "102.105 obs",
        "variant": "emphasis",
        "citations": [
          {
            "path": "src/modeling/orchestration/runner.py",
            "line": 200,
            "end_line": 288,
            "label": "Fit e tuning"
          }
        ],
        "detail": "Fornece `X_fit`, `y_fit`, `X_val`, `y_val` para os 50 trials Optuna e `X_train`, `y_train` (até 2020-Q4) para o ajuste de `model_final`.",
        "payload": {
          "summary": "Partição temporal e hiperparâmetros campeões do XGBoost (Optuna TPE, 50 trials)",
          "sample": {
            "treino_2000Q1_2020Q4": 102105,
            "embargo_2021Q1_2021Q4": 3316,
            "teste_2022Q1_2024Q4": 9393,
            "xgb_best_params": {
              "max_depth": 3,
              "learning_rate": 0.0994,
              "n_estimators": 108,
              "scale_pos_weight": 4.11
            }
          }
        }
      },
      {
        "id": "ml_to_eval",
        "from": "ml_pipeline",
        "to": "threshold_eval",
        "label": "probs P(Y=1)",
        "classification": "custo 10:1",
        "variant": "emphasis",
        "citations": [
          {
            "path": "src/modeling/orchestration/runner.py",
            "line": 289,
            "end_line": 301,
            "label": "Predição e avaliação"
          }
        ],
        "detail": "Envia `y_probs_val` (de `model_for_threshold`) para calibrar o corte e `y_probs_test` (de `model_final`) para medir desempenho fora da amostra.",
        "payload": {
          "summary": "Desempenho no teste out-of-time 2022-2024 (N=9.393; 255 insolvências)",
          "sample": {
            "XGBoost_tau_0_2962": {
              "AUC_ROC": 0.837,
              "PR_AUC": 0.205,
              "Recall": 0.412,
              "Precision": 0.265,
              "F1": 0.323,
              "F2": 0.371,
              "MCC": 0.307,
              "VP_FN_FP_VN": "105 / 150 / 291 / 8.847",
              "Custo_10_1": 1791
            },
            "Logistica_tau_0_5924": {
              "AUC_ROC": 0.769,
              "PR_AUC": 0.143,
              "Recall": 0.271,
              "Precision": 0.228,
              "F1": 0.247,
              "F2": 0.261,
              "MCC": 0.225,
              "VP_FN_FP_VN": "69 / 186 / 234 / 8.904",
              "Custo_10_1": 2094
            }
          }
        }
      },
      {
        "id": "split_to_eval",
        "from": "temporal_split",
        "to": "threshold_eval",
        "label": "teste 22-24",
        "classification": "9.393 obs",
        "variant": "security",
        "citations": [
          {
            "path": "src/modeling/orchestration/runner.py",
            "line": 291,
            "end_line": 301,
            "label": "Holdout isolado"
          }
        ],
        "detail": "Entrega `X_test` e `y_test` (2022-Q1 a 2024-Q4, 2,71% de insolvências) estritamente intocados durante tuning e calibração."
      },
      {
        "id": "ml_to_shap",
        "from": "ml_pipeline",
        "to": "xai_shap",
        "label": "árvores XGB",
        "classification": "TreeSHAP",
        "variant": "dashed",
        "citations": [
          {
            "path": "docs/apendice/apendice_g_ranking_shap_importancia_variaveis.md",
            "line": 7,
            "end_line": 39,
            "label": "Atribuição Shapley"
          }
        ],
        "detail": "Extrai valores de Shapley sobre o ensemble XGBoost no conjunto de teste para decomposição global por pilares e auditoria local.",
        "payload": {
          "summary": "Importância global TreeSHAP por pilar e Top 5 indicadores PEARLS",
          "sample": {
            "pilares_pct": {
              "R_Retorno_Custos": 41.12,
              "E_Estrutura": 21.51,
              "S_Crescimento": 16.85,
              "A_Qualidade_Ativos": 8.06,
              "P_Protecao": 6.25,
              "L_Liquidez": 6.22
            },
            "top5_features": [
              "pearls_R12 (ROA): 12,79% — negativo",
              "pearls_R9 (Desp. Adm): 12,28% — positivo",
              "pearls_E3 (TVM/Ativo): 7,84% — não linear",
              "pearls_R5 (Custo Captação): 5,60% — positivo",
              "pearls_E7_proxy (PL/Ativo): 5,50% — negativo"
            ]
          }
        }
      },
      {
        "id": "eval_to_gov",
        "from": "threshold_eval",
        "to": "ews_gov",
        "label": "escore e corte",
        "classification": "4 níveis",
        "variant": "emphasis",
        "citations": [
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 47,
            "end_line": 87,
            "label": "Faixas EWS"
          }
        ],
        "detail": "Mapeia a probabilidade predita e o ponto operacional calibrado nas faixas Regular, Amarelo, Laranja e Vermelho."
      },
      {
        "id": "shap_to_gov",
        "from": "xai_shap",
        "to": "ews_gov",
        "label": "causas locais",
        "classification": "auditoria",
        "variant": "dashed",
        "citations": [
          {
            "path": "docs/apendice/apendice_g_ranking_shap_importancia_variaveis.md",
            "line": 86,
            "end_line": 97,
            "label": "Conclusões prudenciais"
          }
        ],
        "detail": "Acompanha cada alerta com os indicadores PEARLS responsáveis pelo risco para direcionar auditorias remotas ou in loco."
      }
    ],
    "cards": [
      {
        "dot": "emerald",
        "title": "Blindagem Anti-Leakage e Integridade",
        "items": [
          "Recorte 2000-Q1 a 2024-Q4 evita concept drift da Resolução CMN 4.966/2021 (IFRS 9)",
          "NaNs contábeis originais são preservados; winsorização 1%-99% estima quantis só até 2020-Q4",
          "Embargo explícito de 4 trimestres (2021) impede sobreposição com o alvo de 12 meses"
        ]
      },
      {
        "dot": "cyan",
        "title": "Comportamento e Desempenho do Modelo",
        "items": [
          "XGBoost (max_depth=3, lr=0,0994, 108 árvores, spw=4,11) vence a Logística em 8/10 métricas",
          "Holdout 2022-2024: AUC 0,837 vs 0,769 | PR-AUC 0,205 vs 0,143 | Recall 41,2% vs 27,1%",
          "Custo regulatório (10:1) cai 14,5% (1.791 vs 2.094) sem overfitting (CV AUC 0,827 +/- 0,011)"
        ]
      },
      {
        "dot": "rose",
        "title": "Raiz Econômica (SHAP) e Ação EWS",
        "items": [
          "Pilar R concentra 41,1% do poder preditivo: ROA negativo (R12) e despesas (R9) lideram",
          "Liquidez (L: 6,2%) tem baixo peso isolado pelo colchão sistêmico das Centrais e Confederações",
          "Faixas EWS: <0,20 Regular | 0,20-0,40 Amarelo | 0,40-0,70 Laranja | >=0,70 Vermelho"
        ]
      }
    ],
    "meta": {
      "title": "Fluxo de Dados, Engenharia PEARLS e Comportamento do Modelo EWS"
    }
  },
  "arquitetura": {
    "diagram_type": "architecture",
    "layout": {
      "mode": "auto"
    },
    "components": [
      {
        "id": "cli_runner",
        "type": "frontend",
        "icon": "terminal",
        "label": "CLIs (uv run)",
        "sublabel": "processing / main / orch.",
        "tag": "pyproject.toml",
        "sources": [
          {
            "path": "pyproject.toml",
            "line": 73,
            "end_line": 78,
            "label": "project.scripts"
          },
          {
            "path": "src/modeling/orchestration/cli.py",
            "line": 51,
            "end_line": 99,
            "label": "CLI orchestration"
          }
        ],
        "detail": "Expõe `tcc-processing`, `tcc-pearls` (`main:main`) e `orchestration` (`tcc-orchestration`) via `pyproject.toml`.",
        "explanation": "Elimina dependência de notebooks para execução produtiva e reproduzível. Permite selecionar modelos, métricas de limiar, modo A/B, redução PCA e salvamento de artefatos por linha de comando."
      },
      {
        "id": "mod_processing",
        "type": "backend",
        "icon": "tool",
        "label": "src/processing",
        "sublabel": "merge + target 4T",
        "tag": "camada 1",
        "sources": [
          {
            "path": "src/processing/pipeline.py",
            "line": 15,
            "end_line": 62,
            "label": "run_processing_pipeline"
          }
        ],
        "detail": "Executa `run_processing_pipeline` unificando resumo, BP, DRE e CSV de descontinuadas em código versionado.",
        "explanation": "Responsável por consolidar os dados brutos de data/raw/, criar o alvo de 4 trimestres e preservar NaNs contábeis originais."
      },
      {
        "id": "store_intermediary",
        "type": "database",
        "label": "data/intermediary",
        "sublabel": "dataset_modelagem",
        "tag": "parquet",
        "sources": [
          {
            "path": "src/processing/config.py",
            "line": 33,
            "end_line": 42,
            "label": "ProcessingPaths"
          }
        ],
        "detail": "Armazena `dataset_modelagem.parquet` (e grava baseline auxiliar `dataset_financial_features.parquet`).",
        "explanation": "Fronteira física desacoplada entre o pipeline estrutural e o motor contábil PEARLS."
      },
      {
        "id": "mod_pearls",
        "type": "backend",
        "icon": "filter",
        "label": "src/pearls",
        "sublabel": "6 calculadores + lags",
        "tag": "camada 2",
        "sources": [
          {
            "path": "src/pearls/pipeline.py",
            "line": 21,
            "end_line": 77,
            "label": "PearlsPipeline"
          },
          {
            "path": "src/pearls/groups.py",
            "line": 12,
            "end_line": 65,
            "label": "PEARLS_GROUPS"
          }
        ],
        "detail": "`PearlsPipeline` aciona os 6 calculadores (`P`, `E`, `A`, `R`, `L`, `S`) seguindo a lista canônica de `PEARLS_GROUPS`.",
        "explanation": "Centraliza o mapeamento de contas COSIF (accounts.py), flags de governança (settings.py), criação de lags _lag1 e cálculo modular de cada pilar."
      },
      {
        "id": "mod_pearls_guard",
        "type": "security",
        "icon": "lock",
        "label": "Winsor & Auditoria",
        "sublabel": "quantis <= 2020-Q4",
        "tag": "anti-leakage",
        "sources": [
          {
            "path": "src/pearls/utils/winsorize.py",
            "line": 59,
            "end_line": 117,
            "label": "winsorize_dataframe"
          },
          {
            "path": "src/pearls/utils/audit.py",
            "line": 7,
            "end_line": 109,
            "label": "status e quality"
          }
        ],
        "detail": "`winsorize_dataframe` aplica corte 1%-99% só com quantis do treino e gera `build_indicator_status_report` e `build_indicator_quality_report`.",
        "explanation": "Impede vazamento de outliers futuros e documenta automaticamente a cobertura (ok/partial/blocked) e percentis dos 36 indicadores."
      },
      {
        "id": "store_processed",
        "type": "database",
        "label": "data/processed",
        "sublabel": "dataset_pearls + audit",
        "tag": "parquet",
        "sources": [
          {
            "path": "src/pearls/config/settings.py",
            "line": 15,
            "end_line": 23,
            "label": "Settings paths"
          }
        ],
        "detail": "Persiste `dataset_pearls.parquet`, `pearls_indicator_status.parquet` e `pearls_indicator_quality.parquet`.",
        "explanation": "Base oficial imutável consumida por toda a camada src/modeling."
      },
      {
        "id": "mod_loader_split",
        "type": "security",
        "icon": "calendar",
        "label": "Loader & Splits",
        "sublabel": "Purged + WalkForward",
        "tag": "embargo 4T",
        "sources": [
          {
            "path": "src/modeling/data/loader.py",
            "line": 18,
            "end_line": 76,
            "label": "BaseDataLoader"
          },
          {
            "path": "src/modeling/data/split.py",
            "line": 89,
            "end_line": 270,
            "label": "Splits temporais"
          }
        ],
        "detail": "`BaseDataLoader` ordena por data e entrega os dados a `PurgedWalkForwardSplit` (holdout) e `WalkForwardPurgedSplit` (CV).",
        "explanation": "Garante ordenação cronológica e embargo obrigatório de 4 trimestres antes de qualquer ajuste de hiperparâmetros."
      },
      {
        "id": "mod_registry",
        "type": "backend",
        "icon": "ai",
        "label": "MODEL_REGISTRY",
        "sublabel": "LR, Tree, RF, XGB, GAM",
        "tag": "5 modelos",
        "sources": [
          {
            "path": "src/modeling/orchestration/registry.py",
            "line": 23,
            "end_line": 68,
            "label": "MODEL_REGISTRY"
          },
          {
            "path": "src/modeling/pipeline/builder.py",
            "line": 84,
            "end_line": 126,
            "label": "build_pipeline"
          }
        ],
        "detail": "`MODEL_REGISTRY` pluga `logistic`, `tree`, `random_forest`, `xgboost` (padrão) e `gam` (opt-in) sobre `build_pipeline`.",
        "explanation": "Cada modelo fornece seu builder padronizado e espaço de busca Optuna; a CLI roda os 4 principais por padrão e exige --models gam para ativar GAM."
      },
      {
        "id": "mod_orchestrator",
        "type": "backend",
        "icon": "sync",
        "label": "Orquestrador A/B/C",
        "sublabel": "Optuna + Redutor PCA",
        "tag": "camada 3",
        "sources": [
          {
            "path": "src/modeling/orchestration/runner.py",
            "line": 175,
            "end_line": 348,
            "label": "run_scenario"
          },
          {
            "path": "src/modeling/features/reduction.py",
            "line": 65,
            "end_line": 80,
            "label": "FeatureReducer"
          }
        ],
        "detail": "`run_scenario` executa Modo B (padrão), Modo A (`fast_mode` com CV) ou Modo C (experimental), suportando `ConfigurableFeatureReducer` global ou por grupos PEARLS.",
        "explanation": "Coordena tuning bayesiano, duplo refit, calibração de limiar fora do teste e avaliação final em um contrato uniforme."
      },
      {
        "id": "mod_eval_artifacts",
        "type": "database",
        "label": "Métricas & Bundles",
        "sublabel": "JSON + reprodutib.",
        "tag": "outputs/",
        "sources": [
          {
            "path": "src/modeling/orchestration/runner.py",
            "line": 350,
            "end_line": 376,
            "label": "Artefatos JSON"
          },
          {
            "path": "src/modeling/orchestration/cli.py",
            "line": 416,
            "end_line": 434,
            "label": "runs_to_dataframe"
          }
        ],
        "detail": "Grava JSON via `orchestration_result_filename`, bundle opcional via `save_reproducibility_bundle` e consolidação `runs_to_dataframe`.",
        "explanation": "Permite auditar e reproduzir qualquer tabela do TCC congelando artefatos determinísticos por cenário e métrica."
      },
      {
        "id": "nb_validation",
        "type": "frontend",
        "icon": "chart",
        "label": "Validação & XAI",
        "sublabel": "DeLong, McNemar, SHAP",
        "tag": "notebooks 03/04",
        "sources": [
          {
            "path": "docs/model_comparison_report.md",
            "line": 20,
            "end_line": 78,
            "label": "Comparação e SHAP"
          },
          {
            "path": "README.md",
            "line": 109,
            "end_line": 114,
            "label": "Notebooks 04"
          }
        ],
        "detail": "Consome os resultados consolidados para testes estatísticos (`04_statistical_validation`: DeLong AUC-ROC e McNemar) e gráficos TreeSHAP.",
        "explanation": "Valida formalmente a significância dos ganhos do XGBoost sobre a Regressão Logística e gera figuras de interpretabilidade global e local."
      }
    ],
    "boundaries": [
      {
        "kind": "region",
        "label": "Camada 1 — src/processing",
        "wraps": [
          "mod_processing",
          "store_intermediary"
        ]
      },
      {
        "kind": "region",
        "label": "Camada 2 — main.py + src/pearls",
        "wraps": [
          "mod_pearls",
          "mod_pearls_guard",
          "store_processed"
        ]
      },
      {
        "kind": "region",
        "label": "Camada 3 — src/modeling",
        "wraps": [
          "mod_loader_split",
          "mod_registry",
          "mod_orchestrator",
          "mod_eval_artifacts"
        ]
      }
    ],
    "connections": [
      {
        "id": "c_cli_proc",
        "from": "cli_runner",
        "to": "mod_processing",
        "label": "tcc-processing",
        "variant": "emphasis",
        "citations": [
          {
            "path": "pyproject.toml",
            "line": 75,
            "end_line": 75
          }
        ],
        "detail": "Invoca `src.processing.pipeline:main`."
      },
      {
        "id": "c_cli_pearls",
        "from": "cli_runner",
        "to": "mod_pearls",
        "label": "main.py",
        "citations": [
          {
            "path": "pyproject.toml",
            "line": 74,
            "end_line": 74
          }
        ],
        "detail": "Invoca `tcc-pearls` / `main:main` com flags de winsorização e grupos."
      },
      {
        "id": "c_cli_orch",
        "from": "cli_runner",
        "to": "mod_orchestrator",
        "label": "orchestration",
        "variant": "emphasis",
        "citations": [
          {
            "path": "pyproject.toml",
            "line": 76,
            "end_line": 77
          }
        ],
        "detail": "Invoca `src.modeling.orchestration.cli:main`."
      },
      {
        "id": "c_proc_inter",
        "from": "mod_processing",
        "to": "store_intermediary",
        "label": "grava parquet",
        "variant": "emphasis",
        "citations": [
          {
            "path": "src/processing/pipeline.py",
            "line": 45,
            "end_line": 47
          }
        ],
        "detail": "Persiste `modeling_df` em `modeling_output_path`."
      },
      {
        "id": "c_inter_pearls",
        "from": "store_intermediary",
        "to": "mod_pearls",
        "label": "lê painel",
        "variant": "emphasis",
        "citations": [
          {
            "path": "main.py",
            "line": 219,
            "end_line": 220
          }
        ],
        "detail": "Lê base estrutural validada para cálculo dos 6 pilares."
      },
      {
        "id": "c_pearls_guard",
        "from": "mod_pearls",
        "to": "mod_pearls_guard",
        "label": "36 indicadores",
        "variant": "security",
        "citations": [
          {
            "path": "main.py",
            "line": 317,
            "end_line": 320
          }
        ],
        "detail": "Aplica winsorização temporal e emite relatórios de status e qualidade."
      },
      {
        "id": "c_guard_proc",
        "from": "mod_pearls_guard",
        "to": "store_processed",
        "label": "salva + audit",
        "variant": "emphasis",
        "citations": [
          {
            "path": "main.py",
            "line": 328,
            "end_line": 340
          }
        ],
        "detail": "Escreve `df_final`, `status_df` e `quality_df` em parquet."
      },
      {
        "id": "c_proc_loader",
        "from": "store_processed",
        "to": "mod_loader_split",
        "label": "only_pearls",
        "variant": "security",
        "citations": [
          {
            "path": "src/modeling/orchestration/cli.py",
            "line": 351,
            "end_line": 356
          }
        ],
        "detail": "Carrega features PEARLS ordenadas e aplica split purgado."
      },
      {
        "id": "c_split_orch",
        "from": "mod_loader_split",
        "to": "mod_orchestrator",
        "label": "splits 4T",
        "variant": "emphasis",
        "citations": [
          {
            "path": "src/modeling/orchestration/runner.py",
            "line": 200,
            "end_line": 215
          }
        ],
        "detail": "Entrega partições disjuntas de treino, ajuste, validação e teste."
      },
      {
        "id": "c_reg_orch",
        "from": "mod_registry",
        "to": "mod_orchestrator",
        "label": "builder + espaço",
        "citations": [
          {
            "path": "src/modeling/orchestration/runner.py",
            "line": 199,
            "end_line": 199
          }
        ],
        "detail": "Resolve `get_registered_model` para cada algoritmo solicitado."
      },
      {
        "id": "c_orch_art",
        "from": "mod_orchestrator",
        "to": "mod_eval_artifacts",
        "label": "salva JSON",
        "variant": "emphasis",
        "citations": [
          {
            "path": "src/modeling/orchestration/runner.py",
            "line": 350,
            "end_line": 374
          }
        ],
        "detail": "Grava resultados de teste, limiar calibrado e bundle de reprodutibilidade."
      },
      {
        "id": "c_art_nb",
        "from": "mod_eval_artifacts",
        "to": "nb_validation",
        "label": "consolida CSV",
        "variant": "dashed",
        "citations": [
          {
            "path": "docs/model_comparison_report.md",
            "line": 20,
            "end_line": 31
          }
        ],
        "detail": "Alimenta comparação de modelos, testes DeLong/McNemar e auditoria SHAP."
      }
    ],
    "cards": [
      {
        "dot": "cyan",
        "title": "Separação de Camadas e Contratos",
        "items": [
          "src/pearls/groups.py é a fonte única de verdade da whitelist PEARLS importada por src/modeling",
          "Pipeline estrutural (src/processing) e motor PEARLS (src/pearls) são desacoplados por Parquet"
        ]
      },
      {
        "dot": "emerald",
        "title": "Modos de Orquestração e Extensibilidade",
        "items": [
          "Modo B (padrão): tuning na validação temporal + holdout out-of-time com embargo 2021",
          "Modo A (--fast-mode): CV Walk-Forward; Modo C: experimental e desabilitado por padrão",
          "Suporte nativo a 5 modelos (GAM opt-in com --gam-fast-profile) e redução PCA global/por grupo"
        ]
      }
    ],
    "meta": {
      "title": "Arquitetura de Módulos, CLIs e Modelos Plugáveis (tcc_dsa_usp-esalq)",
      "legend": {
        "entries": {
          "frontend": {
            "label": "CLI / Notebooks"
          },
          "backend": {
            "label": "Módulo Python"
          },
          "database": {
            "label": "Parquet / Artefatos"
          },
          "security": {
            "label": "Guarda Anti-Leakage"
          }
        }
      }
    }
  },
  "contratos": {
    "diagram_type": "erd",
    "layout": {
      "mode": "grid",
      "gapX": 68,
      "gapY": 38
    },
    "entities": [
      {
        "id": "b3s_resumo",
        "label": "b3s_resumo_financeiro",
        "sublabel": "data/raw/ (.parquet)",
        "tag": "raw",
        "row": 0,
        "col": 0,
        "sources": [
          {
            "path": "src/processing/config.py",
            "line": 35,
            "end_line": 35
          },
          {
            "path": "docs/DATA_CONTRACTS.md",
            "line": 20,
            "end_line": 40
          }
        ],
        "detail": "Resumo cadastral e financeiro B3S por instituição e trimestre (`resumo_path`).",
        "attributes": [
          {
            "name": "codigo_origem",
            "type": "str",
            "key": "pk"
          },
          {
            "name": "data_base",
            "type": "date",
            "key": "pk"
          },
          {
            "name": "id_instituicao",
            "type": "str",
            "key": "uk"
          },
          {
            "name": "tcb",
            "type": "str (B3S)"
          },
          {
            "name": "uf / regiao / cidade",
            "type": "str"
          }
        ]
      },
      {
        "id": "b3s_bp",
        "label": "b3s_balanco_patrimonial",
        "sublabel": "data/raw/ (.parquet)",
        "tag": "raw",
        "row": 1,
        "col": 0,
        "sources": [
          {
            "path": "src/processing/config.py",
            "line": 36,
            "end_line": 36
          },
          {
            "path": "docs/DATA_CONTRACTS.md",
            "line": 23,
            "end_line": 48
          }
        ],
        "detail": "Contas patrimoniais COSIF de ativo, passivo e patrimônio líquido (`bp_path`).",
        "attributes": [
          {
            "name": "codigo_origem",
            "type": "str",
            "key": "pk"
          },
          {
            "name": "data_base",
            "type": "date",
            "key": "pk"
          },
          {
            "name": "ativo_total",
            "type": "float64"
          },
          {
            "name": "operacoes_de_credito",
            "type": "float64"
          },
          {
            "name": "patrimonio_liquido",
            "type": "float64"
          }
        ]
      },
      {
        "id": "b3s_dre",
        "label": "b3s_demonstracao_resultado",
        "sublabel": "data/raw/ (.parquet)",
        "tag": "raw",
        "row": 2,
        "col": 0,
        "sources": [
          {
            "path": "src/processing/config.py",
            "line": 37,
            "end_line": 37
          },
          {
            "path": "src/processing/build_final_dataset.py",
            "line": 63,
            "end_line": 91
          }
        ],
        "detail": "Fluxos trimestrais de receitas, despesas de captação, despesas administrativas e lucro (`dre_path`).",
        "attributes": [
          {
            "name": "codigo_origem",
            "type": "str",
            "key": "pk"
          },
          {
            "name": "data_base",
            "type": "date",
            "key": "pk"
          },
          {
            "name": "rendas_operacoes_de_credito",
            "type": "float64"
          },
          {
            "name": "despesas_administrativas",
            "type": "float64"
          },
          {
            "name": "lucro_liquido",
            "type": "float64"
          }
        ]
      },
      {
        "id": "descontinuadas",
        "label": "cooperativas_descontinuadas",
        "sublabel": "data/raw/ (.csv)",
        "tag": "raw",
        "row": 3,
        "col": 0,
        "sources": [
          {
            "path": "src/processing/config.py",
            "line": 38,
            "end_line": 38
          },
          {
            "path": "src/processing/build_final_dataset.py",
            "line": 187,
            "end_line": 232
          }
        ],
        "detail": "Eventos de descontinuação usados em `create_target_variable` (`discontinued_path`).",
        "attributes": [
          {
            "name": "codigo_origem",
            "type": "str",
            "key": "pk"
          },
          {
            "name": "ultima_data_base",
            "type": "date"
          }
        ]
      },
      {
        "id": "dataset_modelagem",
        "label": "dataset_modelagem",
        "sublabel": "data/intermediary/ (.parquet)",
        "tag": "intermediary",
        "row": 1,
        "col": 1,
        "emphasis": true,
        "sources": [
          {
            "path": "src/processing/config.py",
            "line": 39,
            "end_line": 39
          },
          {
            "path": "docs/DATA_CONTRACTS.md",
            "line": 11,
            "end_line": 55
          }
        ],
        "detail": "Base estrutural unificada (114.814 linhas, grão único por `id_instituicao` e `data_base`) com `target` binário de 4 trimestres.",
        "attributes": [
          {
            "name": "id_instituicao",
            "type": "str",
            "key": "pk"
          },
          {
            "name": "data_base",
            "type": "datetime",
            "key": "pk"
          },
          {
            "name": "codigo_origem",
            "type": "str",
            "key": "uk"
          },
          {
            "name": "contas_cosif (68+)",
            "type": "float64 (NaN)"
          },
          {
            "name": "target",
            "type": "int8 (0/1)"
          }
        ]
      },
      {
        "id": "dataset_financial_features",
        "label": "dataset_financial_features",
        "sublabel": "data/processed/ (.parquet)",
        "tag": "processed",
        "row": 0,
        "col": 2,
        "sources": [
          {
            "path": "src/processing/config.py",
            "line": 40,
            "end_line": 42
          },
          {
            "path": "docs/DATA_CONTRACTS.md",
            "line": 56,
            "end_line": 79
          }
        ],
        "detail": "Base auxiliar não-PEARLS para EDA e linhas de base com métricas log-transformadas.",
        "attributes": [
          {
            "name": "id_instituicao",
            "type": "str",
            "key": "pk"
          },
          {
            "name": "data_base",
            "type": "datetime",
            "key": "pk"
          },
          {
            "name": "roe / roa / lucro",
            "type": "float64"
          },
          {
            "name": "indicadores_log",
            "type": "float64"
          },
          {
            "name": "target",
            "type": "int8 (0/1)"
          }
        ]
      },
      {
        "id": "dataset_pearls",
        "label": "dataset_pearls",
        "sublabel": "data/processed/ (.parquet)",
        "tag": "processed",
        "row": 1,
        "col": 2,
        "emphasis": true,
        "sources": [
          {
            "path": "src/pearls/config/settings.py",
            "line": 15,
            "end_line": 17
          },
          {
            "path": "docs/DATA_CONTRACTS.md",
            "line": 80,
            "end_line": 123
          }
        ],
        "detail": "Base oficial de modelagem: estende `dataset_modelagem` com derivadas, lags `_lag1` e 36 colunas `pearls_*`.",
        "attributes": [
          {
            "name": "id_instituicao",
            "type": "str",
            "key": "pk"
          },
          {
            "name": "data_base",
            "type": "datetime",
            "key": "pk"
          },
          {
            "name": "derivadas + _lag1",
            "type": "float64"
          },
          {
            "name": "pearls_* (36 cols)",
            "type": "float64"
          },
          {
            "name": "target",
            "type": "int8 (0/1)"
          }
        ]
      },
      {
        "id": "pearls_status",
        "label": "pearls_indicator_status",
        "sublabel": "data/processed/ (.parquet)",
        "tag": "auditoria",
        "row": 2,
        "col": 2,
        "sources": [
          {
            "path": "src/pearls/config/settings.py",
            "line": 18,
            "end_line": 20
          },
          {
            "path": "src/pearls/utils/audit.py",
            "line": 7,
            "end_line": 51
          }
        ],
        "detail": "Relatório de cobertura por indicador (`ok`, `partial` ou `blocked`) gerado por `build_indicator_status_report`.",
        "attributes": [
          {
            "name": "indicator",
            "type": "str",
            "key": "pk"
          },
          {
            "name": "group",
            "type": "str (P..S)"
          },
          {
            "name": "is_proxy",
            "type": "bool"
          },
          {
            "name": "status",
            "type": "str"
          },
          {
            "name": "null_pct",
            "type": "float64"
          }
        ]
      },
      {
        "id": "pearls_quality",
        "label": "pearls_indicator_quality",
        "sublabel": "data/processed/ (.parquet)",
        "tag": "auditoria",
        "row": 3,
        "col": 2,
        "sources": [
          {
            "path": "src/pearls/config/settings.py",
            "line": 21,
            "end_line": 23
          },
          {
            "path": "src/pearls/utils/audit.py",
            "line": 54,
            "end_line": 109
          }
        ],
        "detail": "Estatísticas descritivas e percentis (`p01`, `p50`, `p99`, média e desvio) gerados por `build_indicator_quality_report`.",
        "attributes": [
          {
            "name": "indicator",
            "type": "str",
            "key": "pk"
          },
          {
            "name": "n_finite",
            "type": "int64"
          },
          {
            "name": "p01 / p50 / p99",
            "type": "float64"
          },
          {
            "name": "mean / std",
            "type": "float64"
          },
          {
            "name": "pct_negative / zero",
            "type": "float64"
          }
        ]
      }
    ],
    "relationships": [
      {
        "id": "rel_resumo_mod",
        "from": "b3s_resumo",
        "to": "dataset_modelagem",
        "label": "join lógico (esq.)",
        "fromCardinality": "one",
        "toCardinality": "one",
        "variant": "emphasis",
        "citations": [
          {
            "path": "src/processing/build_final_dataset.py",
            "line": 163,
            "end_line": 185
          }
        ],
        "detail": "Base principal do `merge_prefer_left` por `codigo_origem` e `data_base`."
      },
      {
        "id": "rel_bp_mod",
        "from": "b3s_bp",
        "to": "dataset_modelagem",
        "label": "join lógico 1:1",
        "fromCardinality": "one",
        "fromOptional": true,
        "toCardinality": "one",
        "citations": [
          {
            "path": "src/processing/build_final_dataset.py",
            "line": 180,
            "end_line": 184
          }
        ],
        "detail": "Left join de balanço patrimonial preservando colunas da esquerda quando já preenchidas."
      },
      {
        "id": "rel_dre_mod",
        "from": "b3s_dre",
        "to": "dataset_modelagem",
        "label": "join lógico 1:1",
        "fromCardinality": "one",
        "fromOptional": true,
        "toCardinality": "one",
        "citations": [
          {
            "path": "src/processing/build_final_dataset.py",
            "line": 180,
            "end_line": 184
          }
        ],
        "detail": "Left join da DRE por `codigo_origem` e `data_base`."
      },
      {
        "id": "rel_disc_mod",
        "from": "descontinuadas",
        "to": "dataset_modelagem",
        "label": "rotula target 4T",
        "fromCardinality": "one",
        "fromOptional": true,
        "toCardinality": "many",
        "identifying": false,
        "variant": "dashed",
        "citations": [
          {
            "path": "src/processing/build_final_dataset.py",
            "line": 212,
            "end_line": 227
          }
        ],
        "detail": "Uma instituição descontinuada marca `target` = 1 em até 4 trimestres anteriores à `ultima_data_base`."
      },
      {
        "id": "rel_mod_fin",
        "from": "dataset_modelagem",
        "to": "dataset_financial_features",
        "label": "deriva baseline",
        "fromCardinality": "one",
        "toCardinality": "one",
        "identifying": false,
        "variant": "dashed",
        "citations": [
          {
            "path": "src/processing/pipeline.py",
            "line": 49,
            "end_line": 54
          }
        ],
        "detail": "Geração paralela de indicadores auxiliares não-PEARLS."
      },
      {
        "id": "rel_mod_pearls",
        "from": "dataset_modelagem",
        "to": "dataset_pearls",
        "label": "estende 36 PEARLS",
        "fromCardinality": "one",
        "toCardinality": "one",
        "variant": "emphasis",
        "citations": [
          {
            "path": "main.py",
            "line": 40,
            "end_line": 44
          },
          {
            "path": "main.py",
            "line": 311,
            "end_line": 328
          }
        ],
        "detail": "Preserva grão (`id_instituicao`, `data_base`) acrescentando derivadas, lags e 36 indicadores."
      },
      {
        "id": "rel_pearls_status",
        "from": "dataset_pearls",
        "to": "pearls_status",
        "label": "audita cobertura",
        "fromCardinality": "many",
        "toCardinality": "one",
        "identifying": false,
        "variant": "dashed",
        "citations": [
          {
            "path": "main.py",
            "line": 330,
            "end_line": 334
          }
        ],
        "detail": "Consolida contagem de nulos e status para cada uma das 36 colunas PEARLS."
      },
      {
        "id": "rel_pearls_quality",
        "from": "dataset_pearls",
        "to": "pearls_quality",
        "label": "audita quantis",
        "fromCardinality": "many",
        "toCardinality": "one",
        "identifying": false,
        "variant": "dashed",
        "citations": [
          {
            "path": "main.py",
            "line": 336,
            "end_line": 340
          }
        ],
        "detail": "Resume distribuição numérica (p01, p50, p99, média, desvio e sinais) por indicador."
      }
    ],
    "cards": [
      {
        "dot": "cyan",
        "title": "Granularidade e Chaves Lógicas",
        "items": [
          "Arquivos Parquet/CSV sem DDL SQL: junções lógicas por (codigo_origem, data_base)",
          "Grão único exigido em modo estrito: 1 linha por (id_instituicao, data_base)",
          "dataset_pearls preserva rastreabilidade (UF, região, nome), removida só no Pipeline ML"
        ]
      },
      {
        "dot": "emerald",
        "title": "Camadas Medallion do Projeto",
        "items": [
          "raw: 4 fontes imutáveis do IF.Data BCB e CSV de eventos de descontinuação",
          "intermediary: dataset_modelagem unificado com imputação seletiva preservando NaNs",
          "processed: dataset_pearls (oficial), dataset_financial_features e 2 auditorias ETL"
        ]
      }
    ],
    "meta": {
      "title": "Contratos de Dados e Granularidade do Pipeline PEARLS"
    }
  },
  "cronologia": {
    "diagram_type": "timeline",
    "layout": {
      "breaks": "auto"
    },
    "lanes": [
      {
        "id": "setor",
        "label": "Setor Cooperativo (B3S)"
      },
      {
        "id": "cv",
        "label": "Walk-Forward & Holdout"
      },
      {
        "id": "regulatorio",
        "label": "Marco Regulatório (CMN)"
      }
    ],
    "events": [
      {
        "id": "inicio_serie",
        "at": "2000-03-31T12:00:00-03:00",
        "title": "Início IF.Data: 1.245 singulares",
        "detail": "Início da série histórica consolidada BCB/COSIF (2000-Q1), ponto inicial do painel de 114.814 observações.",
        "lane": "setor",
        "kind": "default",
        "sources": [
          {
            "path": "README.md",
            "line": 48,
            "end_line": 53
          }
        ]
      },
      {
        "id": "pico_setor",
        "at": "2007-12-31T12:00:00-03:00",
        "title": "Ápice: 1.403 singulares ativas",
        "detail": "Máximo histórico de cooperativas singulares no recorte antes do ciclo prolongado de fusões e incorporações.",
        "lane": "setor",
        "kind": "change",
        "sources": [
          {
            "path": "README.md",
            "line": 48,
            "end_line": 53
          }
        ]
      },
      {
        "id": "fold1_val",
        "at": "2019-01-01T12:00:00-03:00",
        "title": "Fold 1 CV (2019): AUC 0,824",
        "detail": "Treino 2000-2017 (91.348 obs.), purge em 2018 (3.778 obs.), validação em 2019 (3.558 obs.; 4,55% insolventes).",
        "lane": "cv",
        "kind": "action",
        "sources": [
          {
            "path": "src/modeling/config.py",
            "line": 34,
            "end_line": 38
          },
          {
            "path": "docs/apendice/apendice_e_validacao_cruzada_walk_forward.md",
            "line": 17,
            "end_line": 35
          }
        ]
      },
      {
        "id": "fold2_covid",
        "at": "2020-01-01T12:00:00-03:00",
        "title": "Fold 2 CV (2020 COVID): AUC 0,839",
        "detail": "Treino 2000-2018 (95.126 obs.), purge em 2019, validação no choque da pandemia (3.421 obs.; PR-AUC 0,238).",
        "lane": "cv",
        "kind": "alert",
        "sources": [
          {
            "path": "docs/apendice/apendice_e_validacao_cruzada_walk_forward.md",
            "line": 20,
            "end_line": 36
          }
        ]
      },
      {
        "id": "cutoff_treino",
        "at": "2020-12-31T12:00:00-03:00",
        "title": "Corte Treino Final (2020-Q4)",
        "detail": "Fim do bloco de treinamento final (102.105 obs., 88,93%) e limite estrito para estimação dos quantis de winsorização.",
        "lane": "cv",
        "kind": "change",
        "sources": [
          {
            "path": "src/modeling/config.py",
            "line": 24,
            "end_line": 27
          },
          {
            "path": "src/pearls/utils/winsorize.py",
            "line": 68,
            "end_line": 75
          }
        ]
      },
      {
        "id": "embargo_2021",
        "at": "2021-01-01T12:00:00-03:00",
        "title": "Embargo 4T (2021) + Fold 3 CV",
        "detail": "3.316 obs. (2,89%) excluídas do treino final e do teste para neutralizar o horizonte de 4 trimestres; no Fold 3 CV atingiu AUC 0,819.",
        "lane": "cv",
        "kind": "alert",
        "sources": [
          {
            "path": "src/modeling/config.py",
            "line": 22,
            "end_line": 27
          },
          {
            "path": "docs/apendice/apendice_e_validacao_cruzada_walk_forward.md",
            "line": 21,
            "end_line": 22
          }
        ]
      },
      {
        "id": "cmn_4966_pub",
        "at": "2021-11-25T12:00:00-03:00",
        "title": "Publicação Res. CMN 4.966/2021",
        "detail": "Normativa que redefine provisões de crédito no COSIF (convergência ao IFRS 9 — perda esperada).",
        "lane": "regulatorio",
        "kind": "change",
        "sources": [
          {
            "path": "README.md",
            "line": 50,
            "end_line": 53
          }
        ]
      },
      {
        "id": "holdout_inicio",
        "at": "2022-01-01T12:00:00-03:00",
        "title": "Holdout Out-of-Time (2022-2024)",
        "detail": "Início da partição intocada de avaliação final (9.393 obs., 8,18%, 255 insolvências sob aperto monetário).",
        "lane": "cv",
        "kind": "recovery",
        "sources": [
          {
            "path": "src/modeling/config.py",
            "line": 27,
            "end_line": 27
          },
          {
            "path": "docs/apendice/apendice_e_validacao_cruzada_walk_forward.md",
            "line": 22,
            "end_line": 35
          }
        ]
      },
      {
        "id": "fim_serie",
        "at": "2024-12-31T12:00:00-03:00",
        "title": "Fim da amostra: 753 singulares",
        "detail": "Encerramento do holdout 2024-Q4 com AUC-ROC 0,837, PR-AUC 0,205 e redução de 14,5% no custo regulatório.",
        "lane": "setor",
        "kind": "default",
        "sources": [
          {
            "path": "docs/apendice/apendice_d_matrizes_confusao_custo_erro.md",
            "line": 25,
            "end_line": 74
          }
        ]
      },
      {
        "id": "cmn_4966_vigencia",
        "at": "2025-01-01T12:00:00-03:00",
        "title": "Vigência CMN 4.966 (IFRS 9)",
        "detail": "Quebra estrutural contábil (perda incorrida → perda esperada): registros de 2025+ são excluídos para impedir concept drift.",
        "lane": "regulatorio",
        "kind": "alert",
        "sources": [
          {
            "path": "README.md",
            "line": 50,
            "end_line": 53
          }
        ]
      }
    ],
    "cards": [
      {
        "dot": "emerald",
        "title": "Estabilidade Entre Regimes Macroeconômicos",
        "items": [
          "Fold 1 (2019 pré-pandemia): AUC 0,824 | Fold 2 (2020 COVID): AUC 0,839 | Fold 3 (2021): AUC 0,819",
          "Média CV (0,827 +/- 0,011) converge para o Holdout 2022-2024 (0,837) sem degradação"
        ]
      },
      {
        "dot": "rose",
        "title": "Fronteiras Temporais Inegociáveis",
        "items": [
          "Embargo 2021 (4 trimestres): bloqueia vazamento do alvo de 12 meses entre treino e teste",
          "Corte em 2024-Q4: preserva homogeneidade sob Res. CMN 2.682/1999 antes do IFRS 9 (2025)"
        ]
      }
    ],
    "meta": {
      "title": "Cronologia das Janelas Temporais, Walk-Forward CV e Marco CMN 4.966",
      "evidence": "observed",
      "timezone": "America/Sao_Paulo"
    }
  },
  "pearls": {
    "diagram_type": "tree",
    "layout": {
      "direction": "right",
      "gapX": 44,
      "gapY": 24
    },
    "nodes": [
      {
        "id": "pearls_root",
        "label": "Sistema PEARLS (36)",
        "sublabel": "6 pilares canônicos",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 12,
            "end_line": 65,
            "label": "PEARLS_GROUPS"
          }
        ],
        "detail": "Lista canônica `PEARLS_FEATURES` (36 indicadores) organizada nos 6 pilares de `PEARLS_GROUPS`. E8_proxy e S8_proxy são omitidos por redundância com E7_proxy e S7_proxy."
      },
      {
        "id": "pilar_P",
        "parent": "pearls_root",
        "label": "P — Proteção (4)",
        "sublabel": "SHAP 6,25% | 2 proxies",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 13,
            "end_line": 18,
            "label": "Grupo P"
          },
          {
            "path": "docs/apendice/apendice_g_ranking_shap_importancia_variaveis.md",
            "line": 74,
            "end_line": 82,
            "label": "SHAP por pilar"
          }
        ],
        "detail": "Avalia suficiência de provisões, perdas e margem de solvência ampliada."
      },
      {
        "id": "pearls_P1",
        "parent": "pilar_P",
        "label": "pearls_P1",
        "sublabel": "Prov. / Inad. >12m | SHAP 0,93%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 14,
            "end_line": 14
          }
        ],
        "detail": "Cobertura de inadimplência longa (> 12m); depende de subconta de atraso no IF.Data."
      },
      {
        "id": "pearls_P2",
        "parent": "pilar_P",
        "label": "pearls_P2",
        "sublabel": "Prov. / Inad. 1-12m | SHAP 0,32%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 15,
            "end_line": 15
          }
        ],
        "detail": "Cobertura de inadimplência curta (1 a 12 meses); parcial quando faltam buckets."
      },
      {
        "id": "pearls_P4_proxy",
        "parent": "pilar_P",
        "label": "pearls_P4_proxy",
        "sublabel": "Δ Provisão / Cart. | lag1 | 1,74%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 16,
            "end_line": 16
          }
        ],
        "detail": "Proxy de estresse de perdas via variação trimestral de provisão sobre carteira média."
      },
      {
        "id": "pearls_P6_proxy",
        "parent": "pilar_P",
        "label": "pearls_P6_proxy",
        "sublabel": "Solvência ampl. | SHAP 3,26%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 17,
            "end_line": 17
          }
        ],
        "detail": "Margem de solvência simplificada com ativo ajustado, passivo exigível e depósitos."
      },
      {
        "id": "pilar_E",
        "parent": "pearls_root",
        "label": "E — Estrutura (7)",
        "sublabel": "SHAP 21,51% | E8 omitido",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 19,
            "end_line": 27,
            "label": "Grupo E"
          },
          {
            "path": "docs/apendice/apendice_g_ranking_shap_importancia_variaveis.md",
            "line": 74,
            "end_line": 82,
            "label": "SHAP por pilar"
          }
        ],
        "detail": "Mede composição de ativos produtivos, captações e capital próprio sobre o Ativo Total."
      },
      {
        "id": "pearls_E1",
        "parent": "pilar_E",
        "label": "pearls_E1",
        "sublabel": "Crédito Líq. / Ativo | SHAP 2,77%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 20,
            "end_line": 20
          }
        ],
        "detail": "Participação da carteira de crédito líquida de provisão no ativo total (efeito não linear)."
      },
      {
        "id": "pearls_E2",
        "parent": "pilar_E",
        "label": "pearls_E2",
        "sublabel": "Aplic. Interfin. / Ativo | 0,10%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 21,
            "end_line": 21
          }
        ],
        "detail": "Proporção de aplicações interfinanceiras de liquidez no ativo total."
      },
      {
        "id": "pearls_E3",
        "parent": "pilar_E",
        "label": "pearls_E3",
        "sublabel": "TVM / Ativo | Top 3 | 7,84%",
        "emphasis": true,
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 22,
            "end_line": 22
          },
          {
            "path": "docs/apendice/apendice_g_ranking_shap_importancia_variaveis.md",
            "line": 32,
            "end_line": 32
          }
        ],
        "detail": "3º maior driver SHAP (7,84%): alocação em títulos e valores mobiliários com forte interação com margem bruta."
      },
      {
        "id": "pearls_E4",
        "parent": "pilar_E",
        "label": "pearls_E4",
        "sublabel": "Inv. Não Fin. | constante 0",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 23,
            "end_line": 23
          }
        ],
        "detail": "Premissa constante igual a 0,0 na base pública (SHAP 0,00%)."
      },
      {
        "id": "pearls_E5",
        "parent": "pilar_E",
        "label": "pearls_E5",
        "sublabel": "Dep. Membros / Ativo | 4,50%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 24,
            "end_line": 24
          }
        ],
        "detail": "7º no SHAP (4,50%): estabilidade de funding próprio via depósitos dos associados."
      },
      {
        "id": "pearls_E6",
        "parent": "pilar_E",
        "label": "pearls_E6",
        "sublabel": "Empr. Repasses / Ativo | 0,89%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 25,
            "end_line": 25
          }
        ],
        "detail": "Dependência de obrigações por empréstimos e repasses externos."
      },
      {
        "id": "pearls_E7_proxy",
        "parent": "pilar_E",
        "label": "pearls_E7_proxy",
        "sublabel": "PL / Ativo | Top 5 | 5,50%",
        "emphasis": true,
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 26,
            "end_line": 26
          },
          {
            "path": "docs/apendice/apendice_g_ranking_shap_importancia_variaveis.md",
            "line": 34,
            "end_line": 34
          }
        ],
        "detail": "5º no SHAP (5,50%): amortecedor de capital próprio contra perdas inesperadas."
      },
      {
        "id": "pilar_A",
        "parent": "pearls_root",
        "label": "A — Qualidade (3)",
        "sublabel": "SHAP 8,06% | 2 proxies",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 28,
            "end_line": 32,
            "label": "Grupo A"
          },
          {
            "path": "docs/apendice/apendice_g_ranking_shap_importancia_variaveis.md",
            "line": 74,
            "end_line": 82,
            "label": "SHAP por pilar"
          }
        ],
        "detail": "Captura intensidade de provisionamento e peso dos ativos não geradores de renda."
      },
      {
        "id": "pearls_A1_proxy",
        "parent": "pilar_A",
        "label": "pearls_A1_proxy",
        "sublabel": "Provisão / Cart. Bruta | 2,87%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 29,
            "end_line": 29
          }
        ],
        "detail": "Intensidade de provisionamento como proxy de risco percebido na carteira."
      },
      {
        "id": "pearls_A2",
        "parent": "pilar_A",
        "label": "pearls_A2",
        "sublabel": "Ativ. Não Ger. / Ativo | 0,34%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 30,
            "end_line": 30
          }
        ],
        "detail": "Peso de disponibilidades, permanente líquido e outros ativos realizáveis improdutivos."
      },
      {
        "id": "pearls_A3_proxy",
        "parent": "pilar_A",
        "label": "pearls_A3_proxy",
        "sublabel": "Financ. Não Ger. | Top 6 | 4,80%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 31,
            "end_line": 31
          }
        ],
        "detail": "6º no SHAP (4,80%): cobertura de ativos não rentáveis por capital e recursos sem custo."
      },
      {
        "id": "pilar_R",
        "parent": "pearls_root",
        "label": "R — Retornos & Custos (11)",
        "sublabel": "SHAP 41,12% | 9 winsor.",
        "emphasis": true,
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 33,
            "end_line": 45,
            "label": "Grupo R"
          },
          {
            "path": "docs/apendice/apendice_g_ranking_shap_importancia_variaveis.md",
            "line": 74,
            "end_line": 82,
            "label": "SHAP por pilar"
          }
        ],
        "detail": "Pilar dominante (41,12% do SHAP): fluxos DRE divididos pela média de estoques em t e t-1 (_lag1)."
      },
      {
        "id": "pearls_R1",
        "parent": "pilar_R",
        "label": "pearls_R1",
        "sublabel": "Rend. Crédito | lag1, W | 3,39%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 34,
            "end_line": 34
          }
        ],
        "detail": "Rendas de operações de crédito sobre média da carteira líquida (winsorizado 1%-99%)."
      },
      {
        "id": "pearls_R2",
        "parent": "pilar_R",
        "label": "pearls_R2",
        "sublabel": "Rend. Interfin. | lag1, W | 0,02%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 35,
            "end_line": 35
          }
        ],
        "detail": "Rendimento de aplicações interfinanceiras (winsorizado 1%-99%)."
      },
      {
        "id": "pearls_R3",
        "parent": "pilar_R",
        "label": "pearls_R3",
        "sublabel": "Rend. TVM | lag1, W | 0,46%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 36,
            "end_line": 36
          }
        ],
        "detail": "Rendimento líquido de títulos e valores mobiliários (winsorizado 1%-99%)."
      },
      {
        "id": "pearls_R5",
        "parent": "pilar_R",
        "label": "pearls_R5",
        "sublabel": "Custo Captação | Top 4 | W | 5,60%",
        "emphasis": true,
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 37,
            "end_line": 37
          },
          {
            "path": "docs/apendice/apendice_g_ranking_shap_importancia_variaveis.md",
            "line": 33,
            "end_line": 33
          }
        ],
        "detail": "4º no SHAP (5,60%): custo de remuneração de depósitos sobre média de depósitos de membros (winsorizado)."
      },
      {
        "id": "pearls_R6",
        "parent": "pilar_R",
        "label": "pearls_R6",
        "sublabel": "Custo Repasses | Top 10 | W | 4,30%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 38,
            "end_line": 38
          }
        ],
        "detail": "10º no SHAP (4,30%): custo de obrigações por empréstimos e repasses (winsorizado)."
      },
      {
        "id": "pearls_R8",
        "parent": "pilar_R",
        "label": "pearls_R8",
        "sublabel": "Margem Bruta | lag1, W | 0,58%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 39,
            "end_line": 39
          }
        ],
        "detail": "Resultado de intermediação ajustado por provisão sobre ativo médio (winsorizado)."
      },
      {
        "id": "pearls_R9",
        "parent": "pilar_R",
        "label": "pearls_R9",
        "sublabel": "Desp. Adm/Pess. | Top 2 | W | 12,28%",
        "emphasis": true,
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 40,
            "end_line": 40
          },
          {
            "path": "docs/apendice/apendice_g_ranking_shap_importancia_variaveis.md",
            "line": 31,
            "end_line": 31
          }
        ],
        "detail": "2º maior driver SHAP (12,28%): despesas de pessoal, administrativas e tributárias sobre ativo médio (winsorizado)."
      },
      {
        "id": "pearls_R10",
        "parent": "pilar_R",
        "label": "pearls_R10",
        "sublabel": "Desp. Provisão DRE | lag1 | 0,27%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 41,
            "end_line": 41
          }
        ],
        "detail": "Carga imediata de despesas de provisão no DRE sobre ativo médio."
      },
      {
        "id": "pearls_R11",
        "parent": "pilar_R",
        "label": "pearls_R11",
        "sublabel": "Res. Não Operac. / Ativo | lag1",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 42,
            "end_line": 42
          }
        ],
        "detail": "Resultado não operacional sobre média do ativo total."
      },
      {
        "id": "pearls_R12",
        "parent": "pilar_R",
        "label": "pearls_R12",
        "sublabel": "ROA Líquido | Top 1 | W | 12,79%",
        "emphasis": true,
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 43,
            "end_line": 43
          },
          {
            "path": "docs/apendice/apendice_g_ranking_shap_importancia_variaveis.md",
            "line": 30,
            "end_line": 30
          }
        ],
        "detail": "1º maior driver SHAP (12,79%): lucro líquido sobre ativo médio (winsorizado); ROA negativo dispara risco de insolvência."
      },
      {
        "id": "pearls_R13_proxy",
        "parent": "pilar_R",
        "label": "pearls_R13_proxy",
        "sublabel": "ROE Proxy | lag1, W | 1,29%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 44,
            "end_line": 44
          }
        ],
        "detail": "Lucro líquido sobre patrimônio líquido médio (winsorizado 1%-99%)."
      },
      {
        "id": "pilar_L",
        "parent": "pearls_root",
        "label": "L — Liquidez (3)",
        "sublabel": "SHAP 6,22% | 1 proxy",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 46,
            "end_line": 50,
            "label": "Grupo L"
          },
          {
            "path": "docs/apendice/apendice_g_ranking_shap_importancia_variaveis.md",
            "line": 74,
            "end_line": 82,
            "label": "SHAP por pilar"
          }
        ],
        "detail": "Menor peso isolado no SHAP (6,22%) porque Centrais e Confederações atuam como colchão sistêmico de liquidez."
      },
      {
        "id": "pearls_L1",
        "parent": "pilar_L",
        "label": "pearls_L1",
        "sublabel": "(Aplic.+Disp.) / Dep. | 1,20%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 47,
            "end_line": 47
          }
        ],
        "detail": "Cobertura de liquidez imediata sobre depósitos de membros."
      },
      {
        "id": "pearls_L2_proxy",
        "parent": "pilar_L",
        "label": "pearls_L2_proxy",
        "sublabel": "Reservas 10% / Dep. | 1,97%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 48,
            "end_line": 48
          }
        ],
        "detail": "Proxy de reservas de liquidez (fração 0,1 das aplicações interfinanceiras sobre depósitos)."
      },
      {
        "id": "pearls_L3",
        "parent": "pilar_L",
        "label": "pearls_L3",
        "sublabel": "Disponib. / Ativo | 3,05%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 49,
            "end_line": 49
          }
        ],
        "detail": "Proporção de caixa imediato ocioso sobre o ativo total."
      },
      {
        "id": "pilar_S",
        "parent": "pearls_root",
        "label": "S — Crescimento (8)",
        "sublabel": "SHAP 16,85% | 6 winsor.",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 51,
            "end_line": 60,
            "label": "Grupo S"
          },
          {
            "path": "docs/apendice/apendice_g_ranking_shap_importancia_variaveis.md",
            "line": 74,
            "end_line": 82,
            "label": "SHAP por pilar"
          }
        ],
        "detail": "Variações trimestrais (x_t / x_{t-1} - 1) com _lag1 por instituição; S8_proxy omitido por redundância."
      },
      {
        "id": "pearls_S1",
        "parent": "pilar_S",
        "label": "pearls_S1",
        "sublabel": "Δ Crédito Líq. | lag1, W | 2,37%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 52,
            "end_line": 52
          }
        ],
        "detail": "Crescimento ou contração da carteira de crédito líquida (winsorizado)."
      },
      {
        "id": "pearls_S2",
        "parent": "pilar_S",
        "label": "pearls_S2",
        "sublabel": "Δ Aplic. Interfin. | lag1, W | 0,09%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 53,
            "end_line": 53
          }
        ],
        "detail": "Variação das aplicações interfinanceiras de liquidez (winsorizado)."
      },
      {
        "id": "pearls_S3",
        "parent": "pilar_S",
        "label": "pearls_S3",
        "sublabel": "Δ TVM | lag1, W | 0,84%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 54,
            "end_line": 54
          }
        ],
        "detail": "Variação de títulos e valores mobiliários e derivativos (winsorizado)."
      },
      {
        "id": "pearls_S4",
        "parent": "pilar_S",
        "label": "pearls_S4",
        "sublabel": "Δ Inv. Não Fin. | constante 0",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 55,
            "end_line": 55
          }
        ],
        "detail": "Premissa constante igual a 0,0 na base pública (SHAP 0,00%)."
      },
      {
        "id": "pearls_S5",
        "parent": "pilar_S",
        "label": "pearls_S5",
        "sublabel": "Δ Depósitos | lag1, W | 3,52%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 56,
            "end_line": 56
          }
        ],
        "detail": "Fuga silenciosa de depósitos antecipa crise de confiança (winsorizado)."
      },
      {
        "id": "pearls_S6",
        "parent": "pilar_S",
        "label": "pearls_S6",
        "sublabel": "Δ Empr. Repasses | lag1, W | 1,27%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 57,
            "end_line": 57
          }
        ],
        "detail": "Crescimento de captações externas e repasses (winsorizado)."
      },
      {
        "id": "pearls_S7_proxy",
        "parent": "pilar_S",
        "label": "pearls_S7_proxy",
        "sublabel": "Δ PL | Top 8 | lag1 | 4,40%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 58,
            "end_line": 58
          }
        ],
        "detail": "8º no SHAP (4,40%): descapitalização contínua reflete perda de sobras e saída de sócios."
      },
      {
        "id": "pearls_S11",
        "parent": "pilar_S",
        "label": "pearls_S11",
        "sublabel": "Δ Ativo Total | Top 9 | W | 4,40%",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 59,
            "end_line": 59
          }
        ],
        "detail": "9º no SHAP (4,40%): encolhimento de balanço ou expansão descontrolada elevam risco (winsorizado)."
      }
    ],
    "cards": [
      {
        "dot": "cyan",
        "title": "Hierarquia de Poder Preditivo (TreeSHAP)",
        "items": [
          "R (41,12%) + E (21,51%) + S (16,85%) respondem por 79,48% da decisão do XGBoost",
          "pearls_R12 (12,79%) e pearls_R9 (12,28%) somam sozinhas 25,07% da importância total",
          "Liquidez (L: 6,22%) pesa pouco isoladamente pelo papel centralizador das Centrais"
        ]
      },
      {
        "dot": "emerald",
        "title": "Legenda de Tratamento (W e lag1)",
        "items": [
          "W: 15 indicadores R/S winsorizados em 1%-99% com quantis ajustados só até 2020-Q4",
          "lag1: estoques defasados por entidade para médias (t, t-1) em R e variações em S",
          "Divisão segura gera NaN em denominador zero; ausência de coluna gera NaN (nunca zero)"
        ]
      },
      {
        "dot": "amber",
        "title": "Proxies, Invariantes e Exclusões",
        "items": [
          "pearls_E8_proxy e pearls_S8_proxy não são materializados por redundância com E7/S7",
          "pearls_E4 e pearls_S4 são constantes 0,0 na base pública (impacto SHAP 0,00%)",
          "Sufixo _proxy documenta adaptações necessárias à granularidade do IF.Data BCB"
        ]
      }
    ],
    "meta": {
      "title": "Taxonomia dos 36 Indicadores PEARLS (Pilares, Proxies, Lags e TreeSHAP)"
    }
  },
  "modelo": {
    "diagram_type": "workflow",
    "layout": {
      "mode": "auto"
    },
    "lanes": [
      {
        "id": "prep",
        "label": "Dados & Pré-processamento"
      },
      {
        "id": "train",
        "label": "Otimização & Modelo XGBoost"
      },
      {
        "id": "decision",
        "label": "Calibração, Teste & XAI"
      },
      {
        "id": "ex",
        "label": "Guardas & Fallbacks",
        "variant": "exception"
      }
    ],
    "phases": [
      {
        "id": "fase_prep",
        "label": "1. Partição & Transformação",
        "nodeIds": [
          "split_purgado",
          "pipe_transform",
          "embargo_drop"
        ]
      },
      {
        "id": "fase_treino",
        "label": "2. Tuning & Duplo Refit XGBoost",
        "variant": "emphasis",
        "nodeIds": [
          "optuna_tpe",
          "xgb_ensemble",
          "trial_fallback",
          "cuda_fallback"
        ]
      },
      {
        "id": "fase_decisao",
        "label": "3. Decisão 10:1, Holdout & XAI",
        "variant": "dashed",
        "nodeIds": [
          "calib_limiar",
          "eval_oot",
          "shap_ews"
        ]
      }
    ],
    "mainPath": [
      "split_purgado",
      "pipe_transform",
      "optuna_tpe",
      "xgb_ensemble",
      "calib_limiar",
      "eval_oot",
      "shap_ews"
    ],
    "nodes": [
      {
        "id": "split_purgado",
        "lane": "prep",
        "type": "security",
        "icon": "calendar",
        "label": "Split Purgado",
        "sublabel": "Treino | Gap | Teste",
        "tag": "2000-2024",
        "sources": [
          {
            "path": "src/modeling/data/split.py",
            "line": 89,
            "end_line": 177,
            "label": "PurgedWalkForwardSplit"
          },
          {
            "path": "src/modeling/orchestration/splits.py",
            "line": 20,
            "end_line": 55,
            "label": "build_train_val"
          }
        ],
        "detail": "`PurgedWalkForwardSplit` separa `X_train` (até 2020-Q4, 102.105 obs.) de `X_test` (2022-Q1+, 9.393 obs.) e `temporal_train_val_split_for_threshold` cria `X_fit` e `X_val` com gap interno de 4 trimestres.",
        "explanation": "O particionamento temporal garante zero vazamento: o embargo de 4 trimestres (2021) corresponde exatamente à janela de antecipação da insolvência (12 meses). No modo A (fast_mode), WalkForwardPurgedSplit usa 3 folds expansivos (2019, 2020 e 2021) para validação cruzada."
      },
      {
        "id": "pipe_transform",
        "lane": "prep",
        "type": "backend",
        "icon": "filter",
        "label": "Pipeline Sklearn",
        "sublabel": "Clean → Impute → Scale",
        "tag": "36 PEARLS",
        "sources": [
          {
            "path": "src/modeling/pipeline/builder.py",
            "line": 11,
            "end_line": 126,
            "label": "build_pipeline"
          },
          {
            "path": "src/modeling/features/reduction.py",
            "line": 65,
            "end_line": 80,
            "label": "FeatureReducer"
          }
        ],
        "detail": "`build_pipeline` aplica `CleanFeaturesTransformer` (whitelist `PEARLS_FEATURES`, remove colunas 100% nulas), `SimpleImputer` (mediana ajustada no treino), `StandardScaler` e `ConfigurableFeatureReducer` opcional.",
        "explanation": "Encapsula toda transformação numérica dentro do ajuste do treino, impedindo vazamento de medianas ou desvios-padrão do futuro. Garante pipeline padronizado para comparar logistic, tree, random_forest, xgboost e gam (opt-in) sob a mesma matriz."
      },
      {
        "id": "optuna_tpe",
        "lane": "train",
        "type": "backend",
        "icon": "search",
        "label": "Optuna TPE",
        "sublabel": "50 trials (seed 42)",
        "tag": "Modo B",
        "sources": [
          {
            "path": "src/modeling/orchestration/runner.py",
            "line": 249,
            "end_line": 276,
            "label": "Loop Optuna"
          },
          {
            "path": "src/modeling/models/xgboost_wrapper.py",
            "line": 110,
            "end_line": 125,
            "label": "Espaço XGBoost"
          },
          {
            "path": "src/modeling/orchestration/config.py",
            "line": 27,
            "end_line": 79,
            "label": "OrchestrationConfig"
          }
        ],
        "detail": "`TPESampler` otimiza `n_estimators` [50, 200], `max_depth` [3, 8], `learning_rate` [0,01; 0,20] e `scale_pos_weight` [1,0; 15,0], maximizando a métrica de limiar (negativo de `cost` 10:1) em `X_val`.",
        "explanation": "Substitui SMOTE por aprendizado sensível ao custo via scale_pos_weight na função de perda binária. A busca Bayesiana convergiu para árvores rasas e taxa de aprendizado conservadora (max_depth=3, learning_rate=0,0994, n_estimators=108, scale_pos_weight=4,11), evitando overfitting."
      },
      {
        "id": "xgb_ensemble",
        "lane": "train",
        "type": "backend",
        "icon": "ai",
        "label": "XGBoost & Refit",
        "sublabel": "108 árv. | prof. 3",
        "tag": "spw 4,11",
        "sources": [
          {
            "path": "src/modeling/models/xgboost_wrapper.py",
            "line": 30,
            "end_line": 108,
            "label": "GPUXGBoostClassifier"
          },
          {
            "path": "src/modeling/orchestration/runner.py",
            "line": 127,
            "end_line": 173,
            "label": "_fit_best_stable_models"
          },
          {
            "path": "src/modeling/orchestration/runner.py",
            "line": 277,
            "end_line": 292,
            "label": "Duplo refit"
          }
        ],
        "detail": "`GPUXGBoostClassifier` (hist, CUDA/CPU) treina 108 árvores rasas (prof. 3, L2) e `_fit_best_stable_models` executa duplo refit limpo: `model_for_threshold` em `X_fit` (pontua `X_val`) e `model_final` em `X_train` (pontua `X_test`).",
        "explanation": "Cada árvore sequencial corrige os resíduos de log-odds das anteriores: L(t) = Σ l(y, ŷ) + γT + (λ/2)||ω||². A profundidade 3 captura interações bivariadas e trivariadas entre pilares PEARLS sem memorizar ruído. O duplo refit garante limiar estritamente out-of-sample (X_val) enquanto model_final aproveita 100% do treino até 2020-Q4."
      },
      {
        "id": "calib_limiar",
        "lane": "decision",
        "type": "backend",
        "icon": "decision",
        "label": "Calibração 10:1",
        "sublabel": "min 10*FN + 1*FP",
        "tag": "τ = 0,2962",
        "sources": [
          {
            "path": "src/modeling/evaluation/metrics.py",
            "line": 108,
            "end_line": 155,
            "label": "optimize_threshold"
          },
          {
            "path": "src/modeling/evaluation/metrics.py",
            "line": 283,
            "end_line": 312,
            "label": "evaluate_test"
          }
        ],
        "detail": "`optimize_threshold` testa cada probabilidade única em `y_probs_val` minimizando o custo assimétrico (`cost_ratio` = 10), fixando limiar 0,2962 no XGBoost (vs 0,5924 na Regressão Logística).",
        "explanation": "Reflete a assimetria prudencial: omitir uma cooperativa prestes a quebrar (FN, risco sistêmico e acionamento do FGCoop) pesa 10 vezes mais que disparar uma auditoria preventiva excedente (FP). O corte é congelado antes de ver o teste."
      },
      {
        "id": "eval_oot",
        "lane": "decision",
        "type": "backend",
        "icon": "chart",
        "label": "Holdout 22-24",
        "sublabel": "AUC 0,837 | PR 0,205",
        "tag": "Custo 1.791",
        "sources": [
          {
            "path": "src/modeling/evaluation/metrics.py",
            "line": 355,
            "end_line": 420,
            "label": "evaluate_model"
          },
          {
            "path": "docs/apendice/apendice_d_matrizes_confusao_custo_erro.md",
            "line": 25,
            "end_line": 74,
            "label": "Matrizes de Confusão"
          },
          {
            "path": "docs/apendice/apendice_e_validacao_cruzada_walk_forward.md",
            "line": 30,
            "end_line": 72,
            "label": "Estabilidade CV"
          }
        ],
        "detail": "`evaluate_model` aplica o corte fixo em 9.393 obs. (255 insolvências): VP=105, FN=150, FP=291, VN=8.847, Recall 41,2%, Precisão 26,5%, F2 0,371, MCC 0,307 e Custo 1.791 (-14,5% vs Logística 2.094).",
        "explanation": "Sem overfitting: na CV walk-forward (folds 2019, 2020 e 2021) a AUC média foi 0,827 +/- 0,011 (F1 0,321; MCC 0,306), praticamente igual ao teste out-of-time (AUC 0,837; F1 0,323; MCC 0,307). Supera a Regressão Logística em 8 de 10 métricas e antecipa +36 insolvências reais (+52,2%)."
      },
      {
        "id": "shap_ews",
        "lane": "decision",
        "type": "frontend",
        "icon": "brain",
        "label": "TreeSHAP & EWS",
        "sublabel": "f(x) → 4 faixas",
        "tag": "BCB / FGCoop",
        "sources": [
          {
            "path": "docs/apendice/apendice_g_ranking_shap_importancia_variaveis.md",
            "line": 9,
            "end_line": 97,
            "label": "TreeSHAP Global"
          },
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 47,
            "end_line": 87,
            "label": "Faixas EWS"
          }
        ],
        "detail": "Decompõe o log-odds (base -1,647 + soma dos valores de Shapley) destacando Pilar R (41,12%: `pearls_R12` 12,79%, `pearls_R9` 12,28%), E (21,51%) e S (16,85%), e classifica o risco em 4 faixas EWS.",
        "explanation": "Explica cada alerta individualmente: no caso auditado (Comlurb, risco 84,93%), o score sai do valor-base -1,647 até +1,729 impulsionado por ROA negativo (R12=-0,228), contração de crédito (S1=-2,756) e queda de PL (S7_proxy=-0,518). A probabilidade final aciona Regular (<0,20), Amarelo (0,20-0,40), Laranja (0,40-0,70) ou Vermelho (>=0,70)."
      },
      {
        "id": "embargo_drop",
        "lane": "ex",
        "type": "security",
        "icon": "stop",
        "label": "Embargo 2021",
        "sublabel": "3.316 obs. fora",
        "tag": "purge 4T",
        "sources": [
          {
            "path": "src/modeling/data/split.py",
            "line": 40,
            "end_line": 86,
            "label": "Validação do gap"
          },
          {
            "path": "src/modeling/data/split.py",
            "line": 158,
            "end_line": 177,
            "label": "Máscara do embargo"
          },
          {
            "path": "src/modeling/config.py",
            "line": 22,
            "end_line": 27,
            "label": "Cortes temporais"
          }
        ],
        "detail": "`gap_mask` descarta 2021-Q1 a 2021-Q4 (`GAP_START` a `GAP_END`) do treino e do teste, exigindo `expected_gap_quarters` = 4 em `validate_purged_holdout_quarters`.",
        "explanation": "Descarte terminal obrigatório. Como o rótulo de 2020-Q4 observa eventos até 2021-Q4, eliminar 2021 evita sobreposição de horizontes e bloqueia vazamento temporal."
      },
      {
        "id": "trial_fallback",
        "lane": "ex",
        "type": "security",
        "icon": "failure",
        "label": "Fallback Trial",
        "sublabel": "-inf / próx. trial",
        "tag": "resiliência",
        "sources": [
          {
            "path": "src/modeling/orchestration/runner.py",
            "line": 127,
            "end_line": 172,
            "label": "Refit resiliente"
          },
          {
            "path": "src/modeling/orchestration/runner.py",
            "line": 249,
            "end_line": 270,
            "label": "Falha no trial"
          }
        ],
        "detail": "Exceção durante `objective` retorna -inf no Optuna; se o melhor trial falhar no refit final, `_fit_best_stable_models` itera `_iter_ranked_trial_params` até achar o melhor trial estável.",
        "explanation": "Assegura continuidade do experimento mesmo quando uma combinação extrema de hiperparâmetros gera erro numérico durante o ajuste."
      },
      {
        "id": "cuda_fallback",
        "lane": "ex",
        "type": "security",
        "icon": "sync",
        "label": "Fallback CPU",
        "sublabel": "CUDA → hist CPU",
        "tag": "recovery",
        "sources": [
          {
            "path": "src/modeling/models/xgboost_wrapper.py",
            "line": 15,
            "end_line": 85,
            "label": "Fallback CUDA->CPU"
          }
        ],
        "detail": "Quando `_looks_like_cuda_failure` detecta erro de GPU em `fit`, `GPUXGBoostClassifier` reconfigura `XGB_CPU_PARAMS` (`device` cpu) e repete o treino automaticamente.",
        "explanation": "Permite reproduzir exatamente o mesmo algoritmo em ambientes com GPU CUDA ou apenas CPU (laptops e CI) sem alterar o código de chamada."
      }
    ],
    "edges": [
      {
        "id": "e_split_pipe",
        "from": "split_purgado",
        "to": "pipe_transform",
        "label": "X_fit / X_train",
        "variant": "emphasis",
        "role": "main",
        "citations": [
          {
            "path": "src/modeling/orchestration/runner.py",
            "line": 200,
            "end_line": 216,
            "label": "Partições de treino"
          }
        ],
        "detail": "Encaminha `X_fit`, `y_fit` (ajuste) e `X_train`, `y_train` (treino completo até 2020-Q4) para o pipeline."
      },
      {
        "id": "e_split_embargo",
        "from": "split_purgado",
        "to": "embargo_drop",
        "label": "2021 fora",
        "variant": "security",
        "role": "error",
        "condition": "2021-Q1 <= data_base <= 2021-Q4",
        "citations": [
          {
            "path": "src/modeling/data/split.py",
            "line": 160,
            "end_line": 176,
            "label": "Purge 2021"
          }
        ],
        "detail": "Remove 3.316 observações da zona de `gap_mask` para zerar sobreposição com a janela de 4 trimestres."
      },
      {
        "id": "e_pipe_optuna",
        "from": "pipe_transform",
        "to": "optuna_tpe",
        "label": "matriz PEARLS",
        "variant": "emphasis",
        "role": "main",
        "citations": [
          {
            "path": "src/modeling/orchestration/runner.py",
            "line": 249,
            "end_line": 258,
            "label": "Pipeline por trial"
          }
        ],
        "detail": "Cada `trial` monta um pipeline limpo e isolado ajustado somente no bloco de treino do estudo."
      },
      {
        "id": "e_optuna_xgb",
        "from": "optuna_tpe",
        "to": "xgb_ensemble",
        "label": "melhor trial",
        "variant": "emphasis",
        "role": "main",
        "citations": [
          {
            "path": "src/modeling/orchestration/runner.py",
            "line": 250,
            "end_line": 288,
            "label": "TPE e refit campeão"
          }
        ],
        "detail": "Testa `params` amostrados pelo TPE em `X_val` e entrega `best_params` para o duplo refit em `_fit_best_stable_models`."
      },
      {
        "id": "e_optuna_fallback",
        "from": "optuna_tpe",
        "to": "trial_fallback",
        "label": "erro trial",
        "variant": "security",
        "role": "error",
        "condition": "exceção no fit/score",
        "citations": [
          {
            "path": "src/modeling/orchestration/runner.py",
            "line": 267,
            "end_line": 270,
            "label": "Captura de erro"
          }
        ],
        "detail": "Descarta o trial com falha atribuindo -inf para impedir sua seleção no ranking."
      },
      {
        "id": "e_trial_next",
        "from": "trial_fallback",
        "to": "xgb_ensemble",
        "label": "próx. trial",
        "variant": "dashed",
        "role": "branch",
        "citations": [
          {
            "path": "src/modeling/orchestration/runner.py",
            "line": 127,
            "end_line": 164,
            "label": "Seleção estável"
          },
          {
            "path": "src/modeling/orchestration/runner.py",
            "line": 267,
            "end_line": 275,
            "label": "Próximo trial"
          }
        ],
        "detail": "Retorna -inf no Optuna para testar o próximo `trial` válido; no refit, `_fit_best_stable_models` avança no ranking se necessário."
      },
      {
        "id": "e_xgb_cuda",
        "from": "xgb_ensemble",
        "to": "cuda_fallback",
        "label": "falha CUDA",
        "variant": "security",
        "role": "error",
        "condition": "erro de GPU/driver",
        "citations": [
          {
            "path": "src/modeling/models/xgboost_wrapper.py",
            "line": 73,
            "end_line": 83,
            "label": "Captura CUDA"
          }
        ],
        "detail": "Intercepta erro de GPU em `fit` quando `_looks_like_cuda_failure` é verdadeiro e alterna para CPU."
      },
      {
        "id": "e_cuda_calib",
        "from": "cuda_fallback",
        "to": "calib_limiar",
        "label": "fit CPU ok",
        "variant": "dashed",
        "role": "branch",
        "citations": [
          {
            "path": "src/modeling/models/xgboost_wrapper.py",
            "line": 80,
            "end_line": 85,
            "label": "Reajuste CPU"
          }
        ],
        "detail": "Conclui o ajuste com `XGB_CPU_PARAMS` e entrega as probabilidades para a calibração do limiar."
      },
      {
        "id": "e_xgb_calib",
        "from": "xgb_ensemble",
        "to": "calib_limiar",
        "label": "y_probs_val",
        "variant": "emphasis",
        "role": "main",
        "citations": [
          {
            "path": "src/modeling/orchestration/runner.py",
            "line": 289,
            "end_line": 301,
            "label": "Probabilidades val"
          }
        ],
        "detail": "Envia `y_probs_val` (geradas fora da amostra por `model_for_threshold`) para calibrar o corte ótimo."
      },
      {
        "id": "e_xgb_eval",
        "from": "xgb_ensemble",
        "to": "eval_oot",
        "label": "y_probs_test",
        "variant": "dashed",
        "role": "branch",
        "citations": [
          {
            "path": "src/modeling/orchestration/runner.py",
            "line": 291,
            "end_line": 301,
            "label": "Probabilidades test"
          }
        ],
        "detail": "`model_final` pontua `X_test` (2022-2024) gerando `y_probs_test` para avaliação definitiva."
      },
      {
        "id": "e_calib_eval",
        "from": "calib_limiar",
        "to": "eval_oot",
        "label": "τ = 0,2962",
        "variant": "emphasis",
        "role": "main",
        "citations": [
          {
            "path": "src/modeling/evaluation/metrics.py",
            "line": 297,
            "end_line": 312,
            "label": "Corte congelado"
          }
        ],
        "detail": "Aplica `threshold` calibrado na validação sobre `y_probs_test` via `evaluate_model` sem reotimizar no teste."
      },
      {
        "id": "e_eval_shap",
        "from": "eval_oot",
        "to": "shap_ews",
        "label": "escore + XGB",
        "variant": "emphasis",
        "role": "main",
        "citations": [
          {
            "path": "docs/apendice/apendice_g_ranking_shap_importancia_variaveis.md",
            "line": 9,
            "end_line": 39,
            "label": "Cálculo TreeSHAP"
          },
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 47,
            "end_line": 75,
            "label": "Estratificação EWS"
          }
        ],
        "detail": "Combina a probabilidade contínua e a decomposição TreeSHAP em alertas auditáveis por faixa de risco."
      }
    ],
    "cards": [
      {
        "dot": "cyan",
        "title": "Hiperparâmetros Campeões (XGBoost)",
        "items": [
          "max_depth = 3 e learning_rate = 0,0994: árvores rasas e aprendizado gradual contra overfitting",
          "n_estimators = 108 e scale_pos_weight = 4,11: corrige desbalanceamento sem SMOTE",
          "CV Walk-Forward (2019-2021): AUC 0,827 +/- 0,011 vs Holdout 2022-2024: AUC 0,837"
        ]
      },
      {
        "dot": "emerald",
        "title": "XGBoost vs Regressão Logística (2022-2024)",
        "items": [
          "AUC-ROC: 0,837 vs 0,769 (+8,8%) | PR-AUC: 0,205 vs 0,143 (+43,4%, 7,6x acima do acaso)",
          "Recall: 41,2% (105/255 VP) vs 27,1% (69/255 VP) | Precisão: 26,5% vs 22,8%",
          "Custo Regulatório (10*FN + 1*FP): 1.791 vs 2.094 (-14,5%, +36 quebras antecipadas)"
        ]
      },
      {
        "dot": "rose",
        "title": "Como o Modelo Decide (TreeSHAP e EWS)",
        "items": [
          "Log-odds f(x) = base (-1,647) + Σφ_j; Pilar R soma 41,1% (R12 13,1% e R9 12,2%)",
          "Caso Comlurb (p = 84,93%): R12=-0,228, S1=-2,756 e S7_proxy=-0,518 levam f(x) a +1,729",
          "Faixas EWS: <0,20 Regular | 0,20-0,40 Amarelo | 0,40-0,70 Laranja | >=0,70 Vermelho"
        ]
      }
    ],
    "meta": {
      "title": "Arquitetura Interna e Comportamento do Modelo Preditivo (XGBoost EWS)",
      "legend": {
        "entries": {
          "security": {
            "label": "Guarda / Fallback"
          },
          "backend": {
            "label": "Pipeline / Modelo"
          },
          "frontend": {
            "label": "Saída XAI / EWS"
          }
        }
      }
    }
  },
  "ciclo": {
    "diagram_type": "lifecycle",
    "mainPath": [
      "regular",
      "alerta_amarelo",
      "alerta_laranja",
      "alerta_vermelho",
      "saneamento"
    ],
    "states": [
      {
        "id": "regular",
        "type": "start",
        "step": "01",
        "label": "Regular",
        "sublabel": "p < 0,20",
        "tag": "ordinário",
        "sources": [
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 47,
            "end_line": 74,
            "label": "Fluxo EWS"
          }
        ],
        "detail": "Cooperativa em situação normal sob fluxo padrão de fiscalização trimestral do BCB.",
        "explanation": "Abaixo de p = 0,20, o modelo indica baixa probabilidade de estresse nos próximos 12 meses. A instituição segue no calendário ordinário de envio de balancetes ao IF.Data."
      },
      {
        "id": "alerta_amarelo",
        "type": "waiting",
        "step": "02",
        "label": "Alerta Amarelo",
        "sublabel": "0,20 <= p < 0,40",
        "tag": "preventivo",
        "sources": [
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 20,
            "end_line": 23,
            "label": "Faixa 0,20-0,30"
          },
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 76,
            "end_line": 78,
            "label": "Nível 1 Amarelo"
          }
        ],
        "detail": "Monitoramento preventivo: capta primeiras quedas em `pearls_R12` e alta em `pearls_R9`; inclui o ponto oficial calibrado (τ = 0,2962).",
        "explanation": "No corte τ = 0,20 o modelo captura 54,90% das insolvências futuras (140 de 255 no triênio, pico de F2 = 0,392 e custo 1.777). Inclui também o ponto oficial τ = 0,2962 (Modo B, custo 1.791). Ações: inclusão em lista de observação trimestral, aviso preventivo à Cooperativa Central e questionário de governança."
      },
      {
        "id": "alerta_laranja",
        "type": "active",
        "step": "03",
        "label": "Alerta Laranja",
        "sublabel": "0,40 <= p < 0,70",
        "tag": "supervisão especial",
        "sources": [
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 22,
            "end_line": 25,
            "label": "Faixa 0,40-0,60"
          },
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 80,
            "end_line": 82,
            "label": "Nível 2 Laranja"
          }
        ],
        "detail": "Supervisão especial para conter erosão de capital (`pearls_E7_proxy`), desvalorização (`pearls_E3`) e risco de carteira (`pearls_A3_proxy`, `pearls_A1_proxy`, `pearls_P6_proxy`).",
        "explanation": "Entre 0,40 e 0,70 o F1-Score atinge seu máximo (0,331 em τ=0,40). Ações: auditoria remota aprofundada guiada pelo TreeSHAP local, revisão trimestral de custos e exigência de Plano de Recuperação de Solvência."
      },
      {
        "id": "alerta_vermelho",
        "type": "decision",
        "step": "04",
        "label": "Alerta Vermelho",
        "sublabel": "p >= 0,70",
        "tag": "risco crítico",
        "sources": [
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 25,
            "end_line": 27,
            "label": "Faixa 0,70-0,90"
          },
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 84,
            "end_line": 86,
            "label": "Nível 3 Vermelho"
          }
        ],
        "detail": "Intervenção iminente com precisão de 38,06% (τ=0,70) até 61,11% (τ=0,90): inspeção in loco extraordinária, exigência de aporte e aviso preventivo ao FGCoop.",
        "explanation": "Decisão crítica do regulador: prioriza proteção dos depositantes e mitigação de perdas ao FGCoop, avaliando incorporação assistida por cooperativa polo versus instauração de regime de resolução."
      },
      {
        "id": "saneamento",
        "type": "neutral",
        "step": "05",
        "label": "Incorporação / Saneamento",
        "sublabel": "cooperativa polo",
        "tag": "resgate",
        "sources": [
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 84,
            "end_line": 86,
            "label": "Mediação polo"
          },
          {
            "path": "README.md",
            "line": 60,
            "end_line": 66,
            "label": "Evento Y=1"
          }
        ],
        "detail": "Mediação de incorporação assistida por cooperativa polo de maior porte para preservar associados sem liquidação desordenada.",
        "explanation": "Desfecho estruturado de consolidação sob estresse financeiro (distress-driven consolidation), encerrando os balancetes individuais da singular incorporada."
      },
      {
        "id": "plano_recuperacao",
        "type": "waiting",
        "label": "Plano de Recuperação",
        "sublabel": "metas e restrições",
        "tag": "correção",
        "sources": [
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 80,
            "end_line": 82,
            "label": "Plano formal"
          }
        ],
        "detail": "Execução de plano formal de solvência com contenção de despesas operacionais e trava na expansão de crédito sem garantias.",
        "explanation": "Estado intermediário de acompanhamento intensivo: se a rentabilidade e o patrimônio líquido reagirem, a singular retorna ao monitoramento regular; se a deterioração persistir, escala para Alerta Vermelho."
      },
      {
        "id": "intervencao",
        "type": "failure",
        "label": "Intervenção / FGCoop",
        "sublabel": "RAET ou liquidação",
        "tag": "terminal",
        "sources": [
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 84,
            "end_line": 86,
            "label": "Regime resolução"
          },
          {
            "path": "README.md",
            "line": 60,
            "end_line": 66,
            "label": "Liquidação / RAET"
          }
        ],
        "detail": "Instauração de Intervenção Direta, RAET ou Liquidação Extrajudicial pelo BCB com acionamento do FGCoop.",
        "explanation": "Estado terminal mais gravoso (custo FN 10x maior que FP), ativado quando não há aporte de capital nem incorporação viável em tempo hábil."
      }
    ],
    "transitions": [
      {
        "id": "t_reg_ama",
        "from": "regular",
        "to": "alerta_amarelo",
        "label": "p >= 0,20",
        "variant": "emphasis",
        "citations": [
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 55,
            "end_line": 60
          }
        ],
        "detail": "Primeira sinalização de deterioração em rentabilidade ou custos."
      },
      {
        "id": "t_ama_reg",
        "from": "alerta_amarelo",
        "to": "regular",
        "label": "p < 0,20",
        "citations": [
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 56,
            "end_line": 61
          }
        ],
        "detail": "Indicadores R12 e R9 estabilizam nos trimestres seguintes."
      },
      {
        "id": "t_ama_lar",
        "from": "alerta_amarelo",
        "to": "alerta_laranja",
        "label": "p >= 0,40",
        "variant": "emphasis",
        "citations": [
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 54,
            "end_line": 59
          }
        ],
        "detail": "Escalada de risco com perda de capital ou piora de carteira."
      },
      {
        "id": "t_lar_plano",
        "from": "alerta_laranja",
        "to": "plano_recuperacao",
        "label": "auditoria remota",
        "variant": "dashed",
        "citations": [
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 80,
            "end_line": 82
          }
        ],
        "detail": "Exigência formal de Plano de Recuperação de Solvência e contenção de custos."
      },
      {
        "id": "t_plano_reg",
        "from": "plano_recuperacao",
        "to": "regular",
        "label": "solvência ok",
        "variant": "emphasis",
        "citations": [
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 80,
            "end_line": 82
          }
        ],
        "detail": "Plano cumprido reduz o escore para abaixo de 0,20."
      },
      {
        "id": "t_plano_ver",
        "from": "plano_recuperacao",
        "to": "alerta_vermelho",
        "label": "p >= 0,70",
        "variant": "security",
        "citations": [
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 53,
            "end_line": 58
          }
        ],
        "detail": "Descumprimento ou agravamento empurra o risco para a zona crítica."
      },
      {
        "id": "t_lar_ver",
        "from": "alerta_laranja",
        "to": "alerta_vermelho",
        "label": "p >= 0,70",
        "variant": "emphasis",
        "citations": [
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 53,
            "end_line": 58
          }
        ],
        "detail": "Deterioração acelerada cruza o limiar crítico de intervenção."
      },
      {
        "id": "t_ver_san",
        "from": "alerta_vermelho",
        "to": "saneamento",
        "label": "incorporação",
        "variant": "emphasis",
        "citations": [
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 84,
            "end_line": 86
          }
        ],
        "detail": "Resgate estruturado via absorção por cooperativa polo."
      },
      {
        "id": "t_ver_int",
        "from": "alerta_vermelho",
        "to": "intervencao",
        "label": "sem resgate",
        "variant": "security",
        "citations": [
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 84,
            "end_line": 86
          }
        ],
        "detail": "Instauração de RAET, Intervenção Direta ou Liquidação Extrajudicial."
      }
    ],
    "cards": [
      {
        "dot": "amber",
        "title": "Trade-off Recall vs Precisão por Limiar",
        "items": [
          "τ = 0,20: Recall 80,8% (206/255), Precisão 14,1% — varredura preventiva ampla",
          "τ = 0,2962 (oficial 10:1): Recall 41,2% (105/255), Precisão 26,5%, Custo 1.791",
          "τ = 0,70 a 0,90: Precisão sobe de 38,1% a 61,1% para casos críticos iminentes"
        ]
      },
      {
        "dot": "rose",
        "title": "Rastreabilidade Regulatória (XAI)",
        "items": [
          "Cada transição de faixa acompanha o TreeSHAP local para direcionar a auditoria",
          "Ex.: Comlurb (p = 84,93%, Alerta Vermelho) apontou R12, S1 e S7_proxy como causas"
        ]
      }
    ],
    "meta": {
      "title": "Ciclo de Vida Prudencial do Alerta EWS (Governança BCB / FGCoop)"
    }
  },
  "overview": {
    "diagram_type": "architecture",
    "layout": {
      "mode": "auto"
    },
    "components": [
      {
        "id": "doc_home",
        "type": "frontend",
        "icon": "doc",
        "label": "Visão Geral EWS-PEARLS",
        "sublabel": "Início e síntese executiva",
        "tag": "comece aqui",
        "emphasis": true,
        "href": "index.html",
        "sources": [
          {
            "path": "README.md",
            "line": 1,
            "end_line": 45,
            "label": "Visão geral"
          }
        ],
        "detail": "Abre a página inicial com síntese executiva, KPIs do holdout 2022–2024, evolução histórica do setor e o diagrama ponta a ponta.",
        "explanation": "Ponto de entrada da documentação pública do sistema EWS-PEARLS."
      },
      {
        "id": "map_arquitetura",
        "type": "cloud",
        "icon": "server",
        "label": "Arquitetura & Código",
        "sublabel": "src/, CLIs e 5 modelos",
        "tag": "architecture",
        "href": "pages/arquitetura.html#diagrama-modulos",
        "sources": [
          {
            "path": "pyproject.toml",
            "line": 73,
            "end_line": 78,
            "label": "CLIs uv run"
          },
          {
            "path": "src/modeling/orchestration/registry.py",
            "line": 23,
            "end_line": 55,
            "label": "MODEL_REGISTRY"
          }
        ],
        "detail": "Abre o mapa técnico de pacotes, entrypoints (`tcc-processing`, `orchestration`) e `MODEL_REGISTRY`.",
        "explanation": "Mostra como as 3 camadas Python se organizam, os 5 estimadores plugáveis (logistic, tree, random_forest, xgboost e gam opt-in) e os testes estatísticos DeLong/McNemar."
      },
      {
        "id": "map_dataflow",
        "type": "backend",
        "icon": "sync",
        "label": "Fluxo Ponta a Ponta",
        "sublabel": "IF.Data → PEARLS → EWS",
        "tag": "dataflow",
        "href": "index.html#fluxo-ponta-a-ponta",
        "sources": [
          {
            "path": "docs/ARQUITETURA.md",
            "line": 13,
            "end_line": 25,
            "label": "Fluxo ponta a ponta"
          }
        ],
        "detail": "Abre o diagrama Dataflow de `data/raw/` até `dataset_pearls.parquet`, `src/modeling`, avaliação out-of-time e explicabilidade TreeSHAP.",
        "explanation": "Acompanha o trajeto completo das 114.814 observações trimestrais (2000-2024) através das 5 etapas do pipeline, com payloads de métricas e inspeção interativa de nós, fluxos e código-fonte."
      },
      {
        "id": "map_contratos",
        "type": "database",
        "icon": "database",
        "label": "Contratos de Dados",
        "sublabel": "raw → intermediary → proc.",
        "tag": "erd",
        "href": "pages/dados-contratos.html#diagrama-erd",
        "sources": [
          {
            "path": "docs/DATA_CONTRACTS.md",
            "line": 1,
            "end_line": 26,
            "label": "Data Contracts"
          }
        ],
        "detail": "Abre o ERD das 9 tabelas Parquet/CSV (`dataset_modelagem.parquet`, `dataset_pearls.parquet` e relatórios de auditoria) com chaves lógicas e granularidade.",
        "explanation": "Documenta os contratos de schema, junções lógicas por instituição e data-base e a política de preservação de NaNs contábeis."
      },
      {
        "id": "map_pearls",
        "type": "backend",
        "icon": "filter",
        "label": "36 Indicadores PEARLS",
        "sublabel": "6 pilares, lags e SHAP",
        "tag": "tree",
        "href": "pages/pearls.html#diagrama-pearls",
        "sources": [
          {
            "path": "src/pearls/groups.py",
            "line": 12,
            "end_line": 65,
            "label": "PEARLS_GROUPS"
          }
        ],
        "detail": "Abre a árvore completa dos 6 pilares de `PEARLS_GROUPS` e 36 atributos de `PEARLS_FEATURES`, indicando proxies, lags, winsorização 1%-99% e peso TreeSHAP.",
        "explanation": "Detalha cada indicador calculado pelo motor PEARLS, destacando o domínio de Retornos e Custos (41,12% no SHAP) e as exclusões de E8/S8."
      },
      {
        "id": "map_cronologia",
        "type": "security",
        "icon": "calendar",
        "label": "Cronologia & Embargo",
        "sublabel": "2000–2025 e CMN 4.966",
        "tag": "timeline",
        "href": "pages/dados-contratos.html#diagrama-cronologia",
        "sources": [
          {
            "path": "src/modeling/config.py",
            "line": 22,
            "end_line": 38,
            "label": "Cortes e CV"
          }
        ],
        "detail": "Abre a linha do tempo com `CUTOFF_TRAIN` (2020-Q4), `GAP_START` a `GAP_END` (2021), `WALK_FORWARD_CV_FOLDS` (2019-2021), holdout 2022-2024 e vigência IFRS 9.",
        "explanation": "Visualiza a evolução histórica do setor cooperativo (1.245 → 1.403 → 753 singulares) e justifica as fronteiras temporais contra vazamento e concept drift."
      },
      {
        "id": "map_modelo",
        "type": "backend",
        "icon": "ai",
        "label": "Modelo Preditivo",
        "sublabel": "Optuna, XGBoost e 10:1",
        "tag": "workflow",
        "emphasis": true,
        "href": "pages/modelagem.html#diagrama-modelo",
        "sources": [
          {
            "path": "src/modeling/orchestration/runner.py",
            "line": 175,
            "end_line": 216,
            "label": "run_scenario"
          }
        ],
        "detail": "Abre o Workflow interno de `run_scenario` (`OrchestrationConfig`): pipeline sklearn, 50 trials Optuna TPE, XGBoost (prof. 3), duplo refit, custo 10:1 e fallbacks.",
        "explanation": "Explica como o modelo campeão atinge AUC-ROC 0,837, PR-AUC 0,205 e reduz em 14,5% o custo regulatório (1.791 vs 2.094 da Logística) sem overfitting."
      },
      {
        "id": "map_ciclo_ews",
        "type": "frontend",
        "icon": "bell",
        "label": "Ciclo de Alerta EWS",
        "sublabel": "4 faixas BCB / FGCoop",
        "tag": "lifecycle",
        "href": "pages/governanca-ews.html#diagrama-ciclo",
        "sources": [
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 47,
            "end_line": 87,
            "label": "Governança EWS"
          }
        ],
        "detail": "Abre a máquina de estados das 4 faixas de risco (Regular, Amarelo, Laranja e Vermelho), Plano de Recuperação, Incorporação e Intervenção/FGCoop.",
        "explanation": "Traduz a probabilidade predita e o TreeSHAP local em ações concretas de supervisão preventiva para o regulador e cooperativas centrais."
      }
    ],
    "boundaries": [
      {
        "kind": "region",
        "label": "Visão Geral & Código",
        "wraps": [
          "doc_home",
          "map_arquitetura"
        ]
      },
      {
        "kind": "region",
        "label": "Dados & Engenharia PEARLS",
        "wraps": [
          "map_dataflow",
          "map_contratos",
          "map_pearls"
        ]
      },
      {
        "kind": "region",
        "label": "Modelagem, Tempo & Governança EWS",
        "wraps": [
          "map_cronologia",
          "map_modelo",
          "map_ciclo_ews"
        ]
      }
    ],
    "connections": [
      {
        "id": "idx_exp_df",
        "from": "doc_home",
        "to": "map_dataflow",
        "label": "fluxo geral",
        "variant": "emphasis",
        "citations": [
          {
            "path": "docs/ARQUITETURA.md",
            "line": 13,
            "end_line": 25
          }
        ],
        "detail": "Detalha a narrativa executiva em estágios de dados ponta a ponta."
      },
      {
        "id": "idx_exp_arch",
        "from": "doc_home",
        "to": "map_arquitetura",
        "label": "código e CLIs",
        "citations": [
          {
            "path": "docs/ARQUITETURA.md",
            "line": 26,
            "end_line": 92
          }
        ],
        "detail": "Conecta a documentação aos módulos Python e comandos de execução."
      },
      {
        "id": "idx_df_erd",
        "from": "map_dataflow",
        "to": "map_contratos",
        "label": "schemas",
        "citations": [
          {
            "path": "docs/DATA_CONTRACTS.md",
            "line": 1,
            "end_line": 26
          }
        ],
        "detail": "Detalha as chaves e tabelas de cada estágio do fluxo."
      },
      {
        "id": "idx_df_tree",
        "from": "map_dataflow",
        "to": "map_pearls",
        "label": "36 features",
        "variant": "emphasis",
        "citations": [
          {
            "path": "src/pearls/groups.py",
            "line": 12,
            "end_line": 65
          }
        ],
        "detail": "Expande os 6 pilares e 36 indicadores PEARLS com pesos TreeSHAP."
      },
      {
        "id": "idx_tree_mod",
        "from": "map_pearls",
        "to": "map_modelo",
        "label": "alimenta ML",
        "variant": "emphasis",
        "citations": [
          {
            "path": "src/modeling/config.py",
            "line": 13,
            "end_line": 17
          }
        ],
        "detail": "Fornece a matriz de atributos PEARLS para tuning e treinamento."
      },
      {
        "id": "idx_time_mod",
        "from": "map_cronologia",
        "to": "map_modelo",
        "label": "embargo 2021",
        "variant": "security",
        "citations": [
          {
            "path": "src/modeling/config.py",
            "line": 22,
            "end_line": 38
          }
        ],
        "detail": "Impõe janelas temporais, purge de 4 trimestres e corte pré-IFRS 9."
      },
      {
        "id": "idx_mod_ews",
        "from": "map_modelo",
        "to": "map_ciclo_ews",
        "label": "escore → EWS",
        "variant": "emphasis",
        "citations": [
          {
            "path": "docs/apendice/apendice_f_sensibilidade_threshold_governanca.md",
            "line": 47,
            "end_line": 75
          }
        ],
        "detail": "Converte probabilidades e causas SHAP nas 4 faixas de atuação prudencial."
      },
      {
        "id": "idx_arch_mod",
        "from": "map_arquitetura",
        "to": "map_modelo",
        "label": "orquestra",
        "variant": "dashed",
        "citations": [
          {
            "path": "src/modeling/orchestration/cli.py",
            "line": 332,
            "end_line": 403
          }
        ],
        "detail": "A CLI orchestration instancia o registro de modelos e executa cenários."
      }
    ],
    "cards": [
      {
        "dot": "emerald",
        "title": "Como Navegar por Este Índice",
        "items": [
          "Comece por Visão Geral EWS-PEARLS para ver KPIs do holdout, evolução histórica e o resumo ponta a ponta.",
          "Clique em qualquer bloco deste mapa para ler o detalhe no inspetor e abrir diretamente a página correspondente.",
          "Use o Visualizador Rápido abaixo para alternar entre os 7 diagramas SVG sem sair desta página."
        ]
      },
      {
        "dot": "cyan",
        "title": "Ferramentas Interativas do Portal",
        "items": [
          "Busca instantânea (/) dentro de cada diagrama e busca global (Ctrl+K) em todo o site.",
          "Rota direcionada (R) via BFS, lente semântica (L) por tipo e radar minimapa (M).",
          "Tema claro/escuro sincronizado e exportação nativa em SVG e PNG 2x."
        ]
      }
    ],
    "meta": {
      "title": "Mapa Interativo da Documentação — EWS-PEARLS",
      "legend": {
        "entries": {
          "frontend": {
            "label": "Leitura / Governança"
          },
          "backend": {
            "label": "Fluxo / Features / Modelo"
          },
          "database": {
            "label": "Contratos de Dados"
          },
          "security": {
            "label": "Validação Temporal"
          },
          "cloud": {
            "label": "Arquitetura de Código"
          }
        }
      }
    }
  }
};
