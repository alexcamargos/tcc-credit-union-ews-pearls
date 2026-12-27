# Predição de Insolvência no Sistema Cooperativo de Crédito Brasileiro via Machine Learning e Dados Públicos

[![LinkedIn](https://img.shields.io/badge/%40alexcamargos-230A66C2?style=social&logo=LinkedIn&label=LinkedIn&color=white)](https://www.linkedin.com/in/alexcamargos)

Curso: [MBA em Data Science e Analytics](https://mbauspesalq.com/cursos/mba-em-data-science-e-analytics)

Aluno: [Alexsander Lopes Camargos](https://www.linkedin.com/in/alexcamargos/)

Orientador: [Ricardo Theodoro](https://www.linkedin.com/in/rtheodoro/)


- [Predição de Insolvência no Sistema Cooperativo de Crédito Brasileiro via Machine Learning e Dados Públicos](#predição-de-insolvência-no-sistema-cooperativo-de-crédito-brasileiro-via-machine-learning-e-dados-públicos)
  - [Contexto da Pesquisa](#contexto-da-pesquisa)
  - [Problema de Pesquisa](#problema-de-pesquisa)
  - [Objetivo](#objetivo)
  - [Metodologia](#metodologia)
    - [1. Estruturação do espaço de variáveis (Feature Engineering)](#1-estruturação-do-espaço-de-variáveis-feature-engineering)
    - [2. Modelagem do risco preditivo](#2-modelagem-do-risco-preditivo)
    - [3. Avaliação e validação de desempenho](#3-avaliação-e-validação-de-desempenho)
    - [4. Garantia de interpretabilidade (XAI)](#4-garantia-de-interpretabilidade-xai)
  - [Resultados Esperados](#resultados-esperados)
  - [Relevância para a Comunidade de Ciência de Dados](#relevância-para-a-comunidade-de-ciência-de-dados)
  - [Estrutura do Projeto](#estrutura-do-projeto)
  - [Documentação Online (GitHub Pages)](#documentação-online-github-pages)
  - [Documentação](#documentação)
  - [Autor](#autor)
  - [Licença](#licença)

## Contexto da Pesquisa

Este repositório apresenta o projeto de pesquisa de TCC voltado à modelagem preditiva de risco de insolvência em cooperativas de crédito singulares brasileiras, com base em dados públicos do Banco Central.

A proposta é estruturar um sistema de alerta precoce (early warning system) capaz de apoiar análises técnicas de risco financeiro por meio de métodos de ciência de dados reproduzíveis e interpretáveis.

## Problema de Pesquisa

É possível, por meio de algoritmos de Machine Learning supervisionado e dos indicadores contábil-financeiros públicos do IF.data, desenvolver um modelo preditivo robusto para antecipar a necessidade de processos de incorporação ou saneamento em cooperativas de crédito brasileiras com alto risco de insolvência?

## Objetivo

Desenvolver e validar um modelo preditivo, baseado em aprendizado de máquina supervisionado, capaz de antecipar o risco de insolvência em cooperativas de crédito singulares brasileiras, utilizando indicadores financeiros do sistema PEARLS derivados de bases públicas do BCB.

## Metodologia

A arquitetura metodológica adota um paradigma empírico-analítico com dados secundários longitudinais e pipeline estruturado de Machine Learning supervisionado para modelagem quantitativa de risco.

### 1. Estruturação do espaço de variáveis (Feature Engineering)

A primeira etapa consiste em extrair, tratar e consolidar informações contábeis longitudinais do portal IF.data. O escopo da amostra contempla Cooperativas de Crédito Singulares, excluindo Centrais e Confederações devido à natureza de organização e funcionamento dessas instituições.

O recorte temporal compreende 2000 a 2024. O ano 2000 marca o início da série histórica consolidada e padronizada disponibilizada pelo Banco Central. O limite em 2024 decorre da entrada em vigor, em 1º de janeiro de 2025, da Resolução CMN nº 4.966/2021.

Essa norma alterou estruturalmente o COSIF para alinhamento ao IFRS 9, introduzindo novas diretrizes de classificação, mensuração e contabilização de instrumentos financeiros e, sobretudo, provisões baseadas em perda esperada de crédito. Como a mudança substitui o modelo anterior de perdas incorridas (Resolução CMN nº 2.682/1999), sua adoção gera quebra estrutural nas séries financeiras. Portanto, incluir dados de 2025 em diante sem harmonização retroativa pode introduzir vieses comparativos e comprometer a generalização dos modelos.

As variáveis explicativas (X) serão derivadas de rubricas do COSIF traduzidas para indicadores PEARLS de proteção, estrutura financeira, qualidade do ativo, retorno, liquidez e sinais de crescimento. Para detalhes sobre a composição matemática e os racionais técnicos de cada variável, consulte o [Dicionário de Variáveis PEARLS](docs/pearls_feature_dictionary.md).

### 2. Modelagem do risco preditivo

Nesta etapa, serão treinados e calibrados algoritmos de classificação para projeção de eventos de insolvência. O desenho do estudo considera janela de observação (input) de 12 meses (4 trimestres) para prever ocorrências nos 12 meses subsequentes (lead time).

A variável alvo (Y) será binária composta:

- `0`: Saudável
- `1`: Insolvente/Incorporada

O evento positivo (Y = 1) abrange: Liquidação Extrajudicial, Intervenção, Regime de Administração Especial Temporária (RAET) ou incorporações de saneamento com Patrimônio Líquido negativo ou Índice de Basileia abaixo do mínimo exigido.

A implementação é feita em Python, com Regressão Logística como baseline, seguida por Árvore de Decisão, Random Forest, XGBoost e GAM. A orquestração oficial roda `logistic`, `tree`, `random_forest` e `xgboost` por padrão; `gam` é opt-in por custo computacional. Para lidar com o desbalanceamento da classe de insolvência, o projeto prioriza pesos de classe, `scale_pos_weight`, métricas de limiar e calibração temporal.

### 3. Avaliação e validação de desempenho

Para evitar vazamento temporal (data leakage), a avaliação final usa holdout temporal out-of-time com embargo. A validação walk-forward de múltiplos folds existe para cenários de validação cruzada, como o `fast_mode`, mas não descreve a execução padrão da CLI.

O critério prioritário de sucesso será a maximização de Sensibilidade (Recall), com meta superior a 75%, para reduzir falsos negativos. A análise será complementada pela AUC-ROC.

### 4. Garantia de interpretabilidade (XAI)

Para interpretação dos resultados, será utilizada a técnica SHAP (SHapley Additive exPlanations), baseada em teoria dos jogos cooperativos. Essa etapa é central para transparência analítica em contexto regulatório e de risco de crédito, permitindo identificar objetivamente quais indicadores financeiros mais influenciam a probabilidade de insolvência ou intervenção.

## Resultados Esperados

Espera-se construir um sistema de alerta precoce com capacidade de superar modelos estatísticos tradicionais na identificação de estresse financeiro em cooperativas de crédito.

Especificamente, espera-se que a tradução de dados COSIF para indicadores PEARLS produza uma matriz de atributos altamente discriminatória, apta a capturar padrões complexos e não lineares de deterioração patrimonial com até 12 meses de antecedência.

Em termos de desempenho, a expectativa é atingir Sensibilidade (Recall) superior a 75%, reduzindo risco sistêmico associado a falsos negativos. Com apoio de XAI, o modelo deve oferecer suporte acionável e transparente para formuladores de política, reguladores e as próprias instituições na antecipação de intervenções, reestruturações e movimentos de fusão/incorporação assistida.

## Relevância para a Comunidade de Ciência de Dados

Este projeto pode ser útil para profissionais e pesquisadores interessados em:

- modelagem preditiva aplicada a risco financeiro em dados reais
- desafios de classes raras e estratégias de balanceamento
- validação temporal rigorosa em séries econômico-financeiras
- explicabilidade de modelos em cenários regulados
- tradução de regras contábeis em variáveis analíticas para Machine Learning

## Estrutura do Projeto

A estrutura abaixo descreve o estado atual do repositório. Ela prioriza separação entre pipeline estrutural, geração dos indicadores PEARLS, modelagem e material de apoio acadêmico.

```text
.
├── .venv/                      <- Ambiente virtual Python (gerido pelo uv)
├── .github/workflows/          <- Automação CI/CD (publicação do GitHub Pages)
├── data/                       <- Estágios dos dados do projeto (não versionados)
│   ├── raw/                    <- Dados extraídos originais, purificados e imutáveis
│   ├── intermediary/           <- Dados temporários ou parcialmente transformados
│   └── processed/              <- Bases finais consumidas pela modelagem
├── docs/                       <- Documentação operacional e metodológica alinhada ao código
├── notebook/                   <- Jupyter notebooks de EDA, processamento e modelagem
│   ├── 01_eda/                 <- Explorações visuais univariadas / bivariadas / textuais
│   ├── 02_processing/          <- Trabalhos brutos em colunas e joins em datasets
│   ├── 03_modeling/            <- Rotinas algoritmicas e provas de conceito (PoC)
│   └── 04_statistical_validation/ <- Análises e testes de validação estatística
├── scripts/                    <- Scripts auxiliares de automação
├── site/                       <- Documentação técnica interativa (GitHub Pages)
├── src/
│   ├── processing/             <- Pipeline estrutural que gera datasets base do projeto
│   ├── pearls/                 <- Feature engineering PEARLS, auditoria e utilitários
│   └── modeling/               <- Split temporal, pipelines, modelos e orquestração
├── tests/                      <- Cobertura unitária e de integração com pytest
├── main.py                     <- Entrypoint do pipeline PEARLS
├── pyproject.toml              <- Metadados do projeto, dependências e comandos CLI
├── README.md                   <- Visão geral do projeto
└── uv.lock                     <- Lockfile de reprodutibilidade
```

## Execução dos Datasets Estruturais

Os notebooks de `notebook/02_processing/` deixam de ser a fonte primária de geração dos datasets estruturais do projeto. A lógica foi migrada para código Python versionado em `src/processing/`, mantendo rastreabilidade, testes automatizados e integração com o restante do pipeline.

Para reconstruir os datasets estruturais:

```bash
uv run tcc-processing
```

Esse comando:

- lê os insumos em `data/raw/`
- gera `data/intermediary/dataset_modelagem.parquet`
- gera `data/processed/dataset_financial_features.parquet`

Os notebooks de `02_processing` podem ser mantidos como referência analítica, mas a implementação oficial e mantida do pipeline passa a ser o código em `src/processing/`.

## Execução das Features PEARLS

Após gerar `data/intermediary/dataset_modelagem.parquet`, o pipeline PEARLS oficial é executado via `main.py`:

```bash
uv run python main.py
```

Opções úteis:

- `uv run python main.py --winsorize`
- `uv run python main.py --no-winsorize`
- `uv run python main.py --pearls-groups P E A`

Esse fluxo:

- lê `data/intermediary/dataset_modelagem.parquet`
- gera `data/processed/dataset_pearls.parquet`
- gera `data/processed/pearls_indicator_status.parquet`
- gera `data/processed/pearls_indicator_quality.parquet`

## Documentação Online (GitHub Pages)

A documentação técnica interativa do projeto fica isolada em `site/` (HTML, CSS e JavaScript puros, sem etapa de build), separada da documentação acadêmica em Markdown mantida em `docs/`. A publicação automática usa `.github/workflows/pages.yml` (`Settings → Pages → Source: GitHub Actions`).

- [Acessar documentação EWS-PEARLS](https://alexcamargos.github.io/tcc-credit-union-ews-pearls/)

O portal reúne 9 páginas em português do Brasil, 8 diagramas SVG interativos nativos (visão geral e 7 diagramas especializados, com animação de fluxo, zoom/pan, busca de nós, rota direcionada, lente semântica, radar, modo tela cheia e menu de exportação em PNG, JPEG, WebP, SVG e área de transferência), explorador filtrável dos 36 indicadores PEARLS, simulador empírico de limiar da Tabela F.1, busca local (`Ctrl+K`) e alternância entre tema claro e escuro.

Para visualizar localmente:

```bash
uv run python -m http.server 8000 --directory site
```

Depois, abra `http://127.0.0.1:8000/` no navegador.

## Documentação

Índice completo: [docs/README.md](docs/README.md).

Guias operacionais e técnicos do projeto:

- [Getting Started](docs/GETTING_STARTED.md): setup do ambiente e ordem recomendada de execução.
- [Arquitetura](docs/ARQUITETURA.md): visão das camadas `processing`, `pearls` e `modeling`.
- [Data Contracts](docs/DATA_CONTRACTS.md): contratos dos datasets e artefatos gerados.
- [CLI Reference](docs/CLI_REFERENCE.md): comandos oficiais disponíveis no repositório.
- [Reprodutibilidade](docs/REPRODUTIBILIDADE.md): roteiro ponta a ponta para reconstruir datasets, features, modelos e artefatos.
- [Experimentos de Modelos](docs/EXPERIMENTOS_MODELOS.md): uso da API Python para tuning, threshold e resultados.
- [Model Card](docs/MODEL_CARD.md): identificação, uso pretendido, limitações e desempenho do modelo campeão.
- [Validação Estatística](docs/VALIDACAO_ESTATISTICA.md): testes de DeLong (AUC-ROC) e McNemar (limiares binarizados).
- [Testing](docs/TESTING.md): como rodar a suíte localmente.
- [Troubleshooting](docs/TROUBLESHOOTING.md): problemas comuns de ambiente, schema e execução.
- [Decisões de Design](docs/DECISOES_DE_DESIGN.md): rationale técnico das principais escolhas do projeto.

Documentação PEARLS e modelagem:

- [Processo de Geração das Features PEARLS](docs/PEARLS_PROCESSO_GERACAO_FEATURES.md)
- [Guia Metodológico de Modelos com Indicadores PEARLS](docs/GUIA_MODELOS_PEARLS_INSOLVENCIA.md)
- [Dicionário de Variáveis PEARLS](docs/pearls_feature_dictionary.md)

Referência histórica:

- [Especificações Técnicas do Sistema PEARLS](docs/PEARLS_ESPECIFICACOES_TECNICAS.md)

## Chamadas CLI mais importantes

Pipeline estrutural:

```bash
uv run tcc-processing
```

Pipeline PEARLS:

```bash
uv run python main.py
```

Orquestração de modelagem padrão:

```bash
uv run orchestration
```

Esse comando roda `logistic`, `tree`, `random_forest` e `xgboost`. O `gam` não entra automaticamente.

Na configuração padrão, a orquestração usa `fast_mode=False` (Modo B): avaliação final por holdout temporal out-of-time com embargo, tuning/calibração em validação temporal interna ao treino e sem validação cruzada walk-forward. Os cortes temporais padrão são treino/desenvolvimento até `2020-Q4`, embargo de `2021-Q1` a `2021-Q4` e teste out-of-time a partir de `2022-Q1`.

Rodar somente `gam`:

```bash
uv run orchestration --models gam
```

Rodar `gam` com preset rápido:

```bash
uv run orchestration --models gam --threshold-metrics cost --n-trials 5 --gam-fast-profile
```

Redução global:

```bash
uv run orchestration --models logistic xgboost --reduction-strategy pca --reduction-grouping global --reduction-components 8 --reduction-max-features 12 --reduction-correlation-threshold 0.90
```

Redução por grupos PEARLS:

```bash
uv run orchestration --models gam --reduction-strategy pca --reduction-grouping pearls_groups --reduction-groups P E R --reduction-components P:1,E:2,R:2,default:1 --reduction-max-features P:2,E:3,R:4,default:2 --reduction-correlation-threshold 0.90
```

## Autor

**Alexsander Lopes Camargos**

Engenheiro de dados e inteligência artificial, com foco em soluções de alta performance para o mercado financeiro.

Este projeto reflete meu interesse em automação de processos, engenharia de dados e análise financeira aplicada.

Contato para discussões técnicas, sugestões ou colaborações:

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/alexcamargos/)
[![Email](https://img.shields.io/badge/Email-D14836?style=for-the-badge&logo=gmail&logoColor=white)](mailto:alcamargos@vivaldi.net)

## Licença

Este projeto está licenciado sob a [GNU General Public License v3.0](LICENSE).
