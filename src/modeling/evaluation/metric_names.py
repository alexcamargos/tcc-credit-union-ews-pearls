"""Nomes canônicos de métricas (limiar, CV) para validação e documentação."""

from __future__ import annotations

# Métricas aceitas em optimize_threshold / OrchestrationConfig.threshold_metric
THRESHOLD_METRIC_CHOICES: frozenset[str] = frozenset(
    {
        "f1",
        "fbeta",
        "recall",
        "mcc",
        "gmean",
        "balanced_accuracy",
        "cost",
    }
)

# Métricas aceitas em optimize_hyperparameters (fast_mode) / OrchestrationConfig.cv_scoring
CV_SCORING_CHOICES: frozenset[str] = frozenset(
    {
        "f1",
        "f2",
        "fbeta",
        "pr_auc",
        "mcc",
        "gmean",
        "balanced_accuracy",
        "roc_auc",
    }
)

RESULT_SCHEMA_VERSION = "2"
