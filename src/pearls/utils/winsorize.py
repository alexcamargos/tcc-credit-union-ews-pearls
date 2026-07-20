"""Winsorização temporal sem vazamento de informação."""

import numpy as np
import pandas as pd
from scipy.stats import mstats


def winsorize_series(
    s: pd.Series, limits: tuple[float, float] = (0.01, 0.01)
) -> pd.Series:
    """Aplica winsorização excluindo NaN.

    Substitui valores extremos pelos limites correspondentes aos percentis em `limits`,
    calculados **na própria série** (uso legado / séries já restritas ao treino).

    Args:
        s: Série a ser winsorizada.
        limits: Proporção para truncamento inferior e superior (ex.: ``(0.01, 0.01)``).

    Returns:
        Série com valores winsorizados.
    """
    non_null = s.dropna()
    if len(non_null) == 0:
        return s

    winsorized = mstats.winsorize(non_null, limits=limits)
    s_copy = s.copy()
    s_copy.loc[non_null.index] = winsorized
    return s_copy


def _train_mask_for_winsor(
    df: pd.DataFrame, date_col: str, train_end: str
) -> pd.Series:
    """Retorna máscara de linhas com período trimestral menor ou igual a ``train_end``."""
    dates = pd.to_datetime(df[date_col]).dt.to_period("Q")
    train_cutoff = pd.Period(train_end, freq="Q")
    return dates <= train_cutoff


def _clip_series_using_train_quantiles(
    s: pd.Series,
    train_values: np.ndarray,
    limits: tuple[float, float],
) -> pd.Series:
    """Recorta a série com quantis inferidos apenas do período de treino."""
    train_values = train_values[np.isfinite(train_values)]
    if train_values.size == 0:
        return s
    q_low, q_high = limits[0], 1.0 - limits[1]
    low = float(np.quantile(train_values, q_low))
    high = float(np.quantile(train_values, q_high))
    if low > high:
        low, high = high, low
    return s.clip(lower=low, upper=high)


def winsorize_dataframe(
    df: pd.DataFrame,
    columns: list[str],
    limits: tuple[float, float] = (0.01, 0.01),
    *,
    enabled: bool = True,
    date_col: str | None = None,
    train_end: str | None = None,
) -> pd.DataFrame:
    """Aplica winsorização em múltiplas colunas.

    Quando ``enabled`` é True, ``date_col`` e ``train_end`` são obrigatórios: os quantis
    são calculados **apenas** nas linhas com ``data_base`` (ou coluna informada) até o
    fim do período de treino (ex.: ``2020-Q4``), e os mesmos limites são aplicados a
    todas as linhas (incluindo validação/teste futuros), evitando vazamento de
    informação do futuro na estimativa dos quantis.

    Quando ``enabled`` é False, retorna uma cópia do DataFrame sem alterar valores.

    Args:
        df: DataFrame de entrada.
        columns: Colunas a winsorizar.
        limits: (proporção inferior, superior) como em scipy (ex. 1% e 1%).
        enabled: Se False, não aplica winsorização.
        date_col: Coluna de data para filtrar o período de referência (obrigatória se enabled).
        train_end: Fim do treino em formato de trimestre aceito por ``pd.Period(..., freq='Q')``
            (ex.: ``\"2020-Q4\"``), alinhado ao split de modelagem.

    Returns:
        Cópia do DataFrame com colunas ajustadas ou inalteradas conforme ``enabled``.
    """
    if not enabled:
        return df.copy()

    if date_col is None or train_end is None:
        raise ValueError(
            "Com winsorização ativada (enabled=True), informe date_col e train_end "
            "para estimar quantis apenas no período de treino e evitar data leakage. "
            "Para desativar, use enabled=False."
        )

    if date_col not in df.columns:
        raise ValueError(f"Coluna de data '{date_col}' não encontrada no DataFrame.")

    mask = _train_mask_for_winsor(df, date_col, train_end)
    df_out = df.copy()

    for col in columns:
        if col not in df_out.columns:
            continue
        train_vals = df_out.loc[mask, col].to_numpy(dtype=float, copy=False)
        train_vals = train_vals[np.isfinite(train_vals)]
        if train_vals.size == 0:
            continue
        df_out[col] = _clip_series_using_train_quantiles(
            df_out[col], train_vals, limits
        )

    return df_out
