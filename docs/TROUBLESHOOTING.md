# Troubleshooting

**Classificação:** operação e suporte local.

## 1. `FileNotFoundError` ao rodar `uv run tcc-processing`

### Sintoma

Arquivos brutos não encontrados em `data/raw/`.

### Verifique

- `data/raw/b3s_resumo_financeiro.parquet`
- `data/raw/b3s_balanco_patrimonial.parquet`
- `data/raw/b3s_demonstracao_resultado.parquet`
- `data/raw/cooperativas_descontinuadas.csv`

### Ação

Confirme os nomes esperados em `src/processing/config.py`.

## 2. `FileNotFoundError` ao rodar `uv run python main.py`

### Sintoma

O pipeline PEARLS não encontra `data/intermediary/dataset_modelagem.parquet`.

### Ação

Rode primeiro:

```bash
uv run tcc-processing
```

## 3. Erro de permissão no `pytest` com diretório temporário

### Sintoma

Falhas ligadas a `%TEMP%` ou `pytest-of-...` no Windows.

### Ação

Use:

```bash
.\.venv\Scripts\python.exe -m pytest -q --basetemp=.pytest-tmp
```

## 4. Warnings de `.pytest_cache` no Windows

### Sintoma

Warnings de cache path não gravável.

### Impacto

Normalmente não invalidam a suíte; são warnings de ambiente.

### Ação

Priorize o resultado da suíte. Se necessário, ajuste permissões locais ou ignore os warnings em ambiente restrito.

## 5. `STRICT_MODE` acusa colunas essenciais ausentes no pipeline PEARLS

### Sintoma

`main.py` falha em `validar_pre_requisitos`.

### Causa comum

`dataset_modelagem.parquet` foi gerado com schema diferente do esperado ou foi alterado manualmente.

### Ação

- regenere a base com `uv run tcc-processing`
- compare os nomes de colunas com `src/pearls/config/accounts.py`

## 6. Indicadores aparecem como `blocked` ou `partial`

### Sintoma

`pearls_indicator_status.parquet` mostra muitos indicadores indisponíveis.

### Causas comuns

- colunas ausentes no dataset de entrada
- proxies dependentes de colunas não públicas do IF.Data
- ausência de lags para séries de crescimento e retorno

### Exemplos conhecidos

- `pearls_P1` e `pearls_P2` dependem de buckets de inadimplência (100% `NaN` / `blocked` no IF.Data público atual)
- `pearls_R2` e `pearls_R3` dependem de `rendas_aplicacoes_interfinanceiras` (100% `NaN` / `blocked` no IF.Data público atual)
- `pearls_A3_proxy` depende de relações interfinanceiras/interdependências no passivo (`partial` quando ausentes)

## 7. Resultados diferentes com e sem winsorização

### Sintoma

Mudança perceptível nas distribuições de `R` e `S`.

### Explicação

A winsorização é aplicada com quantis estimados apenas no treino, depois propagados ao restante do dataset.

### Ação

Teste explicitamente:

```bash
uv run python main.py --winsorize
uv run python main.py --no-winsorize
```

## 8. XGBoost tenta usar GPU e falha

### Ação

Force CPU pela variável de ambiente `TCC_XGB_DEVICE` (valores aceitos para CPU: `cpu`, `0`, `false`, `no`, `off`; para CUDA: `cuda`, `gpu`, `1`, `true`, `yes`, `on`):

PowerShell:

```powershell
$env:TCC_XGB_DEVICE="cpu"
uv run orchestration --models xgboost
```

Bash / Linux:

```bash
TCC_XGB_DEVICE=cpu uv run orchestration --models xgboost
```

### Observação

O projeto já tem fallback para CPU, mas este override elimina ambiguidades de ambiente.

## 9. `run_scenario` falha por falta de `data_base`

### Sintoma

Erros em splits temporais no orquestrador.

### Causa

`X` foi montado sem a coluna de data.

### Ação

Mantenha `data_base` em `X`; o pipeline interno remove o que não deve entrar no modelo.

## 10. `uv run orchestration` não roda o `gam`

### Sintoma

O usuário executa a CLI sem erro, mas não encontra resultados do modelo `gam`.

### Explicação

Esse é o comportamento esperado. O `gam` foi removido da execução padrão por custo computacional alto.

### Ação

Rode explicitamente:

```bash
uv run orchestration --models gam
```

Ou:

```bash
uv run orchestration --models all gam
```

## 11. `gam` está muito lento ou diverge com frequência

### Sintoma

Trials longos, warnings do `pygam` e erros como `PIRLS optimization has diverged`.

### Ação recomendada

Use o preset rápido:

```bash
uv run orchestration --models gam --threshold-metrics cost --n-trials 5 --gam-fast-profile
```

### Explicação

Esse preset aplica redução por grupos PEARLS com filtro por correlação e espaço de hiperparâmetros mais estreito.

## 12. Erro de parsing nas flags de redução

### Sintoma

Falhas ao passar `--reduction-components` ou `--reduction-max-features`.

### Formatos válidos

Valor único:

```bash
--reduction-components 8
--reduction-components 0.95
--reduction-max-features 12
```

Mapa por bloco:

```bash
--reduction-components P:1,E:2,R:2,default:1
--reduction-max-features P:2,E:3,R:4,default:2
```

### Observação

Quando `grouping=pearls_groups`, as chaves esperadas são letras PEARLS como `P`, `E`, `A`, `R`, `L`, `S`, além de `default` opcional.

## 13. A redução por grupos não parece ser aplicada

### Sintoma

O usuário passa `--reduction-grouping pearls_groups`, mas o efeito esperado não aparece.

### Causas comuns

- `--reduction-strategy` não foi informado (a flag obrigatória é `--reduction-strategy pca`)
- as colunas recebidas pelo pipeline não correspondem à whitelist PEARLS (colunas fora de `P/E/A/R/L/S` caem no bloco `other`)
- um grupo válido ficou com `<= 1` coluna após o filtro de correlação e passa sem PCA (já um nome de grupo inválido em `--reduction-groups` gera `ValueError` em `normalize_pearls_groups`)

### Ação

Verifique uma chamada mínima como:

```bash
uv run orchestration --models gam --reduction-strategy pca --reduction-grouping pearls_groups --reduction-groups P E R
```

## 14. `pytest`, `black` ou `mypy` não encontrados após `uv sync`

### Causa

As ferramentas de desenvolvimento estão sob `[project.optional-dependencies] dev` em `pyproject.toml`.

### Ação

Instale o extra explicitamente:

```bash
uv sync --extra dev
```

## 15. `uv run tcc-pearls` ignora flags como `--winsorize` ou `--pearls-groups`

### Causa

Em `main.py`, o bloco `argparse` está dentro de `if __name__ == "__main__":`, enquanto o script `tcc-pearls` chama `main:main` diretamente.

### Ação

Use `uv run python main.py` sempre que precisar passar flags ao pipeline PEARLS:

```bash
uv run python main.py --no-winsorize --pearls-groups P E A
```
