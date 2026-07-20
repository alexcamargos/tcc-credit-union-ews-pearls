# Estratégia de Modelagem Preditiva de Risco de Insolvência
## Guia Técnico — Machine Learning com Python

> **Classificação:** referência histórica de estratégia. A reprodução operacional do experimento deve seguir `docs/REPRODUTIBILIDADE.md`, `docs/EXPERIMENTOS_MODELOS.md` e a CLI `uv run orchestration`.

---

## Visão Geral do Pipeline

```
Dados Brutos → [1. Feature Engineering] → [2. Modelagem] → [3. Validação] → [4. XAI]
                   ↓                           ↓                  ↓              ↓
             Variáveis Estruturadas      Baseline → Ensemble   Walk-Forward    SHAP
                                         Logística   RF/XGB/LGBM  Validation   Values
```

---

## 1. FEATURE ENGINEERING — Estruturação do Espaço de Variáveis

### 1.1 Premissas Fundamentais

O Feature Engineering para risco de insolvência deve capturar **dimensões econômico-financeiras** que antecipam deterioração patrimonial. A teoria subjacente segue os modelos clássicos (Altman Z-Score, Ohlson O-Score) como âncora conceitual, mas o pipeline de ML permite expansão não-linear dessas relações.

### 1.2 Categorias de Variáveis

#### Grupo A — Liquidez
```python
# Capacidade de honrar obrigações de curto prazo
df['liquidez_corrente']  = df['ativo_circulante'] / df['passivo_circulante']
df['liquidez_seca']      = (df['ativo_circulante'] - df['estoques']) / df['passivo_circulante']
df['liquidez_imediata']  = df['caixa_equiv'] / df['passivo_circulante']
df['capital_giro_liq']   = df['ativo_circulante'] - df['passivo_circulante']
df['cgn_ativo']          = df['capital_giro_liq'] / df['ativo_total']   # Altman Feature
```

#### Grupo B — Endividamento e Alavancagem
```python
df['endividamento_geral']   = df['passivo_total'] / df['ativo_total']
df['divida_pl']             = df['divida_bruta'] / df['patrimonio_liquido']
df['cobertura_juros']       = df['ebit'] / df['despesas_financeiras']
df['divida_ebitda']         = df['divida_liquida'] / df['ebitda']
df['passivo_nao_circ_ativo']= df['passivo_nao_circulante'] / df['ativo_total']
```

#### Grupo C — Rentabilidade
```python
df['roa']         = df['lucro_liquido'] / df['ativo_total']          # Ohlson Feature
df['roe']         = df['lucro_liquido'] / df['patrimonio_liquido']
df['margem_ebit'] = df['ebit'] / df['receita_liquida']
df['margem_liq']  = df['lucro_liquido'] / df['receita_liquida']
df['roa_acum_2a'] = df['lucro_liquido'].rolling(8).sum() / df['ativo_total']  # acum. 2 anos
```

#### Grupo D — Eficiência Operacional
```python
df['giro_ativo']       = df['receita_liquida'] / df['ativo_total']
df['prazo_medio_rec']  = (df['contas_receber'] / df['receita_liquida']) * 365
df['prazo_medio_pag']  = (df['fornecedores'] / df['cmv']) * 365
df['ciclo_financeiro'] = df['prazo_medio_rec'] - df['prazo_medio_pag']
```

#### Grupo E — Variáveis de Tendência (Features Temporais)
```python
# Variação percentual entre períodos — captura deterioração progressiva
for col in ['roa', 'liquidez_corrente', 'endividamento_geral', 'receita_liquida']:
    df[f'{col}_var_1t']  = df.groupby('empresa_id')[col].pct_change(1)   # Δ 1 trimestre
    df[f'{col}_var_4t']  = df.groupby('empresa_id')[col].pct_change(4)   # Δ 4 trimestres
    df[f'{col}_media_4t']= df.groupby('empresa_id')[col].transform(
                               lambda x: x.rolling(4).mean())             # média móvel
    df[f'{col}_std_4t']  = df.groupby('empresa_id')[col].transform(
                               lambda x: x.rolling(4).std())              # volatilidade
```

#### Grupo F — Sinais de Alerta Binários (Red Flags)
```python
df['flag_pl_negativo']       = (df['patrimonio_liquido'] < 0).astype(int)
df['flag_prejuizo']          = (df['lucro_liquido'] < 0).astype(int)
df['flag_prejuizo_acum_2a']  = (df['lucro_liquido'].rolling(8).sum() < 0).astype(int)
df['flag_liq_menor1']        = (df['liquidez_corrente'] < 1).astype(int)
df['flag_cobertura_negativa']= (df['cobertura_juros'] < 1).astype(int)
df['n_flags']                = df[['flag_pl_negativo','flag_prejuizo',
                                    'flag_liq_menor1','flag_cobertura_negativa']].sum(axis=1)
```

### 1.3 Tratamento e Preparação

```python
import pandas as pd
import numpy as np
from sklearn.preprocessing import RobustScaler
from sklearn.impute import KNNImputer

# --- Tratamento de Outliers (Winsorização)
from scipy.stats import mstats

def winsorizacao(df, cols, limites=(0.01, 0.99)):
    df = df.copy()
    for col in cols:
        lower, upper = df[col].quantile(limites[0]), df[col].quantile(limites[1])
        df[col] = df[col].clip(lower, upper)
    return df

# --- Imputação por KNN (respeita estrutura de similaridade)
imputer = KNNImputer(n_neighbors=5)
X_imputado = imputer.fit_transform(X_treino)

# --- Escalonamento Robusto (resistente a outliers residuais)
scaler = RobustScaler()
X_scaled = scaler.fit_transform(X_imputado)

# --- Seleção Inicial por Variância e Correlação
from sklearn.feature_selection import VarianceThreshold

selector = VarianceThreshold(threshold=0.01)
X_filtrado = selector.fit_transform(X_scaled)

# Remoção de multicolinearidade (correlação > 0.90)
corr_matrix = pd.DataFrame(X_filtrado).corr().abs()
upper = corr_matrix.where(np.triu(np.ones(corr_matrix.shape), k=1).astype(bool))
to_drop = [col for col in upper.columns if any(upper[col] > 0.90)]
```

### 1.4 Construção do Target (Variável Resposta)

```python
# Horizonte preditivo: insolvência nos próximos N trimestres
HORIZONTE = 4  # 4 trimestres = 1 ano à frente

df_sorted = df.sort_values(['empresa_id', 'data_ref'])

df_sorted['target'] = df_sorted.groupby('empresa_id')['evento_insolvencia'].transform(
    lambda x: x.rolling(window=HORIZONTE, min_periods=1).max().shift(-HORIZONTE)
)
# target = 1 se a empresa entrou em insolvência nos próximos 4 trimestres
# target = 0 caso contrário
```

---

## 2. MODELAGEM DO RISCO PREDITIVO

### 2.1 Tratamento do Desbalanceamento

O desbalanceamento é o principal desafio técnico — taxas de insolvência são tipicamente < 5%.

#### Estratégia A — SMOTE (Reamostragem Sintética)

```python
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline as ImbPipeline

# SMOTE gera exemplos sintéticos da classe minoritária no espaço de features
smote = SMOTE(
    sampling_strategy=0.3,   # razão final: 30% insolventes / 70% solventes
    k_neighbors=5,
    random_state=42
)

X_res, y_res = smote.fit_resample(X_treino, y_treino)
print(f"Distribuição após SMOTE: {pd.Series(y_res).value_counts()}")
```

> ⚠️ **SMOTE deve ser aplicado SOMENTE nos dados de treino**, nunca nos dados de validação ou teste.

#### Estratégia B — Cost-Sensitive Learning (Preferida para Dados Financeiros)

```python
from sklearn.utils.class_weight import compute_class_weight
import numpy as np

# Calcula pesos inversamente proporcionais à frequência de classe
classes = np.unique(y_treino)
weights = compute_class_weight('balanced', classes=classes, y=y_treino)
class_weight_dict = dict(zip(classes, weights))
# Exemplo: {0: 1.05, 1: 18.7} — insolventes pesam ~18x mais

# Aplicação nos modelos:
# XGBoost: scale_pos_weight = n_negativos / n_positivos
scale_pos_weight = (y_treino == 0).sum() / (y_treino == 1).sum()
```

### 2.2 Baseline — Regressão Logística

```python
from sklearn.linear_model import LogisticRegression
from imblearn.pipeline import Pipeline

pipeline_lr = Pipeline([
    ('scaler', RobustScaler()),
    ('model', LogisticRegression(
        C=0.01,                          # regularização L2 forte
        class_weight='balanced',         # cost-sensitive
        solver='lbfgs',
        max_iter=1000,
        random_state=42
    ))
])

# A Regressão Logística serve como:
# 1. Benchmark de performance mínima
# 2. Referência de interpretabilidade (coeficientes diretos)
# 3. Detector de overfitting nos modelos complexos
```

### 2.3 Random Forest

```python
from sklearn.ensemble import RandomForestClassifier

pipeline_rf = Pipeline([
    ('model', RandomForestClassifier(
        n_estimators=500,
        max_depth=8,                  # evita overfitting
        min_samples_leaf=20,          # estabilidade em dados financeiros
        max_features='sqrt',
        class_weight='balanced_subsample',
        n_jobs=-1,
        random_state=42
    ))
])

# Hiperparâmetros críticos para tuning:
# n_estimators: [200, 500, 1000]
# max_depth: [4, 6, 8, None]
# min_samples_leaf: [10, 20, 50]
```

### 2.4 Gradient Boosting — XGBoost e LightGBM

```python
import xgboost as xgb
import lightgbm as lgb

# --- XGBoost
pipeline_xgb = Pipeline([
    ('model', xgb.XGBClassifier(
        n_estimators=500,
        learning_rate=0.05,
        max_depth=4,
        min_child_weight=10,
        subsample=0.8,
        colsample_bytree=0.8,
        scale_pos_weight=scale_pos_weight,   # desbalanceamento
        eval_metric='aucpr',                 # AUC da curva Precision-Recall
        early_stopping_rounds=50,
        random_state=42,
        n_jobs=-1
    ))
])

# --- LightGBM (mais rápido, excelente para dados tabulares)
pipeline_lgbm = Pipeline([
    ('model', lgb.LGBMClassifier(
        n_estimators=500,
        learning_rate=0.05,
        num_leaves=31,
        min_child_samples=20,
        subsample=0.8,
        colsample_bytree=0.8,
        class_weight='balanced',
        metric='auc',
        random_state=42,
        n_jobs=-1
    ))
])
```

### 2.5 Otimização de Hiperparâmetros

```python
from sklearn.model_selection import RandomizedSearchCV
from scipy.stats import randint, uniform

param_dist_xgb = {
    'model__n_estimators':     randint(200, 800),
    'model__learning_rate':    uniform(0.01, 0.1),
    'model__max_depth':        randint(3, 7),
    'model__min_child_weight': randint(5, 30),
    'model__subsample':        uniform(0.6, 0.4),
    'model__colsample_bytree': uniform(0.6, 0.4),
}

search = RandomizedSearchCV(
    pipeline_xgb,
    param_distributions=param_dist_xgb,
    n_iter=50,
    scoring='average_precision', # AUC-PR mantém a calibração de probabilidade para posterior corte
    cv=None,                   # substituído pelo Walk-Forward abaixo
    refit=True,
    n_jobs=-1,
    random_state=42
)
```

---

## 3. VALIDAÇÃO — Walk-Forward Validation

### 3.1 Princípio e Motivação

A validação Walk-Forward (também chamada de **TimeSeriesSplit financeiro**) é obrigatória para dados temporais de empresas. Ela garante que:

- O modelo **nunca vê o futuro** no treinamento
- Simula o cenário real de implantação do modelo
- Evita **data leakage** por proxy (empresas que já insolviram contaminando o treino)

```
Fold 1: [T1..T8]  → treino  |  [T9..T12]   → validação
Fold 2: [T1..T12] → treino  |  [T13..T16]  → validação
Fold 3: [T1..T16] → treino  |  [T17..T20]  → validação
Fold 4: [T1..T20] → treino  |  [T21..T24]  → validação
         ←————————————————→     ←—————————→
              expansão             janela fixa
```

### 3.2 Implementação

```python
import numpy as np
import pandas as pd
from sklearn.metrics import (recall_score, roc_auc_score, precision_score,
                              f1_score, confusion_matrix, average_precision_score)

def walk_forward_validation(pipeline, df, feature_cols, target_col,
                             date_col, n_folds=5, gap_trimestres=1):
    """
    Validação Walk-Forward com gap temporal para evitar data leakage.
    
    gap_trimestres: períodos entre fim do treino e início da validação
                    (respeita o horizonte de predição definido no target)
    """
    datas_ordenadas = sorted(df[date_col].unique())
    fold_size = len(datas_ordenadas) // (n_folds + 1)
    
    resultados = []

    for fold in range(1, n_folds + 1):
        # Definição das janelas
        cutoff_treino = datas_ordenadas[fold * fold_size - 1]
        inicio_val    = datas_ordenadas[fold * fold_size + gap_trimestres]
        fim_val       = datas_ordenadas[min((fold + 1) * fold_size - 1,
                                            len(datas_ordenadas) - 1)]
        
        # Separação treino/validação
        mask_treino = df[date_col] <= cutoff_treino
        mask_val    = (df[date_col] >= inicio_val) & (df[date_col] <= fim_val)
        
        X_tr, y_tr = df.loc[mask_treino, feature_cols], df.loc[mask_treino, target_col]
        X_vl, y_vl = df.loc[mask_val, feature_cols],   df.loc[mask_val, target_col]
        
        # Remoção de NaN no target
        mask_valid_tr = y_tr.notna()
        mask_valid_vl = y_vl.notna()
        X_tr, y_tr = X_tr[mask_valid_tr], y_tr[mask_valid_tr]
        X_vl, y_vl = X_vl[mask_valid_vl], y_vl[mask_valid_vl]
        
        # Treinamento e predição
        pipeline.fit(X_tr, y_tr)
        y_prob = pipeline.predict_proba(X_vl)[:, 1]
        
        # Threshold otimizado para Recall (critério de sucesso)
        threshold = otimizar_threshold_recall(y_vl, y_prob, recall_min=0.75)
        y_pred = (y_prob >= threshold).astype(int)
        
        # Métricas
        fold_result = {
            'fold':              fold,
            'cutoff_treino':     cutoff_treino,
            'periodo_val':       f"{inicio_val} → {fim_val}",
            'n_treino':          len(y_tr),
            'n_val':             len(y_vl),
            'n_insolventes_val': y_vl.sum(),
            'threshold':         threshold,
            'recall':            recall_score(y_vl, y_pred, zero_division=0),
            'precision':         precision_score(y_vl, y_pred, zero_division=0),
            'f1':                f1_score(y_vl, y_pred, zero_division=0),
            'auc_roc':           roc_auc_score(y_vl, y_prob),
            'auc_pr':            average_precision_score(y_vl, y_prob),  # mais informativo com desbalanceamento
            'confusion_matrix':  confusion_matrix(y_vl, y_pred).tolist()
        }
        resultados.append(fold_result)
        
        print(f"Fold {fold} | Recall: {fold_result['recall']:.3f} | "
              f"AUC-ROC: {fold_result['auc_roc']:.3f} | "
              f"Threshold: {threshold:.3f}")
    
    return pd.DataFrame(resultados)


def otimizar_threshold_recall(y_true, y_prob, recall_min=0.75):
    """
    Encontra o menor threshold que satisfaz o critério mínimo de Recall.
    Maximiza Precision dado o Recall mínimo.
    """
    from sklearn.metrics import precision_recall_curve
    precision, recall, thresholds = precision_recall_curve(y_true, y_prob)
    
    # Filtra apenas thresholds que atingem recall_min
    mask = recall[:-1] >= recall_min
    if not mask.any():
        return 0.5  # fallback
    
    # Dentre os válidos, escolhe o que maximiza precision
    best_idx = np.argmax(precision[:-1][mask])
    return thresholds[mask][best_idx]
```

### 3.3 Análise de Resultados da Validação

```python
def analisar_resultados_wfv(resultados_df):
    print("=" * 60)
    print("RESUMO WALK-FORWARD VALIDATION")
    print("=" * 60)
    
    metricas = ['recall', 'precision', 'f1', 'auc_roc', 'auc_pr']
    for m in metricas:
        media = resultados_df[m].mean()
        std   = resultados_df[m].std()
        print(f"  {m.upper():12s}: {media:.3f} ± {std:.3f}")
    
    recall_min = 0.75
    n_folds_ok = (resultados_df['recall'] >= recall_min).sum()
    print(f"\n  Critério Recall ≥ {recall_min}: {n_folds_ok}/{len(resultados_df)} folds ✓")
    
    # Estabilidade temporal
    print(f"\n  Estabilidade AUC-ROC (CV): "
          f"{resultados_df['auc_roc'].std() / resultados_df['auc_roc'].mean():.1%}")
    
    return resultados_df[metricas].describe()
```

### 3.4 Critérios de Sucesso e Interpretação de Métricas

| Métrica | Critério | Justificativa |
|---|---|---|
| **Recall (Sensibilidade)** | ≥ 75% | Critério primário — minimiza falsos negativos (empresas que entram em insolvência sem sinal) |
| **AUC-ROC** | ≥ 0.80 | Critério secundário — discriminação geral do modelo |
| **AUC-PR** | Monitoramento | Mais adequado para classes desbalanceadas que AUC-ROC |
| **Precision** | Monitoramento | Controla o custo de falsos alarmes |

> **Por que Recall é prioritário?** No contexto de risco de crédito, o custo de **não detectar uma insolvência real** (Falso Negativo) é assimétrico e muito maior que o custo de um falso alarme (Falso Positivo). Um FN representa exposição ao risco não provisionada; um FP representa diligência adicional desnecessária.

---

## 4. INTERPRETABILIDADE — SHAP Values (XAI)

### 4.1 Fundamento Teórico

SHAP (SHapley Additive exPlanations) fundamenta-se na teoria dos jogos cooperativos. O valor SHAP de uma feature `i` para uma predição específica representa a **contribuição marginal média** dessa feature considerando todas as possíveis combinações de features.

```
φᵢ = Σ [|S|!(|F|-|S|-1)!/|F|!] × [f(S∪{i}) - f(S)]
      S⊆F\{i}

Onde:
  φᵢ = valor SHAP da feature i
  F  = conjunto completo de features
  S  = subconjunto sem a feature i
  f  = modelo
```

**Propriedades garantidas:**
- **Eficiência:** Σφᵢ = f(x) - E[f(x)] (a soma explica toda a predição)
- **Simetria:** Features com contribuição igual recebem valores iguais
- **Monotonicidade:** Feature mais importante → maior |φᵢ|
- **Ausência (Dummy):** Feature sem impacto tem φᵢ = 0

### 4.2 Implementação Completa

```python
import shap
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

# Inicializar SHAP conforme o tipo de modelo
def criar_explainer(modelo_treinado, X_treino, tipo_modelo='tree'):
    if tipo_modelo == 'tree':
        # TreeExplainer: exato e eficiente para RF, XGBoost, LightGBM
        explainer = shap.TreeExplainer(
            modelo_treinado,
            data=X_treino,
            model_output='probability',     # valores SHAP em unidade de probabilidade
            feature_perturbation='tree_path_dependent'
        )
    elif tipo_modelo == 'linear':
        # LinearExplainer: para Regressão Logística
        explainer = shap.LinearExplainer(
            modelo_treinado,
            X_treino,
            feature_perturbation='correlation_dependent'
        )
    else:
        # KernelExplainer: agnóstico ao modelo, mais lento
        background = shap.sample(X_treino, 100)   # amostra representativa
        explainer = shap.KernelExplainer(
            modelo_treinado.predict_proba,
            background,
            link='logit'
        )
    return explainer


def computar_shap_values(explainer, X_val, feature_names):
    shap_values = explainer(X_val)
    
    # Para classificação binária: pegar a classe positiva (insolvência)
    if isinstance(shap_values, list):
        sv = shap_values[1]  # classe 1 = insolvência
    else:
        sv = shap_values
    
    # DataFrame de valores SHAP
    shap_df = pd.DataFrame(
        sv.values,
        columns=feature_names,
        index=X_val.index
    )
    
    return sv, shap_df
```

### 4.3 Visualizações e Análises XAI

```python
class ShapAnalyzer:
    
    def __init__(self, shap_values, X_val, feature_names, y_true, y_prob):
        self.sv           = shap_values
        self.X_val        = X_val
        self.feature_names= feature_names
        self.y_true       = y_true
        self.y_prob       = y_prob
    
    # --- 4.3.1 Importância Global das Features
    def plot_importancia_global(self, top_n=20):
        """
        Mostra as features mais importantes globalmente.
        Barra = |SHAP médio| em toda a base de validação.
        """
        shap.plots.bar(self.sv, max_display=top_n, show=False)
        plt.title(f'Importância Global das Features (Top {top_n})\nMédia |SHAP value|')
        plt.tight_layout()
        plt.savefig('shap_importancia_global.png', dpi=150, bbox_inches='tight')
        plt.show()
    
    # --- 4.3.2 Beeswarm Plot (Distribuição + Direção)
    def plot_beeswarm(self, top_n=20):
        """
        Combina importância + direção do efeito + magnitude.
        Cor = valor da feature (azul=baixo, vermelho=alto).
        Posição X = contribuição para risco de insolvência.
        """
        shap.plots.beeswarm(self.sv, max_display=top_n, show=False)
        plt.title('Distribuição dos SHAP Values por Feature\n'
                  '(direção e magnitude do impacto no risco)')
        plt.tight_layout()
        plt.savefig('shap_beeswarm.png', dpi=150, bbox_inches='tight')
        plt.show()
    
    # --- 4.3.3 Análise de Caso Individual (Local Explanation)
    def plot_waterfall_empresa(self, idx_empresa, nome_empresa=""):
        """
        Decompõe a predição de uma empresa específica.
        Mostra exatamente por que o modelo classificou como insolvente/solvente.
        """
        shap.plots.waterfall(self.sv[idx_empresa], show=False)
        prob = self.y_prob[idx_empresa]
        real = self.y_true.iloc[idx_empresa]
        plt.title(f'Explicação Individual — {nome_empresa}\n'
                  f'P(Insolvência)={prob:.1%} | Real: {"Insolvente" if real==1 else "Solvente"}')
        plt.tight_layout()
        plt.savefig(f'shap_waterfall_{nome_empresa}.png', dpi=150, bbox_inches='tight')
        plt.show()
    
    # --- 4.3.4 Dependence Plot (Efeito Não-Linear)
    def plot_dependencia(self, feature_principal, feature_interacao=None):
        """
        Visualiza como o SHAP value de uma feature varia com seu valor.
        Detecta não-linearidades e interações entre features.
        """
        shap.dependence_plot(
            ind=feature_principal,
            shap_values=self.sv.values,
            features=self.X_val,
            interaction_index=feature_interacao,   # 'auto' para detecção automática
            show=False
        )
        plt.title(f'Efeito de {feature_principal} no Risco de Insolvência')
        plt.tight_layout()
        plt.savefig(f'shap_dependence_{feature_principal}.png', dpi=150, bbox_inches='tight')
        plt.show()
    
    # --- 4.3.5 Heatmap de SHAP por Empresa
    def plot_heatmap_empresas(self, n_empresas=50):
        """
        Mapa de calor mostrando o perfil de risco de múltiplas empresas.
        Útil para comparar padrões entre grupos.
        """
        shap.plots.heatmap(self.sv[:n_empresas], show=False)
        plt.title(f'Heatmap SHAP — {n_empresas} Empresas\n'
                  f'(vermelho = aumenta risco | azul = reduz risco)')
        plt.tight_layout()
        plt.savefig('shap_heatmap.png', dpi=150, bbox_inches='tight')
        plt.show()
    
    # --- 4.3.6 Tabela de Importância (para Relatórios)
    def tabela_importancia(self):
        """Retorna DataFrame com importância média e direção de cada feature."""
        mean_abs_shap = np.abs(self.sv.values).mean(axis=0)
        mean_shap     = self.sv.values.mean(axis=0)
        
        importancia_df = pd.DataFrame({
            'feature':          self.feature_names,
            'importancia_media':mean_abs_shap,
            'direcao_media':    mean_shap,
            'direcao':          np.where(mean_shap > 0, '↑ Aumenta Risco', '↓ Reduz Risco')
        }).sort_values('importancia_media', ascending=False).reset_index(drop=True)
        
        importancia_df['rank'] = range(1, len(importancia_df) + 1)
        return importancia_df
```

---

## 5. PIPELINE COMPLETO — Integração

```python
def pipeline_completo_insolvencia(df, feature_cols, target_col, date_col):
    """
    Executa o pipeline completo de modelagem preditiva de insolvência.
    """
    
    print("=" * 60)
    print("PIPELINE PREDITIVO DE INSOLVÊNCIA")
    print("=" * 60)
    
    # 1. Feature Engineering (já executado externamente)
    print("\n[1/4] Feature Engineering concluído.")
    print(f"      {len(feature_cols)} features | {df[target_col].sum()} eventos de insolvência")
    
    from imblearn.pipeline import Pipeline
    # 2. Definição dos modelos candidatos
    modelos = {
        'Regressão Logística': Pipeline([
            ('scaler', RobustScaler()),
            ('model', LogisticRegression(C=0.01, class_weight='balanced',
                                          max_iter=1000, random_state=42))
        ]),
        'Random Forest': Pipeline([
            ('model', RandomForestClassifier(n_estimators=500, max_depth=8,
                                              class_weight='balanced_subsample',
                                              n_jobs=-1, random_state=42))
        ]),
        'XGBoost': Pipeline([
            ('model', xgb.XGBClassifier(
                n_estimators=300, learning_rate=0.05, max_depth=4,
                scale_pos_weight=(df[target_col]==0).sum()/(df[target_col]==1).sum(),
                random_state=42, n_jobs=-1, eval_metric='aucpr'
            ))
        ]),
        'LightGBM': Pipeline([
            ('model', lgb.LGBMClassifier(
                n_estimators=300, learning_rate=0.05, num_leaves=31,
                class_weight='balanced', random_state=42, n_jobs=-1, verbose=-1
            ))
        ])
    }
    
    # 3. Walk-Forward Validation para todos os modelos
    print("\n[2/4] Executando Walk-Forward Validation...")
    resultados_comparativos = {}
    
    for nome, pipeline in modelos.items():
        print(f"\n  → {nome}")
        resultados = walk_forward_validation(
            pipeline, df, feature_cols, target_col, date_col,
            n_folds=5, gap_trimestres=4  # Gap DEVE ser >= HORIZONTE preditivo (4) para evitar leakage
        )
        resultados_comparativos[nome] = resultados
    
    # 4. Seleção do melhor modelo
    print("\n[3/4] Seleção do Modelo Champion...")
    comparison = pd.DataFrame({
        nome: res[['recall','auc_roc','auc_pr']].mean()
        for nome, res in resultados_comparativos.items()
    }).T
    
    # Critério: Recall ≥ 0.75 primeiro, depois maior AUC-ROC
    modelos_validos = comparison[comparison['recall'] >= 0.75]
    if len(modelos_validos) == 0:
        print("  ⚠ Nenhum modelo atingiu Recall ≥ 75%. Selecionando maior Recall.")
        champion_nome = comparison['recall'].idxmax()
    else:
        champion_nome = modelos_validos['auc_roc'].idxmax()
    
    print(f"  ✓ Champion: {champion_nome}")
    print(comparison.round(3))
    
    # 5. Retreino final e SHAP
    print("\n[4/4] Retreino final e análise SHAP...")
    champion_pipeline = modelos[champion_nome]
    champion_pipeline.fit(df[feature_cols], df[target_col])
    
    modelo_final = champion_pipeline.named_steps['model']
    explainer = criar_explainer(
        modelo_final, df[feature_cols],
        tipo_modelo='tree' if champion_nome != 'Regressão Logística' else 'linear'
    )
    
    shap_vals, shap_df = computar_shap_values(explainer, df[feature_cols], feature_cols)
    
    analyzer = ShapAnalyzer(
        shap_vals, df[feature_cols], feature_cols,
        df[target_col], champion_pipeline.predict_proba(df[feature_cols])[:, 1]
    )
    
    return {
        'champion_pipeline':  champion_pipeline,
        'resultados_wfv':     resultados_comparativos,
        'comparison':         comparison,
        'shap_analyzer':      analyzer,
        'importancia_features': analyzer.tabela_importancia()
    }
```

---

## 6. DEPENDÊNCIAS E AMBIENTE

```bash
# requirements.txt

# Core
pandas>=2.0.0
numpy>=1.24.0
scikit-learn>=1.3.0

# Gradient Boosting
xgboost>=2.0.0
lightgbm>=4.0.0

# Desbalanceamento
imbalanced-learn>=0.11.0

# XAI
shap>=0.44.0

# Visualização
matplotlib>=3.7.0
seaborn>=0.12.0

# Instalação
# pip install pandas numpy scikit-learn xgboost lightgbm imbalanced-learn shap matplotlib seaborn
```

---

## 7. CHECKLIST DE QUALIDADE

### Feature Engineering
- [ ] Target construído com horizonte temporal correto e sem leakage
- [ ] Features de tendência computadas por grupo (empresa_id)
- [ ] Winsorização aplicada antes do cálculo de features derivadas
- [ ] SMOTE aplicado **somente no treino** de cada fold

### Modelagem
- [ ] Baseline Logístico registrado como benchmark
- [ ] Hiperparâmetros otimizados com scoring='recall'
- [ ] scale_pos_weight ou class_weight configurado em todos os modelos
- [ ] Early stopping configurado para evitar overfitting (Boosting)

### Validação
- [ ] Walk-Forward com gap temporal ≥ horizonte do target
- [ ] Threshold otimizado por fold (não fixado em 0.5)
- [ ] AUC-PR monitorada (mais informativa que AUC-ROC com desbalanceamento)
- [ ] Recall ≥ 75% verificado em todos os folds, não só na média

### XAI
- [ ] TreeExplainer usado para modelos de árvore (eficiência)
- [ ] Waterfall plot para os top-10 casos insolventes de maior probabilidade
- [ ] Dependence plots para as 5 features mais importantes
- [ ] Tabela de importância exportada para documentação

---

*Documento técnico — Modelagem Preditiva de Insolvência | ML Expert Guide*
