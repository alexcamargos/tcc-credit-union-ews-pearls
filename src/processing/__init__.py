"""Pipeline versionado para construir datasets estruturais do projeto."""

from .build_final_dataset import build_modeling_dataset
from .config import ProcessingOutputs, ProcessingPaths
from .feature_engineering import build_financial_feature_dataset
from .pipeline import run_processing_pipeline

__all__ = [
    "ProcessingOutputs",
    "ProcessingPaths",
    "build_modeling_dataset",
    "build_financial_feature_dataset",
    "run_processing_pipeline",
]
