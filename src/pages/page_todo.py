import datetime as dt

import polars as pl
import streamlit as st
from dateutil.relativedelta import relativedelta

from src.components.message import message
from src.data import data


def main_todo():
    st.header("Ma to-do liste des contributions à accomplir 📋")

    today = dt.date.today()

    df_objectif = data.objectif(agregation="Date et Label")
    df_accomplissements: pl.DataFrame = st.session_state.df_contributions

    df_todo = df_objectif.join(df_accomplissements, how="left", on=["Label", "Date"])
    df_todo = df_todo.filter(pl.col("id").is_null())
    df_todo = df_todo.drop(["id", "Catégorie_right", "Score_right"])

    with st.expander(label="🗓️ A faire avant la fin de la journée", expanded=True):
        df = df_todo.filter(pl.col("Date").eq(today))

        if df.is_empty():
            message("Tout a été accompli pour aujourd'hui !", "success")

            st.balloons()

        else:
            st.dataframe(data=df, column_config={"Score cumulé": None})

    with st.expander(label="🗓️ A faire avant la fin de la semaine"):
        debut_semaine = today - dt.timedelta(days=today.weekday())
        fin_semaine = debut_semaine + dt.timedelta(days=6)

        df = df_todo.filter(pl.col("Date").is_between(debut_semaine, fin_semaine))

        if df.is_empty():
            message("Tout a été accompli pour cette semaine !", "success")

            st.balloons()

        else:
            st.dataframe(data=df, column_config={"Score cumulé": None})

    with st.expander(label="🗓️ A faire avant la fin du mois"):
        debut_mois = today.replace(day=1)
        fin_mois = debut_mois + relativedelta(months=1) - dt.timedelta(days=1)

        df = df_todo.filter(pl.col("Date").is_between(debut_mois, fin_mois))

        if df.is_empty():
            message("Tout a été accompli pour ce mois-ci !", "success")

            st.balloons()

        else:
            st.dataframe(data=df, column_config={"Score cumulé": None})

    with st.expander(label="🗓️ A faire avant la fin de l'année"):
        debut_annee = today.replace(month=1, day=1)
        fin_annee = debut_annee + relativedelta(years=1) - dt.timedelta(days=1)

        df = df_todo.filter(pl.col("Date").is_between(debut_annee, fin_annee))

        st.dataframe(data=df, column_config={"Score cumulé": None})
