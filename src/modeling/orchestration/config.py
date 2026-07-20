"""Configuração do orquestrador (tuning + limiar)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal, Optional, Self

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from src.modeling.config import DATE_COL
from src.modeling.config import INSOLVENCY_IDENTIFICATION_QUARTERS
from src.modeling.evaluation.metric_names import (
    CV_SCORING_CHOICES,
    THRESHOLD_METRIC_CHOICES,
)
from src.modeling.features.reduction import ReductionConfig


class OrchestrationConfig(BaseModel):
    """Parâmetros de um cenário de experimento reproduzível."""

    scenario_id: str = Field(default="default", description="Identificador do cenário.")
    model_name: str = Field(
        ...,
        description="Chave em :data:`src.modeling.orchestration.registry.MODEL_REGISTRY`.",
    )
    n_trials: int = Field(default=50, ge=1, description="Trials Optuna.")
    random_state: int = Field(
        default=42, description="Semente para estimadores que usam."
    )
    fast_mode: bool = Field(
        default=False,
        description=(
            "Se True, modo A: CV clássica (limiar implícito 0,5 no scorer) em treino de ajuste; "
            "limiar calibrado só após o melhor trial. Se False, modo B (padrão): cada trial "
            "maximiza a métrica de limiar no conjunto de validação temporal. Incompatível com "
            "use_full_train_in_optuna (modo C)."
        ),
    )
    use_full_train_in_optuna: bool = Field(
        default=False,
        description=(
            "Modo C: quando True e fast_mode=False, cada trial do Optuna faz fit em (X_train, y_train) "
            "inteiro — mesmo tamanho do modelo final — e pontua na métrica de limiar em (X_val, y_val). "
            "EXPERIMENTAL e não recomendado para avaliação principal, pois X_val fica contido "
            "em X_train durante o tuning. Mantido desativado por padrão. Incompatível com fast_mode."
        ),
    )
    date_col: str = Field(
        default=DATE_COL, description="Coluna de data para splits temporais."
    )
    n_val_quarters: int = Field(
        default=2,
        ge=1,
        description="Trimestres finais do treino reservados à validação (limiar / modo B).",
    )
    val_gap_quarters: int = Field(
        default=INSOLVENCY_IDENTIFICATION_QUARTERS,
        ge=0,
        description=(
            "Trimestres purgados entre ajuste e validação temporal para calibração "
            "de limiar."
        ),
    )
    cv_scoring: str = Field(
        default="f1",
        description="Métrica do `cross_val_score` no fast_mode (ex.: f1, f2, pr_auc, mcc).",
    )
    threshold_metric: str = Field(
        default="mcc",
        description="Métrica em :func:`optimize_threshold` (validação e relatório final).",
    )
    threshold_beta: float = Field(
        default=2.0, description="Beta para fbeta / F-beta no limiar."
    )
    cost_ratio: float = Field(
        default=10.0,
        description="Razão FN:FP quando threshold_metric == 'cost'.",
    )
    score_aggregation: Literal["mean", "median"] = Field(
        default="mean",
        description="Agregação dos folds no fast_mode (vide :func:`optimize_hyperparameters`).",
    )
    cv_override: Optional[Any] = Field(
        default=None,
        description=(
            "Validador sklearn (`BaseCrossValidator`) para o fast_mode. "
            "None = :class:`~src.modeling.data.split.WalkForwardPurgedSplit`."
        ),
    )
    output_dir: Optional[Path] = Field(
        default=None,
        description=(
            "Se definido, cria a pasta (se preciso) e grava "
            "``result_{threshold_metric}.json`` (e opcionalmente study.pkl)."
        ),
    )
    save_study_pickle: bool = Field(
        default=False,
        description="Se True e output_dir definido, salva o optuna.Study em study.pkl.",
    )
    save_reproducibility_artifacts: bool = Field(
        default=False,
        description=(
            "Se True, salva modelos ajustados, splits completos, predições e "
            "manifesto de ambiente por métrica. Requer output_dir."
        ),
    )
    reduction_config: ReductionConfig | None = Field(
        default=None,
        description="Configuração opcional de redução de dimensionalidade no pipeline.",
    )
    gam_fast_profile: bool = Field(
        default=False,
        description=(
            "Se True e model_name='gam', usa redução padrão mais agressiva "
            "na CLI e um espaço de hiperparâmetros mais estreito para reduzir custo."
        ),
    )

    model_config = ConfigDict(extra="forbid", arbitrary_types_allowed=True)

    @model_validator(mode="after")
    def _fast_mode_incompatible_with_mode_c(self) -> Self:
        if self.fast_mode and self.use_full_train_in_optuna:
            raise ValueError(
                "use_full_train_in_optuna (modo C) é incompatível com fast_mode=True (modo A)."
            )
        if self.save_reproducibility_artifacts and self.output_dir is None:
            raise ValueError(
                "save_reproducibility_artifacts=True requer output_dir definido."
            )
        return self

    @field_validator("threshold_metric")
    @classmethod
    def _validate_threshold_metric(cls, v: str) -> str:
        s = v.lower().strip()
        if s not in THRESHOLD_METRIC_CHOICES:
            raise ValueError(
                f"threshold_metric deve ser um de {sorted(THRESHOLD_METRIC_CHOICES)}"
            )
        return s

    @field_validator("cv_scoring")
    @classmethod
    def _validate_cv_scoring(cls, v: str) -> str:
        s = v.lower().strip()
        if s not in CV_SCORING_CHOICES:
            raise ValueError(f"cv_scoring deve ser um de {sorted(CV_SCORING_CHOICES)}")
        return s
