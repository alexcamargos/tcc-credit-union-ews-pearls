Os notebooks desta pasta deixaram de ser a implementação oficial do pipeline estrutural.

A lógica mantida e versionada para geração dos datasets foi migrada para `src/processing/`.

Use:

```bash
uv run tcc-processing
```

Os notebooks podem permanecer como referência analítica ou histórico de exploração, mas não devem mais ser usados como fonte primária para gerar `dataset_modelagem.parquet` e `dataset_financial_features.parquet`.
