from __future__ import annotations

import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.processing.build_final_dataset import (
    create_target_variable,
    impute_financial_zeros,
    merge_prefer_left,
)
from src.processing.config import ProcessingPaths
from src.processing.feature_engineering import build_financial_feature_dataset
from src.processing.pipeline import run_processing_pipeline


def test_merge_prefer_left_fills_missing_overlapping_values() -> None:
    df_left = pd.DataFrame(
        {
            "codigo_origem": [1],
            "data_base": ["2024-03-31"],
            "segmento": [np.nan],
            "ativo_total": [100.0],
        }
    )
    df_right = pd.DataFrame(
        {
            "codigo_origem": [1],
            "data_base": ["2024-03-31"],
            "segmento": ["Capital e Empréstimo"],
            "passivo_total": [80.0],
        }
    )

    merged = merge_prefer_left(
        df_left=df_left,
        df_right=df_right,
        right_name="bp",
        merge_keys=["codigo_origem", "data_base"],
    )

    assert merged.loc[0, "segmento"] == "Capital e Empréstimo"
    assert merged.loc[0, "ativo_total"] == pytest.approx(100.0)
    assert merged.loc[0, "passivo_total"] == pytest.approx(80.0)


def test_create_target_variable_marks_rows_within_alert_window() -> None:
    df_master = pd.DataFrame(
        {
            "codigo_origem": [1, 1, 1, 2],
            "data_base": ["2023-03-31", "2023-12-31", "2024-03-31", "2023-12-31"],
            "ativo_total": [10.0, 11.0, 12.0, 13.0],
        }
    )
    discontinued = pd.DataFrame(
        {
            "codigo_origem": [1],
            "ultima_data_base": ["2024-03-31"],
        }
    )

    modeled = create_target_variable(
        df_master,
        discontinued,
        alert_quarters=2,
    )

    assert modeled["target"].tolist() == [0, 1, 1, 0]
    assert "ultima_data_base" not in modeled.columns
    assert "dias_para_descontinuacao" not in modeled.columns


def test_impute_financial_zeros_preserves_systemic_missing_blocks() -> None:
    df = pd.DataFrame(
        {
            "ativo_total": [np.nan, 100.0],
            "passivo_exigivel": [np.nan, 50.0],
            "resultado_antes_tributacao": [np.nan, 5.0],
            "conta_de_pagamento_pre_paga": [np.nan, np.nan],
            "juros_sobre_capital": [np.nan, np.nan],
            "roe": [np.nan, np.nan],
        }
    )

    cleaned = impute_financial_zeros(df)

    assert np.isnan(cleaned.loc[0, "conta_de_pagamento_pre_paga"])
    assert cleaned.loc[1, "conta_de_pagamento_pre_paga"] == pytest.approx(0.0)
    assert np.isnan(cleaned.loc[1, "roe"])


def test_build_financial_feature_dataset_replaces_infinite_values() -> None:
    df = pd.DataFrame(
        {
            "id_instituicao": [1],
            "id_data": [10],
            "codigo_origem": [99],
            "nome_instituicao": ["Coop 1"],
            "nome_instituicao_historico": ["Coop 1"],
            "tipo_instituicao": ["Singular"],
            "tipo_relatorio_bcb": ["IFDATA"],
            "segmento": ["S5"],
            "cidade": ["Belo Horizonte"],
            "uf": ["MG"],
            "regiao": ["Sudeste"],
            "tipo_de_controle": ["Cooperativa"],
            "tcb": ["B3S"],
            "consolidado_bancario": ["N"],
            "data_base": ["2024-03-31"],
            "target": [0],
            "roe": [np.inf],
            "roa": [0.05],
            "lucro_liquido": [25.0],
            "ativo_total": [200.0],
            "patrimonio_liquido": [50.0],
            "carteira_credito": [80.0],
            "provisao_operacoes_de_credito": [4.0],
            "ativo_total_ajustado": [180.0],
            "permanente_ajustado": [15.0],
            "passivo_exigivel": [130.0],
            "aplicacoes_interfinanceiras_liquidez": [20.0],
            "captacoes": [90.0],
            "disponibilidades": [10.0],
            "resultado_provisao_creditos_dificil_liquidacao": [2.0],
            "despesas_administrativas": [8.0],
            "despesas_pessoal": [7.0],
            "receitas_intermediacao_financeira": [40.0],
            "resultado_intermediacao_financeira": [11.0],
            "despesas_captacao": [5.0],
            "depositos": [60.0],
            "depositos_vista": [12.0],
            "rendas_prestacao_servicos": [6.0],
            "rendas_tarifas_bancarias": [4.0],
            "rendas_operacoes_de_credito": [9.0],
        }
    )

    featured = build_financial_feature_dataset(df)

    assert np.isnan(featured.loc[0, "roe"])
    assert featured.loc[0, "proxy_basileia"] == pytest.approx(50.0 / 180.0)
    assert featured.loc[0, "ativo_total_log"] == pytest.approx(np.log1p(200.0))


def test_run_processing_pipeline_creates_intermediary_and_processed_datasets() -> None:
    with tempfile.TemporaryDirectory(
        dir=Path.cwd(), prefix="processing-test-"
    ) as tmp_dir:
        paths = ProcessingPaths(base_dir=Path(tmp_dir))
        paths.raw_dir.mkdir(parents=True, exist_ok=True)

        merge_keys = {
            "codigo_origem": [1],
            "data_base": ["2024-03-31"],
        }
        resumo = pd.DataFrame(
            {
                **merge_keys,
                "id_instituicao": [1],
                "id_data": [10],
                "nome_instituicao": ["Coop 1"],
                "nome_instituicao_historico": ["Coop 1"],
                "tipo_instituicao": ["Singular"],
                "tipo_relatorio_bcb": ["IFDATA"],
                "segmento": ["S5"],
                "cidade": ["Belo Horizonte"],
                "uf": ["MG"],
                "regiao": ["Sudeste"],
                "tipo_de_controle": ["Cooperativa"],
                "tcb": ["B3S"],
                "consolidado_bancario": ["N"],
                "nome_conglomerado": ["Conglomerado X"],
                "roe": [0.1],
                "roa": [0.05],
                "lucro_liquido": [25.0],
                "conta_de_pagamento_pre_paga": [np.nan],
                "juros_sobre_capital": [np.nan],
                "depositos_outros": [np.nan],
            }
        )
        bp = pd.DataFrame(
            {
                **merge_keys,
                "ativo_total": [200.0],
                "ativo_total_ajustado": [180.0],
                "patrimonio_liquido": [50.0],
                "permanente_ajustado": [15.0],
                "passivo_exigivel": [130.0],
                "aplicacoes_interfinanceiras_liquidez": [20.0],
                "disponibilidades": [10.0],
                "carteira_credito": [80.0],
                "provisao_operacoes_de_credito": [4.0],
                "depositos": [60.0],
                "depositos_vista": [12.0],
                "captacoes": [90.0],
            }
        )
        dre = pd.DataFrame(
            {
                **merge_keys,
                "resultado_provisao_creditos_dificil_liquidacao": [2.0],
                "despesas_administrativas": [8.0],
                "despesas_pessoal": [7.0],
                "receitas_intermediacao_financeira": [40.0],
                "resultado_intermediacao_financeira": [11.0],
                "despesas_captacao": [5.0],
                "rendas_prestacao_servicos": [6.0],
                "rendas_tarifas_bancarias": [4.0],
                "rendas_operacoes_de_credito": [9.0],
                "resultado_antes_tributacao": [5.0],
            }
        )
        discontinued = pd.DataFrame(
            {
                "codigo_origem": [1],
                "ultima_data_base": ["2024-03-31"],
            }
        )

        resumo.to_parquet(paths.resumo_path, index=False)
        bp.to_parquet(paths.bp_path, index=False)
        dre.to_parquet(paths.dre_path, index=False)
        discontinued.to_csv(paths.discontinued_path, index=False)

        outputs = run_processing_pipeline(paths=paths)

        assert outputs.modeling_path.exists()
        assert outputs.financial_features_path.exists()

        modeling_df = pd.read_parquet(outputs.modeling_path)
        features_df = pd.read_parquet(outputs.financial_features_path)

        assert "nome_conglomerado" not in modeling_df.columns
        assert modeling_df.loc[0, "conta_de_pagamento_pre_paga"] == pytest.approx(0.0)
        assert features_df.loc[0, "target"] == 1
