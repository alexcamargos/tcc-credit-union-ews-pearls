"""CLI para rodar orquestração de modelos e comparação sem notebooks."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable

from src.modeling.config import DATE_COL, TARGET_COL
from src.modeling.data.loader import BaseDataLoader
from src.modeling.evaluation.metric_names import THRESHOLD_METRIC_CHOICES
from src.modeling.features.reduction import ReductionConfig
from src.modeling.orchestration import (
    OrchestrationConfig,
    run_scenario,
    runs_to_dataframe,
)
from src.modeling.orchestration.registry import list_registered_models
from src.pearls.groups import normalize_pearls_groups

DEFAULT_OUTPUT_ROOT = Path("notebook/03_modeling/03.2_pearls_orchestration/outputs")
DEFAULT_NON_GAM_MODELS = ["logistic", "tree", "random_forest", "xgboost"]
DEFAULT_GAM_FAST_REDUCTION = ReductionConfig(
    enabled=True,
    strategy="pca",
    grouping="pearls_groups",
    n_components={"P": 1, "E": 2, "A": 1, "R": 2, "L": 1, "S": 2, "default": 1},
    correlation_threshold=0.90,
    max_features_to_keep={"P": 2, "E": 3, "A": 2, "R": 4, "L": 2, "S": 3, "default": 2},
    groups=("P", "E", "A", "R", "L", "S"),
)

MODEL_FOLDER_MAP: dict[str, str] = {
    "logistic": "logistic_regression",
    "tree": "tree",
    "random_forest": "random_forest",
    "gam": "gam",
    "xgboost": "xgboost",
}

MODEL_SCENARIO_MAP: dict[str, str] = {
    "logistic": "pearls_logistic_regression",
    "tree": "pearls_decision_tree",
    "random_forest": "pearls_random_forest",
    "gam": "pearls_gam",
    "xgboost": "pearls_xgboost",
}


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Executa orquestração de múltiplos algoritmos/métricas e consolida "
            "resultados (result_*.json) sem notebook."
        )
    )
    parser.add_argument(
        "--dataset",
        type=Path,
        default=None,
        help="Caminho do parquet de entrada. Se omitido, usa DATA_PATH do projeto.",
    )
    parser.add_argument(
        "--models",
        nargs="+",
        default=["all"],
        help=(
            "Modelos a executar (chaves do registry). Use 'all' para todos os modelos "
            "padrão, exceto GAM. O modelo 'gam' só roda quando informado explicitamente."
        ),
    )
    parser.add_argument(
        "--threshold-metrics",
        nargs="+",
        default=["f1"],
        help=(
            "Métricas de calibração de limiar aplicadas a todos os modelos "
            "(ex.: f1 mcc recall cost)."
        ),
    )
    parser.add_argument(
        "--model-threshold-metrics",
        nargs="*",
        default=None,
        metavar="MODEL:METRIC1,METRIC2",
        help=(
            "Override por modelo. Ex.: "
            "--model-threshold-metrics logistic:f1,mcc xgboost:f1,cost"
        ),
    )
    parser.add_argument(
        "--output-root",
        type=Path,
        default=DEFAULT_OUTPUT_ROOT,
        help=(
            "Pasta raiz dos outputs. Cada modelo grava em output-root/<subpasta-do-modelo>/."
        ),
    )
    parser.add_argument(
        "--n-trials",
        type=int,
        default=50,
        help="Número de trials do Optuna por execução.",
    )
    parser.add_argument("--random-state", type=int, default=42)
    parser.add_argument(
        "--fast-mode",
        action="store_true",
        help="Ativa modo A (CV clássica no tuning, limiar calibrado após melhor trial).",
    )
    parser.add_argument(
        "--n-val-quarters",
        type=int,
        default=2,
        help="Quantidade de trimestres finais para validação temporal do limiar.",
    )
    parser.add_argument(
        "--val-gap-quarters",
        type=int,
        default=None,
        help="Gap (purge) entre treino de ajuste e validação temporal.",
    )
    parser.add_argument("--threshold-beta", type=float, default=2.0)
    parser.add_argument("--cost-ratio", type=float, default=10.0)
    parser.add_argument(
        "--gam-fast-profile",
        action="store_true",
        help=(
            "Preset para o modelo GAM com redução por grupos PEARLS usando correlação "
            "e espaço de hiperparâmetros mais estreito."
        ),
    )
    parser.add_argument(
        "--reduction-strategy",
        type=str,
        choices=("pca",),
        default=None,
        help="Ativa redução de dimensionalidade no pipeline. Atualmente: pca.",
    )
    parser.add_argument(
        "--reduction-grouping",
        type=str,
        choices=("global", "pearls_groups"),
        default="global",
        help="Agrupamento da redução: global ou por grupos PEARLS.",
    )
    parser.add_argument(
        "--reduction-components",
        type=str,
        default=None,
        help=(
            "Número de componentes do PCA. Aceita valor único ('8' ou '0.95') "
            "ou mapa por bloco ('P:1,E:2,R:2,default:1')."
        ),
    )
    parser.add_argument(
        "--reduction-max-features",
        type=str,
        default=None,
        help=(
            "Máximo de variáveis mantidas antes do PCA. Aceita valor único ('12') "
            "ou mapa por bloco ('P:2,E:3,default:2')."
        ),
    )
    parser.add_argument(
        "--reduction-correlation-threshold",
        type=float,
        default=None,
        help="Se definido, aplica filtro por correlação absoluta antes do PCA.",
    )
    parser.add_argument(
        "--reduction-groups",
        nargs="+",
        default=None,
        help="Quando grouping=pearls_groups, restringe a redução aos grupos informados.",
    )
    parser.add_argument(
        "--cv-scoring",
        type=str,
        default="f1",
        help="Métrica de CV usada no fast-mode.",
    )
    parser.add_argument(
        "--score-aggregation",
        type=str,
        choices=("mean", "median"),
        default="mean",
    )
    parser.add_argument(
        "--save-study-pickle",
        action="store_true",
        help="Salva study.pkl em cada pasta de modelo.",
    )
    parser.add_argument(
        "--save-reproducibility-artifacts",
        action="store_true",
        help=(
            "Salva, por métrica, os pipelines ajustados, splits completos, "
            "predições completas e manifesto com hashes/ambiente."
        ),
    )
    parser.add_argument(
        "--comparison-csv",
        type=Path,
        default=None,
        help="Se definido, grava a consolidação runs_to_dataframe nesse CSV.",
    )
    parser.add_argument(
        "--continue-on-error",
        action="store_true",
        help="Continua para próximas combinações se algum cenário falhar.",
    )
    return parser


def _normalize_metrics(metrics: Iterable[str]) -> list[str]:
    out: list[str] = []
    for metric in metrics:
        m = str(metric).strip().lower()
        if m == "all":
            for candidate in sorted(THRESHOLD_METRIC_CHOICES):
                if candidate not in out:
                    out.append(candidate)
            continue
        if m not in THRESHOLD_METRIC_CHOICES:
            valid = ", ".join(sorted(THRESHOLD_METRIC_CHOICES))
            raise ValueError(f"Métrica inválida: {metric!r}. Opções: all, {valid}")
        if m not in out:
            out.append(m)
    return out


def _parse_model_metric_overrides(
    items: list[str] | None,
    *,
    valid_models: set[str],
) -> dict[str, list[str]]:
    if not items:
        return {}
    out: dict[str, list[str]] = {}
    for item in items:
        raw = str(item).strip()
        if ":" not in raw:
            raise ValueError(
                f"Formato inválido em override: {item!r}. Use MODEL:METRIC1,METRIC2"
            )
        model, metrics_csv = raw.split(":", maxsplit=1)
        model = model.strip()
        if model not in valid_models:
            raise ValueError(f"Modelo inválido no override: {model!r}")
        metrics = [x.strip() for x in metrics_csv.split(",") if x.strip()]
        if not metrics:
            raise ValueError(f"Nenhuma métrica informada em override: {item!r}")
        out[model] = _normalize_metrics(metrics)
    return out


def _scenario_base_for_model(model_name: str) -> str:
    return MODEL_SCENARIO_MAP.get(model_name, f"pearls_{model_name}")


def _output_dir_for_model(output_root: Path, model_name: str) -> Path:
    return output_root / MODEL_FOLDER_MAP.get(model_name, model_name)


def _parse_scalar_or_mapping(raw: str | None, *, value_type: type[int] | type[float]):
    if raw is None:
        return None
    text = raw.strip()
    if not text:
        return None
    if ":" not in text:
        return value_type(text)

    out: dict[str, int | float] = {}
    for item in text.split(","):
        chunk = item.strip()
        if not chunk:
            continue
        if ":" not in chunk:
            raise ValueError(
                f"Formato inválido em {raw!r}. Use valor único ou CHAVE:VALOR separado por vírgulas."
            )
        key, value = chunk.split(":", maxsplit=1)
        out[key.strip()] = value_type(value.strip())
    return out


def _resolve_models(raw_models: list[str], registered: set[str]) -> list[str]:
    resolved: list[str] = []
    for raw in raw_models:
        model = raw.strip()
        if model == "all":
            for default_model in DEFAULT_NON_GAM_MODELS:
                if default_model in registered and default_model not in resolved:
                    resolved.append(default_model)
            continue
        if model not in resolved:
            resolved.append(model)
    return resolved


def _build_reduction_config(args: argparse.Namespace) -> ReductionConfig | None:
    if args.reduction_strategy is None:
        if args.gam_fast_profile:
            return DEFAULT_GAM_FAST_REDUCTION
        return None

    groups = None
    if args.reduction_groups:
        groups = tuple(normalize_pearls_groups(args.reduction_groups))

    return ReductionConfig(
        enabled=True,
        strategy=args.reduction_strategy,
        grouping=args.reduction_grouping,
        n_components=(
            _parse_scalar_or_mapping(args.reduction_components, value_type=float)
            if args.reduction_components is not None
            else 0.95
        ),
        correlation_threshold=args.reduction_correlation_threshold,
        max_features_to_keep=_parse_scalar_or_mapping(
            args.reduction_max_features,
            value_type=int,
        ),
        groups=groups,
    )


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    registered = set(list_registered_models())
    models = _resolve_models(args.models, registered)
    invalid_models = [m for m in models if m not in registered]
    if invalid_models:
        parser.error(
            f"Modelos inválidos: {invalid_models}. Opções: {sorted(registered)}"
        )

    default_metrics = _normalize_metrics(args.threshold_metrics)
    model_metric_overrides = _parse_model_metric_overrides(
        args.model_threshold_metrics,
        valid_models=registered,
    )
    reduction_config = _build_reduction_config(args)

    loader = (
        BaseDataLoader(args.dataset) if args.dataset is not None else BaseDataLoader()
    )
    df = loader.load_data(only_pearls=True)
    X = df.drop(columns=[TARGET_COL], errors="ignore")
    y = df[TARGET_COL]

    output_root = args.output_root.resolve()
    output_root.mkdir(parents=True, exist_ok=True)

    errors: list[dict[str, str]] = []
    run_count = 0
    for model_name in models:
        metrics_for_model = model_metric_overrides.get(model_name, default_metrics)
        resolved_reduction_config = reduction_config
        if (
            args.gam_fast_profile
            and args.reduction_strategy is None
            and model_name != "gam"
        ):
            resolved_reduction_config = None
        for threshold_metric in metrics_for_model:
            cfg_kwargs = {
                "scenario_id": _scenario_base_for_model(model_name),
                "model_name": model_name,
                "n_trials": args.n_trials,
                "random_state": args.random_state,
                "fast_mode": args.fast_mode,
                "date_col": DATE_COL,
                "n_val_quarters": args.n_val_quarters,
                "threshold_metric": threshold_metric,
                "threshold_beta": args.threshold_beta,
                "cost_ratio": args.cost_ratio,
                "cv_scoring": args.cv_scoring,
                "score_aggregation": args.score_aggregation,
                "output_dir": _output_dir_for_model(output_root, model_name),
                "save_study_pickle": args.save_study_pickle,
                "save_reproducibility_artifacts": args.save_reproducibility_artifacts,
                "gam_fast_profile": bool(args.gam_fast_profile and model_name == "gam"),
                "reduction_config": resolved_reduction_config,
            }
            if args.val_gap_quarters is not None:
                cfg_kwargs["val_gap_quarters"] = args.val_gap_quarters

            try:
                cfg = OrchestrationConfig(**cfg_kwargs)
                result = run_scenario(cfg, X, y)
                run_count += 1
                print(
                    f"[OK] model={model_name} metric={threshold_metric} "
                    f"scenario_id={result.get('scenario_id')}"
                )
            except Exception as exc:  # noqa: BLE001
                msg = str(exc)
                errors.append(
                    {
                        "model_name": model_name,
                        "threshold_metric": threshold_metric,
                        "error": msg,
                    }
                )
                print(f"[ERRO] model={model_name} metric={threshold_metric}: {msg}")
                if not args.continue_on_error:
                    raise

    df_comp = runs_to_dataframe(output_root)
    print(
        f"\nExecuções concluídas: {run_count} | "
        f"linhas consolidadas: {len(df_comp)} em {output_root}"
    )
    if not df_comp.empty:
        print(
            "Modelos no consolidado:",
            ", ".join(
                sorted([str(x) for x in df_comp["model_name"].dropna().unique()])
            ),
        )

    if args.comparison_csv is not None:
        csv_path = args.comparison_csv.resolve()
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        df_comp.to_csv(csv_path, index=False)
        print(f"CSV de comparação salvo em: {csv_path}")

    if errors:
        print("\nFalhas registradas:")
        print(json.dumps(errors, ensure_ascii=False, indent=2))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
