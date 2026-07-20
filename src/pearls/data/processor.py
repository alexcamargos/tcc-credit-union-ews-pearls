"""Transformações temporais aplicadas antes dos indicadores PEARLS."""

import pandas as pd
from loguru import logger


class DataProcessor:
    """Executa transformações antes da engenharia de indicadores."""

    @staticmethod
    def create_lags(
        df: pd.DataFrame,
        columns_to_lag: list[str],
        sort_date_col: str = "data_base",
        group_col: str = "cnpj_agrupado",
    ) -> pd.DataFrame:
        """Cria colunas defasadas (`_lag1`) para cálculos temporais.

        As especificações PEARLS combinam variáveis de fluxo com médias de
        estoques em `t` e `t-1`, por isso a ordenação por instituição e data é
        parte da regra de cálculo.

        Args:
            df: DataFrame de entrada.
            columns_to_lag: Colunas para as quais será calculado lag 1.
            sort_date_col: Coluna usada para ordenação cronológica.
            group_col: Coluna que identifica a instituição.

        Returns:
            DataFrame original acrescido das colunas com sufixo `_lag1`.
        """
        logger.info(
            f"Criando lag1 para {len(columns_to_lag)} colunas, agrupado por {group_col}"
        )

        # O shift só é válido depois de ordenar cada instituição no tempo.
        df = df.sort_values(by=[group_col, sort_date_col])

        # Colunas ausentes são ignoradas para preservar compatibilidade entre schemas.
        existing_cols = [c for c in columns_to_lag if c in df.columns]

        if not existing_cols:
            logger.warning("Nenhuma coluna disponível para cálculo de lag.")
            return df

        lagged_df = df.groupby(group_col)[existing_cols].shift(1)

        rename_dict = {col: f"{col}_lag1" for col in existing_cols}
        lagged_df = lagged_df.rename(columns=rename_dict)

        df_out = pd.concat([df, lagged_df], axis=1)

        logger.info(f"Lags criados com sucesso. Formato atual: {df_out.shape}")

        return df_out
