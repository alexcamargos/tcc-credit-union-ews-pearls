"""Wrapper de árvore de decisão para predição de insolvência."""

from sklearn.tree import DecisionTreeClassifier
from sklearn.base import BaseEstimator, ClassifierMixin


class CostSensitiveDecisionTree(BaseEstimator, ClassifierMixin):
    """Árvore de decisão com ponderação opcional para classes desbalanceadas."""

    def __init__(
        self,
        max_depth: int = 5,
        min_samples_split: int = 2,
        class_weight: str = "balanced",
        random_state: int = 42,
    ):
        """Inicializa a árvore de decisão.

        Args:
            max_depth: Profundidade máxima da árvore.
            min_samples_split: Mínimo de amostras exigido para dividir um nó.
            class_weight: Estratégia de ponderação das classes.
            random_state: Semente de aleatoriedade.
        """
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.class_weight = class_weight
        self.random_state = random_state

        self.model = DecisionTreeClassifier(
            max_depth=self.max_depth,
            min_samples_split=self.min_samples_split,
            class_weight=self.class_weight,
            random_state=self.random_state,
        )

    def fit(self, X, y):
        """Ajusta a árvore de decisão.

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
        """Importâncias de atributos estimadas pela árvore interna."""
        return self.model.feature_importances_


def get_param_space(trial):
    """Define o espaço de busca de hiperparâmetros para Optuna.

    Args:
        trial: Trial do Optuna.

    Returns:
        Hiperparâmetros sugeridos.
    """
    return {
        "max_depth": trial.suggest_int("max_depth", 3, 15),
        "min_samples_split": trial.suggest_int("min_samples_split", 2, 20),
        "class_weight": trial.suggest_categorical("class_weight", ["balanced", None]),
    }


def build_standard_pipeline(params=None, reduction_config=None):
    """Monta o pipeline padrão de árvore de decisão.

    Args:
        params: Hiperparâmetros do modelo.
        reduction_config: Configuração opcional de redução de dimensionalidade.

    Returns:
        Pipeline completo para treino e predição.
    """
    from src.modeling.pipeline.builder import build_pipeline

    model_params = params or {}
    return build_pipeline(
        CostSensitiveDecisionTree(**model_params),
        reduction_config=reduction_config,
    )
