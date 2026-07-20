"""Montagem do pipeline de modelagem de insolvência."""

import numpy as np
import pandas as pd
from imblearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.base import BaseEstimator, TransformerMixin

from src.modeling.features.reduction import ConfigurableFeatureReducer, ReductionConfig
from src.modeling.config import DATE_COL, PEARLS_FEATURES, ID_COLS


class CleanFeaturesTransformer(BaseEstimator, TransformerMixin):
    """Filtra atributos PEARLS válidos antes das etapas numéricas do pipeline."""

    def __init__(self, cols_to_drop=None, features_whitelist=None):
        """Inicializa o transformador.

        Args:
            cols_to_drop: Colunas removidas quando não houver whitelist.
            features_whitelist: Lista de atributos permitidos para treino.
        """
        self.cols_to_drop = cols_to_drop or ([DATE_COL] + ID_COLS)
        self.features_whitelist = features_whitelist or PEARLS_FEATURES
        self.fit_features_ = None

    def fit(self, X, y=None):
        """Identifica os atributos numéricos disponíveis no ajuste.

        Args:
            X: Dados de entrada.
            y: Ignorado; existe por compatibilidade com scikit-learn.
        """
        if isinstance(X, pd.DataFrame):
            if self.features_whitelist:
                features = [f for f in self.features_whitelist if f in X.columns]
            else:
                features = [c for c in X.columns if c not in self.cols_to_drop]

            # Evita que colunas totalmente nulas sigam para o imputador sem sinal útil.
            valid_features = []
            for col in features:
                if pd.api.types.is_numeric_dtype(X[col]) and X[col].notna().any():
                    valid_features.append(col)

            self.fit_features_ = valid_features
        return self

    def transform(self, X, y=None):
        """Seleciona os atributos válidos identificados no ajuste.

        Args:
            X: Dados de entrada.
            y: Ignorado; existe por compatibilidade com scikit-learn.

        Returns:
            Dados contendo apenas os atributos válidos.
        """
        if isinstance(X, pd.DataFrame):
            if self.fit_features_ is not None:
                return X[self.fit_features_].copy()

            # Compatibilidade defensiva para uso fora do fluxo padrão de ajuste/transformação.
            features = (
                [f for f in self.features_whitelist if f in X.columns]
                if self.features_whitelist
                else [c for c in X.columns if c not in self.cols_to_drop]
            )
            return X[features].select_dtypes(include=[np.number])
        return X

    def get_feature_names_out(self, input_features=None):
        """Retorna os nomes dos atributos preservados pelo transformador."""
        if hasattr(self, "fit_features_") and self.fit_features_ is not None:
            return np.array(self.fit_features_)
        return (
            np.array(self.features_whitelist)
            if self.features_whitelist
            else np.array([])
        )


def build_pipeline(
    model,
    use_pca: bool = False,
    pca_components: float | int = 0.95,
    reduction_config: ReductionConfig | None = None,
) -> Pipeline:
    """Monta o pipeline padrão de modelagem de insolvência.

    Args:
        model: Estimador compatível com scikit-learn.
        use_pca: Se verdadeiro, adiciona PCA global legado.
        pca_components: Número de componentes ou variância explicada do PCA legado.
        reduction_config: Configuração genérica de redução de dimensionalidade.

    Returns:
        Pipeline montado com limpeza, imputação, escala, redução opcional e modelo.
    """
    steps = [
        ("clean_features", CleanFeaturesTransformer()),
        ("imputer", SimpleImputer(strategy="median").set_output(transform="pandas")),
        ("scaler", StandardScaler().set_output(transform="pandas")),
    ]

    resolved_reduction = reduction_config
    if resolved_reduction is None and use_pca:
        resolved_reduction = ReductionConfig(
            enabled=True,
            strategy="pca",
            grouping="global",
            n_components=pca_components,
        )

    if resolved_reduction is not None and resolved_reduction.enabled:
        steps.append(
            (
                "feature_reduction",
                ConfigurableFeatureReducer(resolved_reduction),
            )
        )

    steps.append(("model", model))

    return Pipeline(steps)
