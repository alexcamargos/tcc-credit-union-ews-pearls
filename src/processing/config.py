"""Configuração de caminhos e artefatos do pipeline estrutural."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


@dataclass(slots=True)
class ProcessingPaths:
    """Caminhos usados pelo pipeline estrutural de datasets.

    Args:
        base_dir: Raiz do projeto ou pasta equivalente contendo ``data/raw``.
    """

    base_dir: Path = PROJECT_ROOT
    raw_dir: Path = field(init=False)
    intermediary_dir: Path = field(init=False)
    processed_dir: Path = field(init=False)
    resumo_path: Path = field(init=False)
    bp_path: Path = field(init=False)
    dre_path: Path = field(init=False)
    discontinued_path: Path = field(init=False)
    modeling_output_path: Path = field(init=False)
    financial_features_output_path: Path = field(init=False)

    def __post_init__(self) -> None:
        self.base_dir = Path(self.base_dir)
        self.raw_dir = self.base_dir / "data" / "raw"
        self.intermediary_dir = self.base_dir / "data" / "intermediary"
        self.processed_dir = self.base_dir / "data" / "processed"
        self.resumo_path = self.raw_dir / "b3s_resumo_financeiro.parquet"
        self.bp_path = self.raw_dir / "b3s_balanco_patrimonial.parquet"
        self.dre_path = self.raw_dir / "b3s_demonstracao_resultado.parquet"
        self.discontinued_path = self.raw_dir / "cooperativas_descontinuadas.csv"
        self.modeling_output_path = self.intermediary_dir / "dataset_modelagem.parquet"
        self.financial_features_output_path = (
            self.processed_dir / "dataset_financial_features.parquet"
        )


@dataclass(frozen=True, slots=True)
class ProcessingOutputs:
    """Artefatos gerados pelo pipeline de processamento.

    Attributes:
        modeling_path: Caminho do parquet estrutural intermediário.
        financial_features_path: Caminho do parquet de atributos financeiros.
    """

    modeling_path: Path
    financial_features_path: Path
