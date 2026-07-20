"""
Mapeamento de Contas Amigáveis (Português).
As colunas originais do COSIF foram substituídas por nomes descritivos presentes no dataset de modelagem.
"""

# ─────────────────────────────────────────────
# ATIVO
# ─────────────────────────────────────────────
DISPONIBILIDADES = "disponibilidades"
APLICACOES_INTERFINANCEIRAS = "aplicacoes_interfinanceiras_liquidez"
TVM_DERIVATIVOS = "tvm_derivativos"
RELACOES_INTERFINANCEIRAS_AT = "relacoes_interfinanceiras_ativo"
RELACOES_INTERDEPENDENCIAS_AT = "relacoes_interdependencias_ativo"
RELACOES_INTERFINANCEIRAS_PASS = "relacoes_interfinanceiras_passivo"
RELACOES_INTERDEPENDENCIAS_PASS = "relacoes_interdependencias_passivo"
OPERACOES_CREDITO_BRUTO = "operacoes_de_credito"
PROVISAO_OPERACOES_CREDITO = "provisao_operacoes_de_credito"
OPERACOES_ARRENDAMENTO = "arrendamento_mercantil_a_receber"
PROVISAO_ARRENDAMENTO = "provisao_arrendamento_mercantil"
OUTROS_CREDITOS = "outros_creditos_liquido_de_provisao"
OUTROS_VALORES_BENS = "outros_ativos_realizaveis"
PASSIVO_CIRCULANTE_LP = (
    "passivo_circulante_exigivel_longo_prazo"  # Mapeado conforme disponibilidade
)
ATIVO_PERMANENTE = "permanente_ajustado"
IMOBILIZADO_ARRENDAMENTO = "imobilizado_de_arrendamento"
CREDORES_ANT_VALOR_RESIDUAL = "credores_antecipacao_valor_residual"

# Faixas de inadimplência; geralmente exigem processamento externo ou subcontas.
INADIMPLENTE_1A12M = "c_inadimplente_1a12m"
INADIMPLENTE_GT12M = "c_inadimplente_gt12m"

# ─────────────────────────────────────────────
# PASSIVO
# ─────────────────────────────────────────────
DEPOSITOS_TOTAL = "depositos"
DEPOSITOS_VISTA = "depositos_vista"
DEPOSITOS_POUPANCA = "depositos_poupanca"
DEPOSITOS_INTERFINANCEIROS = "depositos_interfinanceiros"
DEPOSITOS_PRAZO = "depositos_a_prazo"
OUTROS_DEPOSITOS = "depositos_outros"
CONTA_PAGAMENTO_PREPAGA = "conta_de_pagamento_pre_paga"
OBG_EMPRESTIMOS_REPASSES = "obrigacoes_emprestimos_repasses"
OUTRAS_OBRIGACOES = "outras_obrigacoes"
PATRIMONIO_LIQUIDO = "patrimonio_liquido"

# ─────────────────────────────────────────────
# DEMONSTRAÇÃO DE RESULTADO — RECEITAS
# ─────────────────────────────────────────────
DRE_RENDAS_CREDITO_A1 = "rendas_operacoes_de_credito"
DRE_RENDAS_ARRENDAMENTO_A2 = "rendas_operacoes_de_arrendamento_mercantil"
DRE_RENDAS_TVM_A3 = "rendas_operacoes_tvm"
DRE_RENDAS_DERIVATIVOS_A4 = "rendas_operacoes_instrumentos_financeiros_derivativos"
DRE_RESULTADO_CAMBIO_A5 = "resultado_operacoes_cambio"
DRE_RENDAS_COMPULSORIAS_A6 = "rendas_aplicacoes_compulsorias"
DRE_RECEITAS_INTERMEDIACAO_A = "receitas_intermediacao_financeira"

RENDAS_APLICACOES_INTERFINANCEIRAS = "rendas_aplicacoes_interfinanceiras"

# ─────────────────────────────────────────────
# DEMONSTRAÇÃO DE RESULTADO — DESPESAS
# ─────────────────────────────────────────────
DRE_DESPESAS_CAPTACAO_B1 = "despesas_captacao"
DRE_DESP_EMPRESTIMOS_REPASSES_B2 = "despesas_obrigacoes_emprestimos_repasses"
DRE_DESP_ARRENDAMENTO_B3 = "despesas_operacoes_arrendamento_mercantil"
DRE_RESULTADO_CAMBIO_B4 = "resultado_operacoes_cambio"
DRE_PROVISAO_CREDITO_B5 = "resultado_provisao_creditos_dificil_liquidacao"
DRE_DESPESAS_INTERMEDIACAO_B = "despesas_intermediacao_financeira"
DRE_RESULTADO_INTERMEDIACAO_C = "resultado_intermediacao_financeira"

# ─────────────────────────────────────────────
# DEMONSTRAÇÃO DE RESULTADO — OUTRAS RECEITAS/DESPESAS
# ─────────────────────────────────────────────
DRE_RENDAS_SERVICOS_D1 = "rendas_prestacao_servicos"
DRE_TARIFAS_BANCARIAS_D2 = "rendas_tarifas_bancarias"
DRE_DESPESAS_PESSOAL_D3 = "despesas_pessoal"
DRE_DESPESAS_ADMINISTRATIVAS_D4 = "despesas_administrativas"
DRE_DESPESAS_TRIBUTARIAS_D5 = "despesas_tributarias"
DRE_RESULTADO_PARTICIPACOES_D6 = "resultado_participacoes"
DRE_OUTRAS_RECEITAS_D7 = "outras_receitas_operacionais"
DRE_OUTRAS_DESPESAS_D8 = "outras_despesas_operacionais"
DRE_RESULTADO_OPERACIONAL_E = "resultado_operacional"
DRE_RESULTADO_NAO_OPERACIONAL_F = "resultado_nao_operacional"
DRE_RESULTADO_ANTES_IR_G = "resultado_antes_tributacao"
DRE_IR_CSLL_H = "imposto_renda_contribuicao_social"
DRE_PARTICIPACOES_LUCROS_I = "participacao_lucros"
DRE_LUCRO_LIQUIDO_J = "lucro_liquido"
DRE_JUROS_CAPITAL_PROPRIO_K = "juros_sobre_capital"

# ─────────────────────────────────────────────
# COLUNAS COMPUTADAS
# ─────────────────────────────────────────────
ATIVO_TOTAL = "ativo_total"
PL_TOTAL = "patrimonio_liquido"
DEPOSITOS_MEMBROS = "depositos_membros"
OPERACOES_CREDITO_LIQUIDO = "operacoes_de_credito_liquidas_provisao"
ATIVOS_NAO_GERADORES = "ativos_nao_geradores"
