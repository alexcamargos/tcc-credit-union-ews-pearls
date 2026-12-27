# Dicionário de Variáveis — Sistema PEARLS

Este documento fornece uma descrição detalhada de todas as variáveis (features) de modelagem criadas para o projeto de predição de insolvência, baseadas no sistema internacional **PEARLS** (WOCCU).

---

## Estrutura do PEARLS

O sistema PEARLS é um acrônimo onde cada letra representa um grupo de indicadores fundamentais para a saúde financeira de cooperativas de crédito:

- **P (Protection)**: Proteção (Provisões para perdas).
- **E (Effective Financial Structure)**: Estrutura Financeira Efetiva (Composição do balanço).
- **A (Asset Quality)**: Qualidade dos Ativos (Ativos não geradores de renda).
- **R (Rates of Return and Cost)**: Taxas de Retorno e Custos (Rentabilidade e Eficiência).
- **L (Liquidity)**: Liquidez (Reservas e disponibilidade de caixa).
- **S (Signs of Growth)**: Sinais de Crescimento (Variação temporal).

---

## Grupo P: Proteção (Protection)

Mede a suficiência das provisões para cobrir eventuais perdas em empréstimos.

| Feature | Descrição | Fórmula Base / Lógica | Contas COSIF Envolvidas |
| :--- | :--- | :--- | :--- |
| `pearls_P1` | Cobertura de Inadimplência Longa | Provisão / Inadimplência > 12 meses | `provisao_operacoes_de_credito` (c_16900008) / `c_inadimplente_gt12m` |
| `pearls_P2` | Cobertura de Inadimplência Curta | (Provisão - Inad. >12m) / Inadimplência 1-12m | `provisao_operacoes_de_credito` (c_16900008), `c_inadimplente_1a12m` |
| `pearls_P4_proxy` | Estimativa de Baixas (Charge-offs) | Variação da Provisão / Média da Carteira | `provisao_operacoes_de_credito` (c_16900008), `operacoes_de_credito` (c_16000001) |
| `pearls_P6_proxy` | Margem de Solvência Ampliada | (Ativo Ajustado - Passivo Exigível) / (Depósitos + PL) | `ativo_total`, `passivo_circulante_exigivel_longo_prazo`, `depositos_membros`, `patrimonio_liquido` |

### Justificativas de Proxy (Grupo P)

- **Limitação IF.Data**: O manual PEARLS exige a saldo total dos contratos inadimplentes segregados por faixas (1-12 meses e >12 meses). Infelizmente, os relatórios públicos de Instituições Individuais (IF.Data) não abrem o COSIF 31000000 nessas réguas temporais específicas.
- **Racional da Proxy (P4/P6)**: Para contornar a falta de *Write-offs* reais, utilizamos a variação na constituição de provisões (`P4_proxy`) como sinalizador de estresse. No `P6_proxy`, a solvência é calculada de forma conservadora utilizando o Patrimônio Líquido consolidado na ausência da abertura exata das Reservas Institucionais.

---

## Grupo E: Estrutura Financeira Efetiva (Effective Financial Structure)

Analisa a composição do ativo e passivo para otimizar a rentabilidade.

| Feature | Descrição | Fórmula Base / Lógica | Contas COSIF Envolvidas |
| :--- | :--- | :--- | :--- |
| `pearls_E1` | Empréstimos Líquidos / Ativo | Carteira de Crédito Líquida / Ativo Total | `operacoes_de_credito` (c_16000001), `provisao_operacoes_de_credito` (c_16900008), `ativo_total` |
| `pearls_E2` | Investimentos Líquidos / Ativo | Aplicações de Liquidez / Ativo Total | `aplicacoes_interfinanceiras_liquidez` (c_12000005), `ativo_total` |
| `pearls_E3` | Investimentos Financeiros / Ativo | Títulos e Valores Mobiliários / Ativo Total | `tvm_derivativos` (c_13000004), `ativo_total` |
| `pearls_E4` | Investimentos Não Financeiros / Ativo | Constante `0.0` (sem conta materializada no IF.Data público) | — |
| `pearls_E5` | Depósitos dos Membros / Ativo | Depósitos (excl. Interf.) / Ativo Total | `depositos` (c_41000007), `depositos_interfinanceiros` (c_41300006), `ativo_total` |
| `pearls_E6` | Recursos Externos / Ativo | Empréstimos e Repasses / Ativo Total | `obrigacoes_emprestimos_repasses` (c_46000002), `ativo_total` |
| `pearls_E7_proxy` | Capital dos Sócios (Cotas) / Ativo | Patrimônio Líquido / Ativo Total | `patrimonio_liquido` (c_60000002), `ativo_total` |

### Justificativas de Proxy (Grupo E)

- **Limitação IF.Data**: O Capital Social (cotas dos sócios) e as Reservas Institucionais (Fundos de Reserva e FATES) estão agrupados na rubrica `c_60000002` (Patrimônio Líquido) sem distinção granular.
- **Racional da Proxy**: Utilizamos o PL Total como proxy para `E7_proxy`. A alias histórica `E8_proxy` não é materializada no dataset final porque seria numericamente idêntica com a base disponível.

---

## Grupo A: Qualidade dos Ativos (Asset Quality)

Identifica ativos que não geram rendimentos (improdutivos).

| Feature | Descrição | Fórmula Base / Lógica | Contas COSIF Envolvidas |
| :--- | :--- | :--- | :--- |
| `pearls_A1_proxy` | Índice de Delinquência | Provisão / Carteira Bruta | `provisao_operacoes_de_credito` (c_16900008), `operacoes_de_credito` (c_16000001) |
| `pearls_A2` | Ativos Não Geradores / Ativo | (Disponibilidades + Permanente + Outros) / Ativo | `disponibilidades` (c_11000006), `permanente_ajustado` (c_20000004), `outros_ativos_realizaveis` (c_19000008) |
| `pearls_A3_proxy` | Financiamento de Ativos Mortos | (PL + Rel. Interfinanceiras Passivo + Rel. Interdependências Passivo) / Ativos Não Geradores | `patrimonio_liquido` (c_60000002), `relacoes_interfinanceiras_passivo`, `relacoes_interdependencias_passivo`, `ativos_nao_geradores` |

### Justificativas de Proxy (Grupo A)

- **Limitação IF.Data**: Assim como no Grupo P, a falta de saldo por nível de risco (A-H) impede o cálculo direto da inadimplência técnica.
- **Racional da Proxy**: O índice de provisionamento (`A1_proxy`) é a melhor representação do risco percebido pela instituição sob as regras do CMN 2.682/99. A proxy `A3_proxy` soma ao PL as relações interfinanceiras e de interdependências no passivo (quando presentes; ausentes permanecem `NaN`) como fontes de custo explícito nulo ou reduzido.

---

## Grupo R: Taxas de Retorno e Custos (Rates of Return and Cost)

Mede o rendimento de aplicações e os custos de captação e operação.

| Feature | Descrição | Fórmula Base / Lógica | Contas COSIF Envolvidas |
| :--- | :--- | :--- | :--- |
| `pearls_R1` | Retorno sobre Crédito | Rendas de Crédito / Média da Carteira Líquida | `rendas_operacoes_de_credito` (dre_a1), `operacoes_de_credito_liquidas_provisao` |
| `pearls_R2` | Retorno sobre Aplicações | Rendas Interf. / Média das Aplicações | `rendas_aplicacoes_interfinanceiras` (c_71400000), `aplicacoes_interfinanceiras_liquidez` (c_12000005) |
| `pearls_R3` | Retorno sobre TVM e Derivativos | (Rendas TVM - Rendas Interf.) / Média de TVM | `rendas_operacoes_tvm` (dre_a3), `rendas_aplicacoes_interfinanceiras` (c_71400000), `tvm_derivativos` (c_13000004) |
| `pearls_R5` | Custo de Captação | Despesas de Captação / Média de Depósitos | `despesas_captacao` (dre_b1), `depositos_membros` |
| `pearls_R6` | Custo de Recursos Externos | Despesas de Repasses / Média de Obrigações | `despesas_obrigacoes_emprestimos_repasses` (dre_b2), `obrigacoes_emprestimos_repasses` (c_46000002) |
| `pearls_R8` | Margem Bruta de Intermediação | (Res. Interm. + \|Provisão DRE\|) / Média do Ativo | `resultado_intermediacao_financeira` (dre_c), `resultado_provisao_creditos_dificil_liquidacao` (dre_b5) |
| `pearls_R9` | Eficiência Operacional | \|Pessoal + Admin + Trib\| / Média do Ativo | `despesas_pessoal` (dre_d3), `despesas_administrativas` (dre_d4), `despesas_tributarias` (dre_d5) |
| `pearls_R10` | Custo de Provisionamento | \|Provisão DRE\| / Média do Ativo | `resultado_provisao_creditos_dificil_liquidacao` (dre_b5), `ativo_total` |
| `pearls_R11` | Resultado Não Operacional / Ativo | Resultado Não Operacional / Média do Ativo | `resultado_nao_operacional` (dre_f), `ativo_total` |
| `pearls_R12` | ROA (Retorno sobre Ativos) | Lucro Líquido / Média do Ativo Total | `lucro_liquido` (dre_j), `ativo_total` |
| `pearls_R13_proxy` | ROE (Retorno sobre Patrimônio) | Lucro Líquido / Média do PL Total | `lucro_liquido` (dre_j), `patrimonio_liquido` (c_60000002) |

### Justificativas de Proxy (Grupo R)

- **Limitação IF.Data**: O lucro do cooperado (ajustes por sobras e capital institucional transitório) não é aberto na DRE pública como no modelo WOCCU.
- **Racional da Proxy**: O `R13_proxy` adota o conceito padrão de ROE (Return on Equity) de mercado, medindo a eficiência com que a cooperativa remunera o capital total investido pelos associados.

---

## Grupo L: Liquidez (Liquidity)

Avalia a capacidade da cooperativa em honrar retiradas abruptas de depósitos.

| Feature | Descrição | Fórmula Base / Lógica | Contas COSIF Envolvidas |
| :--- | :--- | :--- | :--- |
| `pearls_L1` | Liquidez Imediata | (Aplicações + Disponibilidades) / Depósitos | `aplicacoes_interfinanceiras_liquidez` (c_12000005), `disponibilidades` (c_11000006), `depositos_membros` |
| `pearls_L2_proxy` | Reservas de Liquidez | (Aplicações * 10%) / Depósitos | `aplicacoes_interfinanceiras_liquidez` (c_12000005), `depositos_membros` |
| `pearls_L3` | Caixa Ocioso / Ativo | Disponibilidades / Ativo Total | `disponibilidades` (c_11000006), `ativo_total` |

### Justificativas de Proxy (Grupo L)

- **Limitação IF.Data**: O valor exato dos depósitos compulsórios retidos no Banco Central/Central não é detalhado nas aplicações interfinanceiras.
- **Racional da Proxy**: Arbitramos 10% do caixa interfinanceiro como proxy da reserva de liquidez estatutária (`L2_proxy`), permitindo ao modelo capturar variações na folga de caixa das cooperativas sob estresse.

---

## Grupo S: Sinais de Crescimento (Signs of Growth)

Analisa a variação percentual dos principais itens do balanço entre o período atual (T) e o anterior (T-1).

| Feature | Descrição | Conta Referência (Variação %) |
| :--- | :--- | :--- |
| `pearls_S1` | Crescimento de Empréstimos | `operacoes_de_credito_liquidas_provisao` |
| `pearls_S2` | Crescimento de Investimentos Líquidos | `aplicacoes_interfinanceiras_liquidez` (c_12000005) |
| `pearls_S3` | Crescimento de TVM | `tvm_derivativos` (c_13000004) |
| `pearls_S4` | Crescimento de Invest. Não Financeiros | Constante `0.0` (sem conta no IF.Data público) |
| `pearls_S5` | Crescimento de Depósitos | `depositos_membros` |
| `pearls_S6` | Crescimento de Empréstimos e Repasses | `obrigacoes_emprestimos_repasses` (c_46000002) |
| `pearls_S7_proxy` | Crescimento das Quotas (PL) | `patrimonio_liquido` (c_60000002) |
| `pearls_S11` | Crescimento do Ativo Total | `ativo_total` |

### Justificativas de Proxy (Grupo S)

- **Limitação IF.Data**: Crescimento de associados (`S10`) não é reportado financeiramente no IF.Data.
- **Racional da Proxy**: O crescimento do PL (`S7_proxy`) atua como um sinalizador do influxo ou retenção de capital dos membros, suprindo a falta de dados populacionais da base pública. A alias histórica `S8_proxy` não é materializada no dataset final porque seria numericamente idêntica com a base disponível.

---

## Notas Metodológicas

1. **Escala**: Todos os indicadores são calculados em escala decimal (ex: 0.05 representa 5%).
2. **Médias**: Itens de fluxo (DRE) são divididos pela média simples do estoque (Ativo/Passivo) entre os períodos T e T-1 para neutralizar sazonalidade.
3. **Proxies**: Algumas variáveis utilizam o sufixo `_proxy` quando os dados detalhados do COSIF (subcontas) não estão disponíveis nos relatórios públicos do BCB (IF.data).
