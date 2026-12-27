# Decisões de Design

**Classificação:** registro técnico de decisões.

## 1. Separação entre pipeline estrutural e pipeline PEARLS

**Decisão:** manter `src/processing` separado de `src/pearls`.

**Motivo:** o dataset estrutural é uma base de trabalho reutilizável; os indicadores PEARLS são uma camada adicional e não devem se confundir com a etapa de consolidação de dados brutos.

## 2. `dataset_pearls.parquet` preserva colunas de rastreabilidade

**Decisão:** não reduzir a base PEARLS apenas às colunas `pearls_*`.

**Motivo:** a modelagem precisa de `data_base` para split temporal, e colunas de rastreabilidade são úteis para auditoria, cortes regionais e depuração.

## 3. `MISSING_COLUMN_POLICY="nan"` como padrão

**Decisão:** colunas ausentes devem virar `NaN`, não zero silencioso.

**Motivo:** zero econômico e dado inexistente não são equivalentes. O default atual privilegia auditabilidade sobre completude artificial.

## 4. Normalização de sinal de provisões

**Decisão:** quando a mediana das provisões (`provisao_operacoes_de_credito` e `provisao_arrendamento_mercantil`) vem negativa, o pipeline converte cada coluna para magnitude positiva antes das fórmulas.

**Motivo:** os cálculos usam expressões do tipo `carteira - provisão`; a semântica fica mais estável ao padronizar a convenção contábil no pré-processamento.

## 5. `USE_CREDITO_LIQUIDO_FOR_E1=True`

**Decisão:** preferir `operacoes_de_credito_liquidas_provisao` para `E1` quando a coluna estiver disponível e consistente.

**Motivo:** evita recalcular o mesmo conceito de forma divergente sem necessidade e preserva a coluna derivada mais próxima da base original.

## 6. `E8_proxy` e `S8_proxy` não materializados

**Decisão:** manter apenas `E7_proxy` e `S7_proxy` na whitelist final.

**Motivo:** com a base pública disponível, `E8_proxy` e `S8_proxy` seriam redundantes com as proxies baseadas em patrimônio líquido.

## 7. Winsorização com quantis estimados apenas no treino

**Decisão:** calcular limites de winsorização usando apenas observações até `CUTOFF_TRAIN`.

**Motivo:** evita vazamento temporal na estimativa dos limites.

## 8. Holdout principal com gap explícito

**Decisão:** usar um holdout temporal out-of-time com embargo explícito, implementado pela classe `PurgedWalkForwardSplit`, alinhado à janela de identificação de insolvência.

**Cortes usados:** treino/desenvolvimento até `2020-Q4`; embargo de `2021-Q1` a `2021-Q4`; teste out-of-time a partir de `2022-Q1`.

**Motivo:** a regra de negócio exige evitar contaminação entre treino e teste quando o alvo olha trimestres futuros.

**Nota terminológica:** apesar do nome da classe conter `WalkForward`, o split principal tem apenas um corte temporal de treino/teste; portanto, na redação metodológica, ele deve ser descrito como holdout out-of-time com purge/embargo. A validação walk-forward de múltiplos folds é implementada separadamente por `WalkForwardPurgedSplit` e usada apenas em cenários de CV, como o `fast_mode`.

## 9. Calibração de threshold fora do teste

**Decisão:** calibrar o limiar em validação temporal e só depois avaliar no holdout.

**Motivo:** otimizar threshold no teste inflaria artificialmente as métricas finais.

## 10. CLI oficial de orquestração de modelagem

**Decisão:** expor uma CLI oficial para orquestração em `uv run orchestration` (com alias `uv run tcc-orchestration`).

**Motivo:** a camada de modelagem já estabilizou o suficiente para uso operacional sem notebooks, incluindo tuning, calibração de threshold e consolidação de artefatos.

**Execução padrão:** `uv run orchestration` roda `logistic`, `tree`, `random_forest` e `xgboost`, com `fast_mode=False`. Assim, a execução padrão usa o Modo B: holdout out-of-time com embargo para avaliação final e validação temporal interna para tuning/calibração de limiar. Ela não usa validação cruzada walk-forward por padrão.

## 11. `gam` fora da execução padrão da orquestração

**Decisão:** a chamada padrão do orquestrador roda `logistic`, `tree`, `random_forest` e `xgboost`, mas **não** roda `gam` automaticamente.

**Motivo:** o `GAM` tem custo computacional muito superior aos demais modelos no contexto do projeto, com maior risco de divergência numérica e tempo excessivo de trial.

## 12. `gam` deve ser opt-in explícito

**Decisão:** o modelo `gam` só roda quando informado explicitamente em `--models`.

**Motivo:** evita que a chamada genérica do projeto pareça barata quando, na prática, pode levar horas por causa do `GAM`.

## 13. Redução de dimensionalidade como etapa genérica do pipeline

**Decisão:** a redução de dimensionalidade fica disponível como etapa genérica do pipeline de modelagem, e não como lógica especial do `GAM`.

**Motivo:** isso preserva reuso para qualquer modelo atual ou futuro e mantém a montagem do pipeline consistente entre algoritmos.

## 14. Estratégias suportadas de redução

**Decisão:** suportar PCA global e PCA por grupos PEARLS, ambos com filtro opcional por correlação e limite de variáveis antes do PCA.

**Motivo:** o projeto precisa equilibrar redução de custo, controle de redundância e preservação de estrutura econômica dos grupos PEARLS.

## 15. Preferência por redução por grupos PEARLS para o `GAM`

**Decisão:** o preset rápido do `GAM` usa, por padrão, redução por grupos PEARLS com filtro por correlação.

**Motivo:** PCA global mistura dimensões econômicas heterogêneas; para o `GAM`, a redução por grupos preserva melhor a estrutura conceitual do sistema PEARLS.

## 16. `--gam-fast-profile` como preset operacional

**Decisão:** expor `--gam-fast-profile` na CLI.

**Motivo:** o `GAM` precisa de uma forma curta e segura de execução, com redução por grupos e espaço de hiperparâmetros mais estreito, sem obrigar o usuário a passar várias flags manuais em toda rodada.

## 17. Espaço de busca estreito no preset do `GAM`

**Decisão:** quando `--gam-fast-profile` está ativo, o espaço de busca do `GAM` fica mais estreito do que o padrão.

**Motivo:** trials do `GAM` com muitas splines e regularização fraca são caros e mais propensos a divergência; o preset privilegia robustez e tempo de execução.

## 18. Fallback para trial estável no refit final

**Decisão:** a orquestração não assume mais que o melhor trial do Optuna sempre conseguirá refit no conjunto final.

**Motivo:** no `GAM`, um trial pode pontuar no tuning e ainda falhar no refit final; o orquestrador deve tentar o próximo trial estável antes de abortar o cenário.

## 19. Corte temporal em 2024 pela Resolução CMN nº 4.966/2021

**Decisão:** encerrar o painel histórico em `2024-Q4` (início em `2000-Q1`).

**Motivo:** a Resolução CMN nº 4.966/2021 entrou em vigor em 1º de janeiro de 2025, migrando o COSIF para o modelo de perda esperada (IFRS 9). Misturar dados posteriores sem harmonização retroativa introduziria quebra estrutural nas provisões.

## 20. Desbalanceamento sem SMOTE e custo assimétrico 10:1

**Decisão:** tratar a classe rara com pesos de classe (`class_weight='balanced'`), `scale_pos_weight` e calibração de limiar orientada a custo (`cost_ratio = 10.0`), sem gerar amostras sintéticas com SMOTE por padrão.

**Motivo:** em painéis temporais de risco financeiro, oversampling sintético pode criar padrões artificiais entre trimestres; a penalização assimétrica `10·FN + 1·FP` reflete diretamente a prioridade prudencial.

## 21. Fallback automático CUDA para CPU no XGBoost

**Decisão:** resolver o dispositivo do XGBoost via `resolve_xgboost_extra_params()` respeitando `TCC_XGB_DEVICE`, disponibilidade de build CUDA e GPU visível, com fallback em tempo de execução para CPU dentro de `GPUXGBoostClassifier.fit()`.

**Motivo:** garante execução contínua em máquinas de desenvolvimento, servidores com GPU e ambientes CI sem CUDA.

## 22. Bundles de reprodutibilidade opt-in com SHA-256

**Decisão:** disponibilizar `--save-reproducibility-artifacts` (`src/modeling/orchestration/reproducibility.py`) de forma opt-in.

**Motivo:** evita gravar centenas de MB de splits/modelos em execuções exploratórias rápidas, mas permite congelar `model_final.pkl`, `model_for_threshold.pkl`, splits, predições e `manifest.json` com hashes SHA-256 nos experimentos finais.

## 23. Portal HTML isolado em `site/` com deploy via GitHub Actions

**Decisão:** manter a documentação interativa (HTML, CSS e JavaScript puros, com diagramas SVG nativos) em `site/`, separada da documentação Markdown em `docs/`, com publicação automática via `.github/workflows/pages.yml`.

**Motivo:** elimina etapa de build de framework estático, preserva independência dos textos acadêmicos do TCC e garante inspeção interativa reproduzível.
