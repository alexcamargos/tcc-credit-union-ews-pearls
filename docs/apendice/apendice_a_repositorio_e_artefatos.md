# Apêndice A – Repositório de Código-Fonte, Estrutura de Arquitetura e Artefatos do Projeto

Este apêndice documenta o repositório institucional de código-fonte aberto, a arquitetura modular do projeto, as diretrizes de governança de dados e os protocolos de reprodutibilidade computacional que sustentam a pesquisa desenvolvida para o TCC da **USP/ESALQ** (*Data Science e Analytics*).

---

### A.1 Identificação e Acesso ao Repositório Público

Todos os scripts de extração automatizada de dados contábeis, rotinas de pré-processamento, engenharia de atributos do Sistema PEARLS, orquestração de experimentos de *Machine Learning*, calibração hiperparamétrica bayesiana (Optuna) e geração de gráficos de explicabilidade (SHAP) estão disponibilizados publicamente sob licença de código aberto.

* **Repositório Oficial (GitHub):** [https://github.com/alexcamargos/tcc-credit-union-ews-pearls](https://github.com/alexcamargos/tcc-credit-union-ews-pearls)
* **Identificador de Citação Científica:** Registrado conforme especificação internacional [`CITATION.cff`](../../CITATION.cff).
* **Licença:** [GNU General Public License v3.0 (GPL-3.0)](../../LICENSE) (código aberto com garantia de liberdade de uso, modificação, redistribuição e rastreabilidade científica integral).

---

### A.2 Arquitetura Modular do Código-Fonte

O projeto foi projetado seguindo as melhores práticas de Engenharia de Software e *Clean Code* para Ciência de Dados (PEP 8, *Type Hinting* estrito, tipagem estática e testes unitários com *pytest*). O código está estruturado em pacotes modulares conforme a árvore de diretórios apresentada abaixo:

```text
tcc-credit-union-ews-pearls/
├── data/                               # Armazenamento estruturado de dados
│   ├── raw/                            # Dados contábeis brutos extraídos do IF.data (COSIF)
│   ├── external/                       # Metadados regulatórios e cadastrais do BCB
│   └── processed/                      # Datasets consolidados (dataset_pearls.parquet)
├── docs/                               # Documentação técnica e especificações metodológicas
│   ├── apendice/                       # Documentos integrais dos Apêndices do TCC
│   ├── CLI_REFERENCE.md                # Manual de uso da interface de linha de comando
│   ├── DATA_CONTRACTS.md               # Contratos de dados e esquemas Pandera
│   ├── DECISOES_DE_DESIGN.md           # Registro histórico de decisões de arquitetura
│   ├── EXPERIMENTOS_MODELOS.md         # Protocolos de execução dos modelos
│   └── REPRODUTIBILIDADE.md            # Guia de replicação estrita de experimentos
├── notebook/                           # Cadernos Jupyter para exploração e visualização
│   ├── 01_data_extraction/             # Coleta automatizada via APIs e web scrapers
│   ├── 02_feature_engineering/         # Construção dos indicadores do Sistema PEARLS
│   └── 03_modeling/                    # Baseline, tuning bayesiano e análises SHAP
├── src/                                # Código-fonte modular da biblioteca Python
│   ├── data/                           # Módulos de ingestão e download do IF.data
│   ├── processing/                     # Limpeza, unificação COSIF e controle de missing
│   ├── pearls/                         # Motor contábil de cálculo dos índices PEARLS
│   │   ├── config/                     # Mapeamento de contas e constantes contábeis
│   │   ├── features/                   # Calculadores para cada pilar (P, E, A, R, L, S)
│   │   ├── groups.py                   # Definição e agrupamento canônico das features
│   │   └── pipeline.py                 # Pipeline de orquestração das features PEARLS
│   └── modeling/                       # Pipeline de Machine Learning e EWS
│       ├── data/                       # Split temporal purgado e embargo (split.py)
│       ├── evaluation/                 # Métricas de custo regulatório e XAI (metrics.py, visualizer.py)
│       ├── optimization/               # Otimização bayesiana com Optuna (tuner.py)
│       └── orchestration/              # Orquestrador de experimentos e CLI
├── tests/                              # Bateria de testes automatizados unitários e de integração
├── CITATION.cff                        # Metadados acadêmicos de citação
├── pyproject.toml                      # Gerenciamento de dependências e metadados via Astral uv
├── README.md                           # Visão geral do projeto e instruções de inicialização
└── uv.lock                             # Trava determinística de dependências e versões
```

---

### A.3 Protocolo de Reprodutibilidade e Execução

A replicação determinística dos pipelines de dados e de modelagem preditiva é gerenciada pelo empacotador de alta performance **Astral `uv`**, garantindo total paridade ambiental entre diferentes sistemas operacionais.

1. **Clonagem do Repositório e Sincronização de Dependências:**
   ```bash
   git clone https://github.com/alexcamargos/tcc-credit-union-ews-pearls.git
   cd tcc-credit-union-ews-pearls
   uv sync
   ```

2. **Execução da Suíte de Testes Automatizados:**
   ```bash
   uv run pytest
   ```

3. **Execução do Pipeline Oficial de Modelagem e Avaliação Out-of-Time:**
   ```bash
   uv run orchestration --models logistic xgboost --threshold-metrics f1 cost recall
   ```

---
*Fonte: Elaborado pelo autor (2026).*
