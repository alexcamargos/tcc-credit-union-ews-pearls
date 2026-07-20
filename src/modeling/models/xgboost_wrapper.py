"""Wrapper de XGBoost com preferência por GPU e fallback para CPU."""

from __future__ import annotations

from xgboost import XGBClassifier
from sklearn.base import BaseEstimator, ClassifierMixin

from src.modeling.config import (
    RANDOM_STATE,
    XGB_CPU_PARAMS,
    resolve_xgboost_extra_params,
)


def _looks_like_cuda_failure(exc: BaseException) -> bool:
    """Indica se uma exceção parece falha de ambiente CUDA/GPU."""
    msg = f"{type(exc).__name__} {exc!s}".lower()
    return any(
        s in msg
        for s in (
            "cuda",
            "gpu",
            "nvidia",
            "no visible gpu",
            "invalid device",
        )
    )


class GPUXGBoostClassifier(BaseEstimator, ClassifierMixin):
    """Classificador XGBoost com dispositivo resolvido pela configuração do projeto."""

    def __init__(
        self,
        n_estimators: int = 100,
        learning_rate: float = 0.1,
        max_depth: int = 3,
        scale_pos_weight: float = 1.0,
        random_state: int = RANDOM_STATE,
    ):
        """Inicializa o estimador XGBoost.

        Args:
            n_estimators: Número de árvores.
            learning_rate: Taxa de aprendizado.
            max_depth: Profundidade máxima das árvores.
            scale_pos_weight: Peso relativo da classe positiva.
            random_state: Semente de aleatoriedade.
        """
        self.n_estimators = n_estimators
        self.learning_rate = learning_rate
        self.max_depth = max_depth
        self.scale_pos_weight = scale_pos_weight
        self.random_state = random_state

        extra = resolve_xgboost_extra_params()
        self._device_params: dict[str, str] = {k: str(v) for k, v in extra.items()}

        self.model = XGBClassifier(
            n_estimators=self.n_estimators,
            learning_rate=self.learning_rate,
            max_depth=self.max_depth,
            scale_pos_weight=self.scale_pos_weight,
            random_state=self.random_state,
            **extra,
        )

    def fit(self, X, y):
        """Ajusta o XGBoost.

        Se o treino falhar com erro típico de CUDA/GPU, reconfigura para CPU e tenta de novo.
        """
        try:
            self.model.fit(X, y)
        except Exception as e:
            if self._device_params.get(
                "device"
            ) != "cuda" or not _looks_like_cuda_failure(e):
                raise
            self.model.set_params(**XGB_CPU_PARAMS)
            self._device_params = dict(XGB_CPU_PARAMS)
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


def get_param_space(trial):
    """Define o espaço de busca de hiperparâmetros para Optuna.

    Args:
        trial: Trial do Optuna.

    Returns:
        Hiperparâmetros sugeridos.
    """
    return {
        "n_estimators": trial.suggest_int("n_estimators", 50, 200),
        "max_depth": trial.suggest_int("max_depth", 3, 8),
        "learning_rate": trial.suggest_float("learning_rate", 0.01, 0.2),
        "scale_pos_weight": trial.suggest_float("scale_pos_weight", 1.0, 15.0),
    }


def build_standard_pipeline(params=None, reduction_config=None):
    """Monta o pipeline padrão de XGBoost.

    Args:
        params: Hiperparâmetros do modelo.
        reduction_config: Configuração opcional de redução de dimensionalidade.

    Returns:
        Pipeline completo para treino e predição.
    """
    from src.modeling.pipeline.builder import build_pipeline

    model_params = params or {}
    return build_pipeline(
        GPUXGBoostClassifier(**model_params),
        reduction_config=reduction_config,
    )
