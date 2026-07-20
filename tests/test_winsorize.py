"""Testes da winsorização temporal (quantis só no treino)."""

import numpy as np
import pandas as pd
import pytest

from src.modeling.config import DATE_COL
from src.pearls.utils.winsorize import winsorize_dataframe


@pytest.fixture
def df_two_periods():
    """Treino 2020 (valores moderados) e 'futuro' 2022 com outliers."""
    rng = np.random.default_rng(42)
    n = 30
    dates = (
        [pd.Timestamp("2020-03-31")] * (n // 2)
        + [pd.Timestamp("2020-09-30")] * (n - n // 2)
        + [pd.Timestamp("2022-06-30")] * 10
    )
    x_train = rng.normal(0, 1, size=n)
    x_future = np.array([100.0, -100.0, 50.0, -50.0, 0.0, 1.0, 2.0, 3.0, 4.0, 5.0])
    values = np.concatenate([x_train, x_future])
    return pd.DataFrame({DATE_COL: dates, "pearls_R1": values})


def test_winsorize_disabled_returns_copy_untouched(df_two_periods):
    out = winsorize_dataframe(
        df_two_periods,
        columns=["pearls_R1"],
        enabled=False,
    )
    pd.testing.assert_series_equal(out["pearls_R1"], df_two_periods["pearls_R1"])


def test_winsorize_enabled_requires_date_and_train_end():
    df = pd.DataFrame({"x": [1.0, 2.0]})
    with pytest.raises(ValueError, match="date_col e train_end"):
        winsorize_dataframe(df, columns=["x"], enabled=True)


def test_winsorize_temporal_uses_train_quantiles_only(df_two_periods):
    """Outliers no período futuro devem ser recortados pelos limites do treino."""
    out = winsorize_dataframe(
        df_two_periods,
        columns=["pearls_R1"],
        limits=(0.01, 0.01),
        enabled=True,
        date_col=DATE_COL,
        train_end="2020-Q4",
    )
    train_vals = df_two_periods.loc[
        pd.to_datetime(df_two_periods[DATE_COL]).dt.to_period("Q")
        <= pd.Period("2020-Q4", "Q"),
        "pearls_R1",
    ]
    q_lo = float(np.quantile(train_vals, 0.01))
    q_hi = float(np.quantile(train_vals, 0.99))
    future_idx = pd.to_datetime(df_two_periods[DATE_COL]).dt.year == 2022
    clipped = out.loc[future_idx, "pearls_R1"]
    assert (clipped >= min(q_lo, q_hi)).all() and (clipped <= max(q_lo, q_hi)).all()
    assert not np.isclose(clipped.iloc[0], 100.0)


def test_missing_date_column_raises():
    df = pd.DataFrame({"pearls_R1": [1.0, 2.0]})
    with pytest.raises(ValueError, match="não encontrada"):
        winsorize_dataframe(
            df,
            columns=["pearls_R1"],
            enabled=True,
            date_col="data_base",
            train_end="2020-Q4",
        )
