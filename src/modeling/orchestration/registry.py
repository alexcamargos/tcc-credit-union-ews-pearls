"""Registro de modelos (builder + espaço de hiperparâmetros Optuna)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict

import optuna

ModelBuilder = Callable[[Dict[str, Any] | None], Any]
ParamSpaceFn = Callable[[optuna.Trial], Dict[str, Any]]


@dataclass(frozen=True)
class RegisteredModel:
    """Metadados de um modelo plugável no orquestrador."""

    key: str
    build: ModelBuilder
    param_space: ParamSpaceFn


def _load_registry() -> dict[str, RegisteredModel]:
    from src.modeling.models import gam, logistic, random_forest, tree, xgboost_wrapper

    return {
        "logistic": RegisteredModel(
            "logistic",
            logistic.build_standard_pipeline,
            logistic.get_param_space,
        ),
        "tree": RegisteredModel(
            "tree",
            tree.build_standard_pipeline,
            tree.get_param_space,
        ),
        "random_forest": RegisteredModel(
            "random_forest",
            random_forest.build_standard_pipeline,
            random_forest.get_param_space,
        ),
        "xgboost": RegisteredModel(
            "xgboost",
            xgboost_wrapper.build_standard_pipeline,
            xgboost_wrapper.get_param_space,
        ),
        "gam": RegisteredModel(
            "gam",
            gam.build_standard_pipeline,
            gam.get_param_space,
        ),
    }


MODEL_REGISTRY: dict[str, RegisteredModel] = _load_registry()


def get_registered_model(name: str) -> RegisteredModel:
    """Resolve nome → :class:`RegisteredModel`."""
    if name not in MODEL_REGISTRY:
        keys = ", ".join(sorted(MODEL_REGISTRY))
        raise KeyError(f"Modelo desconhecido: {name!r}. Opções: {keys}")
    return MODEL_REGISTRY[name]


def list_registered_models() -> list[str]:
    """Lista chaves registradas (ordenadas)."""
    return sorted(MODEL_REGISTRY.keys())
