"""Persistência de resultados do orquestrador."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import numpy as np

# Segmento seguro para nome de arquivo (threshold_metric)
_METRIC_FILE_RE = re.compile(r"[^a-z0-9_]+", re.IGNORECASE)


def orchestration_result_filename(threshold_metric: str) -> str:
    """Nome do JSON gravado em ``output_dir``: ``result_{métrica}.json``."""
    raw = str(threshold_metric).strip().lower()
    safe = _METRIC_FILE_RE.sub("_", raw).strip("_") or "metric"
    return f"result_{safe}.json"


def effective_orchestration_scenario_id(
    scenario_id: str,
    threshold_metric: str,
    *,
    use_full_train_in_optuna: bool = False,
) -> str:
    """ID de cenário no resultado: ``{scenario_id}_{threshold_metric}``; sufixo ``_c`` no modo C."""
    base = str(scenario_id).strip()
    m = str(threshold_metric).strip().lower()
    out = f"{base}_{m}"
    if use_full_train_in_optuna:
        return f"{out}_c"
    return out


def _jsonable(obj: Any) -> Any:
    if obj is None or isinstance(obj, (bool, str)):
        return obj
    if isinstance(obj, Path):
        return str(obj)
    if isinstance(obj, (int, np.integer)):
        return int(obj)
    if isinstance(obj, (np.floating, float)):
        if isinstance(obj, float) and (np.isnan(obj) or np.isinf(obj)):
            return None
        return float(obj)
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, dict):
        return {str(k): _jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_jsonable(x) for x in obj]
    return str(obj)


def save_orchestration_json(path: Path, payload: dict[str, Any]) -> None:
    """Grava dicionário de resultado em JSON (tipos numpy/path seguros)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(_jsonable(payload), f, indent=2, ensure_ascii=False)
