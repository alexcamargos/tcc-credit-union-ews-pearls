# Apêndice B – Ambiente Computacional e Especificação de Dependências

Este apêndice detalha a infraestrutura computacional, o sistema operacional, o interpretador Python e o ecossistema de bibliotecas de código aberto empregados no desenvolvimento, treinamento e validação dos modelos preditivos e das ferramentas de explicabilidade (*XAI*) deste estudo.

---

### B.1 Infraestrutura de Hardware e Plataforma

Os experimentos e rotinas de busca bayesiana de hiperparâmetros foram executados no seguinte ambiente computacional:

* **Sistema Operacional:** Microsoft Windows 11 Pro (64-bit) / Compatível com Linux (Ubuntu 22.04 LTS via WSL2 / Docker).
* **Processador (CPU):** Arquitetura x86_64 multinúcleo de alta performance.
* **Memória RAM:** 32 GB DDR4.
* **Aceleração Gráfica (GPU):** NVIDIA GPU com suporte a CUDA 12.x para aceleração de matrizes de histogramas no XGBoost (`tree_method="hist"`, `device="cuda"`), com contingência automática para CPU (`device="cpu"`).
* **Gerenciador de Ambientes e Pacotes:** Astral `uv`.

---

### B.2 Especificação das Bibliotecas de Software

O ecossistema de pacotes Python é declarado em `pyproject.toml` e travado em `uv.lock`, garantindo consistência matemática e reprodutibilidade estrita dos resultados. A Tabela B.1 apresenta as principais bibliotecas e suas versões mínimas especificadas no repositório.

#### **Tabela B.1 – Especificação das Bibliotecas e Versões Mínimas do Projeto**

| Biblioteca | Versão em `pyproject.toml` | Finalidade Principal no Pipeline |
| :--- | :---: | :--- |
| **Python** | `>= 3.12` | Linguagem de programação base do pipeline |
| **pandas** | `>= 3.0.1` | Manipulação estruturada de dados em painel, merges e agregações contábeis |
| **numpy** | `>= 2.3.5` | Computação matricial e operações numéricas vetorizadas |
| **pyarrow** | `>= 23.0.1` | Serialização e leitura em disco em formato Apache Parquet |
| **pandera** | `>= 0.30.1` | Validação de contratos de dados e esquemas de DataFrames |
| **scikit-learn** | `>= 1.8.0` | Pipelines, pré-processamento, imputação, métricas e baseline linear |
| **xgboost** | `>= 3.2.0` | Algoritmo principal de aprendizado supervisionado (Extreme Gradient Boosting) |
| **optuna** | `>= 4.8.0` | Otimização bayesiana de hiperparâmetros via amostragem TPE |
| **shap** | `>= 0.51.0` | Explicabilidade global e local baseada em valores de Shapley (*TreeSHAP*) |
| **imbalanced-learn** | `>= 0.11.0` | Infraestrutura de pipeline compatível com fluxos de desbalanceamento |
| **pygam** | `>= 0.12.0` | Modelos aditivos generalizados (GAM opt-in) |
| **statsmodels** | `>= 0.14.6` | Diagnósticos econométricos, testes de hipóteses e modelos lineares generalizados |
| **matplotlib** | `>= 3.10.8` | Geração de gráficos estáticos, histogramas e curvas de densidade (KDE) |
| **seaborn** | `>= 0.13.2` | Visualização estatística e matrizes de correlação |
| **plotly** | `>= 6.6.0` | Renderização de gráficos interativos de sensibilidade e superfícies de decisão |
| **pydantic** | `>= 2.12.5` | Validação tipada de parâmetros de orquestração |
| **pydantic-settings** | `>= 2.13.1` | Carregamento tipado de configurações e variáveis de ambiente |
| **loguru** | `>= 0.7.3` | Rastreabilidade operacional e registro estruturado de logs |
| **pytest** | `>= 9.0.2` | Execução automatizada de testes unitários e de integração (`[extra: dev]`) |
| **pytest-mock** | `>= 3.15.1` | Mocks e fixtures nativas para testes isolados (`[extra: dev]`) |

---

### B.3 Controle de Aleatoriedade e Determinismo

Para neutralizar variações espúrias decorrentes de inicializações estocásticas, fixou-se a semente aleatória global em `seed = 42` em todas as etapas que envolvem amostragem, validação interna e subamostras das árvores de decisão. O manifesto de reprodutibilidade (`manifest.json`) registra adicionalmente as versões exatas instaladas em tempo de execução e os hashes SHA-256 de `uv.lock`, `dataset_pearls.parquet` e dos artefatos gerados.

---
*Fonte: Elaborado pelo autor (2026).*
