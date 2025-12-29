import datetime as dt
import io
from typing import Literal

import polars as pl
import streamlit as st

from src import logger
from src.components.icons import icon
from src.components.message import message
from src.data import database
from src.middlewares import middleware
from src.models.exceptions import CustomException


def bouton_telechargement(table: Literal["référentiel", "accomplissements"]):
    if table == "référentiel":
        key = "df_referentiel"

    elif table == "accomplissements":
        key = "df_contributions"

    if key not in st.session_state:
        return

    df: pl.DataFrame = st.session_state[key]

    data = df.write_csv()

    timestamp = dt.datetime.now().strftime("%Y%m%dT%H%M%S")

    file_name = f"{timestamp}_{table}.csv"

    label = "Télécharger"

    if table == "référentiel":
        label = f"{label} mon {table}"

    elif table == "accomplissements":
        label = f"{label} mes {table}"

    st.download_button(
        disabled=df.is_empty(),
        label=f"Télécharger mon {table}",
        type="primary",
        data=data,
        file_name=file_name,
        mime="text/csv",
        icon=icon("download"),
    )

    logger.info(f"{table} téléchargé.")


def bouton_actualisation(table: Literal["référentiel", "accomplissements"]):
    label = "Actualiser"

    if table == "référentiel":
        label = f"{label} le {table}"

    elif table == "accomplissements":
        label = f"{label} les {table}"

    if st.button(label=label, icon=icon("refresh"), type="secondary"):
        with st.spinner(show_time=True, text="Actualisation..."):
            if table == "référentiel":
                database.fetch_user_referentiel()

            elif table == "accomplissements":
                database.fetch_user_accomplissements()

            st.rerun()


@st.dialog("Aperçu des données", on_dismiss="rerun")
def dataframe_preview(file: io.BytesIO, format: Literal["xlsx", "csv"] = "xlsx"):
    if format == "xlsx":
        df = pl.read_excel(file)

    elif format == "csv":
        df = pl.read_csv(file)

    st.dataframe(df)

    if st.button(label="Valider les données", icon=icon("check_circle")):
        with st.spinner(show_time=True, text="Intégration des données..."):
            try:
                df = middleware.middleware_contributions(df)

                df = df.rename(
                    {
                        "Label": "label",
                        "Catégorie": "categorie",
                        "Score": "score",
                        "Echéance": "echeance",
                        "Fréquence": "frequence",
                    }
                )

                database.upsert_referentiel(df)

                message("Le référentiel a bien été importé !", "success")

                st.rerun()

            except CustomException as error:
                logger.error(error)

                message(str(error), "error")

            except Exception as error:
                logger.error(error)

                raise error


def bouton_import(table: Literal["référentiel", "accomplissements"] = "référentiel"):
    label = "Importer"

    if table == "référentiel":
        label = f"{label} un {table}"

    elif table == "accomplissements":
        label = f"{label} des {table}"

    if st.button(
        label=label,
        icon=icon("upload"),
        type="tertiary",
        help="Le plus simple est d'exporter un référentiel puis de le remplir et le réimporter.",
    ):
        st.file_uploader(
            label="Sélectionnez un fichier .xlsx avec les bonnes colonnes :",
            type="xlsx",
            key="import_fichier_referentiel",
        )

    uploaded_file = st.session_state.get("import_fichier_referentiel", None)

    if uploaded_file is not None:
        dataframe_preview(uploaded_file, "xlsx")
