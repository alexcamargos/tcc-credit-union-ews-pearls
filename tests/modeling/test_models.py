"""Testes dos adaptadores de modelos."""

import pytest
import numpy as np

from src.modeling.models.logistic import InsolvencyLogisticRegression
from src.modeling.models.tree import CostSensitiveDecisionTree
from src.modeling.models.gam import ScikitLogisticGAM
from src.modeling.config import XGB_CPU_PARAMS, resolve_xgboost_extra_params
from src.modeling.models.xgboost_wrapper import GPUXGBoostClassifier
from pygam.utils import OptimizationError
from sklearn.exceptions import NotFittedError


@pytest.fixture
def synthetic_data():
    """Cria dados sintéticos para os modelos."""
    X = np.random.randn(100, 5)
    y = np.random.randint(0, 2, 100)
    return X, y


def test_logistic_regression(synthetic_data):
    """Valida o adaptador de regressão logística."""
    X, y = synthetic_data
    model = InsolvencyLogisticRegression()
    model.fit(X, y)
    preds = model.predict(X)
    probs = model.predict_proba(X)

    assert preds.shape == (100,)
    assert probs.shape == (100, 2)


def test_decision_tree(synthetic_data):
    """Valida o adaptador de árvore de decisão."""
    X, y = synthetic_data
    model = CostSensitiveDecisionTree()
    model.fit(X, y)
    preds = model.predict(X)
    probs = model.predict_proba(X)

    assert preds.shape == (100,)
    assert probs.shape == (100, 2)


def test_resolve_xgboost_extra_params_env_cpu(monkeypatch):
    monkeypatch.setenv("TCC_XGB_DEVICE", "cpu")
    assert resolve_xgboost_extra_params() == XGB_CPU_PARAMS


def test_xgboost_wrapper(synthetic_data, monkeypatch):
    """Valida o adaptador XGBoost com CPU fixa para CI sem GPU."""
    X, y = synthetic_data
    monkeypatch.setattr(
        "src.modeling.models.xgboost_wrapper.resolve_xgboost_extra_params",
        lambda: {"tree_method": "hist", "device": "cpu"},
    )
    model = GPUXGBoostClassifier(n_estimators=10)
    model.fit(X, y)
    preds = model.predict(X)
    probs = model.predict_proba(X)

    assert preds.shape == (100,)
    assert probs.shape == (100, 2)


def test_gam_wrapper(synthetic_data):
    """Valida o adaptador GAM."""
    X, y = synthetic_data
    model = ScikitLogisticGAM(n_splines=5)
    model.fit(X, y)
    preds = model.predict(X)
    probs = model.predict_proba(X)

    assert preds.shape == (100,)
    assert probs.shape == (100, 2)


def test_gam_wrapper_raises_when_fit_fails(monkeypatch, synthetic_data):
    """Falha de ajuste do GAM deve interromper o fluxo explicitamente."""
    X, y = synthetic_data

    class FailingGAM:
        def __init__(self, *args, **kwargs):
            pass

        def fit(self, X, y):
            raise OptimizationError("forced failure")

    monkeypatch.setattr("src.modeling.models.gam.LogisticGAM", FailingGAM)

    model = ScikitLogisticGAM(n_splines=5)
    with pytest.raises(RuntimeError, match="O ajuste do GAM"):
        model.fit(X, y)


def test_gam_predict_proba_requires_fit(synthetic_data):
    """Sem ajuste válido, o adaptador deve falhar como estimador sklearn comum."""
    X, _ = synthetic_data
    model = ScikitLogisticGAM(n_splines=5)
    with pytest.raises(NotFittedError):
        model.predict_proba(X)
