import polars as pl
import streamlit as st
import supabase
from supabase import Client, create_client

from src import logger

SCHEMA_CONTRIBUTIONS = {
    "Label": pl.String,
    "Catégorie": pl.String,
    "Score": pl.Float32,
    "Date": pl.Date,
}

SCHEMA_REFERENTIEL = {
    "Label": pl.String,
    "Catégorie": pl.String,
    "Score": pl.Float32,
    "Echéance": pl.Date,
    "Fréquence": pl.String,
}


@st.cache_resource
def init_database_connection() -> Client:
    try:
        logger.info("Tentative de connexion à la base de données.")

        url: str = st.secrets.supabase_credentials.get("SUPABASE_URL", "")
        key: str = st.secrets.supabase_credentials.get("SUPABASE_KEY", "")

        connection: Client = create_client(url, key)

        logger.info("Connexion à la base de données réussie.")

        return connection

    except Exception as error:
        logger.error(error)

        raise error


def fetch_user_referentiel():
    try:
        logger.debug("SELECT FROM REFERENTIEL.")

        connection = init_database_connection()

        response = (
            connection.table("referentiel")
            .select("id, label, categorie, score, echeance, frequence")
            .execute()
        )

        data = response.data

        df = pl.DataFrame(data=data)

        if not df.is_empty():
            df = df.rename(
                {
                    "label": "Label",
                    "categorie": "Catégorie",
                    "score": "Score",
                    "echeance": "Echéance",
                    "frequence": "Fréquence",
                }
            )

            df = df.with_columns(
                pl.col("Echéance").str.strptime(dtype=pl.Date, format="%Y-%m-%d")
            )

        st.session_state["df_referentiel"] = df

    except Exception as error:
        logger.error(error)

        raise error


def fetch_user_accomplissements():
    try:
        logger.debug("Extraction des accomplissements.")

        connection = init_database_connection()

        response = (
            connection.table("accomplissements")
            .select("id, label, categorie, score, date")
            .execute()
        )

        data = response.data

        df = pl.DataFrame(data=data)

        if not df.is_empty():
            df = df.rename(
                {
                    "label": "Label",
                    "categorie": "Catégorie",
                    "score": "Score",
                    "date": "Date",
                }
            )

            df = df.with_columns(
                pl.col("Date").str.strptime(dtype=pl.Date, format="%Y-%m-%d")
            )

        st.session_state["df_contributions"] = df

    except Exception as error:
        logger.error(error)

        raise error


def get_user_id() -> str:
    if "user" not in st.session_state:
        return ""

    return st.session_state.user.id


def is_logged_in() -> bool:
    return get_user_id() != ""


def upsert_referentiel(payload: dict | pl.DataFrame):
    try:
        logger.info("UPSERT d'un élément dans le référentiel.")

        connection = init_database_connection()

        if isinstance(payload, dict):
            payload["id_user"] = get_user_id()

            connection.table("referentiel").upsert(json=payload).execute()

        elif isinstance(payload, pl.DataFrame):
            payload = payload.with_columns(pl.lit(get_user_id()).alias("id_user"))

            connection.table("referentiel").upsert(json=payload.to_dicts()).execute()

        logger.debug("UPSERT réussi.")

        fetch_user_referentiel()

    except Exception as error:
        logger.error(error)

        raise error


def upsert_accomplissement(payload: dict):
    try:
        logger.info("UPSERT d'un élément dans les accomplissements.")

        connection = init_database_connection()

        payload["id_user"] = get_user_id()

        connection.table("accomplissements").insert(json=payload).execute()

        logger.debug("INSERT réussi.")

        fetch_user_accomplissements()

    except Exception as error:
        logger.error(error)

        raise error


def signin_user(email: str, password: str) -> None | str:
    try:
        logger.debug("Tentative de connexion.")

        connection = init_database_connection()

        response = connection.auth.sign_in_with_password(
            {
                "email": email,
                "password": password,
            }
        )

        st.session_state["user"] = response.user

        logger.debug("Connexion réussie.")

    except supabase.AuthApiError as error:
        logger.error(error)

        return error.message

    except Exception as error:
        logger.error(error)

        raise error


def signup_user(email: str, password: str):
    try:
        logger.debug("Tentative de création de compte.")

        connection = init_database_connection()

        connection.auth.sign_up(
            {
                "email": email,
                "password": password,
            }
        )

        logger.debug("Création de compte réussie.")

    except Exception as error:
        logger.error(error)

        raise error


def signout_user():
    try:
        logger.debug("Tentative de déconnexion.")

        connection = init_database_connection()

        connection.auth.sign_out()

        st.session_state.clear()

        logger.debug("Déconnexion réussie.")

    except Exception as error:
        logger.error(error)

        raise error


def delete_referentiel(id_referentiel: int | list[int]):
    try:
        logger.info("DELETE FROM REFERENTIEL.")

        connection = init_database_connection()

        if isinstance(id_referentiel, int):
            id_referentiel = [id_referentiel]

        connection.table("referentiel").delete().in_("id", id_referentiel).execute()

        logger.debug("DELETE SUCCEED.")

        fetch_user_referentiel()

    except Exception as error:
        logger.error(error)

        raise error


def delete_accomplissement(id_accomplissement: int | list[int]):
    try:
        logger.info("DELETE FROM ACCOMPLISSEMENTS.")

        connection = init_database_connection()

        if isinstance(id_accomplissement, int):
            id_accomplissement = [id_accomplissement]

        (
            connection.table("accomplissements")
            .delete()
            .in_("id", id_accomplissement)
            .execute()
        )

        logger.debug("DELETE SUCCEED.")

        fetch_user_accomplissements()

    except Exception as error:
        logger.error(error)

        raise error


def send_reset_email(email: str):
    try:
        logger.debug("Envoi du mail de réinitialisation de mot de passe.")

        connection = init_database_connection()

        connection.auth.reset_password_for_email(
            email,
            {
                "redirect_to": st.secrets.supabase_credentials.get(
                    "RESET_PASSWORD_URL", ""
                ),
            },
        )

        logger.debug("Envoi du mail réussi.")

    except Exception as error:
        logger.error(error)

        raise error


def reset_password(password: str):
    try:
        logger.debug("_n\n\nRéinitialisation du mot de passe.")

        access_token = st.query_params.get("access_token", "")
        refresh_token = st.query_params.get("refresh_token", "")

        connection = init_database_connection()

        connection.auth.set_session(
            access_token=access_token, refresh_token=refresh_token
        )

        connection.auth.update_user({"password": password})

        logger.debug("Réinitialisation réussie.")

    except Exception as error:
        logger.error(error)

        raise error
