# Apêndice B – Ambiente Computacional e Especificação de Dependências

Este apêndice detalha a infraestrutura computacional, o sistema operacional, o interpretador Python e o ecossistema de bibliotecas de código aberto empregados no desenvolvimento, treinamento e validação dos modelos preditivos e das ferramentas de explicabilidade (*XAI*) deste estudo.

---

### B.1 Infraestrutura de Hardware e Plataforma

Os experimentos e rotinas de busca bayesiana de hiperparâmetros foram executados no seguinte ambiente computacional:

* **Sistema Operacional:** Microsoft Windows 11 Pro (64-bit) / Compatível com Linux (Ubuntu 22.04 LTS via WSL2 / Docker).
* **Processador (CPU):** Arquitetura x86_64 multinúcleo de alta performance.
* **Memória RAM:** 32 GB DDR4.
* **Aceleração Gráfica (GPU):** NVIDIA GPU com suporte a CUDA 12.x para aceleração de matrizes de histogramas no XGBoost (`tree_method="hist"`, `device="cuda"`), com mecanismo de contingência automática para CPU (`device="cpu"`).
* **Gerenciador de Ambientes e Pacotes:** Astral `uv` (versão $\ge 0.4.0$).

---

### B.2 Especificação das Bibliotecas de Software

O ecossistema de pacotes Python foi rigorosamente congelado e documentado via arquivo `uv.lock` e `pyproject.toml`, garantindo consistência matemática e reprodutibilidade estrita dos resultados. A Tabela B.1 apresenta as principais bibliotecas e suas respectivas atribuições no ciclo de vida do projeto.

#### **Tabela B.1 – Especificação das Bibliotecas e Versões do Projeto**

| Biblioteca | Versão de Referência | Finalidade Principal no Pipeline |
| :--- | :---: | :--- |
| **Python** | $\ge 3.12$ | Linguagem de programação base do pipeline |
| **pandas** | $\ge 2.2.0$ | Manipulação estruturada de dados em painel, merges e agregações contábeis |
| **numpy** | $\ge 1.26.0$ | Computação matricial e operações numéricas vetorizadas |
| **pyarrow** | $\ge 15.0.0$ | Serialização e leitura em disco de alta performance em formato Apache Parquet |
| **pandera** | $\ge 0.18.0$ | Validação estrita de contratos de dados e esquemas de dataframes em tempo de execução |
| **scikit-learn** | $\ge 1.4.0$ | Métricas de avaliação, pré-processamento, imputação e modelo baseline (Regressão Logística) |
| **xgboost** | $\ge 2.0.0$ | Algoritmo principal de aprendizado supervisionado (Extreme Gradient Boosting) |
| **optuna** | $\ge 3.6.0$ | Framework de otimização bayesiana de hiperparâmetros via amostragem TPE |
| **shap** | $\ge 0.45.0$ | Explicabilidade e interpretabilidade global e local baseada em valores de Shapley (*TreeSHAP*) |
| **imbalanced-learn** | $\ge 0.12.0$ | Algoritmos de tratamento de desbalanceamento e métricas sensíveis a custo |
| **statsmodels** | $\ge 0.14.0$ | Diagnósticos econométricos, testes de hipóteses e modelos lineares generalizados |
| **matplotlib** | $\ge 3.8.0$ | Geração de gráficos estáticos, histogramas e curvas de densidade (KDE) |
| **seaborn** | $\ge 0.13.0$ | Visualização estatística e matrizes de correlação |
| **plotly** | $\ge 5.20.0$ | Renderização de gráficos interativos de sensibilidade e superfícies de decisão |
| **pydantic** | $\ge 2.6.0$ | Validação tipada de parâmetros de orquestração e configurações do sistema |
| **loguru** | $\ge 0.7.2$ | Rastreabilidade operacional e registro estruturado de logs de execução |
| **pytest** | $\ge 8.0.0$ | Framework para execução automatizada de testes unitários e de integração |
| **pytest-mock** | $\ge 3.14.0$ | Criação de mocks e fixtures nativas para testes de componentes isolados |

---

### B.3 Controle de Aleatoriedade e Determinismo

Para neutralizar variações espúrias decorrentes de inicializações estocásticas, fixou-se a semente aleatória global em **`seed = 42`** em todas as etapas que envolvem amostragem, embaralhamento interno de validação e divisões de subamostras no treinamento das árvores de decisão.

---
*Fonte: Elaborado pelo autor (2026).*
