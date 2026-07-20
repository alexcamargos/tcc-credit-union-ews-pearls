import pandas as pd

from src.pearls.utils.audit import (
    build_indicator_quality_report,
    build_indicator_status_report,
)


def test_build_indicator_status_report() -> None:
    df = pd.DataFrame(
        {
            "pearls_E1": [0.1, 0.2, 0.3],
            "pearls_A1_proxy": [0.1, None, 0.2],
            "pearls_R2": [None, None, None],
            "other_col": [1, 2, 3],
        }
    )

    report = build_indicator_status_report(df)
    status = {r["indicator"]: r["status"] for _, r in report.iterrows()}

    assert status["pearls_E1"] == "ok"
    assert status["pearls_A1_proxy"] == "partial"
    assert status["pearls_R2"] == "blocked"


def test_build_indicator_quality_report() -> None:
    df = pd.DataFrame(
        {
            "pearls_E1": [0.1, 0.2, -0.05, 0.0],
        }
    )
    q = build_indicator_quality_report(df)
    row = q[q["indicator"] == "pearls_E1"].iloc[0]
    assert row["status"] == "ok"
    assert row["n_finite"] == 4
    assert row["p01"] is not None
    assert row["mean"] is not None
