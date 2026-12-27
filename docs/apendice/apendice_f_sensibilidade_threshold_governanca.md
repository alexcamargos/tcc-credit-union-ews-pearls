# Apêndice F – Análise de Sensibilidade do Limiar de Decisão (Threshold): Governança Operacional do EWS para o Regulador

Este apêndice documenta a análise de sensibilidade e o comportamento paramétrico do modelo **XGBoost Otimizado** (`notebook/03_modeling/03.3_pipeline/outputs/xgboost/reproducibility/cost/predictions/test_predictions.parquet`) frente a variações sistemáticas no limiar de corte de probabilidade (`τ ∈ [0,10; 0,90]`). O objetivo é subsidiar a calibração de políticas prudenciais por órgãos fiscalizadores (Banco Central do Brasil e Centrais Cooperativas) e pelo mecanismo de proteção depositária (FGCoop).

---

### F.1 Comportamento das Métricas de Classificação sob Variação de τ

Em problemas com forte desbalanceamento de classes (2,71% de insolvências), a probabilidade predita pelo modelo reflete a densidade relativa de risco. A conversão de $\hat{p}$ em uma decisão binária ($\hat{Y} \in \lbrace 0, 1 \rbrace$) depende do limiar de corte $\tau$:

```math
\hat{Y} = \begin{cases} 1 & \text{se } \hat{p} \ge \tau \quad \text{(Cooperativa em Alerta de Insolvência)} \\ 0 & \text{se } \hat{p} < \tau \quad \text{(Cooperativa em Situação Normal)} \end{cases}
```

A Tabela F.1 expõe a curva monotônica de transição das métricas operacionais no conjunto de teste *out-of-time* (`N = 9.393` trimestres-cooperativa; `255` eventos reais de insolvência; probabilidade máxima predita igual a `0,8590`).

#### **Tabela F.1 – Grade de Sensibilidade Operacional do XGBoost sob Variação do Limiar (τ)**

| Limiar de Corte (τ) | Alertas Emitidos (VP + FP) | Alertas Corretos (VP) | Insolvências Omitidas (FN) | Sensibilidade (Recall) | Precisão | F1-Score | F2-Score | MCC | Custo Total (10×FN + 1×FP) | Perfil de Supervisão Associado |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **0,10** | 2.074 | 190 | 65 | 74,51% | 9,16% | 0,163 | 0,307 | 0,211 | 2.534 | **Ultra-Conservador:** Varredura ampla com alta carga de alarmes |
| **0,20** | 767 | 140 | 115 | 54,90% | 18,25% | 0,274 | 0,392 | 0,285 | 1.777 | **Preventivo (Alerta Amarelo):** Pico de F2 e menor custo na grade fixa |
| **0,2962\*** | **396** | **105** | **150** | **41,18%** | **26,52%** | **0,323** | **0,371** | **0,307** | **1.791** | **Ponto Oficial — Modo B (Custo 10:1):** Máximo F1 e MCC na grade |
| **0,30** | 388 | 103 | 152 | 40,39% | 26,55% | 0,320 | 0,366 | 0,304 | 1.805 | **Amarelo Estendido:** Comportamento próximo ao ponto oficial |
| **0,40** | 209 | 72 | 183 | 28,24% | 34,45% | 0,310 | 0,293 | 0,295 | 1.967 | **Alerta Laranja:** Foco seletivo com precisão acima de 34% |
| **0,60** | 83 | 29 | 226 | 11,37% | 34,94% | 0,172 | 0,131 | 0,187 | 2.314 | **Otimização de Equipes:** Maior precisão entre os cortes avaliados |
| **0,70** | 62 | 17 | 238 | 6,67% | 27,42% | 0,107 | 0,079 | 0,124 | 2.425 | **Alerta Vermelho:** Recursos humanos restritos |
| **0,80** | 47 | 10 | 245 | 3,92% | 21,28% | 0,066 | 0,047 | 0,081 | 2.487 | **Intervenção Iminente:** Casos extremos no topo da distribuição |
| **0,90** | 0 | 0 | 255 | 0,00% | 0,00% | 0,000 | 0,000 | 0,000 | 2.550 | **Sem Alertas:** Nenhuma observação atingiu p ≥ 0,90 (máximo = 0,8590) |

*\*Nota: `τ = 0,2962` (`0,296183`) foi fixado pela calibração no **Modo B (`fast_mode = False`)** sobre a validação temporal interna ao treino (`n_fit = 96.929`, `n_val = 1.699`), sem contato com o conjunto de teste 2022–2024.*

---

### F.2 Análise dos *Trade-Offs* e Dinâmica de Curvas

A variação do limiar sobre as predições congeladas evidencia três pontos práticos:

1. **Trade-off Recall vs. Precisão:**
   * À medida que `τ` sobe de `0,10` para `0,80`, o número de alertas cai monotonicamente de **2.074 para 47** e a **Sensibilidade cai de 74,51% para 3,92%**.
   * Em `τ = 0,20`, o modelo captura **54,90% das insolvências futuras** (140 de 255 casos), emitindo média de **63,9 alertas por trimestre** no país (767 no triênio) e atingindo o **menor custo da grade fixa (1.777)**.
   * A **Precisão** sobe até **34,94% em `τ = 0,60`**, mas decresce nos extremos superiores porque há poucas observações com probabilidade acima de `0,70`. Em `τ = 0,90`, não há alertas emitidos (`max(p) = 0,8590`).

2. **Comportamento de F1-Score, F2-Score e MCC:**
   * O **F1-Score máximo (0,323)** e o **MCC máximo (0,307)** da grade coincidem com o ponto operacional oficial **`τ = 0,2962*`**.
   * O **F2-Score** (que pondera Recall duas vezes acima da precisão) atinge seu pico em **`τ = 0,20` (`F2 = 0,392`)**, indicando preferência por faixas inferiores a `0,30` quando o objetivo regulatório é maximizar captura.

---

### F.3 Governança Operacional: Estratificação do EWS em Quatro Faixas (Regular e Três Níveis de Alerta)

Com base na distribuição empírica das probabilidades geradas pelo XGBoost, recomenda-se estruturar a atuação do *Early Warning System* em uma faixa regular e **três níveis de alerta operacional**:

```mermaid
graph TD
    P["Probabilidade Predita pelo Modelo EWS (p)"] --> A1{"p >= 0.70"}
    P --> A2{"0.40 <= p < 0.70"}
    P --> A3{"0.20 <= p < 0.40"}
    P --> A4{"p < 0.20"}
    
    A1 -->|Sim| R["ALERTA VERMELHO (Intervenção Iminente)"]
    A2 -->|Sim| O["ALERTA LARANJA (Supervisão Especial)"]
    A3 -->|Sim| Y["ALERTA AMARELO (Monitoramento Preventivo / Ponto Oficial)"]
    A4 -->|Sim| G["REGULAR (Monitoramento Ordinário)"]
    
    R --> R1["Inspeção in loco extraordinária imediata"]
    R --> R2["Exigência de aporte de capital ou plano de saneamento"]
    R --> R3["Comunicação preventiva e provisionamento no FGCoop"]
    
    O --> O1["Auditoria remota focada nos indicadores R12, R9 e E3"]
    O --> O2["Revisão trimestral de metas de contenção de custos"]
    
    Y --> Y1["Acompanhamento automático via painel do BCB"]
    Y --> Y2["Envio de questionário de conformidade contábil"]
    
    G --> G1["Fluxo padrão de fiscalização trimestral"]
```

#### **1. Nível 1: Alerta Amarelo (`0,20 <= p < 0,40` — Monitoramento Preventivo / Ponto Oficial `τ = 0,2962`)**
* **Objetivo:** Detectar as primeiras deteriorações na rentabilidade operacional (`pearls_R12`) e no custo administrativo (`pearls_R9`), além de operar o ponto de corte oficial (`τ = 0,2962`, F1 = 0,323, MCC = 0,307, Custo 10:1 = 1.791).
* **Ação Recomendada:** Inclusão em lista de observação trimestral, notificação preventiva à Cooperativa Central e questionário de governança contábil.

#### **2. Nível 2: Alerta Laranja (`0,40 <= p < 0,70` — Supervisão Especial)**
* **Objetivo:** Conter perda de capital próprio (`pearls_E7_proxy`), desalocação de títulos (`pearls_E3`) e pressão de financiamento de ativos não geradores (`pearls_A3_proxy`).
* **Ação Recomendada:** Auditoria remota aprofundada, solicitação formal de Plano de Recuperação de Solvência e acompanhamento trimestral de contenção de custos.

#### **3. Nível 3: Alerta Vermelho (`p >= 0,70` — Intervenção Iminente / Risco Crítico)**
* **Objetivo:** Proteger recursos dos depositantes e mitigar perdas para o FGCoop.
* **Ação Recomendada:** Auditoria *in loco* extraordinária, avaliação de incorporação por cooperativa polo de maior porte ou instauração de Regime de Resolução junto ao BCB.

---
*Fonte: Elaborado pelo autor a partir das predições congeladas em `notebook/03_modeling/03.3_pipeline/outputs/xgboost/reproducibility/cost/predictions/test_predictions.parquet` (2026).*
