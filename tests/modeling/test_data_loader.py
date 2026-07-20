from pathlib import Path
from uuid import uuid4

import pandas as pd

from src.modeling.config import DATE_COL, PEARLS_FEATURES, TARGET_COL, TRACEABILITY_COLS
from src.modeling.data.loader import BaseDataLoader


def test_load_data_only_pearls_preserves_traceability_columns(tmp_path: Path):
    feature_col = PEARLS_FEATURES[0]
    other_feature = PEARLS_FEATURES[1]
    source = pd.DataFrame(
        {
            "id_instituicao": ["inst-b", "inst-a"],
            "codigo_origem": [20, 10],
            "id_data": [2, 1],
            "nome_instituicao": ["B", "A"],
            DATE_COL: ["2021-06-30", "2021-03-31"],
            TARGET_COL: [1, 0],
            feature_col: [0.2, 0.1],
            other_feature: [1.5, 1.0],
            "coluna_irrelevante": ["x", "y"],
        }
    )
    temp_dir = tmp_path / f"loader-{uuid4().hex}"
    temp_dir.mkdir(parents=True, exist_ok=True)
    parquet_path = temp_dir / "dataset_pearls.parquet"
    source.to_parquet(parquet_path, index=False)

    loaded = BaseDataLoader(parquet_path).load_data(only_pearls=True)

    expected_traceability = {
        "id_instituicao",
        "codigo_origem",
        "id_data",
        "nome_instituicao",
    }
    assert expected_traceability.issubset(loaded.columns)
    assert set(loaded.columns).issubset(
        set(TRACEABILITY_COLS + [DATE_COL, TARGET_COL] + PEARLS_FEATURES)
    )
    assert "coluna_irrelevante" not in loaded.columns
    assert loaded[DATE_COL].tolist() == list(
        pd.to_datetime(["2021-03-31", "2021-06-30"])
    )
    assert loaded["id_instituicao"].tolist() == ["inst-a", "inst-b"]
