"""Grupos PEARLS, ordem canônica das colunas e utilitários de seleção."""

from __future__ import annotations

from typing import Iterable

import pandas as pd

# Nota: `pearls_E8_proxy` e `pearls_S8_proxy` não são materializados no dataset
# final nem entram na whitelist por redundância perfeita com E7_proxy e S7_proxy
# no IF.Data (mesma base = PL total).
PEARLS_GROUPS: dict[str, list[str]] = {
    "P": [
        "pearls_P1",
        "pearls_P2",
        "pearls_P4_proxy",
        "pearls_P6_proxy",
    ],
    "E": [
        "pearls_E1",
        "pearls_E2",
        "pearls_E3",
        "pearls_E4",
        "pearls_E5",
        "pearls_E6",
        "pearls_E7_proxy",
    ],
    "A": [
        "pearls_A1_proxy",
        "pearls_A2",
        "pearls_A3_proxy",
    ],
    "R": [
        "pearls_R1",
        "pearls_R2",
        "pearls_R3",
        "pearls_R5",
        "pearls_R6",
        "pearls_R8",
        "pearls_R9",
        "pearls_R10",
        "pearls_R11",
        "pearls_R12",
        "pearls_R13_proxy",
    ],
    "L": [
        "pearls_L1",
        "pearls_L2_proxy",
        "pearls_L3",
    ],
    "S": [
        "pearls_S1",
        "pearls_S2",
        "pearls_S3",
        "pearls_S4",
        "pearls_S5",
        "pearls_S6",
        "pearls_S7_proxy",
        "pearls_S11",
    ],
}

PEARLS_GROUP_ORDER: tuple[str, ...] = tuple(PEARLS_GROUPS.keys())

PEARLS_FEATURES: list[str] = [col for cols in PEARLS_GROUPS.values() for col in cols]

GROUP_ALIASES: dict[str, str] = {
    "protection": "P",
    "effective_financial_structure": "E",
    "effective_structure": "E",
    "effective": "E",
    "asset_quality": "A",
    "rates_of_return_and_costs": "R",
    "rates": "R",
    "liquidity": "L",
    "signs_of_growth": "S",
    "growth": "S",
}


def normalize_pearls_group(name: str) -> str:
    """Converte nome ou letra do grupo para código P/E/A/R/L/S.

    Args:
        name: Letra do grupo ou alias textual.

    Returns:
        Código canônico do grupo.

    Raises:
        ValueError: Se ``name`` estiver vazio ou não for reconhecido.
    """
    n = (name or "").strip()
    if not n:
        raise ValueError("Grupo PEARLS vazio.")
    u = n.upper()
    if u in PEARLS_GROUPS:
        return u
    key = n.lower().replace(" ", "_").replace("-", "_")
    if key in GROUP_ALIASES:
        return GROUP_ALIASES[key]
    raise ValueError(
        f"Grupo PEARLS desconhecido: {name!r}. "
        f"Use uma letra em {list(PEARLS_GROUP_ORDER)} ou um alias em {sorted(GROUP_ALIASES)}."
    )


def normalize_pearls_groups(groups: Iterable[str]) -> list[str]:
    """Normaliza e ordena grupos conforme ``PEARLS_GROUP_ORDER``.

    Args:
        groups: Letras ou aliases dos grupos solicitados.

    Returns:
        Lista sem duplicatas, na ordem canônica.
    """
    seen: set[str] = set()
    for raw in groups:
        seen.add(normalize_pearls_group(raw))
    return [g for g in PEARLS_GROUP_ORDER if g in seen]


def pearls_feature_names_for_group(group: str) -> list[str]:
    """Lista nomes canônicos de colunas do grupo.

    Args:
        group: Letra ou alias do grupo PEARLS.

    Returns:
        Lista canônica independente das colunas presentes no DataFrame.
    """
    g = normalize_pearls_group(group)
    return list(PEARLS_GROUPS[g])


def pearls_columns_for_group(df: pd.DataFrame, group: str) -> list[str]:
    """Lista colunas ``pearls_*`` do grupo presentes em ``df``.

    Args:
        df: Dataset a consultar.
        group: Letra ou alias do grupo PEARLS.

    Returns:
        Colunas existentes em ``df``, preservando a ordem canônica.
    """
    return [c for c in pearls_feature_names_for_group(group) if c in df.columns]


def reorder_pearls_columns(
    df: pd.DataFrame, canonical: list[str] | None = None
) -> pd.DataFrame:
    """Reordena colunas PEARLS para a posição final do DataFrame.

    Coloca as colunas listadas em ``canonical`` (padrão: ``PEARLS_FEATURES``) na ordem 1..N,
    após todas as demais colunas (preservando a ordem relativa das não-PEARLS).

    Args:
        df: Dataset com colunas PEARLS.
        canonical: Ordem desejada das colunas PEARLS.

    Returns:
        DataFrame reordenado.
    """
    canon = canonical if canonical is not None else PEARLS_FEATURES
    canon_set = set(canon)
    ordered_present = [c for c in canon if c in df.columns]
    rest = [c for c in df.columns if c not in canon_set]
    return df[rest + ordered_present]
