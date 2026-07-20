# Testing

**Classificação:** referência operacional de testes.

## Comando recomendado

No ambiente atual de Windows, rode a suíte com base temporária local:

```bash
.\.venv\Scripts\python.exe -m pytest -q --basetemp=.pytest-tmp
```

## Por que usar `--basetemp`

Alguns ambientes apresentam erro de permissão no diretório temporário padrão do `pytest`. O uso de `.pytest-tmp` evita esse problema e já foi validado no repositório.

## Escopo da suíte

### `tests/`

Cobertura do pipeline PEARLS:

- cálculo por grupo (`P`, `E`, `A`, `R`, `L`, `S`)
- carregamento
- auditoria
- winsorização

### `tests/modeling/`

Cobertura da camada de modelagem:

- loader de dados
- splits temporais
- métricas e calibração de threshold
- wrappers de modelos
- orquestração de experimentos
- consolidação de resultados

## Comandos úteis

Rodar tudo:

```bash
.\.venv\Scripts\python.exe -m pytest -q --basetemp=.pytest-tmp
```

Rodar só PEARLS:

```bash
.\.venv\Scripts\python.exe -m pytest tests\test_pipeline.py tests\test_processing_pipeline.py -q --basetemp=.pytest-tmp
```

Rodar só modelagem:

```bash
.\.venv\Scripts\python.exe -m pytest tests\modeling -q --basetemp=.pytest-tmp
```

Rodar um arquivo:

```bash
.\.venv\Scripts\python.exe -m pytest tests\modeling\test_orchestration.py -q --basetemp=.pytest-tmp
```

## O que um teste novo deve cobrir

- comportamento nominal
- caso com coluna ausente ou input inválido quando aplicável
- comportamento temporal quando a lógica depender de `data_base`
- artefato salvo, quando a função gera arquivo ou relatório

## Convenções úteis

- use `tmp_path` para artefatos temporários
- prefira dados sintéticos pequenos e explícitos
- para modelagem, preserve `data_base` quando o teste passar por split temporal
- valide nomes canônicos de features a partir de `src/pearls/groups.py`

## O que não confundir

- Warnings de `.pytest_cache` podem ser de permissão local e não significam regressão lógica.
- Erros em `%TEMP%` no Windows não significam falha dos módulos; normalmente indicam problema de ambiente de teste.
