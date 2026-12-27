# Apêndice C – Dicionário Técnico de Variáveis e Mapeamento COSIF/PEARLS: Rastreabilidade Contábil e Justificativa de Proxies

Este apêndice documenta a transposição metodológica e a rastreabilidade contábil entre as contas padronizadas do Plano Contábil das Instituições do Sistema Financeiro Nacional (**COSIF**), disponibilizadas publicamente nos relatórios do Banco Central do Brasil (**IF.data**), e o sistema internacional de avaliação de cooperativas de crédito (**PEARLS**), formulado pelo *World Council of Credit Unions* (**WOCCU**).

---

### C.1 Metodologia de Cálculo e Tratamento de Variáveis

1. **Padronização de Escala Decimal:** Todos os índices e rácios são expressos em formato decimal puro (`0,0500` corresponde a 5,00%).
2. **Harmonização de Fluxo e Estoque:** Para indicadores que relacionam dados da Demonstração de Resultado do Exercício (fluxo) com contas do Balanço Patrimonial (estoque), o denominador utiliza a média aritmética simples dos estoques no início e no final do trimestre:

```math
\bar{E}_t = \frac{E_t + E_{t-1}}{2}
```

3. **Política de Normalização de Provisões e Despesas:** Contas de provisão em balanço com mediana negativa são convertidas para magnitude positiva no pré-processamento (`provisao_operacoes_de_credito` e `provisao_arrendamento_mercantil`). Nas fórmulas da DRE que envolvem despesas, o código aplica valor absoluto conforme especificado em cada indicador.
4. **Política de Ausência de Dados (*Missing Values*):** Contas inexistentes no relatório trimestral são tratadas como `NaN` (*Not a Number*) e não substituídas por zero artificial (`MISSING_COLUMN_POLICY="nan"`).

---

### C.2 Mapeamento Técnico de Indicadores Contábeis e Racional das Proxies

A Tabela C.1 apresenta a especificação dos 36 indicadores canônicos calculados pelo motor contábil do projeto (`src/pearls/features/` e `src/pearls/groups.py`), estruturados nos seis pilares do Sistema PEARLS.

#### **Tabela C.1 – Dicionário Operacional dos 36 Indicadores Canônicos do Sistema PEARLS**

| Código PEARLS | Pilar | Nome e Descrição do Indicador | Fórmula Operacional Utilizada | Contas Contábeis / Colunas IF.data | Racional da Proxy e Justificativa Regulatória |
| :--- | :---: | :--- | :--- | :--- | :--- |
| `pearls_P1` | **P** | Cobertura de Inadimplência Longa (> 12m) | $\frac{\lvert\text{Provisão}\rvert}{\text{Inadimplência > 12m}}$ | `provisao_operacoes_de_credito` / `c_inadimplente_gt12m` | Avalia a suficiência das provisões para perdas em créditos vencidos há mais de 12 meses. Sem a coluna de bucket no IF.data, permanece `NaN` (`blocked`). |
| `pearls_P2` | **P** | Cobertura de Inadimplência Curta (1 a 12m) | $\frac{\lvert\text{Provisão}\rvert - \text{Inadimplência > 12m}}{\text{Inadimplência 1 a 12m}}$ | `provisao_operacoes_de_credito`, `c_inadimplente_1a12m`, `c_inadimplente_gt12m` | Mede a suficiência de provisões restantes para absorver a carteira em atraso recente. Sem as colunas de bucket no IF.data, permanece `NaN` (`blocked`). |
| `pearls_P4_proxy` | **P** | Estimativa de Baixas por Perdas (Write-offs) | $\frac{\lvert\text{Provisão}_t\rvert - \lvert\text{Provisão}_{t-1}\rvert}{\text{Carteira Bruta Média}}$ | `provisao_operacoes_de_credito` / `operacoes_de_credito` (média) | **Proxy:** Como as baixas reais não são discriminadas no IF.data trimestral, utiliza a variação da PDD sobre a carteira bruta média. |
| `pearls_P6_proxy` | **P** | Margem de Solvência Ampliada | $\frac{(\text{Ativo} + \text{Provisões}) - (\text{Passivo} - \text{Depósitos Membros})}{\text{Depósitos Membros} + \text{PL}}$ | `ativo_total`, `provisao_operacoes_de_credito`, `provisao_arrendamento_mercantil`, `passivo_circulante_exigivel_longo_prazo`, `depositos_membros`, `patrimonio_liquido` | **Proxy:** Relaciona fundos próprios livres ao volume de depósitos de membros e patrimônio líquido, somando provisões de crédito e arrendamento. |
| `pearls_E1` | **E** | Empréstimos Líquidos / Ativo Total | $\frac{\text{Crédito Líquido de Provisão}}{\text{Ativo Total}}$ | `operacoes_de_credito_liquidas_provisao` / `ativo_total` | Mede o peso da carteira de crédito líquida no total de ativos (`USE_CREDITO_LIQUIDO_FOR_E1=True`). |
| `pearls_E2` | **E** | Aplicações Interfinanceiras / Ativo Total | $\frac{\text{Aplicações Interfinanceiras}}{\text{Ativo Total}}$ | `aplicacoes_interfinanceiras_liquidez` / `ativo_total` | Mede a proporção alocada em liquidez de curto prazo no mercado interfinanceiro. |
| `pearls_E3` | **E** | Títulos e Valores Mobiliários / Ativo Total | $\frac{\text{TVM e Derivativos}}{\text{Ativo Total}}$ | `tvm_derivativos` / `ativo_total` | Avalia a carteira de títulos e valores mobiliários no balanço. |
| `pearls_E4` | **E** | Investimentos Não Financeiros / Ativo Total | Constante `0,0` | Sem conta materializada no IF.data público | Não há abertura de investimentos não financeiros extrínsecos no IF.data público. |
| `pearls_E5` | **E** | Depósitos dos Membros / Ativo Total | $\frac{\text{Depósitos Totais} - \text{Depósitos Interf.}}{\text{Ativo Total}}$ | `depositos`, `depositos_interfinanceiros` / `ativo_total` | Avalia a proporção do ativo financiada por depósitos dos associados. |
| `pearls_E6` | **E** | Empréstimos e Repasses / Ativo Total | $\frac{\text{Obrigações por Empréstimos e Repasses}}{\text{Ativo Total}}$ | `obrigacoes_emprestimos_repasses` / `ativo_total` | Mede a dependência institucional de captações externas (Centrais e bancos). |
| `pearls_E7_proxy` | **E** | Patrimônio Líquido Total / Ativo Total | $\frac{\text{Patrimônio Líquido}}{\text{Ativo Total}}$ | `patrimonio_liquido` / `ativo_total` | **Proxy:** Usa o PL Total como substituto contábil do capital social e reservas (`E8_proxy` omitida por redundância). |
| `pearls_A1_proxy` | **A** | Provisão Percebida / Carteira Bruta | $\frac{\lvert\text{Provisão}\rvert}{\text{Carteira de Crédito Bruta}}$ | `provisao_operacoes_de_credito` / `operacoes_de_credito` | **Proxy:** Mensura a intensidade de provisionamento como proxy de risco percebido sob a Resolução CMN 2.682/1999. |
| `pearls_A2` | **A** | Ativos Não Geradores de Renda / Ativo Total | $\frac{\text{Disponibilidades} + \text{Permanente} + \text{Outros}}{\text{Ativo Total}}$ | `disponibilidades`, `permanente_ajustado`, `outros_ativos_realizaveis` / `ativo_total` | Avalia o percentual de ativos que não geram renda de intermediação financeira. |
| `pearls_A3_proxy` | **A** | Financiamento de Ativos Não Geradores | $\frac{\text{PL} + \text{Rel. Interf. Passivo} + \text{Rel. Interdep. Passivo}}{\text{Ativos Não Geradores}}$ | `patrimonio_liquido`, `relacoes_interfinanceiras_passivo`, `relacoes_interdependencias_passivo`, `ativos_nao_geradores` | **Proxy:** Verifica a cobertura de ativos não rentáveis por fontes de custo explícito nulo ou reduzido. |
| `pearls_R1` | **R** | Rendimento da Carteira de Crédito | $\frac{\text{Rendas de Operações de Crédito}}{\text{Carteira Líquida Média}}$ | `rendas_operacoes_de_credito` / `operacoes_de_credito_liquidas_provisao` (média) | Mede o rendimento operacional direto sobre o estoque médio da carteira líquida de provisões. |
| `pearls_R2` | **R** | Rendimento de Aplicações Interfinanceiras | $\frac{\text{Rendas de Aplicações Interfinanceiras}}{\text{Aplicações Interfinanceiras Médias}}$ | `rendas_aplicacoes_interfinanceiras` / `aplicacoes_interfinanceiras_liquidez` (média) | Depende da abertura de `rendas_aplicacoes_interfinanceiras` na DRE; ausente no painel atual (`blocked`). |
| `pearls_R3` | **R** | Rendimento de TVM e Derivativos | $\frac{\text{Rendas TVM} - \text{Rendas Aplic. Interf.}}{\text{TVM Médio}}$ | `rendas_operacoes_tvm`, `rendas_aplicacoes_interfinanceiras`, `tvm_derivativos` (média) | Rendimento da carteira de títulos descontando rendas já alocadas em R2. Ausente no painel atual (`blocked`). |
| `pearls_R5` | **R** | Custo de Captação dos Depósitos | $\frac{\lvert\text{Despesas de Captação}\rvert}{\text{Depósitos de Membros Médios}}$ | `despesas_captacao` / `depositos_membros` (média) | Custo financeiro médio pago aos associados sobre o estoque médio de depósitos de membros. |
| `pearls_R6` | **R** | Custo de Empréstimos e Repasses | $\frac{\lvert\text{Despesas de Empréstimos}\rvert}{\text{Obrigações por Empréstimos Médias}}$ | `despesas_obrigacoes_emprestimos_repasses` / `obrigacoes_emprestimos_repasses` (média) | Custo associado às captações institucionais externas. |
| `pearls_R8` | **R** | Resultado de Intermediação Ajustado / Ativo Médio | $\frac{\text{Resultado Intermediação} + \lvert\text{PDD DRE}\rvert}{\text{Ativo Total Médio}}$ | `resultado_intermediacao_financeira`, `resultado_provisao_creditos_dificil_liquidacao` / `ativo_total` (média) | Margem financeira bruta de intermediação recomposta pela magnitude da despesa de PDD. |
| `pearls_R9` | **R** | Despesas Administrativas e Pessoal / Ativo Médio | $\frac{\lvert\text{Pessoal} + \text{Administrativas} + \text{Tributárias}\rvert}{\text{Ativo Total Médio}}$ | `despesas_pessoal`, `despesas_administrativas`, `despesas_tributarias` / `ativo_total` (média) | Indicador de eficiência operacional e peso do custo estrutural agregado sobre o ativo médio. |
| `pearls_R10` | **R** | Despesa de Provisão na DRE / Ativo Médio | $\frac{\lvert\text{Despesa de PDD}\rvert}{\text{Ativo Total Médio}}$ | `resultado_provisao_creditos_dificil_liquidacao` / `ativo_total` (média) | Impacto do fluxo trimestral de provisões de crédito no resultado. |
| `pearls_R11` | **R** | Resultado Não Operacional / Ativo Médio | $\frac{\text{Resultado Não Operacional}}{\text{Ativo Total Médio}}$ | `resultado_nao_operacional` / `ativo_total` (média) | Impacto de receitas e despesas não operacionais ou alienação de ativos. |
| `pearls_R12` | **R** | Retorno Líquido sobre o Ativo (ROA) | $\frac{\text{Lucro Líquido (Sobras Líquidas)}}{\text{Ativo Total Médio}}$ | `lucro_liquido` / `ativo_total` (média) | Rácio de rentabilidade líquida e capacidade de acumulação patrimonial. |
| `pearls_R13_proxy` | **R** | Retorno sobre o Capital dos Membros (ROE) | $\frac{\text{Lucro Líquido}}{\text{Patrimônio Líquido Médio}}$ | `lucro_liquido` / `patrimonio_liquido` (média) | **Proxy:** Mede o retorno das sobras líquidas sobre o patrimônio líquido médio. |
| `pearls_L1` | **L** | Disponibilidades e Aplicações / Depósitos | $\frac{\text{Aplicações Interf.} + \text{Disponibilidades}}{\text{Depósitos dos Membros}}$ | `aplicacoes_interfinanceiras_liquidez`, `disponibilidades` / `depositos_membros` | Mede a proporção dos depósitos de membros coberta por liquidez imediata e interfinanceira. |
| `pearls_L2_proxy` | **L** | Reservas de Liquidez Estimadas / Depósitos | $\frac{0{,}1 \times \text{Aplicações Interfinanceiras}}{\text{Depósitos dos Membros}}$ | `aplicacoes_interfinanceiras_liquidez` / `depositos_membros` | **Proxy:** Aproxima reservas de liquidez via fração `L2_RESERVAS_FRACAO = 0,1` das aplicações interfinanceiras. |
| `pearls_L3` | **L** | Disponibilidades / Ativo Total | $\frac{\text{Disponibilidades}}{\text{Ativo Total}}$ | `disponibilidades` / `ativo_total` | Proporção de caixa estrito em relação ao ativo total. |
| `pearls_S1` | **S** | Crescimento da Carteira de Crédito Líquida | $\frac{\text{Crédito Líquido}_t}{\text{Crédito Líquido}_{t-1}} - 1$ | Variação trimestral de `operacoes_de_credito_liquidas_provisao` | Taxa de expansão ou retração trimestral da carteira de crédito líquida. |
| `pearls_S2` | **S** | Crescimento das Aplicações Interfinanceiras | $\frac{\text{Aplicações}_t}{\text{Aplicações}_{t-1}} - 1$ | Variação trimestral de `aplicacoes_interfinanceiras_liquidez` | Dinâmica de realocação de liquidez na tesouraria. |
| `pearls_S3` | **S** | Crescimento de TVM e Derivativos | $\frac{\text{TVM}_t}{\text{TVM}_{t-1}} - 1$ | Variação trimestral de `tvm_derivativos` | Expansão ou contração na carteira de títulos de investimento. |
| `pearls_S4` | **S** | Crescimento de Investimentos Não Financeiros | Constante `0,0` | Sem conta materializada no IF.data público | Assumido em `0,0` diante da ausência de investimentos não financeiros abertos no IF.data. |
| `pearls_S5` | **S** | Crescimento dos Depósitos dos Membros | $\frac{\text{Depósitos}_t}{\text{Depósitos}_{t-1}} - 1$ | Variação trimestral de `depositos_membros` | Indicador de atratividade comercial e confiança do quadro social. |
| `pearls_S6` | **S** | Crescimento de Empréstimos e Repasses | $\frac{\text{Obrigações}_t}{\text{Obrigações}_{t-1}} - 1$ | Variação trimestral de `obrigacoes_emprestimos_repasses` | Variação na captação de recursos junto a terceiros institucionais. |
| `pearls_S7_proxy` | **S** | Crescimento do Patrimônio Líquido | $\frac{\text{PL}_t}{\text{PL}_{t-1}} - 1$ | Variação trimestral de `patrimonio_liquido` | **Proxy:** Crescimento do capital institucional e retenção de sobras (`S8_proxy` omitida por redundância). |
| `pearls_S11` | **S** | Crescimento do Ativo Total | $\frac{\text{Ativo}_t}{\text{Ativo}_{t-1}} - 1$ | Variação trimestral de `ativo_total` | Taxa de expansão ou retração trimestral do balanço total. |

---
*Fonte: Elaborado pelo autor com base nas diretrizes do WOCCU (Richardson, 2009) e na implementação vigente em `src/pearls/features/` (2026).*
