"""Agregação e comparação de arquivos de resultado do orquestrador (``result*.json``)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Iterator

import pandas as pd


def iter_result_json_paths(root: Path, *, glob: str | None = None) -> Iterator[Path]:
    """Percorre ``root`` e devolve JSONs do orquestrador: ``result.json`` e ``result_*.json``.

    Se ``glob`` for informado, usa apenas esse padrão (compatível com buscas antigas).
    """
    if not root.is_dir():
        return
    if glob is not None:
        yield from sorted(root.glob(glob))
        return
    seen: set[str] = set()
    paths: list[Path] = []
    for pattern in ("**/result.json", "**/result_*.json"):
        paths.extend(root.glob(pattern))
    for p in sorted(paths, key=lambda x: str(x).lower()):
        key = str(p.resolve())
        if key not in seen:
            seen.add(key)
            yield p


def load_result_flat(path: Path) -> dict[str, Any]:
    """Carrega um arquivo de resultado (ex.: ``result_f1.json``) e achata para linha de tabela."""
    with path.open(encoding="utf-8") as f:
        data: dict[str, Any] = json.load(f)

    row: dict[str, Any] = {
        "result_path": str(path.resolve()),
        "run_folder": str(path.parent.resolve()),
        "result_schema_version": data.get("result_schema_version"),
        "scenario_id": data.get("scenario_id"),
        "model_name": data.get("model_name"),
        "fast_mode": data.get("fast_mode"),
        "threshold_metric": data.get("threshold_metric"),
        "threshold": data.get("threshold"),
        "validation_score_at_calibration": data.get("validation_score_at_calibration"),
        "study_best_value": data.get("study_best_value"),
        "study_best_value_note": data.get("study_best_value_note"),
        "n_trials": data.get("n_trials"),
        "generated_at_utc": data.get("generated_at_utc"),
    }

    tm = data.get("test_metrics") or {}
    for k, v in tm.items():
        row[f"test_{k}"] = v

    sp = data.get("splits") or {}
    for k, v in sp.items():
        row[f"split_{k}"] = v

    params = data.get("best_params")
    row["best_params_json"] = (
        json.dumps(params, sort_keys=True, ensure_ascii=False) if params else None
    )

    return row


def runs_to_dataframe(
    root: Path | str,
    *,
    glob: str | None = None,
) -> pd.DataFrame:
    """Consolida todos os arquivos de resultado sob ``root`` num único DataFrame.

    Por padrão inclui ``result.json`` (legado) e ``result_{métrica}.json``.
    Cada arquivo encontrado vira uma linha.
    Colunas típicas: ``model_name``, ``scenario_id``, ``test_roc_auc``, ``test_f1``,
    ``split_n_test``, etc., mais ``result_path`` para rastrear o arquivo.

    Args:
        root: Pasta raiz (ex.: ``notebook/.../outputs``).
        glob: Padrão glob opcional; o padrão ``None`` busca ``result.json`` e ``result_*.json``.

    Returns:
        DataFrame ordenado por ``generated_at_utc`` (quando existir) e ``model_name``.
    """
    root = Path(root)
    rows = [load_result_flat(p) for p in iter_result_json_paths(root, glob=glob)]
    if not rows:
        return pd.DataFrame()

    df = pd.DataFrame(rows)
    sort_cols = [
        c for c in ("generated_at_utc", "model_name", "scenario_id") if c in df.columns
    ]
    if sort_cols:
        df = df.sort_values(by=sort_cols, kind="stable").reset_index(drop=True)
    return df


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Agrega arquivos result*.json do orquestrador numa tabela (stdout e opcionalmente CSV).",
    )
    parser.add_argument(
        "root",
        type=Path,
        nargs="?",
        default=None,
        help="Pasta que contém subpastas com result*.json (ex.: outputs do notebook).",
    )
    parser.add_argument(
        "--csv",
        type=Path,
        default=None,
        help="Se definido, grava a tabela neste caminho CSV.",
    )
    args = parser.parse_args()
    if args.root is None:
        parser.error(
            "Informe a pasta root ou use: python -m src.modeling.orchestration.comparison <pasta>"
        )

    df = runs_to_dataframe(args.root)
    if df.empty:
        print(f"Nenhum arquivo result*.json encontrado em {args.root.resolve()!s}")
        return

    # Colunas principais primeiro para leitura no terminal
    preferred = [
        "model_name",
        "scenario_id",
        "result_schema_version",
        "test_roc_auc",
        "test_average_precision",
        "test_f1",
        "test_precision",
        "test_recall",
        "test_mcc",
        "test_optimization_metric_on_test",
        "test_optimization_metric_name",
        "threshold",
        "validation_score_at_calibration",
        "split_n_test",
        "generated_at_utc",
        "result_path",
    ]
    cols = [c for c in preferred if c in df.columns]
    rest = [c for c in df.columns if c not in cols]
    df = df[cols + rest]

    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", None)
    pd.set_option("display.max_colwidth", 80)
    print(df.to_string(index=False))

    if args.csv is not None:
        args.csv.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(args.csv, index=False)
        print(f"\nCSV gravado em: {args.csv.resolve()}")


if __name__ == "__main__":
    main()
