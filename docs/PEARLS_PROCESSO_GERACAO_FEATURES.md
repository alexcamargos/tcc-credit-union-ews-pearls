# Documentação do processo de geração dos indicadores PEARLS

**Classificação:** documento operacional e metodológico.  
**Finalidade:** referência metodológica para redação de artigo/TCC sobre o modelo preditivo com dados do **IF.Data** (Banco Central do Brasil), sem fontes externas adicionais além das já extraídas.

**Fonte de verdade operacional:** `main.py`, `src/pearls/`, `src/pearls/config/settings.py`, `src/pearls/groups.py` e `src/modeling/config.py`.

---

## 1. Contexto e referencial teórico

O sistema **PEARLS** (*Protection, Effective financial structure, Asset quality, Rates of return and costs, Liquidity, Signs of growth*) é um conjunto de indicadores financeiros padronizado para cooperativas de crédito, consolidado internacionalmente pela WOCCU. No Brasil, os saldos e fluxos utilizados derivam do **plano contábil COSIF** e das demonstrações padronizadas divulgadas no **IF.Data**.

**Escopo empírico deste projeto:** cooperativas de crédito singulares com **TCB = B3S** (consolidado bancário singular), conforme filtro aplicado na extração para o arquivo base (ex.: `dataset_modelagem.parquet`).

**Observação para o artigo:** os indicadores implementados são **inspirados no PEARLS**; onde o IF.Data não discrimina contas no nível exigido pelo manual WOCCU, utilizam-se **proxies** documentadas ou exclusão da variável na whitelist do modelo.

---

## 2. Visão geral do pipeline (ELT)

O fluxo reproduz a sequência abaixo. A ordem importa: normalização de sinal e colunas derivadas precedem **lags** e o cálculo dos grupos **P, E, A, R, L, S**; por último, **winsorização** e **artefatos de auditoria**.

```mermaid
flowchart LR
    A[dataset_modelagem.parquet] --> B[validar_pre_requisitos]
    B --> C[otimizar_dataset]
    C --> D[normalizar_convencoes_contabeis]
    D --> E[garantir_colunas_derivadas]
    E --> F[processar_lags]
    F --> G[PearlsPipeline.calculate_all]
    G --> H[winsorize_dataframe]
    H --> I[dataset_pearls.parquet]
    H --> J[pearls_indicator_status.parquet]
    H --> K[pearls_indicator_quality.parquet]
```

**Arquivos de entrada/saída (padrão):**

| Artefato | Caminho configurável |
|----------|----------------------|
| Entrada | `data/intermediary/dataset_modelagem.parquet` (`Settings.DATA_RAW_PARQUET`) |
| Saída principal | `data/processed/dataset_pearls.parquet` (`DATA_OUTPUT_PARQUET`) |
| Status por indicador | `data/processed/pearls_indicator_status.parquet` |
| Distribuição numérica | `data/processed/pearls_indicator_quality.parquet` |

**Execução:** `uv run python main.py` (opções `--winsorize` / `--no-winsorize` / `--pearls-groups`).

---

## 3. Granularidade e chaves

- **Unidade observada:** instituição financeira identificada por `id_instituicao` (e colunas auxiliares de agregação, se existirem).
- **Tempo:** `data_base` (datetime), com ordenação crescente antes dos **lags**.
- **Pré-requisito:** uma linha por par (`id_instituicao`, `data_base`); duplicatas geram erro em modo estrito (`STRICT_MODE`).

**Lags:** criados por grupo de entidade (`id_instituicao`, ou `CNPJ_Base`, ou `cnpj_agrupado` — primeira coluna disponível) com sufixo `_lag1` sobre estoques usados em taxas **R** e crescimentos **S**. Colunas de lag: ativo total, aplicações interfinanceiras, TVM, carteira bruta, provisão, crédito líquido, depósitos de membros, obrigações por empréstimos/repasses, PL.

---

## 4. Pré-processamento antes dos indicadores

### 4.1 Validação inicial (`validar_pre_requisitos`)

Colunas mínimas esperadas (entre outras): `id_instituicao`, `data_base`, `ativo_total`, `operacoes_de_credito`, `provisao_operacoes_de_credito`, `depositos`, `depositos_interfinanceiros`, `passivo_circulante_exigivel_longo_prazo`, `patrimonio_liquido`.

### 4.2 Otimização numérica (`otimizar_dataset`)

Na implementação atual, esta etapa faz apenas **otimização leve** e preserva os **NaN originais**. A ausência de dado não é convertida silenciosamente em zero nessa fase; o comportamento posterior depende da política explícita de coluna ausente (`MISSING_COLUMN_POLICY`) e das regras específicas de cada feature.

### 4.3 Normalização de sinal das provisões (`normalizar_convencoes_contabeis`)

Se `NORMALIZE_PROVISION_SIGN` estiver ativo e a **mediana** de `provisao_operacoes_de_credito` ou `provisao_arrendamento_mercantil` for **negativa**, todas as observações da coluna são multiplicadas por **−1**, de modo que a provisão em balanço seja tratada como **magnitude positiva** nas fórmulas “carteira menos provisão”.

### 4.4 Colunas derivadas (`garantir_colunas_derivadas`)

| Coluna derivada | Regra implementada |
|-----------------|-------------------|
| `operacoes_de_credito_liquidas_provisao` | **Referência:** `operacoes_de_credito - |provisao_operacoes_de_credito|` após normalização. Se a coluna já existir no IF.Data, **mantém-se** o valor original quando a mediana de `|IF − calculado|` ≤ `CREDITO_LIQUIDO_MEDIAN_ABS_DIFF_TOL` (padrão **1.0**); caso contrário, **substitui-se** pelo calculado. |
| `depositos_membros` | `depositos - depositos_interfinanceiros` (se não existir). |
| `ativos_nao_geradores` | `disponibilidades + permanente_ajustado + outros_ativos_realizaveis` (se não existir); `permanente_ajustado` é tratado como permanente já líquido no extrato. |
| `relacoes_interfinanceiras_passivo` / `relacoes_interdependencias_passivo` | Se ausentes, preenchidas com **NaN** (não zero), para não simular dado inexistente; impacta principalmente **A3_proxy**. |

---

## 5. Convenções de cálculo

- **Escala:** razões e percentuais em **decimal** (ex.: 0,05 = 5%), salvo indicação em contrário no texto do artigo.
- **Divisão segura:** denominador zero ou inválido produz **NaN**, não infinito.
- **Política de coluna ausente** (`MISSING_COLUMN_POLICY`): padrão **`nan`** — coluna requerida ausente gera série **NaN** em vez de zero silencioso (configurável para `zero` ou `error`).
- **Proxies:** sufixo `_proxy` no nome da feature; devem ser descritas na metodologia como aproximações.

---

## 6. Indicadores por grupo (implementação)

Abaixo, **nome da feature** (coluna no `dataset_pearls.parquet`), lógica resumida e **variáveis** (`src/pearls/config/accounts.py`). Detalhes finos estão nos módulos `src/pearls/features/*.py`.

### 6.1 P — Proteção (`protection.py`)

| Feature | Descrição resumida |
|---------|-------------------|
| `pearls_P1` | `provisao_operacoes_de_credito` (magnitude) / `c_inadimplente_gt12m` — requer coluna de inadimplência; sem ela, **NaN**. |
| `pearls_P2` | `(|provisao_operacoes_de_credito| - c_inadimplente_gt12m) / c_inadimplente_1a12m` — depende de colunas de *buckets*; sem elas, **NaN**. |
| `pearls_P4_proxy` | Variação de provisão (magnitude em *t* e *t−1*) / média da carteira bruta — proxy de estresse de perdas, **não** charge-off contábil. |
| `pearls_P6_proxy` | Fórmula de solvência simplificada com ativo ajustado por provisões, passivo exigível e depósitos de membros; ver código para numerador/denominador exatos. |

### 6.2 E — Estrutura financeira efetiva (`effective_structure.py`)

| Feature | Descrição resumida |
|---------|-------------------|
| `pearls_E1` | Crédito líquido / ativo total. Com `USE_CREDITO_LIQUIDO_FOR_E1=True`, numerador = `operacoes_de_credito_liquidas_provisao`; senão `operacoes_de_credito - |provisao|`. |
| `pearls_E2` | `aplicacoes_interfinanceiras_liquidez / ativo_total` |
| `pearls_E3` | `tvm_derivativos / ativo_total` |
| `pearls_E4` | Constante **0** (premissa para investimentos não financeiros) |
| `pearls_E5` | `(depositos - depositos_interfinanceiros) / ativo_total` |
| `pearls_E6` | `obrigacoes_emprestimos_repasses / ativo_total` |
| `pearls_E7_proxy` | `patrimonio_liquido / ativo_total` |
| `pearls_E8_proxy` | Alias histórico de E7 no IF.Data (PL total); **não é materializado** no dataset final por redundância perfeita. |

### 6.3 A — Qualidade dos ativos (`asset_quality.py`)

| Feature | Descrição resumida |
|---------|-------------------|
| `pearls_A1_proxy` | `|provisao_operacoes_de_credito| / operacoes_de_credito` — intensidade de provisionamento, **não** taxa de contratos inadimplentes por faixa. |
| `pearls_A2` | (Disponibilidades + permanente ajustado + outros ativos realizáveis) / ativo total |
| `pearls_A3_proxy` | (PL + obrigações “sem custo” mapeadas) / ativos não geradores — **comprometido** se faltarem relações no passivo (NaN). |

### 6.4 R — Taxas e custos (`rates.py`)

Indicadores usam **média de dois períodos** \((x_t + x_{t-1})/2\) para estoques no denominador, com sufixo `_lag1`.

| Feature | Descrição resumida |
|---------|-------------------|
| `pearls_R1` | `rendas_operacoes_de_credito / média(operacoes_de_credito_liquidas_provisao)` |
| `pearls_R2` | `rendas_aplicacoes_interfinanceiras / média(aplicacoes_interfinanceiras_liquidez)` — **depende** da coluna `rendas_aplicacoes_interfinanceiras` no dataset. |
| `pearls_R3` | `(rendas_operacoes_tvm - rendas_aplicacoes_interfinanceiras) / média(tvm_derivativos)` |
| `pearls_R5` | `|despesas_captacao| / média(depositos_membros)` — usa magnitude positiva do numerador para neutralizar a convenção contábil de despesa negativa. |
| `pearls_R6` | `|despesas_obrigacoes_emprestimos_repasses| / média(obrigacoes_emprestimos_repasses)` — usa magnitude positiva do numerador para neutralizar a convenção contábil de despesa negativa. |
| `pearls_R8` | `(resultado_intermediacao_financeira + |resultado_provisao_creditos_dificil_liquidacao|) / média(ativo_total)` |
| `pearls_R9` | `|despesas_pessoal + despesas_administrativas + despesas_tributarias| / média(ativo total)` — usa a magnitude positiva do custo operacional agregado para neutralizar a convenção contábil de despesa negativa. |
| `pearls_R10` | `|resultado_provisao_creditos_dificil_liquidacao| / média(ativo_total)` |
| `pearls_R11` | `resultado_nao_operacional / média(ativo_total)` |
| `pearls_R12` | `lucro_liquido / média(ativo_total)` (ROA) |
| `pearls_R13_proxy` | `lucro_liquido / média(patrimonio_liquido)` (proxy de retorno sobre capital, tipo ROE) |

### 6.5 L — Liquidez (`liquidity.py`)

| Feature | Descrição resumida |
|---------|-------------------|
| `pearls_L1` | `(aplicacoes_interfinanceiras_liquidez + disponibilidades) / depositos_membros` |
| `pearls_L2_proxy` | `(L2_RESERVAS_FRACAO × aplicacoes_interfinanceiras_liquidez) / depositos_membros` — padrão **0,1**; proxy de reserva compulsória. |
| `pearls_L3` | `disponibilidades / ativo_total` |

### 6.6 S — Crescimento (`growth.py`)

Taxa \((x_t / x_{t-1}) - 1\) com colunas `_lag1`; `pearls_S4` = **0** (premissa).

| Feature | Base |
|---------|------|
| `pearls_S1` | `operacoes_de_credito_liquidas_provisao` |
| `pearls_S2` | `aplicacoes_interfinanceiras_liquidez` |
| `pearls_S3` | `tvm_derivativos` |
| `pearls_S4` | Constante **0** (premissa para investimentos não financeiros) |
| `pearls_S5` | `depositos_membros` |
| `pearls_S6` | `obrigacoes_emprestimos_repasses` |
| `pearls_S7_proxy` | `patrimonio_liquido` |
| `pearls_S11` | `ativo_total` |

Nota: `pearls_S8_proxy` é apenas alias histórico de `S7_proxy` e **não é materializado** no dataset final por redundância perfeita.

---

## 7. Pós-processamento: winsorização

- **Objetivo:** reduzir influência de outliers em taxas e taxas de crescimento.
- **Parâmetro:** limites inferiores e superiores de **1%** cada (`limits=(0.01, 0.01)`).
- **Anti-vazamento temporal:** quantis estimados **apenas** nas linhas com `data_base` pertencente ao período de treino até `CUTOFF_TRAIN` (ex.: `"2020-Q4"` em `src/modeling/config.py`); os mesmos limites são aplicados a **todos** os períodos.
- **Coluna de data:** `data_base` (constante `DATE_COL` no módulo de modelagem).
- **Indicadores alvo da winsorização:** lista fixa em `main.py` (grupos **R** e **S** especificados no código).

---

## 8. Auditoria e rastreabilidade

Após o pipeline:

1. **`pearls_indicator_status.parquet`:** por indicador, status `ok` (sem NaN), `partial` (alguns NaN) ou `blocked` (todos NaN).
2. **`pearls_indicator_quality.parquet`:** estatísticas nos valores finitos (percentis, média, desvio, percentuais de zeros e negativos).

Funções: `build_indicator_status_report` e `build_indicator_quality_report` em `src/pearls/utils/audit.py`.

---

## 9. Conjunto de features para o modelo (whitelist)

A lista canônica `PEARLS_FEATURES` vive em `src/pearls/groups.py` e é reutilizada pela modelagem via import em `src/modeling/config.py`.

**Exclusões metodológicas atuais:**

- **`pearls_E8_proxy` e `pearls_S8_proxy`:** redundantes com `pearls_E7_proxy` e `pearls_S7_proxy` quando ambos usam apenas PL total como proxy de capital/cotas; por isso não são materializados no dataset final.

**Total de features na lista (revisão do código):** 36 variáveis materializadas — conferir em `src/pearls/groups.py` se a lista for alterada.

---

## 10. Limitações próprias do IF.Data (texto sugerido para o artigo)

1. **Inadimplência por faixa** (P1, P2): exige subcontas não sempre disponíveis no extrato público — indicadores podem permanecer **incompletos**.
2. **R2 / R3:** dependem de `rendas_aplicacoes_interfinanceiras`; se ausente no parquet, R2 fica sem numerador adequado e R3 exige consistência na agregação da DRE.
3. **A3_proxy:** relações interfinanceiras/interdependências no passivo podem faltar — numerador incompleto.
4. **Proxies fixas (L2, P4, A1):** não substituem medição regulatória direta; devem ser apresentadas como **variáveis proxy** com interpretação cautelosa.

---

## 11. Referências de implementação (citação no TCC)

| Tema | Local no repositório |
|------|----------------------|
| Orquestração ELT | `main.py` |
| Configurações (caminhos, tolerâncias, flags) | `src/pearls/config/settings.py` |
| Mapeamento nome de colunas | `src/pearls/config/accounts.py` |
| Cálculo por grupo | `src/pearls/features/*.py` |
| Lags | `src/pearls/data/processor.py` |
| Winsorização | `src/pearls/utils/winsorize.py` |
| Auditoria | `src/pearls/utils/audit.py` |
| Features do modelo | `src/pearls/groups.py` e `src/modeling/config.py` (`PEARLS_FEATURES`, `CUTOFF_TRAIN`, `DATE_COL`) |

---

## 12. Como reutilizar trechos na seção de metodologia

- **Dados:** descrever origem IF.Data, filtro B3S, granularidade instituição × data.
- **Engenharia de features:** referir este documento e o dicionário `docs/pearls_feature_dictionary.md` (complementar por nome de variável).
- **Tratamento de outliers:** winsorização temporal com treino definido por `CUTOFF_TRAIN`.
- **Seleção de variáveis:** whitelist `PEARLS_FEATURES` e não materialização das redundâncias E8/S8.

---

*Documento gerado para apoio à redação acadêmica e operação do pipeline; revisar comandos, paths e listas de indicadores sempre que o repositório for atualizado.*
