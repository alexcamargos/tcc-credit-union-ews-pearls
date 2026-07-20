"""Testes do construtor de pipeline de modelagem."""

import pytest
import numpy as np
import pandas as pd
from imblearn.pipeline import Pipeline

from src.modeling.config import DATE_COL, PEARLS_FEATURES
from src.modeling.features.reduction import ReductionConfig
from src.modeling.pipeline.builder import CleanFeaturesTransformer, build_pipeline
from src.modeling.models.logistic import InsolvencyLogisticRegression


@pytest.fixture
def synthetic_data():
    """Cria dados sintéticos para testes do pipeline."""
    rng = np.random.default_rng(42)
    X = rng.standard_normal((50, 10))
    X[0, 0] = np.nan  # Força a etapa de imputação.
    y = rng.integers(0, 2, size=50)
    return X, y


def test_build_pipeline_no_pca(synthetic_data):
    """Valida a montagem do pipeline básico."""
    X, y = synthetic_data
    model = InsolvencyLogisticRegression()
    pipeline = build_pipeline(model, use_pca=False)

    assert isinstance(pipeline, Pipeline)
    assert len(pipeline.steps) == 4  # limpeza, imputação, escala e modelo.

    pipeline.fit(X, y)
    preds = pipeline.predict(X)
    assert preds.shape == (50,)


def test_build_pipeline_with_pca(synthetic_data):
    """Valida a montagem do pipeline com PCA."""
    X, y = synthetic_data
    model = InsolvencyLogisticRegression()
    pipeline = build_pipeline(model, use_pca=True, pca_components=2)

    assert isinstance(pipeline, Pipeline)
    assert len(pipeline.steps) == 5  # limpeza, imputação, escala, PCA e modelo.

    pipeline.fit(X, y)
    preds = pipeline.predict(X)
    assert preds.shape == (50,)


def test_build_pipeline_with_global_reduction_config(synthetic_data):
    X, y = synthetic_data
    model = InsolvencyLogisticRegression()
    reduction_config = ReductionConfig(
        enabled=True,
        strategy="pca",
        grouping="global",
        n_components=2,
        correlation_threshold=0.95,
        max_features_to_keep=5,
    )
    pipeline = build_pipeline(model, reduction_config=reduction_config)

    assert isinstance(pipeline, Pipeline)
    assert len(pipeline.steps) == 5
    assert pipeline.steps[3][0] == "feature_reduction"

    pipeline.fit(X, y)
    preds = pipeline.predict(X)
    assert preds.shape == (50,)


def test_build_pipeline_with_grouped_reduction_config():
    rng = np.random.default_rng(42)
    X = pd.DataFrame(
        {
            PEARLS_FEATURES[0]: rng.normal(size=40),
            PEARLS_FEATURES[1]: rng.normal(size=40),
            PEARLS_FEATURES[4]: rng.normal(size=40),
            PEARLS_FEATURES[5]: rng.normal(size=40),
            PEARLS_FEATURES[14]: rng.normal(size=40),
            PEARLS_FEATURES[15]: rng.normal(size=40),
        }
    )
    y = rng.integers(0, 2, size=40)
    model = InsolvencyLogisticRegression()
    reduction_config = ReductionConfig(
        enabled=True,
        strategy="pca",
        grouping="pearls_groups",
        n_components={"P": 1, "E": 1, "R": 1},
        max_features_to_keep={"P": 2, "E": 2, "R": 2},
    )
    pipeline = build_pipeline(model, reduction_config=reduction_config)

    pipeline.fit(X, y)
    transformed = pipeline.named_steps["feature_reduction"].transform(
        pipeline.named_steps["scaler"].transform(
            pipeline.named_steps["imputer"].transform(
                pipeline.named_steps["clean_features"].transform(X)
            )
        )
    )
    assert transformed.shape[1] == 3


def test_clean_features_transformer_excludes_traceability_columns():
    feature_col = PEARLS_FEATURES[0]
    other_feature = PEARLS_FEATURES[1]
    X = pd.DataFrame(
        {
            "id_instituicao": ["inst-a", "inst-b"],
            "codigo_origem": [101, 202],
            DATE_COL: pd.to_datetime(["2021-03-31", "2021-06-30"]),
            feature_col: [0.1, 0.2],
            other_feature: [1.0, 2.0],
        }
    )

    transformed = CleanFeaturesTransformer().fit_transform(X)

    assert list(transformed.columns) == [feature_col, other_feature]
