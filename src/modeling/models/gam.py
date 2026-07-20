"""Wrapper pyGAM compatível com pipelines scikit-learn."""

import numpy as np
from pygam import LogisticGAM, s
from pygam.utils import OptimizationError
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.exceptions import NotFittedError


class ScikitLogisticGAM(BaseEstimator, ClassifierMixin):
    """GAM logístico com interface de estimador scikit-learn."""

    def __init__(self, n_splines: int = 20, lam: float = 0.6):
        """Inicializa o GAM logístico.

        Args:
            n_splines: Número de splines por termo.
            lam: Parâmetro de suavização.
        """
        self.n_splines = n_splines
        self.lam = lam
        self.model = None
        self.classes_ = np.array([0, 1])

    def fit(self, X, y):
        """Ajusta o modelo pyGAM.

        Args:
            X: Dados de treino.
            y: Valores do alvo.
        """
        # pyGAM exige arrays NumPy.
        X_array = np.asarray(X)
        y_array = np.asarray(y)

        # Cada atributo recebe um termo spline para modelar não linearidade suave.
        n_features = X_array.shape[1]
        terms = s(0, n_splines=self.n_splines)
        for i in range(1, n_features):
            terms += s(i, n_splines=self.n_splines)

        try:
            self.model = LogisticGAM(terms, lam=self.lam).fit(X_array, y_array)
        except (OptimizationError, ValueError, RuntimeError) as e:
            self.model = None
            raise RuntimeError(
                f"O ajuste do GAM não convergiu ou não foi concluído com sucesso: {e}"
            ) from e

        return self

    def predict(self, X):
        """Prediz classes.

        Args:
            X: Dados para predição.

        Returns:
            Classes previstas.
        """
        if self.model is None:
            raise NotFittedError(
                "Esta instância de ScikitLogisticGAM ainda não foi ajustada. Chame "
                "'fit' com dados de treino válidos antes de usar 'predict'."
            )

        return self.model.predict(np.asarray(X)).astype(int)

    def predict_proba(self, X):
        """Prediz probabilidades de classe.

        Args:
            X: Dados para predição.

        Returns:
            Probabilidades por classe.
        """
        if self.model is None:
            raise NotFittedError(
                "Esta instância de ScikitLogisticGAM ainda não foi ajustada. Chame "
                "'fit' com dados de treino válidos antes de usar 'predict_proba'."
            )

        proba = self.model.predict_proba(np.asarray(X))
        return np.vstack([1 - proba, proba]).T


def get_param_space(trial):
    """Define o espaço de busca de hiperparâmetros para Optuna.

    Args:
        trial: Trial do Optuna.

    Returns:
        Hiperparâmetros sugeridos.
    """
    return {
        "n_splines": trial.suggest_int("n_splines", 5, 25),
        "lam": trial.suggest_float("lam", 0.5, 10.0, log=True),
    }


def get_fast_param_space(trial):
    """Define espaço de busca mais estreito para execução rápida do GAM."""
    return {
        "n_splines": trial.suggest_int("n_splines", 5, 8),
        "lam": trial.suggest_float("lam", 5.0, 50.0, log=True),
    }


def build_standard_pipeline(params=None, reduction_config=None):
    """Monta o pipeline padrão de GAM.

    Args:
        params: Hiperparâmetros do modelo.
        reduction_config: Configuração opcional de redução de dimensionalidade.

    Returns:
        Pipeline completo para treino e predição.
    """
    from src.modeling.pipeline.builder import build_pipeline

    model_params = params or {}
    return build_pipeline(
        ScikitLogisticGAM(**model_params),
        reduction_config=reduction_config,
    )
