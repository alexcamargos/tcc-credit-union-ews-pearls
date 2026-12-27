"""Testes unitários para o módulo src.pearls.descriptive.

Verifica os cálculos de evolução institucional anual, estatísticas descritivas
por quartis, formatação acadêmica e exportação de artefatos.
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd
import pytest

from src.pearls.descriptive import (
    DEFAULT_FINANCIAL_VARIABLES,
    build_categorical_summary,
    build_comprehensive_statistical_summary,
    build_descriptive_statistics_table,
    build_institutional_evolution_table,
    build_temporal_size_evolution_table,
    export_table_artifacts,
    format_academic_number,
    format_academic_table,
)


@pytest.fixture
def sample_panel_data() -> pd.DataFrame:
    """Fixture com painel sintético de cooperativas para testes.

    Returns:
        pd.DataFrame: Dados simulando 3 anos com 4 trimestres e rubricas contábeis.
    """
    dates = [
        "2000-03-01",
        "2000-06-01",
        "2000-09-01",
        "2000-12-01",
        "2001-03-01",
        "2001-06-01",
        "2001-09-01",
        "2001-12-01",
        "2007-03-01",
        "2007-06-01",
        "2007-09-01",
        "2007-12-01",
    ]

    records = []
    # No ano 2000: coops 1, 2, 3 (Q4 tem 3 coops)
    for dt in dates[:4]:
        for cid in [1, 2, 3]:
            records.append(
                {
                    "data_base": dt,
                    "id_instituicao": cid,
                    "quantidade_postos_atendimento": cid * 2,
                    "ativo_total": cid * 1000.0,
                    "passivo_total": cid * 800.0,
                    "passivo_exigivel": cid * 700.0,
                    "patrimonio_liquido": cid * 200.0,
                    "carteira_credito": cid * 600.0,
                    "provisao_operacoes_de_credito": cid * 30.0,
                    "captacoes": cid * 750.0,
                    "lucro_liquido": cid * 15.0,
                }
            )

    # No ano 2001: coops 1, 2, 3, 4 (Q4 tem 4 coops -> crescimento de 33,33%)
    for dt in dates[4:8]:
        for cid in [1, 2, 3, 4]:
            records.append(
                {
                    "data_base": dt,
                    "id_instituicao": cid,
                    "quantidade_postos_atendimento": cid * 3,
                    "ativo_total": cid * 1200.0,
                    "passivo_total": cid * 950.0,
                    "passivo_exigivel": cid * 850.0,
                    "patrimonio_liquido": cid * 250.0,
                    "carteira_credito": cid * 700.0,
                    "provisao_operacoes_de_credito": cid * 35.0,
                    "captacoes": cid * 900.0,
                    "lucro_liquido": cid * 20.0,
                }
            )

    # No ano 2007: coops 1, 2, 3, 4, 5 (Q4 tem 5 coops)
    for dt in dates[8:]:
        for cid in [1, 2, 3, 4, 5]:
            records.append(
                {
                    "data_base": dt,
                    "id_instituicao": cid,
                    "quantidade_postos_atendimento": cid * 4,
                    "ativo_total": cid * 2000.0,
                    "passivo_total": cid * 1600.0,
                    "passivo_exigivel": cid * 1400.0,
                    "patrimonio_liquido": cid * 400.0,
                    "carteira_credito": cid * 1200.0,
                    "provisao_operacoes_de_credito": cid * 60.0,
                    "captacoes": cid * 1500.0,
                    "lucro_liquido": cid * 40.0,
                }
            )

    return pd.DataFrame(records)


def test_build_institutional_evolution_table_success(
    sample_panel_data: pd.DataFrame,
) -> None:
    """Testa a geração correta da tabela de evolução institucional anual.

    Args:
        sample_panel_data: Fixture com o painel sintético de dados.
    """
    res = build_institutional_evolution_table(sample_panel_data)

    assert isinstance(res, pd.DataFrame)
    assert len(res) == 3
    assert list(res["ano"]) == [2000, 2001, 2007]

    # Verifica contagem de cooperativas no Q4
    assert res.loc[res["ano"] == 2000, "qtd_cooperativas"].iloc[0] == 3
    assert res.loc[res["ano"] == 2001, "qtd_cooperativas"].iloc[0] == 4
    assert res.loc[res["ano"] == 2007, "qtd_cooperativas"].iloc[0] == 5

    # Variação YoY 2001 em relação a 2000: (4 - 3) / 3 = 33.333%
    var_2001 = res.loc[res["ano"] == 2001, "var_yoy_cooperativas_pct"].iloc[0]
    assert np.isclose(var_2001, 33.3333, atol=0.01)

    # Observações trimestrais: 4 trimestres * coops por ano
    assert res.loc[res["ano"] == 2000, "observacoes_trimestrais"].iloc[0] == 12
    assert res.loc[res["ano"] == 2001, "observacoes_trimestrais"].iloc[0] == 16
    assert res.loc[res["ano"] == 2007, "observacoes_trimestrais"].iloc[0] == 20

    # Variação acumulada em relação a 2007 (pico): em 2007 deve ser 0%
    var_pico = res.loc[res["ano"] == 2007, "var_acum_pico_2007_pct"].iloc[0]
    assert np.isclose(var_pico, 0.0)


def test_build_institutional_evolution_table_empty_or_missing_columns() -> None:
    """Testa tratamento de erro para DataFrame vazio ou colunas ausentes."""
    with pytest.raises(ValueError, match="vazio"):
        build_institutional_evolution_table(pd.DataFrame())

    df_invalid = pd.DataFrame({"coluna_qualquer": [1, 2, 3]})
    with pytest.raises(ValueError, match="Colunas obrigatórias"):
        build_institutional_evolution_table(df_invalid)


def test_build_descriptive_statistics_table_metrics(
    sample_panel_data: pd.DataFrame,
) -> None:
    """Testa o cálculo das estatísticas descritivas (min, quartis, média, IQR).

    Args:
        sample_panel_data: Fixture com o painel sintético de dados.
    """
    stats = build_descriptive_statistics_table(sample_panel_data)

    assert isinstance(stats, pd.DataFrame)
    assert len(stats) == len(DEFAULT_FINANCIAL_VARIABLES)

    # Verifica colunas presentes
    expected_cols = [
        "rubrica",
        "coluna_original",
        "n",
        "minimo",
        "q1",
        "mediana",
        "media",
        "q3",
        "maximo",
        "desvio_padrao",
        "iqr",
    ]
    for col in expected_cols:
        assert col in stats.columns

    # Verifica Ativo Total
    row_ativo = stats[stats["coluna_original"] == "ativo_total"].iloc[0]
    assert row_ativo["n"] == len(sample_panel_data)
    assert row_ativo["minimo"] == 1000.0
    assert row_ativo["maximo"] == 10000.0
    assert row_ativo["iqr"] == row_ativo["q3"] - row_ativo["q1"]
    assert row_ativo["q1"] <= row_ativo["mediana"] <= row_ativo["q3"]


def test_build_descriptive_statistics_table_missing_vars() -> None:
    """Testa erro quando nenhuma das variáveis solicitadas existe."""
    df_empty_vars = pd.DataFrame({"outra_coisa": [1, 2, 3]})
    with pytest.raises(ValueError, match="Nenhuma das variáveis"):
        build_descriptive_statistics_table(
            df_empty_vars, variables={"ativo_total": "Ativo"}
        )


def test_build_temporal_size_evolution_table(
    sample_panel_data: pd.DataFrame,
) -> None:
    """Testa o cálculo da trajetória temporal do porte mediano e médio.

    Args:
        sample_panel_data: Fixture com o painel sintético de dados.
    """
    res = build_temporal_size_evolution_table(sample_panel_data, years=[2000, 2007])

    assert len(res) == 2
    assert list(res["ano"]) == [2000, 2007]
    assert "ativo_total_mediana" in res.columns
    assert "ativo_total_media" in res.columns

    # Em 2000, coops têm ativos 1000, 2000, 3000 -> mediana = 2000
    assert res.loc[res["ano"] == 2000, "ativo_total_mediana"].iloc[0] == 2000.0


def test_format_academic_number() -> None:
    """Testa formatação no padrão brasileiro (ABNT)."""
    assert format_academic_number(1245, is_integer=True) == "1.245"
    assert format_academic_number(5.8634, is_percent=True, decimals=2) == "+5,86%"
    assert format_academic_number(-5.7297, is_percent=True, decimals=2) == "-5,73%"
    assert (
        format_academic_number(138662.487, is_currency=True, decimals=2) == "138.662,49"
    )
    assert format_academic_number(None) == "-"
    assert format_academic_number(np.nan) == "-"


def test_format_academic_table() -> None:
    """Testa formatação de DataFrame para exibição acadêmica."""
    df_raw = pd.DataFrame(
        {
            "coops": [1245, 1318],
            "var_pct": [0.0, 5.86],
            "ativo": [1000.5, 2000.75],
        }
    )

    df_fmt = format_academic_table(
        df_raw,
        integer_cols=["coops"],
        percent_cols=["var_pct"],
        currency_cols=["ativo"],
    )

    assert df_fmt["coops"].tolist() == ["1.245", "1.318"]
    assert df_fmt["var_pct"].tolist() == ["0,00%", "+5,86%"]
    assert df_fmt["ativo"].tolist() == ["1.000,50", "2.000,75"]

    # Testa percentual não-assinado e controle independente de decimais
    df_fmt_unsigned = format_academic_table(
        df_raw,
        unsigned_percent_cols=["var_pct"],
        percent_decimals=1,
    )
    assert df_fmt_unsigned["var_pct"].tolist() == ["0,0%", "5,9%"]


def test_export_table_artifacts(tmp_path: Path) -> None:
    """Testa a exportação de tabelas para CSV, Markdown e LaTeX.

    Args:
        tmp_path: Diretório temporário fornecido pelo pytest.
    """
    df_dummy = pd.DataFrame({"ano": [2000, 2001], "valor": [10, 20]})
    tables = {"tabela_teste": df_dummy}

    exported = export_table_artifacts(tables, tmp_path)

    assert "tabela_teste" in exported
    file_extensions = [p.suffix for p in exported["tabela_teste"]]

    assert ".csv" in file_extensions
    assert ".md" in file_extensions
    assert ".tex" in file_extensions

    for p in exported["tabela_teste"]:
        assert p.exists()
        assert p.stat().st_size > 0


def test_build_comprehensive_statistical_summary_metrics() -> None:
    """Testa o cálculo do resumo estatístico aprofundado com métricas conhecidas."""
    data = {
        "valor": [10.0, 20.0, 20.0, 30.0, 40.0, 50.0, 110.0, np.nan],
        "constante": [5.0, 5.0, 5.0, 5.0, 5.0, 5.0, 5.0, 5.0],
    }
    df = pd.DataFrame(data)

    res = build_comprehensive_statistical_summary(
        df,
        columns={"valor": "Valor Teste", "constante": "Constante Teste"},
    )

    assert isinstance(res, pd.DataFrame)
    assert len(res) == 2

    # Verifica linha da variável 'valor'
    row_val = res[res["coluna_original"] == "valor"].iloc[0]
    assert row_val["variavel"] == "Valor Teste"
    assert row_val["n"] == 7
    # 1 nulo em 8 = 12.5%
    assert np.isclose(row_val["pct_missing"], 12.5)
    # Média: (10 + 20 + 20 + 30 + 40 + 50 + 110) / 7 = 280 / 7 = 40.0
    assert np.isclose(row_val["media"], 40.0)
    # Moda empírica: 20.0 (aparece 2 vezes em 7 = 28.57%)
    assert np.isclose(row_val["moda"], 20.0)
    assert np.isclose(row_val["moda_freq_pct"], (2 / 7) * 100.0)
    # Mediana de [10, 20, 20, 30, 40, 50, 110] = 30.0
    assert np.isclose(row_val["mediana"], 30.0)
    # Min e Max
    assert row_val["minimo"] == 10.0
    assert row_val["maximo"] == 110.0
    # Quartis e IQR
    assert row_val["q1"] <= row_val["mediana"] <= row_val["q3"]
    assert np.isclose(row_val["iqr"], row_val["q3"] - row_val["q1"])
    # Dispersão
    assert row_val["desvio_padrao"] > 0
    assert np.isclose(row_val["variancia"], row_val["desvio_padrao"] ** 2)
    assert np.isclose(
        row_val["cv_pct"], (row_val["desvio_padrao"] / row_val["media"]) * 100.0
    )
    # Assimetria positiva devido ao outlier 110.0
    assert row_val["assimetria"] > 0

    # Verifica linha da constante (sem dispersão)
    row_const = res[res["coluna_original"] == "constante"].iloc[0]
    assert row_const["n"] == 8
    assert row_const["pct_missing"] == 0.0
    assert row_const["media"] == 5.0
    assert row_const["moda"] == 5.0
    assert row_const["moda_freq_pct"] == 100.0
    assert row_const["desvio_padrao"] == 0.0


def test_build_comprehensive_statistical_summary_inputs_and_errors() -> None:
    """Testa variações de entrada e tratamento de exceções do resumo estatístico."""
    df = pd.DataFrame({"a": [1.0, 2.0, 3.0], "b": [4.0, 5.0, 6.0]})

    # Passando lista de colunas
    res_list = build_comprehensive_statistical_summary(df, columns=["a"])
    assert len(res_list) == 1
    assert res_list["coluna_original"].iloc[0] == "a"

    # Passando None (todas as numéricas)
    res_none = build_comprehensive_statistical_summary(df, columns=None)
    assert len(res_none) == 2

    # DataFrame vazio
    with pytest.raises(ValueError, match="vazio"):
        build_comprehensive_statistical_summary(pd.DataFrame())

    # Tipo inválido de colunas
    with pytest.raises(ValueError, match="lista, um dicionário ou None"):
        build_comprehensive_statistical_summary(df, columns=123)  # type: ignore[arg-type]

    # Nenhuma coluna válida
    with pytest.raises(ValueError, match="Nenhuma coluna numérica válida"):
        build_comprehensive_statistical_summary(df, columns=["coluna_inexistente"])


def test_build_categorical_summary_metrics() -> None:
    """Testa o cálculo das estatísticas de caracterização categórica."""
    df = pd.DataFrame(
        {
            "uf": ["SP", "SP", "SP", "MG", "MG", "PR", None],
            "regiao": [
                "Sudeste",
                "Sudeste",
                "Sudeste",
                "Sudeste",
                "Sudeste",
                "Sul",
                "Sul",
            ],
        }
    )

    res = build_categorical_summary(
        df,
        columns={"uf": "Unidade Federativa", "regiao": "Região Geográfica"},
    )

    assert isinstance(res, pd.DataFrame)
    assert len(res) == 2

    # Verifica linha da UF
    row_uf = res[res["coluna_original"] == "uf"].iloc[0]
    assert row_uf["variavel"] == "Unidade Federativa"
    assert row_uf["n"] == 6
    assert np.isclose(row_uf["pct_missing"], (1 / 7) * 100.0)
    assert row_uf["n_categorias"] == 3
    assert row_uf["moda"] == "SP"
    assert row_uf["moda_freq_abs"] == 3
    assert np.isclose(row_uf["moda_freq_pct"], (3 / 6) * 100.0)
    assert row_uf["segunda_mais_freq"] == "MG"

    # Verifica linha de Região
    row_reg = res[res["coluna_original"] == "regiao"].iloc[0]
    assert row_reg["variavel"] == "Região Geográfica"
    assert row_reg["n"] == 7
    assert row_reg["pct_missing"] == 0.0
    assert row_reg["n_categorias"] == 2
    assert row_reg["moda"] == "Sudeste"
    assert row_reg["moda_freq_abs"] == 5
    assert np.isclose(row_reg["moda_freq_pct"], (5 / 7) * 100.0)
    assert row_reg["segunda_mais_freq"] == "Sul"


def test_build_categorical_summary_inputs_and_errors() -> None:
    """Testa variações de entrada e tratamento de erros do resumo categórico."""
    df = pd.DataFrame(
        {
            "categoria": ["A", "B", "A"],
            "numero": [1, 2, 3],
        }
    )

    # Seleção automática de colunas categóricas (None)
    res_none = build_categorical_summary(df, columns=None)
    assert len(res_none) == 1
    assert res_none["coluna_original"].iloc[0] == "categoria"

    # Passando lista
    res_list = build_categorical_summary(df, columns=["categoria"])
    assert len(res_list) == 1

    # DataFrame vazio
    with pytest.raises(ValueError, match="vazio"):
        build_categorical_summary(pd.DataFrame())

    # Tipo inválido
    with pytest.raises(ValueError, match="lista, um dicionário ou None"):
        build_categorical_summary(df, columns=456)  # type: ignore[arg-type]

    # Nenhuma coluna categórica encontrada
    df_num = pd.DataFrame({"x": [1, 2], "y": [3, 4]})
    with pytest.raises(ValueError, match="Nenhuma coluna categórica válida"):
        build_categorical_summary(df_num, columns=None)
