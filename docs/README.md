# Documentação do Projeto EWS-PEARLS

Este diretório reúne a documentação operacional, metodológica, de governança e os apêndices técnicos do TCC **Predição de Insolvência no Sistema Cooperativo de Crédito Brasileiro via Machine Learning e Dados Públicos** (MBA em Data Science e Analytics — USP/ESALQ).

Para navegação visual com diagramas SVG interativos, explorador dos 36 indicadores PEARLS e simulador de limiar, acesse o portal estático em [site/index.html](../site/index.html) (publicado em [GitHub Pages](https://alexcamargos.github.io/tcc-credit-union-ews-pearls/)).

---

## Mapa de leitura por perfil

* **Revisor acadêmico / banca:** [MODEL_CARD.md](MODEL_CARD.md) → [VALIDACAO_ESTATISTICA.md](VALIDACAO_ESTATISTICA.md) → [apendice/README.md](apendice/README.md) → [REPRODUTIBILIDADE.md](REPRODUTIBILIDADE.md).
* **Desenvolvedor / reprodução local:** [GETTING_STARTED.md](GETTING_STARTED.md) → [ARQUITETURA.md](ARQUITETURA.md) → [CLI_REFERENCE.md](CLI_REFERENCE.md) → [DATA_CONTRACTS.md](DATA_CONTRACTS.md) → [TESTING.md](TESTING.md).
* **Analista prudencial / risco de crédito:** [MODEL_CARD.md](MODEL_CARD.md) → [pearls_feature_dictionary.md](pearls_feature_dictionary.md) → [apendice/apendice_f_sensibilidade_threshold_governanca.md](apendice/apendice_f_sensibilidade_threshold_governanca.md) → [apendice/apendice_g_ranking_shap_importancia_variaveis.md](apendice/apendice_g_ranking_shap_importancia_variaveis.md).

---

## 1. Guias operacionais vigentes

| Documento | Classificação | Descrição |
| :--- | :---: | :--- |
| [GETTING_STARTED.md](GETTING_STARTED.md) | Operacional | Setup com `uv sync --extra dev` e ordem de execução ponta a ponta. |
| [ARQUITETURA.md](ARQUITETURA.md) | Operacional | Camadas `src/processing`, `src/pearls`, `src/modeling`, `scripts/` e `site/`. |
| [DATA_CONTRACTS.md](DATA_CONTRACTS.md) | Operacional | Schemas Parquet, regras de imputação, alvo binário e bundles de reprodutibilidade. |
| [CLI_REFERENCE.md](CLI_REFERENCE.md) | Operacional | Referência dos 4 scripts de `pyproject.toml` e todas as flags da CLI. |
| [REPRODUTIBILIDADE.md](REPRODUTIBILIDADE.md) | Operacional | Roteiro completo com `--save-reproducibility-artifacts` e hashes SHA-256. |
| [EXPERIMENTOS_MODELOS.md](EXPERIMENTOS_MODELOS.md) | Operacional | Uso da API Python, Modos A/B/C do orquestrador e redução de dimensionalidade. |
| [TESTING.md](TESTING.md) | Operacional | Escopo dos 24 arquivos de teste (`pytest`) e ferramentas de qualidade. |
| [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | Operacional | Diagnóstico e solução dos 15 problemas mais comuns de ambiente e execução. |
| [DECISOES_DE_DESIGN.md](DECISOES_DE_DESIGN.md) | Operacional | Registro das 23 decisões técnicas e metodológicas do projeto. |

---

## 2. Engenharia PEARLS, modelagem, governança e validação

| Documento | Classificação | Descrição |
| :--- | :---: | :--- |
| [PEARLS_PROCESSO_GERACAO_FEATURES.md](PEARLS_PROCESSO_GERACAO_FEATURES.md) | Metodológico | Pipeline ELT PEARLS, normalização de provisões, lags, winsorização e auditoria. |
| [pearls_feature_dictionary.md](pearls_feature_dictionary.md) | Metodológico | Dicionário dos 36 indicadores canônicos, fórmulas, contas COSIF e proxies. |
| [GUIA_MODELOS_PEARLS_INSOLVENCIA.md](GUIA_MODELOS_PEARLS_INSOLVENCIA.md) | Metodológico | Estratégia de desbalanceamento, correlação e evolução dos modelos. |
| [MODEL_CARD.md](MODEL_CARD.md) | Governança | Model Card formal do modelo campeão (`pearls_xgboost_cost`, Modo B). |
| [VALIDACAO_ESTATISTICA.md](VALIDACAO_ESTATISTICA.md) | Validação | Testes de DeLong (AUC-ROC) e McNemar (limiares binarizados) entre XGBoost e Logística. |

---

## 3. Apêndices do TCC e saídas geradas

O índice consolidado está em [apendice/README.md](apendice/README.md):

| Documento | Identificação | Foco |
| :--- | :---: | :--- |
| [apendice/apendice_a_repositorio_e_artefatos.md](apendice/apendice_a_repositorio_e_artefatos.md) | Apêndice A | Estrutura real do repositório e protocolo de reprodução via `uv`. |
| [apendice/apendice_b_ambiente_computacional.md](apendice/apendice_b_ambiente_computacional.md) | Apêndice B | Hardware, SO e versões mínimas de `pyproject.toml`. |
| [apendice/apendice_c_dicionario_variaveis_cosif_pearls.md](apendice/apendice_c_dicionario_variaveis_cosif_pearls.md) | Apêndice C | Rastreabilidade COSIF/PEARLS e fórmulas operacionais vigentes. |
| [apendice/apendice_d_matrizes_confusao_custo_erro.md](apendice/apendice_d_matrizes_confusao_custo_erro.md) | Apêndice D | Matrizes de confusão e função de custo assimétrico 10:1 no holdout. |
| [apendice/apendice_e_validacao_cruzada_walk_forward.md](apendice/apendice_e_validacao_cruzada_walk_forward.md) | Apêndice E | Estabilidade temporal walk-forward (Folds 1–3) vs. holdout 2022–2024. |
| [apendice/apendice_f_sensibilidade_threshold_governanca.md](apendice/apendice_f_sensibilidade_threshold_governanca.md) | Apêndice F | Grade monotônica de limiares (0,10 a 0,90) e protocolo de 4 faixas EWS. |
| [apendice/apendice_g_ranking_shap_importancia_variaveis.md](apendice/apendice_g_ranking_shap_importancia_variaveis.md) | Apêndice G | Ranking global TreeSHAP das 32 features efetivas do modelo congelado. |

Saídas analíticas exportadas pelos scripts de `scripts/`:

* `docs/tabelas/`: tabelas descritivas e de evolução institucional em CSV, Markdown e LaTeX.
* `docs/figuras/`: gráficos em PNG de evolução do setor, porte mediano e distribuição PEARLS.

---

## 4. Referência histórica e analítica

Estes documentos são mantidos para rastreabilidade histórica e **não** substituem o código nem os artefatos congelados como fonte principal:

| Documento | Classificação | Observação |
| :--- | :---: | :--- |
| [PEARLS_ESPECIFICACOES_TECNICAS.md](PEARLS_ESPECIFICACOES_TECNICAS.md) | Histórico | Especificação inicial de referência conceitual (contém exemplos anteriores à estrutura vigente). |
| [model_comparison_report.md](model_comparison_report.md) | Analítico | Orientações históricas de consolidação e leitura de relatórios de modelos. |
