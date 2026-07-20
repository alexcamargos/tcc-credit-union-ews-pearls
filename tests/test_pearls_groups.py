import pandas as pd
import pytest

from src.pearls.groups import (
    PEARLS_FEATURES,
    PEARLS_GROUPS,
    normalize_pearls_group,
    normalize_pearls_groups,
    pearls_columns_for_group,
    reorder_pearls_columns,
)


def test_pearls_features_matches_groups_order() -> None:
    flat = [c for cols in PEARLS_GROUPS.values() for c in cols]
    assert PEARLS_FEATURES == flat


def test_normalize_aliases() -> None:
    assert normalize_pearls_group("P") == "P"
    assert normalize_pearls_group("protection") == "P"
    assert normalize_pearls_group("Liquidity") == "L"


def test_normalize_pearls_groups_order() -> None:
    assert normalize_pearls_groups(["L", "P"]) == ["P", "L"]


def test_reorder_pearls_columns() -> None:
    df = pd.DataFrame(
        {
            "id": [1],
            "pearls_E1": [0.1],
            "meta": [2],
            "pearls_P1": [0.2],
        }
    )
    out = reorder_pearls_columns(df)
    assert list(out.columns) == ["id", "meta", "pearls_P1", "pearls_E1"]


def test_pearls_columns_for_group_filters() -> None:
    df = pd.DataFrame({"pearls_P1": [1.0], "pearls_P2": [2.0], "x": [0]})
    assert pearls_columns_for_group(df, "P") == ["pearls_P1", "pearls_P2"]


def test_normalize_unknown_group() -> None:
    with pytest.raises(ValueError, match="desconhecido"):
        normalize_pearls_group("ZZZ")
