import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve, roc_auc_score, precision_recall_curve, auc
import numpy as np

# File paths
lr_path = 'notebook/03_modeling/03.3_pipeline/outputs/logistic_regression/reproducibility/cost/predictions/test_predictions.parquet'
xgb_path = 'notebook/03_modeling/03.3_pipeline/outputs/xgboost/reproducibility/cost/predictions/test_predictions.parquet'

# Load data
df_lr = pd.read_parquet(lr_path)
df_xgb = pd.read_parquet(xgb_path)

# True labels
y_true_lr = df_lr['__target__'].astype(int)
y_prob_lr = df_lr['__y_prob__']

y_true_xgb = df_xgb['__target__'].astype(int)
y_prob_xgb = df_xgb['__y_prob__']

# Baseline PR
baseline = y_true_xgb.mean()

# Calculate ROC
fpr_lr, tpr_lr, _ = roc_curve(y_true_lr, y_prob_lr)
roc_auc_lr = roc_auc_score(y_true_lr, y_prob_lr)

fpr_xgb, tpr_xgb, _ = roc_curve(y_true_xgb, y_prob_xgb)
roc_auc_xgb = roc_auc_score(y_true_xgb, y_prob_xgb)

# Calculate PR
precision_lr, recall_lr, _ = precision_recall_curve(y_true_lr, y_prob_lr)
pr_auc_lr = auc(recall_lr, precision_lr)

precision_xgb, recall_xgb, _ = precision_recall_curve(y_true_xgb, y_prob_xgb)
pr_auc_xgb = auc(recall_xgb, precision_xgb)

# Criação da figura e subplots
fig, axes = plt.subplots(1, 2, figsize=(16, 6))

# --- Subplot 1: Curva ROC ---
ax1 = axes[0]
ax1.plot(fpr_lr, tpr_lr, color='#d95f02', lw=2.5, label=f'Regressão Logística (AUC = {roc_auc_lr:.4f})')
ax1.fill_between(fpr_lr, tpr_lr, alpha=0.1, color='#d95f02')

ax1.plot(fpr_xgb, tpr_xgb, color='#1b9e77', lw=2.5, label=f'XGBoost (AUC = {roc_auc_xgb:.4f})')
ax1.fill_between(fpr_xgb, tpr_xgb, alpha=0.1, color='#1b9e77')

ax1.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--', label='Aleatório (AUC = 0.5000)')

ax1.set_xlim([0.0, 1.0])
ax1.set_ylim([0.0, 1.05])
ax1.set_xlabel('Taxa de Falsos Positivos (FPR)', fontsize=12)
ax1.set_ylabel('Taxa de Verdadeiros Positivos (TPR / Recall)', fontsize=12)
ax1.set_title('Curva ROC (Receiver Operating Characteristic)\n(Capacidade Global de Ordenação)', fontsize=14)
ax1.legend(loc="lower right")
ax1.grid(True, linestyle='--', alpha=0.3)

# --- PR Curve ---
ax2 = axes[1]
ax2.plot(recall_lr, precision_lr, color='#d95f02', lw=2.5, label=f'Regressão Logística (AUC = {pr_auc_lr:.4f})')
ax2.fill_between(recall_lr, precision_lr, alpha=0.1, color='#d95f02')

ax2.plot(recall_xgb, precision_xgb, color='#1b9e77', lw=2.5, label=f'XGBoost (AUC = {pr_auc_xgb:.4f})')
ax2.fill_between(recall_xgb, precision_xgb, alpha=0.1, color='#1b9e77')

ax2.axhline(y=baseline, color='navy', lw=2, linestyle='--', label=f'Aleatório (linha de base = {baseline:.4f})')

ax2.set_xlim([0.0, 1.0])
ax2.set_ylim([0.0, 1.05])
ax2.set_xlabel('Revocação (Recall)', fontsize=12)
ax2.set_ylabel('Precisão (Precision)', fontsize=12)
ax2.set_title('Curva Precision-Recall\n(Foco na Classe de Insolvência)', fontsize=14)
ax2.legend(loc="upper right")
ax2.grid(True, linestyle='--', alpha=0.3)

plt.tight_layout()
plt.savefig('scripts/scratch/roc_pr_comparison_lr_xgb.png', bbox_inches='tight', dpi=300)
print('Saved plot to scripts/scratch/roc_pr_comparison_lr_xgb.png')
