import polars as pl
import streamlit as st

from src.models.exceptions import CustomException


def middleware_contributions(df: pl.DataFrame) -> pl.DataFrame:
    df_referentiel: pl.DataFrame = st.session_state["df_referentiel"]

    if "Label" not in df.columns:
        raise CustomException("Le label est absent des données !")

    if df.is_empty():
        return df

    if df.filter(pl.col("Label").is_duplicated()).height > 0:
        raise CustomException("Il y a des labels en double dans les données !")

    if df_referentiel.is_empty():
        return df

    if df.filter(pl.col("Label").is_in(df_referentiel["Label"])).height > 0:
        raise CustomException(
            "Il y a des labels qui existent déjà dans le référentiel !"
        )

    return df


def middleware_contribution(contribution: dict) -> dict:
    df_referentiel: pl.DataFrame = st.session_state["df_referentiel"]

    if "label" not in contribution:
        raise CustomException("Le label est absent de la contribution !")

    if df_referentiel.is_empty():
        return contribution

    return contribution
