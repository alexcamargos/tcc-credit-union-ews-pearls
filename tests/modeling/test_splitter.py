"""Testes dos particionadores temporais."""

import numpy as np
import pandas as pd
import pytest

from src.modeling.config import DATE_COL
from src.modeling.data.split import (
    PurgedWalkForwardSplit,
    WalkForwardPurgedSplit,
    validate_purged_holdout_quarters,
    validate_walk_forward_cv_fold,
)


@pytest.fixture
def sample_temporal_data():
    """Cria um dataset sequencial de exemplo."""
    rng = np.random.default_rng(42)
    dates = [
        "2020-03-31",
        "2020-06-30",
        "2020-12-31",  # treino
        "2021-03-31",
        "2021-09-30",  # embargo
        "2022-03-31",
        "2022-06-30",
        "2023-12-31",  # teste
    ]
    df = pd.DataFrame(
        {DATE_COL: pd.to_datetime(dates), "feat1": rng.standard_normal(8)}
    )
    return df


def test_purged_split(sample_temporal_data):
    """Gap explícito de 4 trimestres; treino e teste disjuntos do embargo."""
    splitter = PurgedWalkForwardSplit(
        train_end="2020-12-31",
        gap_start="2021-01-01",
        gap_end="2021-12-31",
        test_start="2022-01-01",
    )

    splits = list(splitter.split(sample_temporal_data))
    assert len(splits) == 1

    train_idx, test_idx = splits[0]

    assert len(train_idx) == 3
    assert len(test_idx) == 3

    assert 0 in train_idx and 1 in train_idx and 2 in train_idx
    assert 5 in test_idx and 6 in test_idx and 7 in test_idx

    assert 3 not in train_idx and 3 not in test_idx
    assert 4 not in train_idx and 4 not in test_idx


def test_validate_purged_holdout_rejects_short_gap():
    with pytest.raises(ValueError, match="exatamente 4 trimestres"):
        validate_purged_holdout_quarters(
            "2020-Q4",
            "2021-Q1",
            "2021-Q3",
            "2022-Q1",
        )


def test_validate_purged_holdout_rejects_non_contiguous_gap_start():
    with pytest.raises(ValueError, match="trimestre seguinte a train_end"):
        validate_purged_holdout_quarters(
            "2020-Q4",
            "2021-Q2",
            "2022-Q1",
            "2022-Q2",
        )


def test_default_config_constants_pass_validation():
    from src.modeling.config import (
        CUTOFF_TEST_START,
        CUTOFF_TRAIN,
        GAP_END,
        GAP_START,
    )

    validate_purged_holdout_quarters(
        CUTOFF_TRAIN, GAP_START, GAP_END, CUTOFF_TEST_START
    )


@pytest.fixture
def wf_quarterly_df():
    """Um registro por trimestre de 2018-Q1 a 2022-Q4 (índice = ordem temporal)."""
    per = pd.period_range("2018-Q1", "2022-Q4", freq="Q")
    return pd.DataFrame(
        {
            DATE_COL: per.to_timestamp(),
            "feat1": np.arange(len(per), dtype=float),
        }
    )


def test_walk_forward_purged_yields_multiple_disjoint_folds(wf_quarterly_df):
    folds = [
        ("2018-Q4", "2020-Q1", "2020-Q2"),
        ("2019-Q4", "2021-Q1", "2021-Q2"),
    ]
    splitter = WalkForwardPurgedSplit(folds=folds)
    splits = list(splitter.split(wf_quarterly_df))
    assert len(splits) == 2
    assert splitter.get_n_splits(wf_quarterly_df) == 2

    dates = pd.to_datetime(wf_quarterly_df[DATE_COL]).dt.to_period("Q")

    for (tr, te), (train_end, test_start, test_end) in zip(splits, folds):
        te_tr = pd.Period(train_end, freq="Q")
        ts = pd.Period(test_start, freq="Q")
        te_ts = pd.Period(test_end, freq="Q")
        assert dates.iloc[tr].max() <= te_tr
        assert dates.iloc[te].min() >= ts
        assert dates.iloc[te].max() <= te_ts
        assert np.intersect1d(tr, te).size == 0


def test_walk_forward_get_n_splits_matches_yielded(wf_quarterly_df):
    splitter = WalkForwardPurgedSplit()
    n = splitter.get_n_splits(wf_quarterly_df)
    assert n == len(list(splitter.split(wf_quarterly_df)))


def test_validate_walk_forward_cv_fold_rejects_missing_gap():
    with pytest.raises(ValueError, match="gap de 4 trimestres"):
        validate_walk_forward_cv_fold(
            "2018-Q4",
            "2019-Q1",
            "2019-Q4",
        )
