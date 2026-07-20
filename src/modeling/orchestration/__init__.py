"""Orquestrador de tuning + calibração de limiar."""

from src.modeling.orchestration.config import OrchestrationConfig
from src.modeling.orchestration.registry import (
    get_registered_model,
    list_registered_models,
)
from src.modeling.orchestration.comparison import runs_to_dataframe
from src.modeling.orchestration.reproducibility import (
    load_reproducibility_bundle,
    save_reproducibility_bundle,
    sha256_file,
)
from src.modeling.orchestration.runner import run_scenario

__all__ = [
    "OrchestrationConfig",
    "get_registered_model",
    "list_registered_models",
    "run_scenario",
    "runs_to_dataframe",
    "load_reproducibility_bundle",
    "save_reproducibility_bundle",
    "sha256_file",
]
