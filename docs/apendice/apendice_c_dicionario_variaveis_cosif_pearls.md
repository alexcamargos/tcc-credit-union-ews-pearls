# Apêndice C – Dicionário Técnico de Variáveis e Mapeamento COSIF/PEARLS: Rastreabilidade Contábil e Justificativa de Proxies

Este apêndice documenta a transposição metodológica e a rastreabilidade contábil completa entre as contas padronizadas do Plano Contábil das Instituições do Sistema Financeiro Nacional (**COSIF**), disponibilizadas publicamente nos relatórios do Banco Central do Brasil (**IF.data**), e o sistema internacional de avaliação de cooperativas de crédito (**PEARLS**), formulado pelo *World Council of Credit Unions* (**WOCCU**).

---

### C.1 Metodologia de Cálculo e Tratamento de Variáveis

1. **Padronização de Escala Decimal:** Todos os índices e rácios são expressos em formato decimal puro ($0{,}0500$ corresponde a $5{,}00\%$).
2. **Harmonização de Fluxo e Estoque:** Para indicadores que relacionam dados de Demonstração de Resultado do Exercício (fluxo) com contas patrimoniais do Balanço Patrimonial (estoque), o denominador utiliza a **média aritmética simples** dos estoques no início e no final do trimestre ($\bar{E}_t = \frac{E_t + E_{t-1}}{2}$), neutralizando flutuações sazonais.
3. **Política de Normalização de Provisões:** Contas de provisão com sinal originalmente devedor ou credor são convertidas para magnitude estritamente positiva em magnitude antes da computação das frações.
4. **Política de Ausência de Dados (*Missing Values*):** Em conformidade com as melhores práticas de auditoria contábil, contas inexistentes no relatório trimestral são tratadas como `NaN` (*Not a Number*), e não substituídas por zero artificial, garantindo integridade econométrica.

---

### C.2 Tabela Geral de Mapeamento COSIF $\rightarrow$ PEARLS (31 Indicadores)

#### **Tabela C.1 – Mapeamento Técnico de Indicadores Contábeis e Racional das Proxies**

| Código PEARLS | Pilar | Nome e Descrição do Indicador | Fórmula Operacional Utilizada | Contas COSIF / Nomes de Coluna IF.data | Racional da Proxy e Justificativa Regulatória |
| :--- | :---: | :--- | :--- | :--- | :--- |
| `pearls_P1` | P | Cobertura de Inadimplência Longa | $\frac{\text{Provisão}}{\text{Inad. > 12m}}$ | `provisao_operacoes_de_credito` / `c_inadimplente_gt12m` | Avalia suficiência de perdas estimadas para créditos em atraso prolongado. |
| `pearls_P2` | P | Cobertura de Inadimplência Curta | $\frac{\text{Provisão} - \text{Inad. > 12m}}{\text{Inad. 1 a 12m}}$ | `provisao_operacoes_de_credito`, `c_inadimplente_1a12m`, `c_inadimplente_gt12m` | Cobertura de perdas para créditos com atraso inicial e médio. |
| `pearls_P3_proxy` | P | Provisão Líquida / Ativo Total | $\frac{\text{Provisões Acumuladas}}{\text{Ativo Total}}$ | `provisao_operacoes_de_credito` / `ativo_total` | **Proxy:** Substitui a taxa exata de recuperação de créditos não segregada no IF.data agregado. |
| `pearls_P4_proxy` | P | Baixas para Prejuízo / Carteira Média | $\frac{\text{Provisões do Período}}{\text{Carteira Média}}$ | `provisao_operacoes_de_credito` / $\overline{\text{operacoes_de_credito}}$ | **Proxy:** Usa fluxo de provisões como estimador do descarte de ativos irrecuperáveis. |
| `pearls_P6` | P | Provisão Total / Inadimplência Total | $\frac{\text{Provisão}}{\text{Inad. Total (> 15 dias)}}$ | `provisao_operacoes_de_credito` / `c_inadimplente_total` | Rácio amplo de cobertura frente a toda a carteira com risco classificado. |
| `pearls_E1` | E | Empréstimos Líquidos / Ativo Total | $\frac{\text{Crédito Líquido de Provisão}}{\text{Ativo Total}}$ | `operacoes_de_credito_liquidas_provisao` / `ativo_total` | Mede o peso da atividade-fim de concessão de crédito no balanço. |
| `pearls_E2` | E | Investimentos Líquidos / Ativo Total | $\frac{\text{Aplicações Interfinanceiras}}{\text{Ativo Total}}$ | `aplicacoes_interfinanceiras_liquidez` / `ativo_total` | Mede a parcela alocada em liquidez remunerada de curto prazo. |
| `pearls_E3` | E | Ativos Não Financeiros / Ativo Total | $\frac{\text{Ativo Permanente (Imobilizado)}}{\text{Ativo Total}}$ | `permanente` (COSIF 2.0.0.00.00-1) / `ativo_total` | Avalia o grau de imobilização e o dreno de recursos não geradores de renda. |
| `pearls_E4` | E | Depósitos à Vista / Ativo Total | $\frac{\text{Depósitos à Vista}}{\text{Ativo Total}}$ | `depositos_a_vista` / `ativo_total` | Fonte de recursos não onerosa dos cooperados. |
| `pearls_E5` | E | Depósitos Totais / Ativo Total | $\frac{\text{Depósitos à Vista + Prazo}}{\text{Ativo Total}}$ | `depositos_totais` / `ativo_total` | Base de captação comercial interna do quadro social. |
| `pearls_E6` | E | Empréstimos Externos / Ativo Total | $\frac{\text{Recursos de Outras Instituições}}{\text{Ativo Total}}$ | `recursos_aceites_e_emissoes` + `obrigacoes_por_emprestimos` / `ativo_total` | Mede a dependência financeira de captações externas (Centrais e bancos). |
| `pearls_E7_proxy` | E | Capital Institucional / Ativo Total | $\frac{\text{Reservas Legais + Sobras Acumuladas}}{\text{Ativo Total}}$ | `patrimonio_liquido` - `capital_social` / `ativo_total` | **Proxy:** Representa o capital indivisível próprio da cooperativa. |
| `pearls_E8` | E | Capital Social dos Membros / Ativo Total | $\frac{\text{Capital Social Integralizado}}{\text{Ativo Total}}$ | `capital_social` / `ativo_total` | Quotas-partes subscritas pelos membros cooperados. |
| `pearls_E9` | E | Ativos Totais Financiados por Capital Próprio | $\frac{\text{Patrimônio Líquido}}{\text{Ativo Total}}$ | `patrimonio_liquido` / `ativo_total` | Nível geral de alavancagem patrimonial da singular. |
| `pearls_A1_proxy` | A | Inadimplência Relativa (> 90 dias) | $\frac{\text{Créditos E-H (Atraso > 90d)}}{\text{Carteira Total}}$ | `c_inadimplente_gt90d` / `operacoes_de_credito` | **Proxy:** Risco de crédito estrutural conforme Resolução CMN 2.682/1999. |
| `pearls_A2_proxy` | A | Ativos Não Financeiros Líquidos / Ativo | $\frac{\text{Bens Não de Uso (BNDU) + Outros}}{\text{Ativo Total}}$ | `outros_valores_e_bens` / `ativo_total` | **Proxy:** Imóveis e bens adjudicados recebidos em liquidação de dívidas. |
| `pearls_A3_proxy` | A | Estimativa de Perdas / Ativo Total | $\frac{\text{Provisão de Crédito}}{\text{Ativo Total}}$ | `provisao_operacoes_de_credito` / `ativo_total` | Carga de risco de crédito não performante sobre a base de ativos. |
| `pearls_R1` | R | Rendimento de Crédito / Carteira Média | $\frac{\text{Rendas de Operações de Crédito}}{\overline{\text{operacoes_de_credito}}}$ | `rendas_op_credito` (COSIF 7.1.1.00.00-0) / $\bar{C}$ | Rentabilidade operacional direta gerada pelos empréstimos. |
| `pearls_R2` | R | Rendimento de Aplicações / Aplicações Médias | $\frac{\text{Rendas de Aplicações Interfinanceiras}}{\overline{\text{aplicacoes_interfinanceiras}}}$ | `rendas_aplic_interfin` (COSIF 7.1.3.00.00-8) / $\bar{A}$ | Eficiência na remuneração de excedentes de tesouraria. |
| `pearls_R3_proxy` | R | Renda de Outros Investimentos / Investimentos Médios | $\frac{\text{Rendas de TVM}}{\overline{\text{tvm_derivativos}}}$ | `rendas_tvm` (COSIF 7.1.5.00.00-6) / $\overline{\text{TVM}}$ | **Proxy:** Rendimentos de títulos e instrumentos de longo prazo. |
| `pearls_R4_proxy` | R | Outras Rendas Operacionais / Ativo Médio | $\frac{\text{Rendas de Prestação de Serviços}}{\overline{\text{ativo_total}}}$ | `rendas_prestacao_servicos` / $\bar{A}_{\text{total}}$ | **Proxy:** Receitas de tarifas e serviços aos associados. |
| `pearls_R5` | R | Custo de Captação / Depósitos Médios | $\frac{\text{Despesas de Captação}}{\overline{\text{depositos_totais}}}$ | `despesas_captacao` (COSIF 8.1.1.00.00-3) / $\bar{D}$ | Custo médio ponderado pago aos associados pelos depósitos. |
| `pearls_R6` | R | Custo de Empréstimos Externos / Dívida Média | $\frac{\text{Despesas de Recursos Tomados}}{\overline{\text{obrigacoes_por_emprestimos}}}$ | `despesas_obrig_emprestimos` / $\overline{\text{Obrig}}$ | Custo financeiro das captações interfinanceiras. |
| `pearls_R7_proxy` | R | Despesas com Pessoal / Ativo Médio | $\frac{\text{Despesas de Pessoal}}{\overline{\text{ativo_total}}}$ | `despesas_pessoal` (COSIF 8.1.7.00.00-5) / $\bar{A}_{\text{total}}$ | **Proxy:** Custo da estrutura funcional em relação ao porte institucional. |
| `pearls_R9` | R | Despesas Administrativas / Ativo Médio | $\frac{\text{Despesas Administrativas Totais}}{\overline{\text{ativo_total}}}$ | `despesas_administrativas` (COSIF 8.1.7) / $\bar{A}_{\text{total}}$ | Medida de ineficiência operacional de gestão da singular. |
| `pearls_R12` | R | Retorno Líquido sobre o Ativo (ROA) | $\frac{\text{Sobras ou Perdas Líquidas}}{\overline{\text{ativo_total}}}$ | `lucro_liquido` / $\bar{A}_{\text{total}}$ | Retorno final gerado pela cooperativa (capacidade de autofinanciamento). |
| `pearls_L1` | L | Disponibilidades / Depósitos Totais | $\frac{\text{Disponibilidades Imediatas}}{\text{Depósitos Totais}}$ | `disponibilidades` (COSIF 1.1.0.00.00-6) / `depositos_totais` | Capacidade de resposta imediata a saques de depósitos. |
| `pearls_L2` | L | Liquidez Voluntária / Depósitos Totais | $\frac{\text{Disponibilidades + Aplicações Líquidas}}{\text{Depósitos Totais}}$ | `disponibilidades` + `aplicacoes_interfinanceiras` / `depositos_totais` | Reserva de liquidez estendida não vinculada a compulsórios. |
| `pearls_L3` | L | Liquidez Operacional / Passivos de Curto Prazo | $\frac{\text{Ativo Circulante Líquido}}{\text{Passivo Circulante}}$ | `ativo_circulante` / `passivo_circulante` | Rácio clássico de solvência de curto prazo. |
| `pearls_S1` | S | Variação da Carteira de Crédito | $\frac{\text{Crédito}_t - \text{Crédito}_{t-1}}{\text{Crédito}_{t-1}}$ | Variação percentual trimestral de `operacoes_de_credito` | Taxa de expansão ou contração da carteira de crédito principal. |
| `pearls_S5` | S | Variação dos Depósitos Totais | $\frac{\text{Depósitos}_t - \text{Depósitos}_{t-1}}{\text{Depósitos}_{t-1}}$ | Variação percentual trimestral de `depositos_totais` | Dinâmica de captação e confiança do quadro social. |
| `pearls_S7_proxy` | S | Variação do Patrimônio Líquido | $\frac{\text{PL}_t - \text{PL}_{t-1}}{\text{PL}_{t-1}}$ | Variação percentual trimestral de `patrimonio_liquido` | **Proxy:** Mede o crescimento do capital institucional e retenção de sobras. |
| `pearls_S8` | S | Variação do Capital Social | $\frac{\text{Capital}_t - \text{Capital}_{t-1}}{\text{Capital}_{t-1}}$ | Variação percentual trimestral de `capital_social` | Mede o fluxo de ingresso ou desmutualização de quotas de associados. |
| `pearls_S10` | S | Variação das Sobras Líquidas | $\frac{\text{Resultado}_t - \text{Resultado}_{t-1}}{\text{Resultado}_{t-1}}$ | Variação percentual trimestral de `lucro_liquido` | Aceleração ou desaceleração na produção de superávits operacionais. |
| `pearls_S11` | S | Variação do Ativo Total | $\frac{\text{Ativo}_t - \text{Ativo}_{t-1}}{\text{Ativo}_{t-1}}$ | Variação percentual trimestral de `ativo_total` | Taxa de crescimento macroestrutural da instituição cooperativa. |

---
*Fonte: Elaborado pelo autor com base nas diretrizes do WOCCU (Richardson, 2009) e no COSIF/BCB (2026).*
