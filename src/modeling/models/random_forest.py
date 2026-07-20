"""Wrapper de Random Forest para predição de insolvência."""

from __future__ import annotations

from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.ensemble import RandomForestClassifier

from src.modeling.config import RANDOM_STATE


class CostSensitiveRandomForest(BaseEstimator, ClassifierMixin):
    """Random Forest com pesos opcionais para alvo desbalanceado."""

    def __init__(
        self,
        n_estimators: int = 200,
        max_depth: int | None = 15,
        min_samples_split: int = 2,
        max_features: str | float | None = "sqrt",
        class_weight: str | None = "balanced",
        random_state: int = RANDOM_STATE,
        n_jobs: int = -1,
    ):
        """Inicializa a floresta aleatória.

        Args:
            n_estimators: Número de árvores.
            max_depth: Profundidade máxima de cada árvore.
            min_samples_split: Mínimo de amostras exigido para dividir um nó.
            max_features: Estratégia de seleção de atributos por split.
            class_weight: Estratégia de ponderação das classes.
            random_state: Semente de aleatoriedade.
            n_jobs: Número de processos paralelos usados pelo scikit-learn.
        """
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.max_features = max_features
        self.class_weight = class_weight
        self.random_state = random_state
        self.n_jobs = n_jobs

        self.model = RandomForestClassifier(
            n_estimators=self.n_estimators,
            max_depth=self.max_depth,
            min_samples_split=self.min_samples_split,
            max_features=self.max_features,
            class_weight=self.class_weight,
            random_state=self.random_state,
            n_jobs=self.n_jobs,
        )

    def fit(self, X, y):
        """Ajusta a floresta aleatória.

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
    def feature_importances_(self):
        """Importâncias de atributos estimadas pela floresta interna."""
        return self.model.feature_importances_


def get_param_space(trial):
    """Espaço de hiperparâmetros para Optuna."""
    return {
        "n_estimators": trial.suggest_int("n_estimators", 50, 300),
        "max_depth": trial.suggest_int("max_depth", 5, 25),
        "min_samples_split": trial.suggest_int("min_samples_split", 2, 20),
        "max_features": trial.suggest_categorical(
            "max_features", ["sqrt", "log2", None]
        ),
        "class_weight": trial.suggest_categorical("class_weight", ["balanced", None]),
    }


def build_standard_pipeline(params=None, reduction_config=None):
    """Monta o pipeline padrão de Random Forest."""
    from src.modeling.pipeline.builder import build_pipeline

    model_params = params or {}
    return build_pipeline(
        CostSensitiveRandomForest(**model_params),
        reduction_config=reduction_config,
    )
