"""Artefatos para reprodutibilidade de execuções do orquestrador."""

from __future__ import annotations

import hashlib
import json
import os
import pickle
import platform
import sys
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path
from typing import Any, Mapping

import numpy as np
import pandas as pd

from src.modeling.config import DATA_PATH, PROJECT_ROOT, resolve_xgboost_extra_params
from src.modeling.orchestration.artifacts import save_orchestration_json

ARTIFACT_SCHEMA_VERSION = "1"

PACKAGE_VERSION_NAMES = (
    "numpy",
    "pandas",
    "scikit-learn",
    "imbalanced-learn",
    "optuna",
    "xgboost",
    "shap",
    "pyarrow",
)

REPRODUCIBILITY_ENV_VARS = (
    "PYTHONHASHSEED",
    "TCC_XGB_DEVICE",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
)


def sha256_file(path: Path | str, *, chunk_size: int = 1024 * 1024) -> str:
    """Calcula SHA-256 de um arquivo local."""
    file_path = Path(path)
    digest = hashlib.sha256()
    with file_path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def save_pickle_artifact(obj: Any, path: Path | str) -> Path:
    """Serializa um objeto Python em pickle."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("wb") as handle:
        pickle.dump(obj, handle, protocol=pickle.HIGHEST_PROTOCOL)
    return out


def load_pickle_artifact(path: Path | str) -> Any:
    """Carrega um objeto Python serializado em pickle."""
    with Path(path).open("rb") as handle:
        return pickle.load(handle)


def save_dataframe_artifact(df: pd.DataFrame, path: Path | str) -> Path:
    """Salva um DataFrame em parquet preservando o índice."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out, index=True)
    return out


def save_series_artifact(series: pd.Series, path: Path | str, *, name: str) -> Path:
    """Salva uma Series em parquet preservando o índice."""
    safe_series = series.copy()
    safe_series.name = safe_series.name or name
    return save_dataframe_artifact(safe_series.to_frame(), path)


def load_series_artifact(path: Path | str) -> pd.Series:
    """Carrega uma Series salva por :func:`save_series_artifact`."""
    df = pd.read_parquet(path)
    if df.shape[1] != 1:
        raise ValueError(
            f"Esperada uma única coluna em {path!s}; obtido {df.shape[1]}."
        )
    return df.iloc[:, 0]


def _series_from_any(values: Any, *, index: pd.Index, name: str) -> pd.Series:
    if isinstance(values, pd.Series):
        out = values.copy()
        out.name = out.name or name
        return out
    return pd.Series(np.asarray(values), index=index, name=name)


def _prediction_frame(
    X: pd.DataFrame,
    y: pd.Series,
    y_probs: np.ndarray,
    *,
    threshold: float,
) -> pd.DataFrame:
    out = X.copy()
    probs = np.asarray(y_probs, dtype=float)
    out["__target__"] = np.asarray(y).astype(int)
    out["__y_prob__"] = probs
    out["__threshold__"] = float(threshold)
    out["__y_pred__"] = (probs >= float(threshold)).astype(int)
    return out


def _package_versions() -> dict[str, str | None]:
    versions: dict[str, str | None] = {}
    for package_name in PACKAGE_VERSION_NAMES:
        try:
            versions[package_name] = metadata.version(package_name)
        except metadata.PackageNotFoundError:
            versions[package_name] = None
    return versions


def _optional_sha256(path: Path) -> str | None:
    if not path.is_file():
        return None
    return sha256_file(path)


def _relative_artifact_paths(
    paths: Mapping[str, Path],
    *,
    base_dir: Path,
) -> dict[str, str]:
    return {
        name: path.relative_to(base_dir).as_posix()
        for name, path in sorted(paths.items())
    }


def _hashes_for_paths(
    paths: Mapping[str, Path],
    *,
    base_dir: Path,
) -> dict[str, str]:
    return {
        path.relative_to(base_dir).as_posix(): sha256_file(path)
        for path in sorted(paths.values())
        if path.is_file()
    }


def runtime_reproducibility_manifest(
    *,
    result: Mapping[str, Any],
    file_hashes: Mapping[str, str],
) -> dict[str, Any]:
    """Monta metadados de ambiente e hashes dos arquivos salvos."""
    uv_lock_path = PROJECT_ROOT / "uv.lock"
    source_data_path = DATA_PATH

    return {
        "artifact_schema_version": ARTIFACT_SCHEMA_VERSION,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "python": {
            "version": sys.version,
            "executable": sys.executable,
        },
        "platform": {
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
            "processor": platform.processor(),
        },
        "packages": _package_versions(),
        "environment": {
            name: os.environ.get(name) for name in REPRODUCIBILITY_ENV_VARS
        },
        "xgboost_extra_params": resolve_xgboost_extra_params(),
        "project": {
            "root": str(PROJECT_ROOT),
            "uv_lock_sha256": _optional_sha256(uv_lock_path),
            "source_data_path": str(source_data_path),
            "source_data_sha256": _optional_sha256(source_data_path),
        },
        "run": {
            "scenario_id": result.get("scenario_id"),
            "model_name": result.get("model_name"),
            "threshold_metric": result.get("threshold_metric"),
            "orchestration_mode": result.get("orchestration_mode"),
            "random_state": result.get("random_state"),
            "n_trials": result.get("n_trials"),
            "threshold": result.get("threshold"),
            "best_params": result.get("best_params"),
            "splits": result.get("splits"),
            "selected_trial_number": result.get("selected_trial_number"),
            "selected_trial_value": result.get("selected_trial_value"),
            "study_best_value": result.get("study_best_value"),
        },
        "files_sha256": dict(sorted(file_hashes.items())),
    }


def save_reproducibility_bundle(
    *,
    output_dir: Path | str,
    result: Mapping[str, Any],
    model_for_threshold: Any,
    model_final: Any,
    X_train: pd.DataFrame,
    y_train: pd.Series,
    X_test: pd.DataFrame,
    y_test: pd.Series,
    X_fit: pd.DataFrame,
    y_fit: pd.Series,
    X_val: pd.DataFrame,
    y_val: pd.Series,
    y_probs_val: np.ndarray,
    y_probs_test: np.ndarray,
    threshold: float,
) -> dict[str, Any]:
    """Salva modelos, splits, predições completas e manifesto da execução.

    O bundle é organizado por métrica de limiar para preservar exatamente o
    pipeline escolhido por aquela execução do Optuna.
    """
    base_dir = Path(output_dir)
    metric = str(result["threshold_metric"])
    bundle_dir = base_dir / "reproducibility" / metric
    models_dir = bundle_dir / "models"
    data_dir = bundle_dir / "data"
    predictions_dir = bundle_dir / "predictions"

    y_train_ser = _series_from_any(y_train, index=X_train.index, name="target")
    y_test_ser = _series_from_any(y_test, index=X_test.index, name="target")
    y_fit_ser = _series_from_any(y_fit, index=X_fit.index, name="target")
    y_val_ser = _series_from_any(y_val, index=X_val.index, name="target")

    paths: dict[str, Path] = {
        "model_final": save_pickle_artifact(
            model_final, models_dir / "model_final.pkl"
        ),
        "model_for_threshold": save_pickle_artifact(
            model_for_threshold, models_dir / "model_for_threshold.pkl"
        ),
        "X_train": save_dataframe_artifact(X_train, data_dir / "X_train.parquet"),
        "y_train": save_series_artifact(
            y_train_ser, data_dir / "y_train.parquet", name="target"
        ),
        "X_test": save_dataframe_artifact(X_test, data_dir / "X_test.parquet"),
        "y_test": save_series_artifact(
            y_test_ser, data_dir / "y_test.parquet", name="target"
        ),
        "X_fit": save_dataframe_artifact(X_fit, data_dir / "X_fit.parquet"),
        "y_fit": save_series_artifact(
            y_fit_ser, data_dir / "y_fit.parquet", name="target"
        ),
        "X_val": save_dataframe_artifact(X_val, data_dir / "X_val.parquet"),
        "y_val": save_series_artifact(
            y_val_ser, data_dir / "y_val.parquet", name="target"
        ),
        "validation_predictions": save_dataframe_artifact(
            _prediction_frame(
                X_val,
                y_val_ser,
                y_probs_val,
                threshold=threshold,
            ),
            predictions_dir / "validation_predictions.parquet",
        ),
        "test_predictions": save_dataframe_artifact(
            _prediction_frame(
                X_test,
                y_test_ser,
                y_probs_test,
                threshold=threshold,
            ),
            predictions_dir / "test_predictions.parquet",
        ),
    }

    file_hashes = _hashes_for_paths(paths, base_dir=base_dir)
    manifest = runtime_reproducibility_manifest(
        result=result,
        file_hashes=file_hashes,
    )
    manifest_path = bundle_dir / "manifest.json"
    save_orchestration_json(manifest_path, manifest)
    paths["manifest"] = manifest_path

    return {
        "bundle_dir": str(bundle_dir),
        "paths": _relative_artifact_paths(paths, base_dir=base_dir),
    }


def load_reproducibility_bundle(bundle_dir: Path | str) -> dict[str, Any]:
    """Carrega modelos, splits, predições e manifesto de um bundle salvo."""
    base_dir = Path(bundle_dir)
    manifest_path = base_dir / "manifest.json"
    with manifest_path.open("r", encoding="utf-8") as handle:
        manifest = json.load(handle)

    return {
        "bundle_dir": base_dir,
        "manifest": manifest,
        "model_final": load_pickle_artifact(base_dir / "models" / "model_final.pkl"),
        "model_for_threshold": load_pickle_artifact(
            base_dir / "models" / "model_for_threshold.pkl"
        ),
        "X_train": pd.read_parquet(base_dir / "data" / "X_train.parquet"),
        "y_train": load_series_artifact(base_dir / "data" / "y_train.parquet"),
        "X_fit": pd.read_parquet(base_dir / "data" / "X_fit.parquet"),
        "y_fit": load_series_artifact(base_dir / "data" / "y_fit.parquet"),
        "X_val": pd.read_parquet(base_dir / "data" / "X_val.parquet"),
        "y_val": load_series_artifact(base_dir / "data" / "y_val.parquet"),
        "X_test": pd.read_parquet(base_dir / "data" / "X_test.parquet"),
        "y_test": load_series_artifact(base_dir / "data" / "y_test.parquet"),
        "validation_predictions": pd.read_parquet(
            base_dir / "predictions" / "validation_predictions.parquet"
        ),
        "test_predictions": pd.read_parquet(
            base_dir / "predictions" / "test_predictions.parquet"
        ),
    }
