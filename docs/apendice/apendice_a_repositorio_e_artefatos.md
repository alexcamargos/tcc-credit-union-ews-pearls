# Apêndice A – Repositório de Código-Fonte, Estrutura de Arquitetura e Artefatos do Projeto

Este apêndice documenta o repositório institucional de código-fonte aberto, a arquitetura modular do projeto, as diretrizes de governança de dados e os protocolos de reprodutibilidade computacional que sustentam a pesquisa desenvolvida para o TCC da **USP/ESALQ** (*Data Science e Analytics*).

---

### A.1 Identificação e Acesso ao Repositório Público

Todos os scripts de processamento contábil, engenharia de atributos do Sistema PEARLS, análise descritiva, orquestração de experimentos de *Machine Learning*, calibração hiperparamétrica bayesiana (Optuna) e geração de gráficos de explicabilidade (SHAP) estão disponibilizados publicamente sob licença de código aberto.

* **Repositório Oficial (GitHub):** [https://github.com/alexcamargos/tcc-credit-union-ews-pearls](https://github.com/alexcamargos/tcc-credit-union-ews-pearls)
* **Identificador de Citação Científica:** Registrado conforme especificação internacional [`CITATION.cff`](../../CITATION.cff).
* **Licença:** [GNU General Public License v3.0 (GPL-3.0)](../../LICENSE) (código aberto com garantia de liberdade de uso, modificação, redistribuição e rastreabilidade científica integral).

---

### A.2 Arquitetura Modular do Código-Fonte

O projeto segue práticas de Engenharia de Software e *Clean Code* para Ciência de Dados (PEP 8, *Type Hinting* estrito, tipagem estática e testes unitários com `pytest`). O código e os artefatos estão estruturados conforme a árvore abaixo:

```text
tcc-credit-union-ews-pearls/
├── .github/workflows/
│   └── pages.yml                       # Deploy automático de site/ no GitHub Pages
├── data/                               # Dados não versionados (padrão Medallion)
│   ├── raw/                            # Bases brutas do IF.Data e cooperativas_descontinuadas.csv
│   ├── intermediary/                   # Base estrutural unificada (dataset_modelagem.parquet)
│   └── processed/                      # Bases finais (dataset_pearls.parquet, financial_features, auditorias)
├── docs/                               # Documentação técnica e metodológica em Markdown
│   ├── apendice/                       # Documentos integrais dos Apêndices A–G do TCC
│   ├── figuras/                        # Figuras geradas pelas análises descritivas
│   ├── tabelas/                        # Tabelas exportadas em CSV, Markdown e LaTeX
│   ├── ARQUITETURA.md                  # Visão das camadas processing, pearls e modeling
│   ├── CLI_REFERENCE.md                # Manual de uso das CLIs oficiais
│   ├── DATA_CONTRACTS.md               # Contratos das tabelas Parquet e artefatos JSON
│   ├── DECISOES_DE_DESIGN.md           # Registro de decisões técnicas e metodológicas
│   ├── EXPERIMENTOS_MODELOS.md         # Protocolos de execução via CLI e API Python
│   ├── GETTING_STARTED.md              # Onboarding e ordem recomendada de execução
│   ├── REPRODUTIBILIDADE.md            # Guia ponta a ponta de replicação
│   ├── TESTING.md                      # Execução e escopo da suíte pytest
│   └── TROUBLESHOOTING.md              # Diagnóstico de problemas comuns
├── notebook/                           # Cadernos Jupyter organizados por etapa
│   ├── 01_eda/                         # Exploração baseline e análises PEARLS (01.1 e 01.2)
│   ├── 02_processing/                  # Referência analítica legada (migrada para src/processing/)
│   ├── 03_modeling/                    # Baseline, PEARLS, orquestração e 03.3_pipeline
│   └── 04_statistical_validation/      # Testes estatísticos de DeLong e McNemar
├── scripts/                            # Scripts de geração/execução de notebooks e gráficos
├── site/                               # Portal HTML/CSS/JS interativo (diagramas SVG nativos)
├── src/                                # Código-fonte modular da biblioteca Python
│   ├── processing/                     # Ingestão, merge COSIF, imputação seletiva e alvo
│   │   ├── config.py                   # Caminhos ProcessingPaths e ProcessingOutputs
│   │   ├── io.py                       # Leitores CSV/Parquet com coerção de chaves
│   │   ├── build_final_dataset.py      # Merge, alvo (4 trimestres) e imputação seletiva
│   │   ├── feature_engineering.py      # Base auxiliar não-PEARLS
│   │   └── pipeline.py                 # Entrypoint tcc-processing
│   ├── pearls/                         # Motor contábil de cálculo dos índices PEARLS
│   │   ├── config/                     # Mapeamento de contas (accounts.py) e settings.py
│   │   ├── data/                       # Loader, lags (processor.py) e schema Pandera legado
│   │   ├── features/                   # Calculadores por pilar (P, E, A, R, L, S)
│   │   ├── utils/                      # Auditoria (audit.py) e winsorização temporal (winsorize.py)
│   │   ├── descriptive.py              # Estatísticas descritivas e exportação acadêmica
│   │   ├── groups.py                   # Whitelist canônica das 36 features PEARLS
│   │   └── pipeline.py                 # Orquestração dos calculadores PEARLS
│   └── modeling/                       # Pipeline de Machine Learning e EWS
│       ├── config.py                   # Constantes temporais, rastreabilidade e device XGBoost
│       ├── data/                       # Loader e splits temporais purgados (split.py)
│       ├── evaluation/                 # Métricas, calibração de limiar e gráficos
│       ├── features/                   # Redução de dimensionalidade (reduction.py)
│       ├── models/                     # Wrappers logistic, tree, random_forest, xgboost, gam
│       ├── optimization/               # Otimização bayesiana com Optuna (tuner.py)
│       ├── orchestration/              # Runner, CLI, comparação e reprodutibilidade SHA-256
│       └── pipeline/                   # Builder do pipeline scikit-learn/imblearn
├── tests/                              # Bateria de testes automatizados (pytest)
├── main.py                             # Entrypoint do pipeline PEARLS (aceita flags CLI)
├── CITATION.cff                        # Metadados acadêmicos de citação
├── pyproject.toml                      # Metadados, dependências e scripts CLI via Astral uv
├── README.md                           # Visão geral do projeto e instruções iniciais
└── uv.lock                             # Trava determinística de dependências e versões
```

---

### A.3 Protocolo de Reprodutibilidade e Execução

A replicação determinística dos pipelines de dados e de modelagem preditiva é gerenciada pelo **Astral `uv`**, garantindo paridade ambiental entre sistemas operacionais.

1. **Clonagem do Repositório e Sincronização de Dependências (incluindo ferramentas de teste):**
   ```bash
   git clone https://github.com/alexcamargos/tcc-credit-union-ews-pearls.git
   cd tcc-credit-union-ews-pearls
   uv sync --extra dev
   ```

2. **Execução da Suíte de Testes Automatizados:**
   ```bash
   uv run pytest
   ```

3. **Reconstrução das Bases Estruturais e das Features PEARLS:**
   ```bash
   uv run tcc-processing
   uv run python main.py
   ```

4. **Execução da Orquestração Oficial com Artefatos de Reprodutibilidade:**
   ```bash
   uv run orchestration --models logistic xgboost --threshold-metrics f1 cost recall --save-reproducibility-artifacts
   ```

---
*Fonte: Elaborado pelo autor (2026).*
