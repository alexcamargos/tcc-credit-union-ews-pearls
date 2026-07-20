"""Entrada do pipeline PEARLS para geração do dataset de modelagem."""

import argparse
import sys
from pathlib import Path

import pandas as pd
from loguru import logger

# Garante que as importações absolutas do pacote src.* funcionem a partir da raiz
sys.path.append(str(Path(__file__).parent))

from src.modeling.config import CUTOFF_TRAIN, DATE_COL
from src.pearls.config import accounts
from src.pearls.config.settings import config
from src.pearls.data.loader import Loader
from src.pearls.data.processor import DataProcessor
from src.pearls.groups import reorder_pearls_columns
from src.pearls.pipeline import PearlsPipeline
from src.pearls.utils.audit import (
    build_indicator_quality_report,
    build_indicator_status_report,
)
from src.pearls.utils.winsorize import winsorize_dataframe


def validar_pre_requisitos(df: pd.DataFrame) -> pd.DataFrame:
    """Valida chaves mínimas e colunas essenciais do pipeline PEARLS.

    Args:
        df: Dataset estrutural carregado de `dataset_modelagem.parquet`.

    Returns:
        O mesmo DataFrame recebido, validado para uso no encadeamento.

    Raises:
        ValueError: Se chaves, colunas essenciais ou granularidade forem inválidas
            em modo estrito.
    """
    required_keys = ["id_instituicao", "data_base"]
    missing_keys = [c for c in required_keys if c not in df.columns]
    if missing_keys and config.STRICT_MODE:
        raise ValueError(f"Dataset sem chaves mínimas obrigatórias: {missing_keys}")

    required_core = [
        accounts.ATIVO_TOTAL,
        accounts.OPERACOES_CREDITO_BRUTO,
        accounts.PROVISAO_OPERACOES_CREDITO,
        accounts.DEPOSITOS_TOTAL,
        accounts.DEPOSITOS_INTERFINANCEIROS,
        accounts.PASSIVO_CIRCULANTE_LP,
        accounts.PL_TOTAL,
    ]
    missing_core = [c for c in required_core if c not in df.columns]
    if missing_core and config.STRICT_MODE:
        raise ValueError(
            "Colunas essenciais ausentes para cálculo PEARLS em modo estrito: "
            f"{missing_core}"
        )
    if missing_core and not config.STRICT_MODE:
        logger.warning(f"Colunas essenciais ausentes: {missing_core}")

    if all(c in df.columns for c in required_keys):
        dup_count = int(df.duplicated(subset=required_keys).sum())
        if dup_count > 0:
            msg = (
                f"Granularidade inválida: {dup_count} linhas duplicadas por "
                f"(id_instituicao, data_base)."
            )
            if config.STRICT_MODE:
                raise ValueError(msg)
            logger.warning(msg)

    return df


def normalizar_convencoes_contabeis(df: pd.DataFrame) -> pd.DataFrame:
    """Normaliza convenções de sinal para manter consistência das fórmulas.

    Args:
        df: Dataset estrutural com colunas contábeis.

    Returns:
        DataFrame com provisões normalizadas para magnitude positiva quando
        a configuração permitir.
    """
    if not config.NORMALIZE_PROVISION_SIGN:
        return df

    for col in [accounts.PROVISAO_OPERACOES_CREDITO, accounts.PROVISAO_ARRENDAMENTO]:
        if col not in df.columns:
            continue
        median = float(df[col].median())
        if median < 0:
            logger.info(
                f"Normalizando sinal da coluna '{col}' para positivo "
                "(mediana original negativa)."
            )
            df[col] = df[col] * -1.0

    return df


def garantir_colunas_derivadas(df: pd.DataFrame) -> pd.DataFrame:
    """Garante colunas derivadas necessárias aos indicadores PEARLS.

    Args:
        df: Dataset estrutural antes do cálculo PEARLS.

    Returns:
        DataFrame acrescido de colunas derivadas ausentes.
    """
    logger.info(
        "Verificando a existência das colunas contábeis fundamentais derivadas..."
    )

    # 1. Crédito líquido: preserva IF.Data se estiver consistente; senão recalcula.
    bruto = df.get(accounts.OPERACOES_CREDITO_BRUTO, 0)
    prov = df.get(accounts.PROVISAO_OPERACOES_CREDITO, 0)
    prov_mag = prov.abs() if hasattr(prov, "abs") else abs(prov)
    credito_liquido_calc = bruto - prov_mag

    if accounts.OPERACOES_CREDITO_LIQUIDO not in df.columns:
        df[accounts.OPERACOES_CREDITO_LIQUIDO] = credito_liquido_calc
    else:
        diff_abs = (df[accounts.OPERACOES_CREDITO_LIQUIDO] - credito_liquido_calc).abs()
        diff_median = float(diff_abs.median())
        tol = config.CREDITO_LIQUIDO_MEDIAN_ABS_DIFF_TOL
        if diff_median <= tol:
            logger.info(
                f"Mantendo '{accounts.OPERACOES_CREDITO_LIQUIDO}' do IF.Data "
                f"(mediana |diff|={diff_median:.4f} <= {tol})."
            )
        else:
            logger.warning(
                f"Inconsistência em '{accounts.OPERACOES_CREDITO_LIQUIDO}' "
                f"(mediana |diff|={diff_median:.2f} > {tol}). Recalculando: bruto - |provisão|."
            )
            df[accounts.OPERACOES_CREDITO_LIQUIDO] = credito_liquido_calc

    # 2. Depósitos de membros: total menos depósitos interfinanceiros.
    if accounts.DEPOSITOS_MEMBROS not in df.columns:
        df[accounts.DEPOSITOS_MEMBROS] = df.get(accounts.DEPOSITOS_TOTAL, 0) - df.get(
            accounts.DEPOSITOS_INTERFINANCEIROS, 0
        )

    # 3. Ativos não geradores.
    if accounts.ATIVOS_NAO_GERADORES not in df.columns:
        # `permanente_ajustado` já é tratado como permanente líquido no dataset base.
        perm_liq = df.get(accounts.ATIVO_PERMANENTE, 0)
        df[accounts.ATIVOS_NAO_GERADORES] = (
            df.get(accounts.DISPONIBILIDADES, 0)
            + perm_liq
            + df.get(accounts.OUTROS_VALORES_BENS, 0)
        )

    # 4. Relações interfinanceiras/interdependências ausentes viram NaN, não zero.
    if accounts.RELACOES_INTERFINANCEIRAS_PASS not in df.columns:
        logger.warning(
            f"Coluna ausente '{accounts.RELACOES_INTERFINANCEIRAS_PASS}'. "
            "A3_proxy pode ficar indisponível."
        )
        df[accounts.RELACOES_INTERFINANCEIRAS_PASS] = float("nan")
    if accounts.RELACOES_INTERDEPENDENCIAS_PASS not in df.columns:
        logger.warning(
            f"Coluna ausente '{accounts.RELACOES_INTERDEPENDENCIAS_PASS}'. "
            "A3_proxy pode ficar indisponível."
        )
        df[accounts.RELACOES_INTERDEPENDENCIAS_PASS] = float("nan")

    return df


def otimizar_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """Realiza otimização leve sem alterar valores ausentes.

    Args:
        df: Dataset estrutural validado.

    Returns:
        DataFrame preservado. A função mantém o ponto de extensão para otimizações
        futuras que não alterem a semântica dos dados.
    """
    logger.info(
        "Executando otimização global do dataset (preservando NaNs originais)..."
    )

    return df


def main(
    winsorize_enabled: bool | None = None,
    pearls_groups: list[str] | None = None,
) -> None:
    """
    Função principal orquestradora do fluxo ELT de cálculos do modelo PEARLS.

    Args:
        winsorize_enabled: Se True, aplica winsorização com quantis estimados só no
            período de treino (até ``CUTOFF_TRAIN``). Se False, não winsoriza. Se None,
            usa ``config.WINSORIZE_ENABLED``.
        pearls_groups: Grupos PEARLS a calcular (letras ou aliases, ex. ``protection``).
            ``None`` calcula todos os grupos.
    """
    use_winsorize = (
        config.WINSORIZE_ENABLED if winsorize_enabled is None else winsorize_enabled
    )
    if use_winsorize:
        logger.info(
            f"Winsorização ativa: quantis estimados apenas até {CUTOFF_TRAIN} "
            f"(coluna {DATE_COL})."
        )
    else:
        logger.info("Winsorização desativada (saída sem recorte por quantis).")

    logger.info("🎬 Iniciando a execução da Pipeline do Sistema PEARLS...")

    try:
        df_raw = Loader.load_parquet(config.DATA_RAW_PARQUET)
    except FileNotFoundError:
        logger.error(
            f"O arquivo {config.DATA_RAW_PARQUET} não existe. Certifique-se de que a base inicial se encontra na pasta data/intermediary/."
        )
        return

    # Essas colunas precisam de lag para indicadores R e S.
    colunas_com_lag = [
        accounts.ATIVO_TOTAL,
        accounts.APLICACOES_INTERFINANCEIRAS,
        accounts.TVM_DERIVATIVOS,
        accounts.OPERACOES_CREDITO_BRUTO,
        accounts.PROVISAO_OPERACOES_CREDITO,
        accounts.OPERACOES_CREDITO_LIQUIDO,
        accounts.DEPOSITOS_MEMBROS,
        accounts.OBG_EMPRESTIMOS_REPASSES,
        accounts.PL_TOTAL,
    ]

    indicadores_winsorizar = [
        "pearls_R1",
        "pearls_R2",
        "pearls_R3",
        "pearls_R5",
        "pearls_R6",
        "pearls_R8",
        "pearls_R9",
        "pearls_R12",
        "pearls_R13_proxy",
        "pearls_S1",
        "pearls_S2",
        "pearls_S3",
        "pearls_S5",
        "pearls_S6",
        "pearls_S11",
    ]

    # Função local mantém a etapa opcional de winsorização dentro do encadeamento.
    def processar_lags(data):
        """Cria lags quando chaves de instituição e data estão disponíveis.

        Args:
            data: DataFrame em processamento.

        Returns:
            DataFrame com colunas `_lag1` quando o schema permite.
        """
        group_col = next(
            (
                c
                for c in ["id_instituicao", "CNPJ_Base", "cnpj_agrupado"]
                if c in data.columns
            ),
            None,
        )
        sort_date = next((c for c in ["data_base", "Data"] if c in data.columns), None)

        if group_col and sort_date:
            return DataProcessor.create_lags(
                data,
                columns_to_lag=colunas_com_lag,
                sort_date_col=sort_date,
                group_col=group_col,
            )
        else:
            logger.warning(
                f"Chaves temporais '{sort_date}' ou '{group_col}' ausentes. Cálculo de lags prejudicado."
            )
            return data

    def aplicar_winsorizacao(df: pd.DataFrame) -> pd.DataFrame:
        """Aplica winsorização temporal conforme configuração do pipeline.

        Args:
            df: Dataset PEARLS antes da ordenação canônica de colunas.

        Returns:
            Dataset com indicadores selecionados winsorizados ou preservados.
        """
        return winsorize_dataframe(
            df,
            columns=indicadores_winsorizar,
            limits=(0.01, 0.01),
            enabled=use_winsorize,
            date_col=DATE_COL,
            train_end=CUTOFF_TRAIN,
        )

    pg = pearls_groups

    # O encadeamento explicita a ordem metodológica documentada no artigo.
    df_final = (
        df_raw.pipe(validar_pre_requisitos)
        .pipe(otimizar_dataset)
        .pipe(normalizar_convencoes_contabeis)
        .pipe(garantir_colunas_derivadas)
        .pipe(processar_lags)
        .pipe(lambda d, g=pg: PearlsPipeline(d).calculate_all(groups=g))
        .pipe(aplicar_winsorizacao)
        .pipe(reorder_pearls_columns)
    )

    output_path = config.DATA_OUTPUT_PARQUET
    output_path.parent.mkdir(parents=True, exist_ok=True)

    logger.info(
        f"💾 Salvando base enriquecida com os indicadores PEARLS em: {output_path}"
    )
    df_final.to_parquet(output_path, engine="pyarrow", index=False)

    status_df = build_indicator_status_report(df_final)
    status_path = config.DATA_INDICATOR_STATUS_PARQUET
    status_path.parent.mkdir(parents=True, exist_ok=True)
    status_df.to_parquet(status_path, engine="pyarrow", index=False)
    logger.info(f"🧾 Status dos indicadores salvo em: {status_path}")

    quality_df = build_indicator_quality_report(df_final)
    quality_path = config.DATA_INDICATOR_QUALITY_PARQUET
    quality_path.parent.mkdir(parents=True, exist_ok=True)
    quality_df.to_parquet(quality_path, engine="pyarrow", index=False)
    logger.info(f"📊 Qualidade numérica dos indicadores salva em: {quality_path}")

    logger.success(
        f"🟢 Pipeline PEARLS concluída com sucesso! Novo dataset gerado tem {df_final.shape[1]} colunas e {df_final.shape[0]} linhas."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Pipeline ELT PEARLS → dataset processado."
    )
    parser.add_argument(
        "--winsorize",
        action="store_true",
        help="Força winsorização (quantis estimados só até CUTOFF_TRAIN).",
    )
    parser.add_argument(
        "--no-winsorize",
        action="store_true",
        help="Desativa a winsorização na saída.",
    )
    parser.add_argument(
        "--pearls-groups",
        nargs="*",
        default=None,
        metavar="GROUP",
        help=(
            "Grupos PEARLS a calcular: letras P E A R L S ou aliases (ex.: protection, "
            "liquidity). Omitir a opção calcula todos os grupos."
        ),
    )
    args = parser.parse_args()
    if args.winsorize and args.no_winsorize:
        parser.error("Use apenas uma opção: --winsorize ou --no-winsorize.")
    pg_arg = args.pearls_groups if args.pearls_groups else None
    if args.no_winsorize:
        main(winsorize_enabled=False, pearls_groups=pg_arg)
    elif args.winsorize:
        main(winsorize_enabled=True, pearls_groups=pg_arg)
    else:
        main(pearls_groups=pg_arg)
