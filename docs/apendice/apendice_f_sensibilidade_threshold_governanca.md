# Apêndice F – Análise de Sensibilidade do Limiar de Decisão (Threshold): Governança Operacional do EWS para o Regulador

Este apêndice documenta a análise de sensibilidade e o comportamento paramétrico do modelo **XGBoost Otimizado** frente a variações sistemáticas no limiar de corte de probabilidade ($\tau \in [0{,}10; 0{,}90]$). Fornece-se um guia prático de governança operacional e calibração de políticas prudenciais para os órgãos fiscalizadores (Banco Central do Brasil e Centrais Cooperativas) e para o mecanismo de proteção depositária (FGCoop).

---

### F.1 Comportamento das Métricas de Classificação sob Variação de $\tau$

Em problemas com forte desbalanceamento de classes ($2{,}71\%$ de insolvências), a probabilidade predita pelo modelo $\hat{p} = P(Y=1|X)$ reflete a densidade relativa de risco. A conversão de $\hat{p}$ em uma decisão operacional binária ($\hat{Y} \in \{0, 1\}$) depende da definição do limiar de corte $\tau$, tal que:

$$\hat{Y} = \begin{cases} 1 & \text{se } \hat{p} \ge \tau \quad \text{(Cooperativa em Alerta de Insolvência)} \\ 0 & \text{se } \hat{p} < \tau \quad \text{(Cooperativa em Situação Normal)} \end{cases}$$

A Tabela F.1 expõe a curva de transição das métricas operacionais no conjunto de teste *out-of-time* ($N = 9.393$ trimestres-cooperativa; $255$ eventos reais de insolvência).

#### **Tabela F.1 – Grade de Sensibilidade Operacional do XGBoost sob Variação do Limiar ($\tau$)**

| Limiar de Corte ($\tau$) | Alertas Emitidos ($\text{VP} + \text{FP}$) | Alertas Corretos ($\text{VP}$) | Insolvências Omitidas ($\text{FN}$) | Sensibilidade (Recall) | Precisão | F1-Score | F2-Score | MCC | Custo Total ($10\text{FN} + 1\text{FP}$) | Perfil de Supervisão Associado |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **0,10** | $2.614$ | $238$ | $17$ | $93{,}33\%$ | $9{,}10\%$ | $0{,}166$ | $0{,}328$ | $0{,}198$ | $2.546$ | **Ultra-Conservador:** Varredura exaustiva |
| **0,20** | $1.462$ | $206$ | $49$ | $80{,}78\%$ | $14{,}09\%$ | $0{,}240$ | $0{,}412$ | $0{,}258$ | $1.746$ | **Conservador:** Auditoria preventiva ampla |
| **0,30** | $895$ | $171$ | $84$ | $67{,}06\%$ | $19{,}11\%$ | $0{,}297$ | $0{,}445$ | $0{,}291$ | $1.564$ | **Preventivo Estendido:** Foco em mitigação sistêmica |
| **0,40** | $567$ | $136$ | $119$ | $53{,}33\%$ | $23{,}99\%$ | $0{,}331$ | $0{,}425$ | $0{,}309$ | $1.621$ | **Equilíbrio Prudencial:** Baixo custo regulatório |
| **0,5057\*** | **396** | **105** | **150** | **41,18%** | **26,52%** | **0,323** | **0,371** | **0,307** | **1.791** | **Ponto Operacional Oficial (Custo 10:1 calibrado na CV)** |
| **0,60** | $248$ | $78$ | $177$ | $30{,}59\%$ | $31{,}45\%$ | $0{,}310$ | $0{,}308$ | $0{,}290$ | $1.940$ | **Otimização de Equipes:** Alta precisão de auditoria |
| **0,70** | $134$ | $51$ | $204$ | $20{,}00\%$ | $38{,}06\%$ | $0{,}262$ | $0{,}220$ | $0{,}261$ | $2.123$ | **Supervisão Restritiva:** Recursos humanos limitados |
| **0,80** | $62$ | $29$ | $226$ | $11{,}37\%$ | $46{,}77\%$ | $0{,}183$ | $0{,}133$ | $0{,}219$ | $2.293$ | **Intervenção Iminente:** Alta probabilidade de quebra |
| **0,90** | $18$ | $11$ | $244$ | $4{,}31\%$ | $61{,}11\%$ | $0{,}081$ | $0{,}052$ | $0{,}155$ | $2.447$ | **Liquidação Imediata:** Casos extremos e críticos |

*\*Nota: $\tau = 0{,}5057$ foi o limiar rigorosamente fixado a partir da calibração média na validação cruzada out-of-time.*

---

### F.2 Análise dos *Trade-Offs* e Dinâmica de Curvas

A variação do limiar expõe dinâmicas fundamentais para a formulação de políticas regulatórias:

1. **Trade-off Recall vs. Precisão:**
   * À medida que $\tau$ cresce de $0{,}10$ para $0{,}90$, a **Sensibilidade cai monotonicamente de $93{,}33\%$ para $4{,}31\%$**, enquanto a **Precisão avança de $9{,}10\%$ para $61{,}11\%$**.
   * Em $\tau = 0{,}20$, o modelo captura **mais de $80\%$ de todas as insolvências futuras** ($206$ de $255$ casos), emitindo uma média de $121{,}8$ alertas por trimestre no país ($1.462$ alertas no triênio).

2. **Comportamento do F1-Score e F2-Score:**
   * O **F1-Score máximo** ($0{,}331$) situa-se na faixa $\tau \in [0{,}40; 0{,}45]$, onde ocorre o equilíbrio harmônico entre precisão ($23{,}99\%$) e revocação ($53{,}33\%$).
   * O **F2-Score** (que pondera a revocação com peso $2\times$ superior à precisão) atinge seu pico em $\tau \approx 0{,}30$ ($F_2 = 0{,}445$), indicando que reguladores orientados a segurança máxima devem operar em faixas inferiores a $0{,}40$.

---

### F.3 Governança Operacional: Estratificação do EWS em Três Faixas de Ação

Com base na distribuição empírica das probabilidades geradas pelo XGBoost, recomenda-se que a autoridade supervisora estruture a atuação do *Early Warning System* em **três níveis de alerta e prontidão operacional**:

```mermaid
graph TD
    P["Probabilidade Predita pelo Modelo EWS (p)"] --> A1{"p >= 0.70"}
    P --> A2{"0.40 <= p < 0.70"}
    P --> A3{"0.20 <= p < 0.40"}
    P --> A4{"p < 0.20"}
    
    A1 -->|Sim| R["ALERTA VERMELHO (Intervenção Iminente)"]
    A2 -->|Sim| O["ALERTA LARANJA (Supervisão Especial)"]
    A3 -->|Sim| Y["ALERTA AMARELO (Monitoramento Preventivo)"]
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

#### **1. Nível 1: Alerta Amarelo ($0{,}20 \le \hat{p} < 0{,}40$ — Monitoramento Preventivo)**
* **Objetivo:** Identificar as primeiras deteriorações na rentabilidade operacional (`pearls_R12`) e no crescimento anômalo de custos (`pearls_R9`).
* **Ação Recomendada:** Inclusão automática em lista de observação trimestral; notificação preventiva à Cooperativa Central e envio de questionário de conformidade de governança.

#### **2. Nível 2: Alerta Laranja ($0{,}40 \le \hat{p} < 0{,}70$ — Supervisão Especial / Ponto Oficial)**
* **Objetivo:** Conter a perda de capital próprio (`pearls_E7_proxy`), a desvalorização de ativos (`pearls_E3`) e a escalada da inadimplência oculta (`pearls_A3_proxy`, `pearls_A1_proxy`, `pearls_P6_proxy`).
* **Ação Recomendada:** Auditoria remota aprofundada; solicitação formal de Plano de Recuperação de Solvência; restrição temporária à expansão desmedida de novas carteiras de crédito sem garantias reais.

#### **3. Nível 3: Alerta Vermelho ($\hat{p} \ge 0{,}70$ — Intervenção Iminente / Risco Crítico)**
* **Objetivo:** Proteger os recursos dos depositantes e minimizar perdas financeiras para o FGCoop.
* **Ação Recomendada:** Determinação de auditoria *in loco* extraordinária de urgência; mediação de processo de incorporação por cooperativa polo de maior porte ou instauração de Regime de Resolução / Intervenção Direta do BCB.

---
*Fonte: Elaborado pelo autor com base nos resultados das simulações computacionais da pesquisa (2026).*
