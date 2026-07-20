"""Relatórios de auditoria dos indicadores PEARLS."""

import numpy as np
import pandas as pd


def build_indicator_status_report(df: pd.DataFrame) -> pd.DataFrame:
    """Gera relatório simples de status dos indicadores PEARLS.

    Regras:
    - status = 'blocked' quando a coluna é 100% NaN
    - status = 'partial' quando há mistura de NaN e valores
    - status = 'ok' quando a coluna não tem NaN

    Args:
        df: Dataset contendo colunas ``pearls_*``.

    Returns:
        DataFrame com cobertura e status por indicador.
    """
    indicator_cols = [c for c in df.columns if c.startswith("pearls_")]
    rows: list[dict[str, object]] = []

    n_rows = len(df)
    for col in sorted(indicator_cols):
        s = df[col]
        n_null = int(s.isna().sum())
        null_pct = float((n_null / n_rows) * 100) if n_rows else 0.0
        non_null = n_rows - n_null

        if non_null == 0:
            status = "blocked"
        elif n_null > 0:
            status = "partial"
        else:
            status = "ok"

        rows.append(
            {
                "indicator": col,
                "group": col.replace("pearls_", "")[:1],
                "is_proxy": col.endswith("_proxy"),
                "status": status,
                "n_rows": n_rows,
                "n_non_null": int(non_null),
                "n_null": n_null,
                "null_pct": round(null_pct, 4),
            }
        )

    return pd.DataFrame(rows)


def build_indicator_quality_report(df: pd.DataFrame) -> pd.DataFrame:
    """Gera estatísticas descritivas por indicador PEARLS.

    Inclui status de cobertura e distribuição (p01, p50, p99) para auditoria do ETL.

    Args:
        df: Dataset contendo colunas ``pearls_*``.

    Returns:
        DataFrame com cobertura, percentuais de sinal e quantis por indicador.
    """
    status_df = build_indicator_status_report(df)
    extra_rows: list[dict[str, object]] = []

    for _, row in status_df.iterrows():
        col = str(row["indicator"])
        if col not in df.columns:
            continue
        s = df[col]
        valid = pd.to_numeric(s, errors="coerce")
        mask = np.isfinite(valid.to_numpy(dtype=float, copy=False))
        vals = valid.loc[mask]

        n_non_null = int(row["n_non_null"])
        if vals.empty:
            extra_rows.append(
                {
                    **row.to_dict(),
                    "n_finite": 0,
                    "pct_negative": None,
                    "pct_zero": None,
                    "p01": None,
                    "p50": None,
                    "p99": None,
                    "mean": None,
                    "std": None,
                }
            )
            continue

        v = vals.astype(float)
        extra_rows.append(
            {
                **row.to_dict(),
                "n_finite": int(len(v)),
                "pct_negative": round(float((v < 0).mean() * 100), 4),
                "pct_zero": round(float((v == 0).mean() * 100), 4),
                "p01": float(v.quantile(0.01)),
                "p50": float(v.quantile(0.50)),
                "p99": float(v.quantile(0.99)),
                "mean": float(v.mean()),
                "std": float(v.std(ddof=1)) if len(v) > 1 else 0.0,
            }
        )

    return pd.DataFrame(extra_rows)
