"""Execução da etapa estrutural de processamento de dados."""

from __future__ import annotations

import argparse

from loguru import logger

from .build_final_dataset import build_modeling_dataset
from .config import ProcessingOutputs, ProcessingPaths
from .feature_engineering import build_financial_feature_dataset
from .io import load_csv_data, load_parquet_data


def run_processing_pipeline(
    *,
    paths: ProcessingPaths | None = None,
    alert_quarters: int = 4,
) -> ProcessingOutputs:
    """Executa o pipeline estrutural de datasets do projeto.

    Args:
        paths: Conjunto de caminhos do projeto. Quando ausente, usa a raiz detectada.
        alert_quarters: Janela de antecedência para a variável alvo.

    Returns:
        Caminhos dos artefatos parquet gerados.
    """

    pipeline_paths = paths or ProcessingPaths()
    logger.info("Carregando insumos estruturais do pipeline de processamento.")

    df_resumo = load_parquet_data(pipeline_paths.resumo_path)
    df_bp = load_parquet_data(pipeline_paths.bp_path)
    df_dre = load_parquet_data(pipeline_paths.dre_path)
    df_discontinued = load_csv_data(pipeline_paths.discontinued_path)

    modeling_df = build_modeling_dataset(
        df_resumo,
        df_bp,
        df_dre,
        df_discontinued,
        alert_quarters=alert_quarters,
    )
    pipeline_paths.intermediary_dir.mkdir(parents=True, exist_ok=True)
    modeling_df.to_parquet(pipeline_paths.modeling_output_path, index=False)
    logger.info(f"Dataset de modelagem salvo em {pipeline_paths.modeling_output_path}")

    financial_features_df = build_financial_feature_dataset(modeling_df)
    pipeline_paths.processed_dir.mkdir(parents=True, exist_ok=True)
    financial_features_df.to_parquet(
        pipeline_paths.financial_features_output_path,
        index=False,
    )
    logger.info(
        f"Dataset de atributos financeiros salvo em {pipeline_paths.financial_features_output_path}"
    )

    return ProcessingOutputs(
        modeling_path=pipeline_paths.modeling_output_path,
        financial_features_path=pipeline_paths.financial_features_output_path,
    )


def main() -> None:
    """CLI para executar a migração do pipeline estrutural para código Python."""

    parser = argparse.ArgumentParser(
        description="Constrói os datasets estruturais de 02_processing sem notebooks."
    )
    parser.add_argument(
        "--base-dir",
        default=str(ProcessingPaths().base_dir),
        help="Diretório base do projeto. Padrão: raiz detectada automaticamente.",
    )
    parser.add_argument(
        "--alert-quarters",
        type=int,
        default=4,
        help="Quantidade de trimestres da janela de alerta para a variável alvo.",
    )
    args = parser.parse_args()

    outputs = run_processing_pipeline(
        paths=ProcessingPaths(base_dir=args.base_dir),
        alert_quarters=args.alert_quarters,
    )
    logger.success(
        "Pipeline concluído. "
        f"modeling={outputs.modeling_path} | "
        f"financial_features={outputs.financial_features_path}"
    )


if __name__ == "__main__":
    main()
