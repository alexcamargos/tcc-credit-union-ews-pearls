"""
Configuration for the Modeling module.
Includes constants for dates, columns, and model parameters.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path
from typing import Any

from src.pearls.groups import PEARLS_FEATURES, PEARLS_GROUPS, PEARLS_GROUP_ORDER

# Caminhos
PROJECT_ROOT = Path(__file__).parent.parent.parent
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "dataset_pearls.parquet"

# Constantes de split temporal com purge
# Janela de identificação de insolvência: 1 ano (4 trimestres). O gap entre treino e teste
# deve cobrir exatamente esse período (nem treino nem teste), alinhado à regra de negócio.
INSOLVENCY_IDENTIFICATION_QUARTERS: int = 4

CUTOFF_TRAIN = "2020-Q4"
GAP_START = "2021-Q1"
GAP_END = "2021-Q4"
CUTOFF_TEST_START = "2022-Q1"

# Walk-forward com vários folds para CV/tuning (treino e teste disjuntos por período).
# Cada tupla: (fim do treino inclusivo, início do teste inclusivo, fim do teste inclusivo).
# Treino: data_base <= train_end. Teste: test_start <= data_base <= test_end.
# Trimestres entre train_end e test_start ficam de fora (purge implícito).
# Ajuste conforme o intervalo de datas do dataset; folds vazios são ignorados em execução.
WALK_FORWARD_CV_FOLDS = [
    ("2017-Q4", "2019-Q1", "2019-Q4"),
    ("2018-Q4", "2020-Q1", "2020-Q4"),
    ("2019-Q4", "2021-Q1", "2021-Q4"),
]

# Granularidades (conferir nomes em dataset_pearls.parquet)
REGION_COL = "regiao"
STATE_COL = "uf"
SYSTEM_COL = (
    "sistema"  # pode não existir no parquet gerado; checar `sistema in df.columns`
)
DATE_COL = "data_base"
TARGET_COL = "target"
ID_COLS = [
    "nome_instituicao",
    "nome_instituicao_historico",
    "tipo_instituicao",
    "uf",
    "regiao",
    "cidade",
]
ENTITY_COL = "id_instituicao"
TRACEABILITY_COLS = [
    ENTITY_COL,
    "codigo_origem",
    "id_data",
    *ID_COLS,
]

# Configurações de modelo
RANDOM_STATE = 42
DEFAULT_TEST_SIZE = 0.2

# GPU / XGBoost — preferência; o dispositivo efetivo vem de :func:`resolve_xgboost_extra_params`.
# Forçar CPU: variável de ambiente ``TCC_XGB_DEVICE=cpu`` (ou ``0`` / ``false``).
# Forçar CUDA: ``TCC_XGB_DEVICE=cuda`` (pode falhar se não houver GPU/driver).
USE_GPU = True
XGB_GPU_PARAMS: dict[str, str] = {
    "tree_method": "hist",
    "device": "cuda",
}
XGB_CPU_PARAMS: dict[str, str] = {
    "tree_method": "hist",
    "device": "cpu",
}


def _cuda_device_likely_available() -> bool:
    """Heurística leve: PyTorch CUDA ou presença de ``nvidia-smi`` no PATH."""
    try:
        import torch

        return bool(torch.cuda.is_available())
    except Exception:
        pass
    return shutil.which("nvidia-smi") is not None


def resolve_xgboost_extra_params() -> dict[str, Any]:
    """Retorna kwargs extras para :class:`xgboost.XGBClassifier` (GPU ou CPU).

    Ordem: variável ``TCC_XGB_DEVICE`` (cpu/cuda/auto) → build CUDA do XGBoost → GPU
    visível. Sem CUDA compilado ou sem GPU provável, usa CPU para o pipeline não
    quebrar em laptops/CI.
    """
    env = os.environ.get("TCC_XGB_DEVICE", "").strip().lower()
    if env in ("cpu", "0", "false", "no", "off"):
        return dict(XGB_CPU_PARAMS)
    if env in ("cuda", "gpu", "1", "true", "yes", "on"):
        return dict(XGB_GPU_PARAMS)

    if not USE_GPU:
        return dict(XGB_CPU_PARAMS)

    try:
        import xgboost as xgb

        bi = xgb.build_info()
        if not isinstance(bi, dict) or not bi.get("USE_CUDA"):
            return dict(XGB_CPU_PARAMS)
    except Exception:
        return dict(XGB_CPU_PARAMS)

    if _cuda_device_likely_available():
        return dict(XGB_GPU_PARAMS)
    return dict(XGB_CPU_PARAMS)


# Features preditoras PEARLS (whitelist) — ordem canônica em src/pearls/groups.py
