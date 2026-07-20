from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import (
    average_precision_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    fbeta_score,
    matthews_corrcoef,
    precision_score,
    recall_score,
    roc_auc_score,
)

from src.modeling.config import INSOLVENCY_IDENTIFICATION_QUARTERS


def calibrated_threshold_label(
    threshold: float,
    optimization_metric: str | None = None,
    *,
    decimals: int = 4,
) -> str:
    """Texto consistente para um limiar vindo de :func:`optimize_threshold`.

    Se ``optimization_metric`` for informado, indica qual métrica foi maximizada na
    calibração; caso contrário, usa rótulo neutro (sem implicar \"ótimo\" absoluto).
    """
    if optimization_metric:
        return (
            f"Limiar calibrado (max. {optimization_metric.upper()}) = "
            f"{threshold:.{decimals}f}"
        )
    return f"Limiar de classificação = {threshold:.{decimals}f}"


def _threshold_candidates(y_probs: Any) -> np.ndarray:
    """Limiar(es) candidatos suficientes para cobrir todas as classificações possíveis.

    Como :func:`evaluate_model` usa a regra ``y_pred = (y_probs >= threshold)``, basta
    testar cada probabilidade distinta observada e um limiar estritamente acima do
    maior valor, que representa a solução ``all-negative``.
    """
    probs = np.asarray(y_probs, dtype=float)
    finite = probs[np.isfinite(probs)]
    if finite.size == 0:
        return np.array([0.5], dtype=float)

    uniq = np.unique(finite)
    all_negative = np.nextafter(float(uniq[-1]), float("inf"))
    return np.concatenate(([all_negative], uniq))


def _threshold_confusion_table(y_true: Any, y_probs: Any) -> dict[str, np.ndarray]:
    """Tabela vetorizada de métricas por threshold candidato.

    Retorna arrays alinhados por ``thresholds`` contendo TP/FP/FN/TN e métricas
    derivadas calculadas diretamente da matriz de confusão em cada limiar.
    """
    y_true_arr = np.asarray(y_true).astype(int)
    y_probs_arr = np.asarray(y_probs, dtype=float)
    thresholds = _threshold_candidates(y_probs_arr)

    tp_list: list[float] = []
    fp_list: list[float] = []
    fn_list: list[float] = []
    tn_list: list[float] = []

    for threshold in thresholds:
        y_pred = (y_probs_arr >= threshold).astype(int)
        cm = confusion_matrix(y_true_arr, y_pred, labels=[0, 1])
        if cm.size != 4:
            tn = fp = fn = tp = 0.0
        else:
            tn, fp, fn, tp = (float(x) for x in cm.ravel())
        tp_list.append(tp)
        fp_list.append(fp)
        fn_list.append(fn)
        tn_list.append(tn)

    tp = np.asarray(tp_list, dtype=float)
    fp = np.asarray(fp_list, dtype=float)
    fn = np.asarray(fn_list, dtype=float)
    tn = np.asarray(tn_list, dtype=float)

    with np.errstate(divide="ignore", invalid="ignore"):
        precision = np.where(tp + fp > 0, tp / (tp + fp), 0.0)
        recall = np.where(tp + fn > 0, tp / (tp + fn), 0.0)
        specificity = np.where(tn + fp > 0, tn / (tn + fp), 0.0)

    return {
        "thresholds": thresholds,
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "precision": precision,
        "recall": recall,
        "specificity": specificity,
    }


def optimize_threshold(y_true, y_probs, metric="f1", beta=2, cost_ratio=10):
    """Escolhe o melhor limiar de probabilidade para maximizar uma métrica.

    **Importante:** use sempre um conjunto de **validação** ou calibração (nunca o
    holdout de teste) para obter ``best_threshold``; aplicar esse limiar depois
    em ``y_test`` evita otimização indevida no conjunto de avaliação final.

    Args:
        y_true: Rótulos verdadeiros (preferencialmente do conjunto de validação).
        y_probs: Probabilidades da classe positiva (mesmo conjunto que y_true).
        metric: Métrica a otimizar
            ('f1', 'recall', 'gmean', 'balanced_accuracy', 'fbeta', 'mcc', 'cost').
        beta: Parâmetro F-beta (beta=2 pesa mais o recall).
        cost_ratio: Peso de FN vs FP quando metric=='cost'.

    Returns:
        Tupla (melhor_threshold, score_alcançado_naquele_conjunto).
    """
    curves = compute_threshold_metric_curves(
        y_true,
        y_probs,
        beta=beta,
        cost_ratio=cost_ratio,
    )
    thresholds = curves["thresholds"]
    metric = metric.lower().strip()

    if metric == "cost":
        best_idx = int(np.argmin(curves["cost"]))
        return float(thresholds[best_idx]), float(curves["cost"][best_idx])

    if metric not in {
        "f1",
        "fbeta",
        "recall",
        "gmean",
        "balanced_accuracy",
        "mcc",
    }:
        raise ValueError(
            "metric deve ser um de: f1, recall, gmean, balanced_accuracy, "
            "fbeta, mcc ou cost."
        )

    scores = np.asarray(curves[metric], dtype=float)
    best_idx = int(np.argmax(scores))
    return float(thresholds[best_idx]), float(scores[best_idx])


def compute_threshold_metric_curves(
    y_true,
    y_probs,
    *,
    beta: float = 2.0,
    cost_ratio: float = 10.0,
) -> dict[str, Any]:
    """Métricas em função do limiar usando matriz de confusão direta em cada ponto.

    Os thresholds candidatos cobrem todas as classificações distintas possíveis sob a
    regra ``y_pred = (y_probs >= threshold)``. Isso evita reconstruir FP/TN a partir
    da curva precision-recall e mantém total coerência entre a calibração do corte e
    a avaliação explícita dos rótulos gerados por cada limiar.

    Returns:
        Dicionário com ``thresholds`` (1D) e arrays da mesma forma para:
        ``precision``, ``recall``, ``f1``, ``fbeta``, ``mcc``, ``gmean``,
        ``balanced_accuracy``, ``cost``.
    """
    table = _threshold_confusion_table(y_true, y_probs)
    thresholds = table["thresholds"]
    precisions = table["precision"]
    recalls = table["recall"]
    tp = table["tp"]
    fp = table["fp"]
    fn = table["fn"]
    tn = table["tn"]
    specificity = table["specificity"]

    b2 = beta**2
    with np.errstate(divide="ignore", invalid="ignore"):
        f1 = np.nan_to_num(
            (2 * precisions * recalls) / (precisions + recalls),
            nan=0.0,
            posinf=0.0,
            neginf=0.0,
        )
        fbeta = np.nan_to_num(
            (1 + b2) * (precisions * recalls) / (b2 * precisions + recalls),
            nan=0.0,
            posinf=0.0,
            neginf=0.0,
        )

    tpr = recalls
    gmean = np.sqrt(np.maximum(tpr * specificity, 0.0))
    balanced_accuracy = (tpr + specificity) / 2.0

    num = (tp * tn) - (fp * fn)
    den = np.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    with np.errstate(divide="ignore", invalid="ignore"):
        mcc = np.where(den > 0, num / den, 0.0)

    costs = (cost_ratio * fn) + fp

    return {
        "thresholds": thresholds,
        "precision": precisions,
        "recall": recalls,
        "f1": f1,
        "fbeta": fbeta,
        "mcc": mcc,
        "gmean": gmean,
        "balanced_accuracy": balanced_accuracy,
        "cost": costs,
    }


def temporal_train_val_split_for_threshold(
    X_train: pd.DataFrame,
    y_train: pd.Series | np.ndarray,
    date_col: str,
    *,
    n_val_quarters: int = 2,
    gap_quarters: int = INSOLVENCY_IDENTIFICATION_QUARTERS,
) -> tuple[pd.DataFrame, pd.Series, pd.DataFrame, pd.Series]:
    """Separa o treino em ajuste e validação temporal com purge entre os blocos.

    O threshold deve ser calibrado em ``(X_val, y_val)``; o modelo pode depois ser
    reajustado em ``X_train`` completo antes de avaliar no teste.

    Args:
        X_train: Features do período de treino (deve conter ``date_col``).
        y_train: Alvo alinhado às linhas de ``X_train``.
        date_col: Coluna de data (ex.: ``data_base``).
        n_val_quarters: Quantidade de trimestres finais reservados à validação.
        gap_quarters: Quantidade de trimestres purgados entre ajuste e validação.

    Returns:
        (X_fit, y_fit, X_val, y_val)
    """
    if date_col not in X_train.columns:
        raise ValueError(f"Coluna '{date_col}' ausente em X_train.")

    dates = pd.to_datetime(X_train[date_col]).dt.to_period("Q")
    unique_q = sorted(dates.unique())
    min_required = n_val_quarters + gap_quarters + 1
    if len(unique_q) < min_required:
        raise ValueError(
            f"Treino tem apenas {len(unique_q)} trimestre(s) distintos; "
            f"é necessário ao menos {min_required} para usar n_val_quarters="
            f"{n_val_quarters} com gap_quarters={gap_quarters}."
        )

    val_q = set(unique_q[-n_val_quarters:])
    gap_start_idx = len(unique_q) - (n_val_quarters + gap_quarters)
    gap_end_idx = len(unique_q) - n_val_quarters
    gap_q = set(unique_q[gap_start_idx:gap_end_idx])

    mask_val = dates.isin(val_q)
    mask_gap = dates.isin(gap_q)

    X_fit = X_train.loc[~mask_val & ~mask_gap].copy()
    X_val = X_train.loc[mask_val].copy()

    y_ser = (
        y_train
        if isinstance(y_train, pd.Series)
        else pd.Series(np.asarray(y_train), index=X_train.index)
    )
    y_fit = y_ser.loc[X_fit.index]
    y_val = y_ser.loc[X_val.index]

    return X_fit, y_fit, X_val, y_val


def evaluate_test_with_calibrated_threshold(
    y_val: Any,
    y_probs_val: Any,
    y_test: Any,
    y_probs_test: Any,
    metric: str = "mcc",
    *,
    beta: float = 2.0,
    cost_ratio: float = 10.0,
) -> dict[str, Any]:
    """Calibra o threshold em validação e reporta métricas no teste com esse limiar fixo.

    Evita ajustar o corte no próprio conjunto de teste.
    """
    threshold, val_score = optimize_threshold(
        y_val, y_probs_val, metric=metric, beta=beta, cost_ratio=cost_ratio
    )
    test_metrics = evaluate_model(
        y_test,
        y_probs_test,
        threshold=threshold,
        optimization_metric=metric,
        threshold_beta=beta,
        cost_ratio=cost_ratio,
    )
    return {
        "threshold": threshold,
        "validation_score_at_calibration": val_score,
        "test_metrics": test_metrics,
    }


def optimization_metric_value_on_labels(
    y_true,
    y_pred,
    metric: str,
    *,
    beta: float = 2.0,
    cost_ratio: float = 10.0,
) -> float:
    """Valor da métrica usada na calibração do limiar, aplicada a rótulos discretizados."""
    y_true = np.asarray(y_true).astype(int)
    y_pred = np.asarray(y_pred).astype(int)
    metric = metric.lower().strip()
    if metric == "f1":
        return float(f1_score(y_true, y_pred, zero_division=0))
    if metric == "fbeta":
        return float(fbeta_score(y_true, y_pred, beta=beta, zero_division=0))
    if metric == "recall":
        return float(recall_score(y_true, y_pred, zero_division=0))
    if metric == "mcc":
        return float(matthews_corrcoef(y_true, y_pred))
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    if cm.size != 4:
        tn = fp = fn = tp = 0
    else:
        tn, fp, fn, tp = cm.ravel()
    if metric == "gmean":
        tpr = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        tnr = tn / (tn + fp) if (tn + fp) > 0 else 0.0
        return float(np.sqrt(max(tpr * tnr, 0.0)))
    if metric == "balanced_accuracy":
        tpr = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        tnr = tn / (tn + fp) if (tn + fp) > 0 else 0.0
        return float((tpr + tnr) / 2.0)
    if metric == "cost":
        return float(cost_ratio * fn + fp)
    raise ValueError(
        "metric must be one of: f1, fbeta, recall, mcc, gmean, balanced_accuracy, cost"
    )


def evaluate_model(
    y_true,
    y_probs,
    threshold=0.5,
    *,
    optimization_metric: str | None = None,
    threshold_beta: float = 2.0,
    cost_ratio: float = 10.0,
) -> dict[str, Any]:
    """Métricas no conjunto de avaliação para um limiar fixo (ex.: calibrado em validação).

    Inclui ROC-AUC, PR-AUC (average_precision), F1, F-beta, precisão, recall, MCC,
    acurácia balanceada, G-mean e custo (FN/FP). Se ``optimization_metric`` for
    informado, acrescenta o valor dessa métrica nos rótulos já discretizados
    (``optimization_metric_on_test``), alinhado a :func:`optimize_threshold`.
    """
    y_true = np.asarray(y_true)
    y_probs = np.asarray(y_probs)
    y_pred = (y_probs >= threshold).astype(int)

    def _safe_roc_auc() -> float:
        try:
            return float(roc_auc_score(y_true, y_probs))
        except ValueError:
            return float("nan")

    def _safe_ap() -> float:
        try:
            return float(average_precision_score(y_true, y_probs))
        except ValueError:
            return float("nan")

    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    if cm.size != 4:
        tn = fp = fn = tp = 0
    else:
        tn, fp, fn, tp = cm.ravel()
    tpr = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    tnr = tn / (tn + fp) if (tn + fp) > 0 else 0.0
    gmean = float(np.sqrt(max(tpr * tnr, 0.0)))

    out: dict[str, Any] = {
        "roc_auc": _safe_roc_auc(),
        "average_precision": _safe_ap(),
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
        "fbeta": float(
            fbeta_score(y_true, y_pred, beta=threshold_beta, zero_division=0)
        ),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "mcc": float(matthews_corrcoef(y_true, y_pred)),
        "balanced_accuracy": float(balanced_accuracy_score(y_true, y_pred)),
        "gmean": gmean,
        "cost": float(cost_ratio * fn + fp),
        "threshold": float(threshold),
    }
    if optimization_metric:
        out["optimization_metric_name"] = optimization_metric.lower().strip()
        out["optimization_metric_on_test"] = optimization_metric_value_on_labels(
            y_true,
            y_pred,
            optimization_metric,
            beta=threshold_beta,
            cost_ratio=cost_ratio,
        )
    return out


def generate_classification_report(
    y_true,
    y_probs,
    threshold=0.5,
    target_names=None,
    *,
    optimization_metric: str | None = None,
):
    """Gera e imprime relatório de classificação com AUC e limiar.

    Args:
        y_true: Rótulos verdadeiros.
        y_probs: Probabilidades previstas para a classe positiva.
        threshold: Limiar de classificação.
        target_names: Nomes exibidos para as classes.
        optimization_metric: Métrica maximizada em ``optimize_threshold`` (rótulo do limiar).
    """
    if target_names is None:
        target_names = ["Saudável", "Insolvente"]

    y_pred = (y_probs >= threshold).astype(int)
    auc_score = roc_auc_score(y_true, y_probs)

    report = classification_report(y_true, y_pred, target_names=target_names)

    print("Relatório de Classificação (threshold fixo, ex.: calibrado em validação):")
    print("-" * 50)
    print(report)
    print("-" * 50)
    print(f"AUC-ROC: {auc_score:.4f}")
    print(calibrated_threshold_label(threshold, optimization_metric, decimals=4))
