"""Visualizações de apoio para avaliação de modelos."""

import matplotlib.pyplot as plt

# Definindo consistência visual e acessibilidade (cores colorblind-friendly) para artigos
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.size": 12,
    "axes.titlesize": 14,
    "axes.labelsize": 12,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
    "figure.titlesize": 16,
    "axes.grid": True,
    "grid.alpha": 0.5,
    "grid.linestyle": "--",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.prop_cycle": plt.cycler("color", ["#0072B2", "#D55E00", "#009E73", "#E69F00", "#56B4E9", "#F0E442", "#CC79A7", "#000000"])
})

import pandas as pd
import numpy as np
import math
from sklearn.metrics import (
    roc_curve,
    precision_recall_curve,
    auc,
    ConfusionMatrixDisplay,
)
from sklearn.calibration import CalibrationDisplay
from sklearn.tree import plot_tree
from typing import Optional

from src.modeling.evaluation.metrics import (
    calibrated_threshold_label,
    compute_threshold_metric_curves,
    optimize_threshold,
)

# SHAP é opcional para permitir uso dos gráficos básicos sem essa dependência.
try:
    import shap

    HAS_SHAP = True
except ImportError:
    HAS_SHAP = False


def _get_base_estimator(model):
    """Extrai o estimador interno de wrappers ou pipelines.

    Args:
        model: Modelo treinado, wrapper ou pipeline.

    Returns:
        Estimador interno com atributos como `coef_` ou `feature_importances_`.
    """
    # Pipelines do projeto mantêm o estimador final no passo "model".
    if hasattr(model, "named_steps") and "model" in model.named_steps:
        model = model.named_steps["model"]

    # Wrappers locais expõem o estimador scikit-learn pelo atributo `.model`.
    if (
        hasattr(model, "model")
        and not hasattr(model, "coef_")
        and not hasattr(model, "feature_importances_")
    ):
        model = model.model

    return model


def plot_roc_curve(y_true, y_probs, title: str = "ROC Curve", ax=None):
    """Plota a curva ROC.

    Args:
        y_true: Rótulos verdadeiros.
        y_probs: Probabilidades previstas para a classe positiva.
        title: Título do gráfico.
        ax: Eixo Matplotlib no qual o gráfico será desenhado.
    """
    fpr, tpr, _ = roc_curve(y_true, y_probs)
    roc_auc = auc(fpr, tpr)

    if ax is None:
        fig, ax = plt.subplots(figsize=(8, 6))

    ax.plot(
        fpr, tpr, color="#D55E00", lw=2.5, label=f"Curva ROC (área = {roc_auc:.2f})"
    )
    ax.plot([0, 1], [0, 1], color="#0072B2", lw=2.5, linestyle="--")
    ax.set_xlim([0.0, 1.0])
    ax.set_ylim([0.0, 1.05])
    ax.set_xlabel("Taxa de falsos positivos")
    ax.set_ylabel("Taxa de verdadeiros positivos")
    ax.set_title(title)
    ax.legend(loc="lower right")

    if ax is None:
        plt.show()


def plot_pr_curve(y_true, y_probs, title: str = "Precision-Recall Curve", ax=None):
    """Plota a curva Precision-Recall.

    Args:
        y_true: Rótulos verdadeiros.
        y_probs: Probabilidades previstas para a classe positiva.
        title: Título do gráfico.
        ax: Eixo Matplotlib no qual o gráfico será desenhado.
    """
    precision, recall, _ = precision_recall_curve(y_true, y_probs)
    pr_auc = auc(recall, precision)

    if ax is None:
        fig, ax = plt.subplots(figsize=(8, 6))

    ax.plot(
        recall, precision, color="#0072B2", lw=2.5, label=f"Curva PR (área = {pr_auc:.2f})"
    )
    ax.set_xlim([0.0, 1.0])
    ax.set_ylim([0.0, 1.05])
    ax.set_xlabel("Recall")
    ax.set_ylabel("Precisão")
    ax.set_title(title)
    ax.legend(loc="lower left")

    if ax is None:
        plt.show()


def explain_model_shap(
    model,
    X_train: pd.DataFrame,
    X_test: Optional[pd.DataFrame] = None,
    plot_type: str = "summary",
    max_display: Optional[int] = None,
):
    """Gera explicações SHAP para modelos baseados em árvores.

    Args:
        model: Modelo treinado.
        X_train: Dados de treino.
        X_test: Dados de teste para explicações locais.
        plot_type: Tipo de gráfico SHAP (`summary`, `waterfall` ou `beeswarm`).
        max_display: Número máximo de atributos/contribuições exibidos no gráfico.
    """
    if not HAS_SHAP:
        raise ImportError("SHAP não está instalado. Instale com `uv pip install shap`.")

    # TreeExplainer é a escolha direta para XGBoost e Random Forest.
    try:
        explainer = shap.TreeExplainer(model)
        data_to_explain = X_test if X_test is not None else X_train
        shap_values = explainer(data_to_explain)

        display_kwargs = {"max_display": max_display} if max_display is not None else {}

        if plot_type == "summary":
            shap.summary_plot(shap_values, data_to_explain, **display_kwargs)
        elif plot_type == "beeswarm":
            shap.plots.beeswarm(shap_values, **display_kwargs)
        elif plot_type == "waterfall":
            # O waterfall exige a explicação de uma única observação.
            shap.plots.waterfall(shap_values[0], **display_kwargs)

    except Exception as e:
        print(f"Não foi possível gerar gráficos SHAP com TreeExplainer: {e}")


def plot_comparative_confusion_matrix(
    y_true,
    y_probs,
    optimal_threshold: float,
    target_names: Optional[list] = None,
    *,
    optimization_metric: Optional[str] = None,
):
    """Plota matrizes de confusão para limiar padrão e limiar calibrado.

    Args:
        y_true: Rótulos verdadeiros.
        y_probs: Probabilidades previstas para a classe positiva.
        optimal_threshold: Limiar calibrado comparado ao corte padrão de 0,5.
        target_names: Rótulos exibidos para as classes.
        optimization_metric: Métrica maximizada na calibração do limiar (só rótulos).
    """
    if target_names is None:
        target_names = ["Saudável", "Insolvente"]

    # As duas matrizes usam as mesmas probabilidades, mudando apenas o limiar.
    y_pred_default = (y_probs >= 0.5).astype(int)
    y_pred_optim = (y_probs >= optimal_threshold).astype(int)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

    # GRÁFICO 1: limiar padrão (0,5)
    ConfusionMatrixDisplay.from_predictions(
        y_true,
        y_pred_default,
        display_labels=target_names,
        cmap="Blues",
        values_format="d",
        ax=ax1,
    )
    ax1.set_title("Limiar padrão (0,5)", fontsize=14)
    ax1.grid(False)

    # GRÁFICO 2: limiar calibrado
    ConfusionMatrixDisplay.from_predictions(
        y_true,
        y_pred_optim,
        display_labels=target_names,
        cmap="Oranges",
        values_format="d",
        ax=ax2,
    )
    ax2.set_title(
        calibrated_threshold_label(optimal_threshold, optimization_metric, decimals=4),
        fontsize=14,
    )
    ax2.grid(False)

    fig.suptitle(
        "Comparação de Matrizes de Confusão", fontsize=16, fontweight="bold", y=1.02
    )

    plt.tight_layout()
    plt.show()


# Chaves de :func:`compute_threshold_metric_curves` alinhadas a :func:`optimize_threshold`.
_CURVE_KEYS_PRIMARY = (
    ("precision", "Precisão", "#4A76D6", "--"),
    ("recall", "Revocação", "#63C863", "-"),
    ("f1", "F1-Score", "#DD5A5A", "-"),
    ("mcc", "MCC (Matthews)", "#9B59B6", "-"),
    ("gmean", "G-mean", "#E67E22", "--"),
    ("balanced_accuracy", "Acurácia balanceada", "#1ABC9C", ":"),
    ("fbeta", None, "#34495E", "-."),  # label com β dinâmico
)

_OPT_TO_CURVE_KEY = {
    "f1": "f1",
    "fbeta": "fbeta",
    "recall": "recall",
    "mcc": "mcc",
    "gmean": "gmean",
    "balanced_accuracy": "balanced_accuracy",
    "cost": "cost",
}


def plot_threshold_metrics(
    y_true,
    y_probs,
    optimal_threshold: Optional[float] = None,
    *,
    optimization_metric: Optional[str] = None,
    curves_to_plot: Optional[list[str]] = None,
    beta: float = 2.0,
    cost_ratio: float = 10.0,
    plot_cost_on_secondary_axis: bool = False,
    show_reference_max_f1: bool = False,
    title: str = "Evolução das Métricas pelo Corte de Probabilidade",
):
    """Métricas de :func:`optimize_threshold` em função do limiar.

    Por padrão, plota apenas ``precision``, ``recall`` e ``f1`` para manter o visual limpo
    (similar ao gráfico clássico de evolução do corte). Use ``curves_to_plot`` para incluir
    outras curvas calculáveis.
    """
    curves = compute_threshold_metric_curves(
        y_true, y_probs, beta=beta, cost_ratio=cost_ratio
    )
    thresholds = curves["thresholds"]
    om_l = (optimization_metric or "").lower()

    default_curves = ["precision", "recall", "f1"]
    requested_curves = default_curves if curves_to_plot is None else curves_to_plot
    requested_curves = [c.lower() for c in requested_curves]
    valid_curve_keys = {k for k, *_ in _CURVE_KEYS_PRIMARY} | {"cost"}
    filtered_curves = [c for c in requested_curves if c in valid_curve_keys]
    if not filtered_curves:
        filtered_curves = default_curves

    show_cost_curve = "cost" in filtered_curves
    show_cost_axis = show_cost_curve and (plot_cost_on_secondary_axis or om_l == "cost")

    fig, ax = plt.subplots(figsize=(11, 6.5))
    ax_cost = None

    for key, label, color, ls in _CURVE_KEYS_PRIMARY:
        if key not in filtered_curves:
            continue
        if key == "fbeta":
            label = f"F-beta (β={beta:g})"
        ax.plot(
            thresholds,
            curves[key],
            label=label,
            color=color,
            linestyle=ls,
            linewidth=2.2,
        )

    if show_cost_axis and len(thresholds):
        ax_cost = ax.twinx()
        ax_cost.plot(
            thresholds,
            curves["cost"],
            color="#7F7F7F",
            linestyle="-",
            linewidth=2.0,
            alpha=0.85,
            label="Custo (ratio·FN + FP)",
        )
        ax_cost.set_ylabel("Custo", fontsize=11, color="#7F7F7F")
        ax_cost.tick_params(axis="y", labelcolor="#7F7F7F")
    elif show_cost_curve:
        ax.plot(
            thresholds,
            curves["cost"],
            color="#7F7F7F",
            linestyle="-",
            linewidth=2.0,
            alpha=0.85,
            label="Custo (ratio·FN + FP)",
        )

    if optimal_threshold is not None:
        line_label = calibrated_threshold_label(
            optimal_threshold, optimization_metric, decimals=2
        )
        ax.axvline(
            x=optimal_threshold,
            color="black",
            linestyle=":",
            linewidth=2.0,
            label=line_label,
        )

        idx = int(np.abs(thresholds - optimal_threshold).argmin())
        om = (optimization_metric or "f1").lower()
        curve_key = _OPT_TO_CURVE_KEY.get(om, "f1")
        y_marker = float(curves[curve_key][idx])

        metric_label = {
            "f1": "F1",
            "fbeta": f"F-beta (β={beta:g})",
            "recall": "Revocação",
            "mcc": "MCC",
            "gmean": "G-mean",
            "balanced_accuracy": "Acurácia balanceada",
            "cost": "Custo",
        }.get(om, "F1")

        if curve_key == "cost" and ax_cost is not None:
            ax_cost.scatter(
                thresholds[idx],
                y_marker,
                s=95,
                c="red",
                edgecolors="black",
                linewidths=1.5,
                zorder=6,
                label=f"{metric_label} no limiar calibrado",
            )
        elif curve_key not in filtered_curves:
            fallback_key = "f1" if "f1" in filtered_curves else filtered_curves[0]
            fallback_value = float(curves[fallback_key][idx])
            ax.scatter(
                thresholds[idx],
                fallback_value,
                s=95,
                c="red",
                edgecolors="black",
                linewidths=1.5,
                zorder=6,
                label=f"{metric_label} no limiar calibrado (curva oculta)",
            )
        else:
            ax.scatter(
                thresholds[idx],
                y_marker,
                s=95,
                c="red",
                edgecolors="black",
                linewidths=1.5,
                zorder=6,
                label=f"{metric_label} no limiar calibrado",
            )

        if show_reference_max_f1 and om != "f1":
            f1_opt_t, _ = optimize_threshold(y_true, y_probs, metric="f1")
            ax.axvline(
                x=f1_opt_t,
                color="#888888",
                linestyle="--",
                linewidth=1.5,
                alpha=0.9,
                label=f"Referência: máx. F1 (t = {f1_opt_t:.2f})",
            )

    ax.set_title(title, fontsize=14, fontweight="bold")
    ax.set_xlabel("Limiar (probabilidade de corte)", fontsize=11)
    ax.set_ylabel("Métrica (escala principal)", fontsize=11)
    ax.grid(alpha=0.5, linestyle="--")
    ax.set_xlim(0.0, 1.0)

    handles, labels = ax.get_legend_handles_labels()
    if ax_cost is not None:
        cost_handles, cost_labels = ax_cost.get_legend_handles_labels()
        handles.extend(cost_handles)
        labels.extend(cost_labels)
    ax.legend(handles, labels, loc="best", fontsize=10)

    plt.tight_layout()
    plt.show()


def plot_calibration_curve(
    y_true, y_probs, name: str = "Modelo", n_bins: int = 10, ax=None
):
    """Plota a curva de calibração das probabilidades previstas.

    Args:
        y_true: Rótulos verdadeiros.
        y_probs: Probabilidades previstas para a classe positiva.
        name: Rótulo da curva do modelo.
        n_bins: Quantidade de faixas para discretizar as probabilidades.
        ax: Eixo Matplotlib no qual o gráfico será desenhado.
    """
    show_plot = False
    if ax is None:
        _fig, ax = plt.subplots(figsize=(10, 6))

        show_plot = True

    CalibrationDisplay.from_predictions(
        y_true,
        y_probs,
        n_bins=n_bins,
        name=name,
        ax=ax,
    )

    ax.set_title(f"Curva de Calibração — {name}", fontsize=14, fontweight="bold")
    ax.legend(loc="best", fontsize=10)

    if show_plot:
        plt.tight_layout()
        plt.show()


def plot_probability_distribution(
    y_true,
    y_probs,
    optimal_threshold: Optional[float] = None,
    bins="auto",
    ax=None,
    *,
    optimization_metric: Optional[str] = None,
):
    """Plota a distribuição das probabilidades previstas por classe.

    Args:
        y_true: Rótulos verdadeiros.
        y_probs: Probabilidades previstas para a classe positiva.
        optimal_threshold: Limiar calibrado destacado no histograma.
        bins: Quantidade de faixas do histograma, ou estratégia aceita pelo Matplotlib.
        ax: Eixo Matplotlib no qual o gráfico será desenhado.
        optimization_metric: Métrica maximizada na calibração do limiar (só legenda).
    """
    y_true = np.asarray(y_true)
    y_probs = np.asarray(y_probs)

    show_plot = False
    if ax is None:
        _fig, ax = plt.subplots(figsize=(10, 6))

        show_plot = True

    ax.hist(
        y_probs[y_true == 0],
        bins=bins,
        alpha=0.6,
        label="Saudável",
        color="#0072B2",
        edgecolor="white",
    )
    # Mantém a cor do notebook de linha de base para facilitar comparação visual.
    ax.hist(
        y_probs[y_true == 1],
        bins=bins,
        alpha=0.6,
        label="Insolvente",
        color="#D55E00",
        edgecolor="white",
    )

    if optimal_threshold is not None:
        ax.axvline(
            x=optimal_threshold,
            color="black",
            linestyle=":",
            lw=2.5,
            label=calibrated_threshold_label(
                optimal_threshold, optimization_metric, decimals=4
            ),
        )

    ax.set_xlabel("Probabilidade Predita (Classe Insolvente)", fontsize=11)
    ax.set_ylabel("Frequência", fontsize=11)
    ax.set_title(
        "Distribuição das Probabilidades por Classe", fontsize=14, fontweight="bold"
    )
    ax.legend(loc="best", fontsize=10)

    ax.grid(alpha=0.5, linestyle="--")

    if show_plot:
        plt.tight_layout()
        plt.show()


def plot_logistic_coefficients(
    model, feature_names, top_n: Optional[int] = None, ax=None
):
    """Plota coeficientes de regressão logística como importância de atributos.

    Args:
        model: Regressão logística treinada ou pipeline.
        feature_names: Nomes dos atributos.
        top_n: Se informado, plota apenas os atributos de maior impacto absoluto.
        ax: Eixo Matplotlib no qual o gráfico será desenhado.
    """
    estimator = _get_base_estimator(model)

    if hasattr(estimator, "coef_"):
        coefs = estimator.coef_[0]
    else:
        if hasattr(model, "named_steps") and "pca" in model.named_steps:
            raise ValueError(
                "Não é possível plotar atributos originais se o pipeline possui PCA."
            )
        raise ValueError(
            "O modelo não possui o atributo 'coef_'. Certifique-se de ser um modelo linear."
        )

    if len(feature_names) != len(coefs):
        if hasattr(model, "get_feature_names_out"):
            try:
                feature_names = model.get_feature_names_out()
            except (AttributeError, ValueError, RuntimeError):
                # Em pipelines, os nomes finais ficam antes do classificador.
                if hasattr(model, "steps") and len(model.steps) > 1:
                    try:
                        feature_names = model[:-1].get_feature_names_out()
                    except Exception:
                        pass

        if len(feature_names) != len(coefs):
            raise ValueError(
                f"Número de nomes de atributos ({len(feature_names)}) não coincide com "
                f"número de coeficientes ({len(coefs)}). "
                "O pipeline pode ter filtrado colunas. Tente passar feature_names=None ou "
                "verifique a configuração de PEARLS_FEATURES."
            )

    df_coefs = pd.DataFrame({"Feature": feature_names, "Coeficiente (Beta)": coefs})

    # A ordenação por magnitude destaca os coeficientes mais influentes.
    df_coefs["abs_coef"] = df_coefs["Coeficiente (Beta)"].abs()

    if top_n is not None:
        df_coefs = df_coefs.nlargest(top_n, "abs_coef")

    # `barh` coloca o último item no topo, por isso a ordenação é ascendente.
    df_coefs = df_coefs.sort_values(by="abs_coef", ascending=True)

    show_plot = False
    if ax is None:
        # Altura dinâmica para não comprimir o gráfico quando houver muitos atributos.
        height = max(8, len(df_coefs) * 0.25)
        fig, ax = plt.subplots(figsize=(12, height))
        show_plot = True

    # Vermelho para insolvência (+), Verde para saudável (-)
    cores = ["#D55E00" if c > 0 else "#0072B2" for c in df_coefs["Coeficiente (Beta)"]]

    ax.barh(df_coefs["Feature"], df_coefs["Coeficiente (Beta)"], color=cores)
    ax.axvline(x=0, color="black", linestyle="--")

    ax.set_title(
        "Importância das Variáveis (Coeficientes da Regressão Logística)",
        fontsize=15,
        fontweight="bold",
    )
    ax.set_xlabel("Impacto no Log-Odds de Insolvência", fontsize=12)

    ax.grid(alpha=0.5, linestyle="-")

    if show_plot:
        plt.tight_layout()
        plt.show()


def plot_performance_curves(y_true, y_probs):
    """Plota curvas ROC e Precision-Recall lado a lado.

    Args:
        y_true: Rótulos verdadeiros.
        y_probs: Probabilidades previstas para a classe positiva.
    """
    fpr, tpr, _ = roc_curve(y_true, y_probs)
    roc_auc = auc(fpr, tpr)

    precision, recall, _ = precision_recall_curve(y_true, y_probs)
    pr_auc = auc(recall, precision)

    # Linha de base da curva PR: proporção de insolventes no teste.
    taxa_positivos = np.mean(y_true)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    fig.suptitle(
        "Avaliação de Performance de Separação do Modelo",
        fontsize=16,
        fontweight="bold",
        y=1.05,
    )

    # GRÁFICO 1: Curva ROC
    ax1.plot(
        fpr, tpr, color="#D55E00", lw=2.5, label=f"Curva ROC (AUC = {roc_auc:.4f})"
    )
    ax1.plot(
        [0, 1],
        [0, 1],
        color="#0072B2",
        lw=2.5,
        linestyle="--",
        label="Aleatório (AUC = 0.5000)",
    )

    ax1.set_xlim([0.0, 1.0])
    ax1.set_ylim([0.0, 1.05])
    ax1.set_xlabel("Taxa de Falsos Positivos (FPR)", fontsize=12)
    ax1.set_ylabel("Taxa de Verdadeiros Positivos (TPR / Recall)", fontsize=12)
    ax1.set_title(
        "Curva ROC (Receiver Operating Characteristic)\n(Capacidade Global de Ordenação)",
        fontsize=14,
    )
    ax1.legend(loc="best", fontsize=10)
    ax1.grid(alpha=0.4, linestyle="--")
    ax1.fill_between(fpr, tpr, alpha=0.1, color="#D55E00")

    # GRÁFICO 2: Curva Precision-Recall
    ax2.plot(
        recall,
        precision,
        color="#009E73",
        lw=2.5,
        label=f"Curva PR (AUC = {pr_auc:.4f})",
    )
    ax2.axhline(
        y=taxa_positivos,
        color="#0072B2",
        lw=2.5,
        linestyle="--",
        label=f"Aleatório (linha de base = {taxa_positivos:.4f})",
    )

    ax2.set_xlim([0.0, 1.0])
    ax2.set_ylim([0.0, 1.05])
    ax2.set_xlabel("Revocação (Recall)", fontsize=12)
    ax2.set_ylabel("Precisão (Precision)", fontsize=12)
    ax2.set_title(
        "Curva Precision-Recall\n(Foco na Classe de Insolvência)", fontsize=14
    )
    ax2.legend(loc="best", fontsize=10)
    ax2.grid(alpha=0.4, linestyle="--")
    ax2.fill_between(recall, precision, alpha=0.1, color="#009E73")

    plt.tight_layout()
    plt.show()


def plot_gam_partial_dependencies(
    gam_model, feature_names, scaler=None, colunas: int = 4
):
    """Plota dependências parciais de um GAM ajustado.

    Args:
        gam_model: Modelo `LogisticGAM` ajustado.
        feature_names: Nomes dos atributos a plotar.
        scaler: Scaler ajustado com `inverse_transform` para voltar à escala original.
        colunas: Quantidade de colunas na grade de subplots.
    """
    n_features = len(feature_names)
    linhas = math.ceil(n_features / colunas)

    fig, axs = plt.subplots(linhas, colunas, figsize=(20, 4 * linhas))
    fig.suptitle(
        "Mapeamento completo de risco - dependências parciais (GAM)",
        fontsize=20,
        fontweight="bold",
        y=1.01,
    )

    if n_features == 1:
        axs = [axs]
    else:
        axs = axs.flatten()

    for feature_index, ax in enumerate(axs):
        if feature_index < n_features:
            # Grade sintética usada pelo pyGAM para a dependência parcial.
            XX = gam_model.generate_X_grid(term=feature_index)

            # Quando possível, o eixo X volta para a escala original do atributo.
            if scaler is not None and hasattr(scaler, "inverse_transform"):
                try:
                    XX_inv = scaler.inverse_transform(XX)
                    x_axis_values = XX_inv[:, feature_index]
                except Exception:
                    x_axis_values = XX[:, feature_index]
            else:
                x_axis_values = XX[:, feature_index]

            pdep, confi = gam_model.partial_dependence(
                term=feature_index, X=XX, width=0.95
            )

            ax.axhline(0, c="k", ls="-", alpha=0.3)

            ax.plot(x_axis_values, pdep, color="#0072B2", lw=2.5)
            ax.plot(x_axis_values, confi, color="lightgray", ls="--")

            ax.set_title(feature_names[feature_index], fontsize=11, fontweight="bold")
            ax.axhline(0, color="red", linestyle=":", alpha=0.6)
            ax.grid(alpha=0.3)

            if feature_index % colunas == 0:
                ax.set_ylabel("Impacto (Log-Odds)", fontsize=9)
        else:
            ax.axis("off")

    plt.tight_layout()
    plt.show()


def plot_decision_tree_structure(
    tree_model, feature_names, class_names=None, title_suffix=""
):
    """Plota a estrutura hierárquica explícita de uma árvore de decisão.

    Args:
        tree_model: `DecisionTreeClassifier` treinado, wrapper ou pipeline.
        feature_names: Nomes dos atributos.
        class_names: Nomes das classes do alvo.
        title_suffix: Texto adicional para o título do gráfico.
    """
    if class_names is None:
        class_names = ["Saudável", "Insolvente"]

    # Aceita tanto a árvore pura quanto adaptadores/pipelines do projeto.
    if hasattr(tree_model, "named_steps") and "model" in tree_model.named_steps:
        dt = tree_model.named_steps["model"]
        if hasattr(dt, "model"):
            dt = dt.model
    elif hasattr(tree_model, "model"):
        dt = tree_model.model
    else:
        dt = tree_model

    if not hasattr(dt, "tree_"):
        raise ValueError(
            "O modelo fornecido não é ou não contém uma DecisionTreeClassifier treinada."
        )

    depth_str = f" Depth={dt.get_depth()}" if hasattr(dt, "get_depth") else ""
    title = (
        f"Estrutura hierárquica de risco financeiro (árvore de decisão -{depth_str})"
    )

    if title_suffix:
        title += f" {title_suffix}"

    plt.figure(figsize=(30, 15))

    plot_tree(
        dt,
        feature_names=feature_names,
        class_names=class_names,
        filled=True,
        rounded=True,
        fontsize=10,
        proportion=False,
    )

    plt.title(title, fontsize=20, fontweight="bold")

    plt.tight_layout()
    plt.show()


def plot_feature_importances(
    model,
    feature_names,
    top_n: Optional[int] = None,
    title: str = "Importância dos atributos — árvore de decisão",
    ax=None,
):
    """Plota importâncias de atributos de modelos baseados em árvores.

    Args:
        model: Modelo treinado com `feature_importances_`.
        feature_names: Nomes dos atributos.
        top_n: Se informado, plota apenas os atributos mais importantes.
        title: Título do gráfico.
        ax: Eixo Matplotlib no qual o gráfico será desenhado.
    """
    estimator = _get_base_estimator(model)

    if not hasattr(estimator, "feature_importances_"):
        raise ValueError(
            "O modelo fornecido não possui 'feature_importances_'. Certifique-se de ser um modelo baseado em árvore."
        )

    importances = estimator.feature_importances_

    if len(feature_names) != len(importances):
        if hasattr(model, "get_feature_names_out"):
            try:
                feature_names = model.get_feature_names_out()
            except (AttributeError, ValueError, RuntimeError):
                # Em pipelines, os nomes finais ficam antes do classificador.
                if hasattr(model, "steps") and len(model.steps) > 1:
                    try:
                        feature_names = model[:-1].get_feature_names_out()
                    except Exception:
                        pass

        if len(feature_names) != len(importances):
            raise ValueError(
                f"Número de nomes de atributos ({len(feature_names)}) não coincide com "
                f"número de importâncias ({len(importances)}). "
                "O pipeline pode ter filtrado colunas. Tente passar feature_names=None ou "
                "verifique a configuração de PEARLS_FEATURES."
            )

    df_importances = pd.DataFrame(
        {"Feature": feature_names, "Importância": importances}
    )

    if top_n is not None:
        df_importances = df_importances.nlargest(top_n, "Importância")

    # `barh` coloca o último item no topo, por isso a ordenação é ascendente.
    df_importances = df_importances.sort_values(by="Importância", ascending=True)

    show_plot = False
    if ax is None:
        height = max(8, len(df_importances) * 0.25)
        fig, ax = plt.subplots(figsize=(10, height))
        show_plot = True

    # Usa a cor especificada no notebook de linha de base.
    ax.barh(df_importances["Feature"], df_importances["Importância"], color="#0072B2")
    ax.set_xlabel("Importância (Gini)", fontsize=12)
    ax.set_title(title, fontsize=14, fontweight="bold")

    ax.grid(alpha=0.5, linestyle="-")

    if show_plot:
        plt.tight_layout()
        plt.show()


def plot_waterfall_auditoria(
    indice_referencia: int,
    nome_instituicao: str,
    probabilidade: float,
    shap_values_instancia,
    num_features: int = 15,
):
    """Plota waterfall SHAP para auditar uma instituição específica.

    Args:
        indice_referencia: Índice da observação no dataset, usado para rastreabilidade.
        nome_instituicao: Nome da instituição exibido no título.
        probabilidade: Probabilidade prevista exibida no título.
        shap_values_instancia: Objeto SHAP da observação específica.
        num_features: Número de atributos exibidos no waterfall.
    """
    if not HAS_SHAP:
        raise ImportError("SHAP não está instalado. Instale com `uv pip install shap`.")

    title = f"Auditoria - {nome_instituicao.title().strip()}\n(Score Predito: {probabilidade:.2%})"

    # Renderiza sem exibir para permitir ajuste do título antes do `show`.
    shap.plots.waterfall(shap_values_instancia, max_display=num_features, show=False)

    plt.title(title, fontsize=14, fontweight="bold", pad=20)

    plt.tight_layout()
    plt.show()


def plot_shap_marginal_dependence_grid(
    shap_values_obj, top_features: list, colunas: int = 2
):
    """Plota uma grade de dependências marginais SHAP com interações.

    Args:
        shap_values_obj: Objeto `Explanation` retornado pelo explainer SHAP.
        top_features: Lista de atributos plotados, em ordem de importância.
        colunas: Quantidade de colunas na grade de subplots.
    """
    if not HAS_SHAP:
        raise ImportError("SHAP não está instalado. Instale com `uv pip install shap`.")

    n_features = len(top_features)
    linhas = math.ceil(n_features / colunas)

    fig, axes = plt.subplots(
        nrows=linhas, ncols=colunas, figsize=(10 * colunas, 5.6 * linhas)
    )

    fig.suptitle(
        f"Top {n_features} atributos mais críticos para insolvência: curvas marginais e interações bivariadas",
        fontsize=18,
        fontweight="bold",
        y=1.01,
    )

    if n_features == 1:
        axes = [axes]
    else:
        axes = axes.flatten()

    for feature_index, feature_audit in enumerate(top_features):
        ax = axes[feature_index]

        # Força o contexto do Matplotlib ativando apenas esse eixo.
        plt.sca(ax)

        # O SHAP colore os pontos pela variável de maior interação detectada.
        shap.plots.scatter(
            shap_values_obj[:, feature_audit], color=shap_values_obj, ax=ax, show=False
        )

        ax.set_title(
            f"{feature_index + 1}º Fator de Risco: {feature_audit.replace('_', ' ').title()}",
            fontsize=12,
            fontweight="bold",
        )
        ax.grid(True, linestyle="--", alpha=0.666)

    # Esconde eventuais subplots finais vazios.
    for feature_index in range(n_features, len(axes)):
        axes[feature_index].axis("off")

    plt.tight_layout()
    plt.show()


def print_shap_feature_importance_ranking(
    shap_values_obj, feature_names: list, top_n: int = 10
):
    """Calcula e imprime ranking textual dos atributos por impacto SHAP.

    Args:
        shap_values_obj: Objeto `Explanation` retornado pelo explainer SHAP.
        feature_names: Nomes dos atributos.
        top_n: Quantidade de atributos exibidos.
    """
    # shap_values_obj.values contém a matriz (n_samples, n_features).
    importancias_absolutas_medias = np.abs(shap_values_obj.values).mean(axis=0)

    impacto_total = importancias_absolutas_medias.sum()

    top_indices = np.argsort(importancias_absolutas_medias)[::-1][:top_n]

    print(f"Top {len(top_indices)} atributos mais críticos para a insolvência (SHAP):")
    print(
        f"{'Rank':<5} | {'Variável':<35} | {'Peso (SHAP)':<12} | {'Impacto Relativo'}"
    )
    print("-" * 80)

    for i, idx_original in enumerate(top_indices):
        feature_name = feature_names[idx_original]
        peso_bruto = importancias_absolutas_medias[idx_original]
        percentual = (peso_bruto / impacto_total) * 100

        rank = i + 1
        print(
            f"{rank:>2}º   | {feature_name:<35} | {peso_bruto:>12.4f} | {percentual:>6.1f}%"
        )
