# Apêndice G – Ranking Completo de Importância das Variáveis (SHAP Global): Transparência Exaustiva de XAI para todas as 35 Features

Este apêndice documenta o ranking exaustivo de explicabilidade global (*eXplainable Artificial Intelligence* — XAI) obtido a partir dos valores de Shapley (*TreeSHAP*) aplicados ao modelo **XGBoost Otimizado** no conjunto de teste *out-of-time* ($N = 9.393$ observações). Apresentam-se a magnitude média absoluta, a participação percentual relativa, o impacto acumulado e o sentido marginal de influência para todas as **35 variáveis contábeis do Sistema PEARLS** utilizadas na modelagem.

---

### G.1 Metodologia de Cálculo dos Valores de Shapley Globais

A importância global de cada preditor $j$ ($j = 1, \dots, 33$ ativos) é formalmente definida pela média da magnitude absoluta dos valores de atribuição local de Shapley ($\phi_j^{(i)}$) calculados sobre todas as $N$ instâncias do conjunto de avaliação independente, conforme a Equação (G.1):

$$\text{SHAP Global}_j = \frac{1}{N} \sum_{i=1}^{N} \left| \phi_j^{(i)} \right| \qquad \text{(G.1)}$$

A importância relativa percentual ($\text{Imp}_j$) e a importância acumulada ($\text{ImpAcum}_j$) são calculadas pela normalização sobre a soma global de todos os atributos:

$$\text{Imp}_j = \left( \frac{\text{SHAP Global}_j}{\sum_{k=1}^{33} \text{SHAP Global}_k} \right) \times 100\% \qquad \text{(G.2)}$$

> [!NOTE]
> Enquanto os gráficos de síntese visual (*SHAP Beeswarm Summary Plot*) gerados na rotina padrão de visualização do pipeline adotam amostragem computacional ($N = 500$) para viabilizar renderização gráfica vetorial ágil, os valores reportados na Tabela G.1 refletem o **cálculo exaustivo sobre a totalidade das $9.393$ observações de teste**, garantindo precisão matemática rigorosa.

---

### G.2 Ranking Exaustivo das 35 Variáveis PEARLS

A Tabela G.1 apresenta a ordenação decrescente de relevância preditiva, o pilar contábil correspondente e a direção causal observada nos gráficos de dependência e dispersão de Shapley.

#### **Tabela G.1 – Ranking Global de Importância SHAP do Modelo XGBoost (35 Features PEARLS)**

| Rank | Código da Feature | Pilar | Nome do Indicador Contábil | SHAP Médio Absoluto ($\mu \lvert\text{SHAP}\rvert$) | Importância Relativa (%) | Importância Acumulada (%) | Sentido Marginal do Impacto no Risco de Insolvência |
| :---: | :--- | :---: | :--- | :---: | :---: | :---: | :--- |
| **1** | `pearls_R12` | **R** | Retorno Líquido sobre o Ativo (ROA) | **0,3689** | **13,10%** | **13,10%** | **Negativo:** ROA elevado reduz drasticamente o risco de insolvência. |
| **2** | `pearls_R9` | **R** | Despesas Administrativas e Pessoal / Ativo Médio | **0,3422** | **12,20%** | **25,30%** | **Positivo:** Ineficiência operacional e custos estruturais aceleram a quebra. |
| **3** | `pearls_E3` | **E** | Títulos e Valores Mobiliários / Ativo Total | **0,2149** | **7,60%** | **32,90%** | **Negativo/Não linear:** Escassez de liquidez remunerada eleva vulnerabilidade. |
| **4** | `pearls_R5` | **R** | Custo de Captação dos Depósitos | **0,1569** | **5,60%** | **38,50%** | **Positivo:** Custo excessivo para remunerar e reter depósitos corrói margens. |
| **5** | `pearls_E7_proxy` | **E** | Patrimônio Líquido Total / Ativo Total | **0,1550** | **5,50%** | **44,00%** | **Negativo:** Baixa capitalização própria expõe a instituição a choques. |
| **6** | `pearls_A3_proxy` | **A** | Financiamento de Ativos Não Geradores | **0,1355** | **4,80%** | **48,80%** | **Negativo:** Déficit de recursos gratuitos para ativos não rentáveis eleva risco. |
| **7** | `pearls_E5` | **E** | Depósitos dos Membros / Ativo Total | **0,1273** | **4,50%** | **53,30%** | **Negativo:** Base sólida de depósitos confere estabilidade financeira. |
| **8** | `pearls_S7_proxy` | **S** | Crescimento do Patrimônio Líquido | **0,1224** | **4,40%** | **57,70%** | **Negativo:** Descapitalização contínua antecipa insolvência estrutural. |
| **9** | `pearls_S11` | **S** | Crescimento do Ativo Total | **0,1224** | **4,40%** | **62,10%** | **Não linear:** Encolhimento de balanço ou expansão desmedida elevam risco. |
| **10** | `pearls_R6` | **R** | Custo de Empréstimos e Repasses | **0,1219** | **4,30%** | **66,40%** | **Positivo:** Dependência de captações externas onerosas amplia perdas. |
| **11** | `pearls_S5` | **S** | Crescimento dos Depósitos dos Membros | **0,0988** | **3,52%** | **69,99%** | **Negativo:** Fuga silenciosa de depósitos precipita crise de confiança. |
| **12** | `pearls_R1` | **R** | Rendimento da Carteira de Crédito | **0,0953** | **3,39%** | **73,38%** | **Negativo:** Baixo spread e taxas defasadas reduzem geração de sobras. |
| **13** | `pearls_P6_proxy` | **P** | Margem de Solvência Ampliada | **0,0915** | **3,26%** | **76,64%** | **Negativo:** Deterioração do capital não comprometido aumenta risco de quebra. |
| **14** | `pearls_L3` | **L** | Disponibilidades / Ativo Total | **0,0856** | **3,05%** | **79,69%** | **Negativo:** Caixa imediato escasso dificulta resposta a saques atípicos. |
| **15** | `pearls_A1_proxy` | **A** | Provisão Percebida / Carteira Bruta | **0,0806** | **2,87%** | **82,56%** | **Positivo:** Densidade de provisões reflete alto risco percebido na carteira. |
| **16** | `pearls_E1` | **E** | Empréstimos Líquidos / Ativo Total | **0,0777** | **2,77%** | **85,33%** | **Não linear:** Baixa originação de crédito reduz rentabilidade; excesso gera risco. |
| **17** | `pearls_S1` | **S** | Crescimento da Carteira de Crédito Líquida | **0,0666** | **2,37%** | **87,70%** | **Não linear:** Crescimento agressivo descontrolado ou retração acentuada. |
| **18** | `pearls_L2_proxy` | **L** | Reservas de Liquidez Estimadas / Depósitos | **0,0553** | **1,97%** | **89,67%** | **Negativo:** Falta de reservas líquidas reduz flexibilidade financeira. |
| **19** | `pearls_P4_proxy` | **P** | Estimativa de Baixas por Perdas (Write-offs) | **0,0488** | **1,74%** | **91,41%** | **Positivo:** Aceleração de perdas irrecuperáveis consome margem operacional. |
| **20** | `pearls_R13_proxy` | **R** | Retorno sobre o Capital dos Membros (ROE) | **0,0362** | **1,29%** | **92,70%** | **Negativo:** Prejuízos sucessivos sobre o PL indicam inviabilidade econômica. |
| **21** | `pearls_S6` | **S** | Crescimento de Empréstimos e Repasses | **0,0357** | **1,27%** | **93,97%** | **Positivo:** Recurso crescente a socorro de terceiros sinaliza iliquidez. |
| **22** | `pearls_L1` | **L** | Disponibilidades e Aplicações / Depósitos | **0,0336** | **1,20%** | **95,17%** | **Negativo:** Cobertura de depósitos insuficiente gera risco de corrida bancária. |
| **23** | `pearls_P1` | **P** | Cobertura de Inadimplência Longa (> 12m) | **0,0262** | **0,93%** | **96,10%** | **Negativo:** Subprovisionamento crônico de créditos vencidos há mais de 1 ano. |
| **24** | `pearls_E6` | **E** | Empréstimos e Repasses / Ativo Total | **0,0251** | **0,89%** | **96,99%** | **Positivo:** Dependência excessiva de linhas interfinanceiras e de terceiros. |
| **25** | `pearls_S3` | **S** | Crescimento de TVM e Derivativos | **0,0236** | **0,84%** | **97,83%** | **Não linear:** Volatilidade na alocação de títulos patrimoniais. |
| **26** | `pearls_R8` | **R** | Resultado de Intermediação Ajustado / Ativo | **0,0164** | **0,58%** | **98,41%** | **Negativo:** Compressão da margem financeira líquida de provisões. |
| **27** | `pearls_R3` | **R** | Rendimento de TVM e Derivativos | **0,0128** | **0,46%** | **98,87%** | **Negativo:** Baixa rentabilidade dos ativos de tesouraria de longo prazo. |
| **28** | `pearls_A2` | **A** | Ativos Não Geradores de Renda / Ativo Total | **0,0096** | **0,34%** | **99,21%** | **Positivo:** Acúmulo de bens não de uso (BNDU) e ativos improdutivos. |
| **29** | `pearls_P2` | **P** | Cobertura de Inadimplência Curta (1 a 12m) | **0,0089** | **0,32%** | **99,53%** | **Negativo:** Déficit de provisões para créditos em atraso recente. |
| **30** | `pearls_R10` | **R** | Despesa de Provisão no DRE / Ativo Médio | **0,0076** | **0,27%** | **99,80%** | **Positivo:** Carga imediata de provisões absorvendo receitas correntes. |
| **31** | `pearls_E2` | **E** | Aplicações Interfinanceiras / Ativo Total | **0,0028** | **0,10%** | **99,90%** | **Negativo:** Escassez de aplicações no mercado interfinanceiro. |
| **32** | `pearls_S2` | **S** | Crescimento das Aplicações Interfinanceiras | **0,0025** | **0,09%** | **99,99%** | **Não linear:** Variação abrupta na liquidez interbancária de curto prazo. |
| **33** | `pearls_R2` | **R** | Rendimento de Aplicações Interfinanceiras | **0,0005** | **0,02%** | **100,00%** | **Negativo:** Rendimento abaixo do referencial CDI nas aplicações. |
| **—** | `pearls_E4` | **E** | Investimentos Não Financeiros / Ativo Total | **0,0000** | **0,00%** | **100,00%** | Invariante na base pública ($0{,}0$). |
| **—** | `pearls_S4` | **S** | Crescimento de Investimentos Não Financeiros | **0,0000** | **0,00%** | **100,00%** | Invariante na base pública ($0{,}0$). |

---

### G.3 Síntese Estrutural por Pilares Contábeis do Sistema PEARLS

A Tabela G.2 consolida a contribuição relativa agregada de cada um dos seis pilares contábeis no processo de tomada de decisão do modelo XGBoost.

#### **Tabela G.2 – Decomposição da Importância Preditiva por Pilar PEARLS**

| Pilar PEARLS | Dimensão Contábil Avaliada | Soma da Importância Relativa (%) | Variáveis Principais no Pilar |
| :---: | :--- | :---: | :--- |
| **R** | **Rentabilidade e Eficiência de Custos** (*Rates of Return & Costs*) | **41,12%** | `pearls_R12` (13,10%), `pearls_R9` (12,20%), `pearls_R5` (5,60%), `pearls_R6` (4,30%), `pearls_R1` (3,39%) |
| **E** | **Estrutura Financeira e Alavancagem** (*Effective Financial Structure*) | **21,51%** | `pearls_E3` (7,60%), `pearls_E7_proxy` (5,50%), `pearls_E5` (4,50%), `pearls_E1` (2,77%) |
| **S** | **Sinais de Crescimento e Dinâmica** (*Signs of Growth*) | **16,85%** | `pearls_S7_proxy` (4,40%), `pearls_S11` (4,40%), `pearls_S5` (3,52%), `pearls_S1` (2,37%) |
| **A** | **Qualidade dos Ativos e Inadimplência** (*Asset Quality*) | **8,06%** | `pearls_A3_proxy` (4,80%), `pearls_A1_proxy` (2,87%), `pearls_A2` (0,34%) |
| **P** | **Proteção e Suficiência de Provisões** (*Protection*) | **6,25%** | `pearls_P6_proxy` (3,26%), `pearls_P4_proxy` (1,74%), `pearls_P1` (0,93%), `pearls_P2` (0,32%) |
| **L** | **Liquidez e Gestão de Tesouraria** (*Liquidity*) | **6,22%** | `pearls_L3` (3,05%), `pearls_L2_proxy` (1,97%), `pearls_L1` (1,20%) |
| **Total** | **Sistema PEARLS Completo** | **100,00%** | **Conjunto Integral de Indicadores PEARLS** |

---

### G.4 Conclusões Prudenciais da Análise de Explicabilidade

1. **Predominância Absoluta da Rentabilidade e Eficiência Operacional (Pilar R — 41,12%):**
   * O rácio de retorno sobre o ativo (`pearls_R12`) e o indicador de despesas administrativas/pessoal (`pearls_R9`) despontam conjuntamente no topo do ranking global, respondendo por **$25,30\%$ de toda a capacidade preditiva do modelo**. Cooperativas que entram em trajetória persistente de perdas líquidas ou enfrentam sobrecarga de custos estruturais esgotam gradualmente seu capital, constituindo o principal vetor precursor da falência cooperativa.
   * O custo de captação de depósitos (`pearls_R5`, 5,60%) e o custo de captações externas (`pearls_R6`, 4,30%) confirmam que a perda de margem financeira decorrente de custos excessivos de *funding* precipita a deterioração da solvência.

2. **O Papel Estrutural do Patrimônio e da Carteira de Investimentos (Pilar E — 21,51%):**
   * A composição de títulos e valores mobiliários (`pearls_E3`, 7,60%) e o patrimônio líquido total (`pearls_E7_proxy`, 5,50%) demonstram que reservas patrimoniais robustas e alocação prudente em títulos de liquidez são barreiras indispensáveis para a absorção de perdas inesperadas.

3. **Sinais de Dinâmica e Descapitalização (Pilar S — 16,85%):**
   * A descapitalização expressa pela retração do patrimônio líquido (`pearls_S7_proxy`, 4,40%), a instabilidade de crescimento do ativo (`pearls_S11`, 4,40%) e a contração nos depósitos dos associados (`pearls_S5`, 3,52%) atuam como os primeiros sinais dinâmicos (*early warnings*) captados pelo modelo antes da manifestação de atrasos críticos na carteira.

---
*Fonte: Elaborado pelo autor com base nos resultados das simulações computacionais e cálculos de TreeSHAP da pesquisa (2026).*
