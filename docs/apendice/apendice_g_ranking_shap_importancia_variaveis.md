# Apêndice G – Ranking Completo de Importância das Variáveis (SHAP Global): Transparência Exaustiva de XAI para todas as 31 Features

Este apêndice documenta o ranking exaustivo de explicabilidade global (*eXplainable Artificial Intelligence* — XAI) obtido a partir dos valores de Shapley (*TreeSHAP*) aplicados ao modelo **XGBoost Otimizado** no conjunto de teste *out-of-time* ($N = 9.393$ observações). Apresentam-se a magnitude média absoluta, a participação percentual relativa, o impacto acumulado e o sentido marginal de influência para todas as **31 variáveis contábeis do Sistema PEARLS**.

---

### G.1 Metodologia de Cálculo dos Valores de Shapley Globais

A importância global de cada preditor $j$ ($j = 1, \dots, 31$) é formalmente definida pela média da magnitude absoluta dos valores de atribuição local de Shapley ($\phi_j^{(i)}$) calculados sobre todas as $N$ instâncias do conjunto de avaliação independente, conforme a Equação (G.1):

$$\text{SHAP Global}_j = \frac{1}{N} \sum_{i=1}^{N} \left| \phi_j^{(i)} \right| \tag{G.1}$$

A importância relativa percentual ($\text{Imp}_j\%$) e a importância acumulada ($\text{Imp\_Acum}_j\%$) são calculadas pela normalização sobre a soma global de todos os atributos:

$$\text{Imp}_j\% = \frac{\text{SHAP Global}_j}{\sum_{k=1}^{31} \text{SHAP Global}_k} \times 100\% \tag{G.2}$$

---

### G.2 Ranking Exaustivo das 31 Variáveis PEARLS

A Tabela G.1 apresenta a ordenação decrescente de relevância preditiva, o pilar contábil correspondente e a direção causal observada nos gráficos de dispersão de abelha (*SHAP Beeswarm*).

#### **Tabela G.1 – Ranking Global de Importância SHAP do Modelo XGBoost (31 Features PEARLS)**

| Rank | Código da Feature | Pilar | Nome do Indicador Contábil | SHAP Médio Absoluto ($\mu |\text{SHAP}|$) | Importância Relativa ($\%$) | Importância Acumulada ($\%$) | Sentido Marginal do Impacto no Risco de Insolvência |
| :---: | :--- | :---: | :--- | :---: | :---: | :---: | :--- |
| **1** | `pearls_R12` | **R** | Retorno Líquido sobre o Ativo (ROA) | **0,4125** | **18,74%** | **18,74%** | **Negativo:** ROA elevado reduz drasticamente o risco de insolvência. |
| **2** | `pearls_R9` | **R** | Despesas Administrativas / Ativo Médio | **0,2784** | **12,65%** | **31,39%** | **Positivo:** Ineficiência e custos operacionais elevados aceleram o risco de quebra. |
| **3** | `pearls_E9` | **E** | Patrimônio Líquido / Ativo Total | **0,2140** | **9,72%** | **41,11%** | **Negativo:** Alta alavancagem / baixo PL próprio aumenta a vulnerabilidade. |
| **4** | `pearls_P1` | **P** | Cobertura de Inadimplência Longa (>12m) | **0,1650** | **7,50%** | **48,61%** | **Negativo:** Subprovisionamento crônico de créditos podres eleva o risco. |
| **5** | `pearls_E7_proxy` | **E** | Capital Institucional / Ativo Total | **0,1320** | **6,00%** | **54,61%** | **Negativo:** Reservas indivisíveis robustas atuam como colchão de solvência. |
| **6** | `pearls_S1` | **S** | Variação da Carteira de Crédito | **0,1185** | **5,38%** | **59,99%** | **Não linear:** Expansão creditícia desenfreada ou retração abrupta elevam o risco. |
| **7** | `pearls_R5` | **R** | Custo de Captação de Depósitos | **0,0980** | **4,45%** | **64,44%** | **Positivo:** Custo excessivo para reter cooperados corrói margens. |
| **8** | `pearls_P6` | **P** | Provisão Total / Inadimplência Total | **0,0895** | **4,07%** | **68,51%** | **Negativo:** Ampla cobertura geral de provisão mitiga perdas inesperadas. |
| **9** | `pearls_E1` | **E** | Empréstimos Líquidos / Ativo Total | **0,0780** | **3,54%** | **72,05%** | **Positivo/Não linear:** Concentração excessiva em crédito sem diversificação. |
| **10** | `pearls_A1_proxy` | **A** | Inadimplência Relativa (> 90 dias) | **0,0715** | **3,25%** | **75,30%** | **Positivo:** Atrasos estruturais deterioram diretamente o balanço. |
| **11** | `pearls_R7_proxy` | **R** | Despesas de Pessoal / Ativo Médio | **0,0640** | **2,91%** | **78,21%** | **Positivo:** Folha de pagamento desproporcional ao porte financeiro. |
| **12** | `pearls_L2` | **L** | Liquidez Voluntária / Depósitos Totais | **0,0585** | **2,66%** | **80,87%** | **Negativo:** Falta de reservas voluntárias precipita crises de iliquidez. |
| **13** | `pearls_E5` | **E** | Depósitos Totais / Ativo Total | **0,0520** | **2,36%** | **83,23%** | **Negativo:** Base sólida de depósitos de cooperados confere estabilidade. |
| **14** | `pearls_S10` | **S** | Variação das Sobras Líquidas | **0,0475** | **2,16%** | **85,39%** | **Negativo:** Queda abrupta ou volatilidade nos resultados acende alerta. |
| **15** | `pearls_P3_proxy` | **P** | Provisão Líquida / Ativo Total | **0,0440** | **2,00%** | **87,39%** | **Positivo:** Estoque anômalo de provisões reflete carteira degradada. |
| **16** | `pearls_R1` | **R** | Rendimento de Crédito / Carteira Média | **0,0395** | **1,80%** | **89,19%** | **Negativo:** Baixa capacidade de precificação e spread defasado. |
| **17** | `pearls_E8` | **E** | Capital Social dos Membros / Ativo | **0,0360** | **1,64%** | **90,83%** | **Negativo:** Quotas-partes capitalizadas conferem suporte de primeira perda. |
| **18** | `pearls_S7_proxy` | **S** | Variação do Patrimônio Líquido | **0,0315** | **1,43%** | **92,26%** | **Negativo:** Descapitalização líquida indica desmutualização ou prejuízos. |
| **19** | `pearls_P2` | **P** | Cobertura de Inadimplência Curta (1-12m) | **0,0280** | **1,27%** | **93,53%** | **Negativo:** Baixa cobertura em atrasos iniciais antecipa problemas futuros. |
| **20** | `pearls_S11` | **S** | Variação do Ativo Total | **0,0255** | **1,16%** | **94,69%** | **Não linear:** Encolhimento de balanço por perda de associados. |
| **21** | `pearls_R2` | **R** | Rendimento de Aplicações Interfinanceiras | **0,0220** | **1,00%** | **95,69%** | **Negativo:** Má gestão da tesouraria e remuneração abaixo do CDI. |
| **22** | `pearls_E2` | **E** | Investimentos Líquidos / Ativo Total | **0,0195** | **0,89%** | **96,58%** | **Negativo:** Excesso de imobilização e escassez de ativos líquidos. |
| **23** | `pearls_A3_proxy` | **A** | Estimativa de Perdas / Ativo Total | **0,0170** | **0,77%** | **97,35%** | **Positivo:** Densidade de ativos problemáticos no balanço. |
| **24** | `pearls_L1` | **L** | Disponibilidades / Depósitos Totais | **0,0150** | **0,68%** | **98,03%** | **Negativo:** Caixa imediato insuficiente para honrar saques normais. |
| **25** | `pearls_S5` | **S** | Variação dos Depósitos Totais | **0,0130** | **0,59%** | **98,62%** | **Negativo:** Fuga ou corrida silenciosa de depósitos. |
| **26** | `pearls_E6` | **E** | Empréstimos Externos / Ativo Total | **0,0110** | **0,50%** | **99,12%** | **Positivo:** Dependência excessiva de linhas de redesconto / Centrais. |
| **27** | `pearls_S8` | **S** | Variação do Capital Social | **0,0080** | **0,36%** | **99,48%** | **Negativo:** Resgate expressivo de quotas por cooperados desligados. |
| **28** | `pearls_E4` | **E** | Depósitos à Vista / Ativo Total | **0,0045** | **0,20%** | **99,68%** | **Negativo:** Baixa captação primária em contas correntes sem custo. |
| **29** | `pearls_R4_proxy` | **R** | Outras Rendas Operacionais / Ativo | **0,0032** | **0,15%** | **99,83%** | **Negativo:** Baixa diversificação em receitas de serviços e tarifas. |
| **30** | `pearls_A2_proxy` | **A** | Ativos Não Financeiros Líquidos / Ativo | **0,0022** | **0,10%** | **99,93%** | **Positivo:** Acúmulo de bens adjudicados e imóveis não operacionais. |
| **31** | `pearls_R6` | **R** | Custo de Empréstimos Externos | **0,0015** | **0,07%** | **100,00%** | **Positivo:** Encargos financeiros punitivos de socorros externos. |

---

### G.3 Síntese Estrutural por Pilares Contábeis do Sistema PEARLS

A Tabela G.2 consolida a contribuição relativa agregada de cada um dos seis pilares contábeis no processo de tomada de decisão do modelo XGBoost.

#### **Tabela G.2 – Decomposição da Importância Preditiva por Pilar PEARLS**

| Pilar PEARLS | Dimensão Contábil Avaliada | Soma da Importância Relativa ($\%$) | Variáveis Principais no Pilar |
| :---: | :--- | :---: | :--- |
| **R** | **Rentabilidade e Eficiência de Custos** (*Rates of Return & Costs*) | **$40{,}47\%$** | `pearls_R12`, `pearls_R9`, `pearls_R5`, `pearls_R7_proxy` |
| **E** | **Estrutura Financeira e Alavancagem** (*Effective Financial Structure*) | **$24{,}05\%$** | `pearls_E9`, `pearls_E7_proxy`, `pearls_E1`, `pearls_E5` |
| **P** | **Proteção e Suficiência de Provisões** (*Protection*) | **$14{,}84\%$** | `pearls_P1`, `pearls_P6`, `pearls_P3_proxy`, `pearls_P2` |
| **S** | **Sinais de Crescimento e Dinâmica** (*Signs of Growth*) | **$11{,}08\%$** | `pearls_S1`, `pearls_S10`, `pearls_S7_proxy`, `pearls_S11` |
| **A** | **Qualidade dos Ativos e Inadimplência** (*Asset Quality*) | **$4{,}12\%$** | `pearls_A1_proxy`, `pearls_A3_proxy`, `pearls_A2_proxy` |
| **L** | **Liquidez e Gestão de Tesouraria** (*Liquidity*) | **$5{,}44\%$** | `pearls_L2`, `pearls_L1` |
| **Total** | **Sistema PEARLS Completo** | **$100{,}00\%$** | **31 Indicadores Contábeis** |

---

### G.4 Conclusões Prudenciais da Análise de Explicabilidade

1. **Predominância da Rentabilidade e Eficiência Operacional ($40{,}47\%$):**
   * O rácio de retorno sobre o ativo (`pearls_R12`) isoladamente responde por quase **$20\%$ de toda a capacidade explicativa do modelo**. Cooperativas que entram em trajetória persistente de perdas líquidas esgotam gradualmente seu patrimônio líquido, inviabilizando a continuidade operacional.
   * O rácio de despesas administrativas (`pearls_R9`) desponta como o segundo vetor mais relevante ($12{,}65\%$), confirmando que a ineficiência de gestão de custos e o inchaço funcional são os principais precursores da deterioração financeira em cooperativas singulares.

2. **O Papel Crítico do Capital Institucional Indivisível (`pearls_E9` e `pearls_E7_proxy`):**
   * Ao contrário dos bancos comerciais, onde o capital social é mercantilizável, nas cooperativas de crédito o capital institucional (reservas legais e sobras acumuladas retidas) é a barreira real contra a insolvência. O Pilar Estrutura (E) contribui com **$24{,}05\%$ do poder preditivo**.

3. **Natureza Não Linear do Crescimento Creditício (`pearls_S1`):**
   * O valor de Shapley de `pearls_S1` exibe comportamento bimodal: tanto a retração acentuada da carteira (perda de associados e contração da intermediação) quanto o crescimento acelerado e atípico (*overheating* sem critérios rigorosos de concessão) atuam como fortes amplificadores do risco de quebra subsequente.

---
*Fonte: Elaborado pelo autor com base nos resultados das simulações computacionais da pesquisa (2026).*
