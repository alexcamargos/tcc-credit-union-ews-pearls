import pytest
import pandas as pd
from src.pearls.config import accounts


@pytest.fixture
def df_base() -> pd.DataFrame:
    """DataFrame mínimo para testes gerais do grupo."""
    return pd.DataFrame(
        {
            "Código": [1, 1, 2, 2],
            "Data": ["2022-12-31", "2023-12-31", "2022-12-31", "2023-12-31"],
            accounts.OPERACOES_CREDITO_BRUTO: [
                1_000_000,
                1_200_000,
                500_000,
                600_000,
            ],  # Carteira bruta
            accounts.PROVISAO_OPERACOES_CREDITO: [
                50_000,
                60_000,
                25_000,
                30_000,
            ],  # Provisão
            accounts.ATIVO_TOTAL: [1_500_000, 1_700_000, 800_000, 900_000],  # Ativo
            accounts.APLICACOES_INTERFINANCEIRAS: [
                100_000,
                80_000,
                50_000,
                70_000,
            ],  # Aplicações interfinanceiras
            accounts.TVM_DERIVATIVOS: [20_000, 25_000, 10_000, 15_000],  # TVM
            accounts.DEPOSITOS_TOTAL: [
                800_000,
                900_000,
                400_000,
                450_000,
            ],  # Depósitos totais
            accounts.DEPOSITOS_INTERFINANCEIROS: [
                0,
                0,
                0,
                0,
            ],  # Depósitos interfinanceiros
            accounts.OBG_EMPRESTIMOS_REPASSES: [
                50_000,
                60_000,
                30_000,
                40_000,
            ],  # Obrigações por empréstimos
            accounts.PL_TOTAL: [200_000, 250_000, 150_000, 160_000],  # PL Total
        }
    ).set_index(["Código", "Data"])
