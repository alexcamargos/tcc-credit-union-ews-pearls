"""Wrapper de regressão logística para predição de insolvência."""

from sklearn.linear_model import LogisticRegression
from sklearn.base import BaseEstimator, ClassifierMixin
from src.modeling.pipeline.builder import build_pipeline


class InsolvencyLogisticRegression(BaseEstimator, ClassifierMixin):
    """Regressão logística com padrões adequados ao alvo desbalanceado."""

    def __init__(
        self,
        C: float = 1.0,
        class_weight: str = "balanced",
        random_state: int = 42,
        max_iter: int = 1000,
    ):
        """Inicializa o estimador.

        Args:
            C: Inverso da força de regularização.
            class_weight: Estratégia de ponderação das classes.
            random_state: Semente de aleatoriedade.
            max_iter: Número máximo de iterações.
        """
        self.C = C
        self.class_weight = class_weight
        self.random_state = random_state
        self.max_iter = max_iter
        self.model = LogisticRegression(
            C=self.C,
            class_weight=self.class_weight,
            random_state=self.random_state,
            max_iter=self.max_iter,
        )

    def fit(self, X, y):
        """Ajusta a regressão logística.

        Args:
            X: Dados de treino.
            y: Valores do alvo.
        """
        self.model.fit(X, y)
        self.classes_ = self.model.classes_
        return self

    def predict(self, X):
        """Prediz classes.

        Args:
            X: Dados para predição.

        Returns:
            Classes previstas.
        """
        return self.model.predict(X)

    def predict_proba(self, X):
        """Prediz probabilidades de classe.

        Args:
            X: Dados para predição.

        Returns:
            Probabilidades por classe.
        """
        return self.model.predict_proba(X)

    @property
    def coef_(self):
        """Coeficientes ajustados do modelo interno."""
        return self.model.coef_

    @property
    def intercept_(self):
        """Intercepto ajustado do modelo interno."""
        return self.model.intercept_


def get_param_space(trial):
    """Define o espaço de busca de hiperparâmetros para Optuna.

    Args:
        trial: Trial do Optuna.

    Returns:
        Hiperparâmetros sugeridos.
    """
    return {
        "C": trial.suggest_float("C", 0.001, 100.0, log=True),
        "class_weight": trial.suggest_categorical("class_weight", ["balanced", None]),
    }


def build_standard_pipeline(params=None, reduction_config=None):
    """Monta o pipeline padrão de regressão logística.

    Args:
        params: Hiperparâmetros do modelo.
        reduction_config: Configuração opcional de redução de dimensionalidade.

    Returns:
        Pipeline completo para treino e predição.
    """

    model_params = params or {}
    return build_pipeline(
        InsolvencyLogisticRegression(**model_params),
        reduction_config=reduction_config,
    )
