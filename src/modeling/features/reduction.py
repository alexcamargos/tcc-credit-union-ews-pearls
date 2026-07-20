"""Redução de dimensionalidade para pipelines de modelagem."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.decomposition import PCA

from src.pearls.groups import PEARLS_GROUP_ORDER, pearls_feature_names_for_group


@dataclass(frozen=True)
class ReductionConfig:
    """Configuração da redução opcional de dimensionalidade."""

    enabled: bool = False
    strategy: str = "pca"
    grouping: str = "global"
    n_components: float | int | dict[str, float | int] = 0.95
    correlation_threshold: float | None = None
    max_features_to_keep: int | dict[str, int] | None = None
    groups: tuple[str, ...] | None = None


def _ensure_frame(X: Any) -> pd.DataFrame:
    """Converte a entrada para DataFrame sem alterar o objeto original."""
    if isinstance(X, pd.DataFrame):
        return X.copy()
    return pd.DataFrame(X)


def _validate_positive_int(value: int, label: str) -> None:
    if value <= 0:
        raise ValueError(f"{label} deve ser maior que zero.")


class PCAReducer(BaseEstimator, TransformerMixin):
    """Wrapper de PCA global mantido para compatibilidade retroativa."""

    def __init__(self, n_components: float | int = 0.95, random_state: int = 42):
        self.n_components = n_components
        self.random_state = random_state
        self.pca = PCA(n_components=self.n_components, random_state=self.random_state)

    def fit(self, X, y=None):
        """Ajusta o PCA global."""
        _ = y
        self.pca.fit(X)
        return self

    def transform(self, X):
        """Transforma os dados no espaço de componentes principais."""
        return self.pca.transform(X)

    def get_feature_names_out(self, input_features=None):
        """Retorna nomes sintéticos para os componentes do PCA."""
        _ = input_features
        return np.array([f"pca_{i}" for i in range(self.pca.n_components_)])


class ConfigurableFeatureReducer(BaseEstimator, TransformerMixin):
    """Aplica PCA global ou por grupos PEARLS com filtro opcional de correlação."""

    def __init__(self, config: ReductionConfig, random_state: int = 42):
        self.config = config
        self.random_state = random_state
        self._selected_columns: list[str] = []
        self._selected_columns_by_block: dict[str, list[str]] = {}
        self._transformers: dict[str, PCA | None] = {}
        self._feature_names_out: list[str] = []

    def fit(self, X, y=None):
        """Ajusta os filtros e transformadores de cada bloco de atributos."""
        _ = y
        frame = _ensure_frame(X)
        self._selected_columns = []
        self._selected_columns_by_block = {}
        self._transformers = {}
        self._feature_names_out = []

        if not self.config.enabled:
            self._selected_columns = list(frame.columns)
            self._feature_names_out = list(frame.columns)
            return self

        if self.config.strategy != "pca":
            raise ValueError(
                f"Estratégia de redução desconhecida: {self.config.strategy!r}. "
                "Atualmente apenas 'pca' é suportada."
            )

        for block_name, block_columns in self._resolve_blocks(frame.columns):
            selected_columns = self._select_columns_for_block(
                frame, block_name, block_columns
            )
            self._selected_columns_by_block[block_name] = selected_columns
            self._selected_columns.extend(selected_columns)

            n_components = self._resolve_n_components(block_name, len(selected_columns))
            transformer = self._build_transformer(frame[selected_columns], n_components)
            self._transformers[block_name] = transformer
            self._feature_names_out.extend(
                self._feature_names_for_block(
                    block_name=block_name,
                    columns=selected_columns,
                    transformer=transformer,
                )
            )
        return self

    def transform(self, X):
        """Transforma os dados preservando a ordem de blocos definida no ajuste."""
        frame = _ensure_frame(X)
        if not self.config.enabled:
            return frame[self._selected_columns].to_numpy(copy=True)

        transformed_blocks: list[np.ndarray] = []
        for block_name, selected_columns in self._selected_columns_by_block.items():
            block_frame = frame[selected_columns]
            transformer = self._transformers[block_name]
            if transformer is None:
                transformed_blocks.append(block_frame.to_numpy(copy=True))
            else:
                transformed_blocks.append(transformer.transform(block_frame))

        if not transformed_blocks:
            return np.empty((len(frame), 0))
        return np.hstack(transformed_blocks)

    def get_feature_names_out(self, input_features=None):
        """Retorna nomes finais dos atributos após redução."""
        _ = input_features
        return np.array(self._feature_names_out)

    def _resolve_blocks(self, columns: pd.Index) -> list[tuple[str, list[str]]]:
        """Resolve os blocos de colunas conforme agrupamento configurado."""
        if self.config.grouping == "global":
            return [("global", list(columns))]

        if self.config.grouping != "pearls_groups":
            raise ValueError(
                f"Grouping desconhecido: {self.config.grouping!r}. "
                "Use 'global' ou 'pearls_groups'."
            )

        requested_groups = self.config.groups or PEARLS_GROUP_ORDER
        blocks: list[tuple[str, list[str]]] = []
        seen_columns: set[str] = set()
        for group in requested_groups:
            group_columns = [
                name
                for name in pearls_feature_names_for_group(group)
                if name in columns
            ]
            if group_columns:
                blocks.append((str(group), group_columns))
                seen_columns.update(group_columns)

        remainder = [col for col in columns if col not in seen_columns]
        if remainder:
            blocks.append(("other", remainder))
        return blocks

    def _select_columns_for_block(
        self,
        frame: pd.DataFrame,
        block_name: str,
        columns: list[str],
    ) -> list[str]:
        """Seleciona colunas de um bloco antes da redução."""
        selected = list(columns)
        if self.config.correlation_threshold is not None:
            selected = self._apply_correlation_filter(
                frame[selected],
                threshold=float(self.config.correlation_threshold),
            )

        max_features = self._resolve_max_features(block_name, len(selected))
        if max_features is not None and len(selected) > max_features:
            variances = frame[selected].var(axis=0).sort_values(ascending=False)
            selected = list(variances.index[:max_features])

        if not selected:
            raise ValueError(
                f"A redução removeu todas as colunas do bloco {block_name!r}."
            )
        return selected

    def _apply_correlation_filter(
        self,
        frame: pd.DataFrame,
        threshold: float,
    ) -> list[str]:
        """Remove colunas altamente correlacionadas mantendo as de maior variância."""
        if not 0.0 < threshold < 1.0:
            raise ValueError("correlation_threshold deve estar entre 0 e 1.")
        if frame.shape[1] <= 1:
            return list(frame.columns)

        corr = frame.corr().abs()
        variances = frame.var(axis=0).sort_values(ascending=False)
        ordered = list(variances.index)
        selected: list[str] = []
        for candidate in ordered:
            if not selected:
                selected.append(candidate)
                continue
            if all(float(corr.loc[candidate, kept]) < threshold for kept in selected):
                selected.append(candidate)
        return selected

    def _resolve_block_value(
        self,
        raw: float | int | dict[str, float | int] | None,
        block_name: str,
    ) -> float | int | None:
        """Resolve valor escalar ou específico por bloco."""
        if raw is None:
            return None
        if isinstance(raw, dict):
            if block_name in raw:
                return raw[block_name]
            if "default" in raw:
                return raw["default"]
            return None
        return raw

    def _resolve_n_components(self, block_name: str, n_features: int) -> float | int:
        """Resolve a quantidade de componentes do PCA para um bloco."""
        value = self._resolve_block_value(self.config.n_components, block_name)
        if value is None:
            value = 0.95
        if isinstance(value, int):
            _validate_positive_int(value, "n_components")
            return min(value, n_features)
        if isinstance(value, float):
            if 0.0 < value <= 1.0:
                return value
            if value > 1.0 and value.is_integer():
                return min(int(value), n_features)
        raise ValueError(
            "n_components deve ser int positivo, float em (0, 1], ou dict por bloco."
        )

    def _resolve_max_features(self, block_name: str, n_features: int) -> int | None:
        """Resolve o limite de atributos mantidos antes do PCA."""
        value = self._resolve_block_value(self.config.max_features_to_keep, block_name)
        if value is None:
            return None
        value_int = int(value)
        _validate_positive_int(value_int, "max_features_to_keep")
        return min(value_int, n_features)

    def _build_transformer(
        self,
        frame: pd.DataFrame,
        n_components: float | int,
    ) -> PCA | None:
        """Cria e ajusta o PCA, ou dispensa redução quando ela não altera o bloco."""
        if frame.shape[1] <= 1:
            return None
        if isinstance(n_components, int) and n_components >= frame.shape[1]:
            return None
        transformer = PCA(n_components=n_components, random_state=self.random_state)
        transformer.fit(frame)
        return transformer

    def _feature_names_for_block(
        self,
        *,
        block_name: str,
        columns: list[str],
        transformer: PCA | None,
    ) -> list[str]:
        """Gera nomes de saída para atributos brutos ou componentes do bloco."""
        if transformer is None:
            if self.config.grouping == "global" and block_name == "global":
                return list(columns)
            return [f"{block_name}_raw_{idx}" for idx, _ in enumerate(columns)]

        prefix = "pca" if self.config.grouping == "global" else f"{block_name}_pca"
        return [f"{prefix}_{i}" for i in range(int(transformer.n_components_))]
