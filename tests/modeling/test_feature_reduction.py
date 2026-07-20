"""Testes da redução configurável de atributos."""

import numpy as np
import pandas as pd

from src.modeling.features.reduction import ConfigurableFeatureReducer, ReductionConfig


def test_global_reducer_applies_correlation_prefilter_and_pca():
    rng = np.random.default_rng(42)
    base = rng.normal(size=60)
    X = pd.DataFrame(
        {
            "f1": base,
            "f2": base * 0.99,
            "f3": rng.normal(size=60),
            "f4": rng.normal(size=60),
        }
    )
    reducer = ConfigurableFeatureReducer(
        ReductionConfig(
            enabled=True,
            grouping="global",
            n_components=2,
            correlation_threshold=0.95,
            max_features_to_keep=3,
        )
    )

    reducer.fit(X)
    transformed = reducer.transform(X)

    assert transformed.shape == (60, 2)
    assert list(reducer.get_feature_names_out()) == ["pca_0", "pca_1"]


def test_grouped_reducer_builds_components_per_pearls_group():
    rng = np.random.default_rng(42)
    X = pd.DataFrame(
        {
            "pearls_P1": rng.normal(size=50),
            "pearls_P2": rng.normal(size=50),
            "pearls_E1": rng.normal(size=50),
            "pearls_E2": rng.normal(size=50),
            "pearls_R1": rng.normal(size=50),
            "pearls_R2": rng.normal(size=50),
        }
    )
    reducer = ConfigurableFeatureReducer(
        ReductionConfig(
            enabled=True,
            grouping="pearls_groups",
            n_components={"P": 1, "E": 1, "R": 1},
            max_features_to_keep={"P": 2, "E": 2, "R": 2},
        )
    )

    reducer.fit(X)
    transformed = reducer.transform(X)

    assert transformed.shape == (50, 3)
    assert list(reducer.get_feature_names_out()) == ["P_pca_0", "E_pca_0", "R_pca_0"]
