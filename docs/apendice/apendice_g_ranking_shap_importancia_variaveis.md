# Apêndice G – Ranking Completo de Importância das Variáveis (SHAP Global): Transparência de XAI para as 32 Features do Modelo

Este apêndice documenta o ranking de explicabilidade global (*eXplainable Artificial Intelligence* — XAI) obtido com valores de Shapley (*TreeSHAP*) sobre o modelo **XGBoost Otimizado** (`notebook/03_modeling/03.3_pipeline/outputs/xgboost/reproducibility/cost/models/model_final.pkl`) avaliado no conjunto de teste *out-of-time* (`N = 9.393` observações).

> **Reconciliação de contagem (36 canônicas vs. 32 no modelo):** A whitelist `PEARLS_FEATURES` (`src/pearls/groups.py`) define **36** indicadores canônicos. Quatro deles (`pearls_P1`, `pearls_P2`, `pearls_R2` e `pearls_R3`) são 100% `NaN` (`blocked` em `pearls_indicator_status.parquet`) por falta de abertura no IF.Data público e são descartados pelo `CleanFeaturesTransformer` antes do ajuste. As **32 features efetivas do modelo** compreendem 30 variáveis ativas (incluindo `pearls_R11`) e 2 constantes em `0,0` (`pearls_E4` e `pearls_S4`).

---

### G.1 Metodologia de Cálculo dos Valores de Shapley Globais

A importância global de cada preditor $j$ ($j = 1, \dots, 32$) corresponde à média da magnitude absoluta das atribuições locais de Shapley ($\phi_j^{(i)}$) sobre todas as `N = 9.393` observações de teste:

```math
\text{SHAP Global}_j = \frac{1}{N} \sum_{i=1}^{N} \left| \phi_j^{(i)} \right| \qquad \text{(G.1)}
```

A participação relativa e a acumulada são normalizadas sobre a soma total (`2,8086`):

```math
\text{Imp}_j = \left( \frac{\text{SHAP Global}_j}{\sum_{k=1}^{32} \text{SHAP Global}_k} \right) \times 100 \qquad \text{(G.2)}
```

> **Nota:** Diferentemente de gráficos *Beeswarm* gerados com subamostragem para renderização vetorial, os valores da Tabela G.1 refletem o cálculo exaustivo sobre as **9.393 observações** de `X_test.parquet`.

---

### G.2 Ranking Exaustivo das 32 Features do Modelo XGBoost

A Tabela G.1 apresenta a ordenação decrescente de relevância preditiva, o pilar contábil correspondente e o sentido marginal típico observado na análise de dependência.

#### **Tabela G.1 – Ranking Global de Importância SHAP do Modelo XGBoost (32 Features Efetivas)**

| Rank | Código da Feature | Pilar | Nome do Indicador Contábil | SHAP Médio Absoluto (μ\|SHAP\|) | Importância Relativa (%) | Importância Acumulada (%) | Sentido Marginal do Impacto no Risco de Insolvência |
| :---: | :--- | :---: | :--- | :---: | :---: | :---: | :--- |
| **1** | `pearls_R12` | **R** | Retorno Líquido sobre o Ativo (ROA) | **0,3592** | **12,79%** | **12,79%** | **Negativo:** ROA elevado reduz o risco de insolvência. |
| **2** | `pearls_R9` | **R** | Despesas Administrativas e Pessoal / Ativo Médio | **0,3449** | **12,28%** | **25,07%** | **Positivo:** Custos estruturais altos aceleram a deterioração. |
| **3** | `pearls_E3` | **E** | Títulos e Valores Mobiliários / Ativo Total | **0,2201** | **7,84%** | **32,91%** | **Negativo/Não linear:** Escassez de liquidez remunerada eleva vulnerabilidade. |
| **4** | `pearls_R5` | **R** | Custo de Captação dos Depósitos | **0,1595** | **5,68%** | **38,59%** | **Positivo:** Custo excessivo para reter depósitos corrói margens. |
| **5** | `pearls_E7_proxy` | **E** | Patrimônio Líquido Total / Ativo Total | **0,1560** | **5,56%** | **44,15%** | **Negativo:** Baixa capitalização própria expõe a instituição a choques. |
| **6** | `pearls_A3_proxy` | **A** | Financiamento de Ativos Não Geradores | **0,1363** | **4,85%** | **49,00%** | **Negativo:** Déficit de fontes sem custo explícito eleva risco. |
| **7** | `pearls_S7_proxy` | **S** | Crescimento do Patrimônio Líquido | **0,1263** | **4,50%** | **53,50%** | **Negativo:** Descapitalização contínua antecipa insolvência. |
| **8** | `pearls_R6` | **R** | Custo de Empréstimos e Repasses | **0,1225** | **4,36%** | **57,86%** | **Positivo:** Captações externas onerosas ampliam perdas. |
| **9** | `pearls_E5` | **E** | Depósitos dos Membros / Ativo Total | **0,1221** | **4,35%** | **62,20%** | **Negativo:** Base sólida de depósitos estabiliza a cooperativa. |
| **10** | `pearls_S11` | **S** | Crescimento do Ativo Total | **0,1196** | **4,26%** | **66,46%** | **Não linear:** Encolhimento ou expansão desmedida elevam risco. |
| **11** | `pearls_S1` | **S** | Crescimento da Carteira de Crédito Líquida | **0,1079** | **3,84%** | **70,30%** | **Não linear:** Retração forte ou crescimento agressivo da carteira. |
| **12** | `pearls_R13_proxy` | **R** | Retorno sobre o Patrimônio Líquido (ROE) | **0,0976** | **3,48%** | **73,78%** | **Negativo:** Prejuízos sucessivos sobre o PL sinalizam fragilidade. |
| **13** | `pearls_P6_proxy` | **P** | Margem de Solvência Ampliada | **0,0918** | **3,27%** | **77,05%** | **Negativo:** Deterioração do capital livre amplia risco. |
| **14** | `pearls_S3` | **S** | Crescimento de TVM e Derivativos | **0,0911** | **3,24%** | **80,29%** | **Não linear:** Volatilidade na alocação em títulos. |
| **15** | `pearls_P4_proxy` | **P** | Estimativa de Baixas por Perdas (Write-offs) | **0,0838** | **2,98%** | **83,27%** | **Positivo:** Aceleração na variação de PDD consome margem. |
| **16** | `pearls_L3` | **L** | Disponibilidades / Ativo Total | **0,0769** | **2,74%** | **86,01%** | **Negativo:** Caixa imediato escasso dificulta resposta a saques. |
| **17** | `pearls_L1` | **L** | Liquidez Imediata e Interfinanceira / Depósitos | **0,0695** | **2,47%** | **88,48%** | **Negativo:** Cobertura insuficiente de depósitos gera fragilidade. |
| **18** | `pearls_E6` | **E** | Empréstimos e Repasses / Ativo Total | **0,0666** | **2,37%** | **90,86%** | **Positivo:** Dependência de linhas externas eleva risco. |
| **19** | `pearls_A1_proxy` | **A** | Provisão Percebida / Carteira Bruta | **0,0453** | **1,61%** | **92,47%** | **Positivo:** Densidade de provisões reflete risco percebido. |
| **20** | `pearls_A2` | **A** | Ativos Não Geradores de Renda / Ativo Total | **0,0447** | **1,59%** | **94,06%** | **Positivo:** Acúmulo de ativos improdutivos pressiona resultado. |
| **21** | `pearls_R11` | **R** | Resultado Não Operacional / Ativo Médio | **0,0390** | **1,39%** | **95,45%** | **Não linear:** Eventos extraordinários ou alienação de ativos. |
| **22** | `pearls_E1` | **E** | Empréstimos Líquidos / Ativo Total | **0,0360** | **1,28%** | **96,73%** | **Não linear:** Excesso ou escassez de crédito distorcem o balanço. |
| **23** | `pearls_L2_proxy` | **L** | Reservas de Liquidez Estimadas / Depósitos | **0,0283** | **1,01%** | **97,74%** | **Negativo:** Folga curta de reservas reduz flexibilidade. |
| **24** | `pearls_R10` | **R** | Despesa de Provisão no DRE / Ativo Médio | **0,0215** | **0,77%** | **98,50%** | **Positivo:** Carga de provisão absorve receitas correntes. |
| **25** | `pearls_S2` | **S** | Crescimento das Aplicações Interfinanceiras | **0,0138** | **0,49%** | **99,00%** | **Não linear:** Oscilações bruscas de liquidez interbancária. |
| **26** | `pearls_S5` | **S** | Crescimento dos Depósitos dos Membros | **0,0122** | **0,44%** | **99,43%** | **Negativo:** Retração de depósitos precede perda de confiança. |
| **27** | `pearls_R1` | **R** | Rendimento da Carteira de Crédito | **0,0062** | **0,22%** | **99,65%** | **Negativo:** Spread baixo reduz geração de sobras. |
| **28** | `pearls_R8` | **R** | Resultado de Intermediação Ajustado / Ativo | **0,0043** | **0,15%** | **99,81%** | **Negativo:** Compressão da margem financeira bruta. |
| **29** | `pearls_E2` | **E** | Aplicações Interfinanceiras / Ativo Total | **0,0032** | **0,11%** | **99,92%** | **Negativo:** Escassez de aplicações no mercado interfinanceiro. |
| **30** | `pearls_S6` | **S** | Crescimento de Empréstimos e Repasses | **0,0022** | **0,08%** | **100,00%** | **Positivo:** Avanço de dívida externa sinaliza aperto. |
| **—** | `pearls_E4` | **E** | Investimentos Não Financeiros / Ativo Total | **0,0000** | **0,00%** | **100,00%** | Invariante na base pública (`0,0`). |
| **—** | `pearls_S4` | **S** | Crescimento de Investimentos Não Financeiros | **0,0000** | **0,00%** | **100,00%** | Invariante na base pública (`0,0`). |

*Nota: Os 4 indicadores canônicos `pearls_P1`, `pearls_P2`, `pearls_R2` e `pearls_R3` permanecem 100% nulos (`blocked`) no painel público e são removidos pelo `CleanFeaturesTransformer` antes do treinamento do modelo.*

---

### G.3 Síntese Estrutural por Pilares Contábeis do Sistema PEARLS

A Tabela G.2 consolida a contribuição relativa agregada de cada um dos seis pilares contábeis no modelo XGBoost congelado.

#### **Tabela G.2 – Decomposição da Importância Preditiva por Pilar PEARLS**

| Pilar PEARLS | Dimensão Contábil Avaliada | Soma da Importância Relativa (%) | Variáveis Principais no Pilar |
| :---: | :--- | :---: | :--- |
| **R** | **Rentabilidade e Eficiência de Custos** (*Rates of Return & Costs*) | **41,12%** | `pearls_R12` (12,79%), `pearls_R9` (12,28%), `pearls_R5` (5,68%), `pearls_R6` (4,36%), `pearls_R13_proxy` (3,48%) |
| **E** | **Estrutura Financeira e Alavancagem** (*Effective Financial Structure*) | **21,51%** | `pearls_E3` (7,84%), `pearls_E7_proxy` (5,56%), `pearls_E5` (4,35%), `pearls_E6` (2,37%) |
| **S** | **Sinais de Crescimento e Dinâmica** (*Signs of Growth*) | **16,85%** | `pearls_S7_proxy` (4,50%), `pearls_S11` (4,26%), `pearls_S1` (3,84%), `pearls_S3` (3,24%) |
| **A** | **Qualidade dos Ativos e Inadimplência** (*Asset Quality*) | **8,06%** | `pearls_A3_proxy` (4,85%), `pearls_A1_proxy` (1,61%), `pearls_A2` (1,59%) |
| **P** | **Proteção e Suficiência de Provisões** (*Protection*) | **6,25%** | `pearls_P6_proxy` (3,27%), `pearls_P4_proxy` (2,98%) |
| **L** | **Liquidez e Gestão de Tesouraria** (*Liquidity*) | **6,22%** | `pearls_L3` (2,74%), `pearls_L1` (2,47%), `pearls_L2_proxy` (1,01%) |
| **Total** | **Sistema PEARLS (32 features no modelo)** | **100,00%** | **Soma dos percentuais não arredondados = 100,00%** |

---

### G.4 Conclusões Prudenciais da Análise de Explicabilidade

1. **Predominância da Rentabilidade e Eficiência Operacional (Pilar R — 41,12%):**
   * O retorno sobre o ativo (`pearls_R12`, 12,79%) e o indicador de despesas administrativas e de pessoal (`pearls_R9`, 12,28%) concentram juntos **25,07%** da capacidade preditiva do modelo.
   * O custo de captação de depósitos (`pearls_R5`, 5,68%) e o custo de repasses externos (`pearls_R6`, 4,36%) reforçam o papel da margem financeira na antecipação de estresse.

2. **Papel Estrutural do Patrimônio e da Tesouraria (Pilar E — 21,51%):**
   * A participação de títulos e valores mobiliários (`pearls_E3`, 7,84%) e a razão patrimônio líquido sobre ativo (`pearls_E7_proxy`, 5,56%) indicam que capitalização própria e colchão remunerado sustentam a absorção de choques.

3. **Sinais de Dinâmica e Descapitalização (Pilar S — 16,85%):**
   * A variação do patrimônio líquido (`pearls_S7_proxy`, 4,50%), do ativo total (`pearls_S11`, 4,26%) e da carteira de crédito líquida (`pearls_S1`, 3,84%) captam movimentos precoces de retração ou expansão acelerada.

---
*Fonte: Elaborado pelo autor via `shap.TreeExplainer` sobre o modelo congelado em `notebook/03_modeling/03.3_pipeline/outputs/xgboost/reproducibility/cost/` (2026).*
