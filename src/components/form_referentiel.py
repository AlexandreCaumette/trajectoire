import polars as pl
import streamlit as st

from src import logger
from src.components.icons import icon
from src.components.message import message
from src.data import database
from src.middlewares import middleware
from src.models.exceptions import CustomException


def ajouter_nouvelle_contribution(contribution: dict):
    try:
        contribution = middleware.middleware_contribution(contribution)

        database.upsert_referentiel(contribution)

        message("La nouvelle contribution a bien été ajoutée !", "success")

        st.rerun()

    except CustomException as error:
        logger.error(error)

        message(str(error), "error")

    except Exception as error:
        logger.error(error)

        raise error


def form_referentiel():
    df_referentiel: pl.DataFrame = st.session_state["df_referentiel"]

    label = st.text_input(
        label="Saisissez le label de la contribution :",
        placeholder="Séance d'escrime, Massage californien, etc.",
        icon=icon("label"),
        help="Le label sera l'identifiant unique de cet élément.",
    )

    options_categorie = []

    is_update = False

    if not df_referentiel.is_empty():
        if not df_referentiel.filter(pl.col("Label").eq(label)).is_empty():
            is_update = True

            message(
                "Ce label d'accomplissement existe déjà, il va être modifié.",
                "info",
            )

        options_categorie = df_referentiel["Catégorie"].unique().sort().to_list()

    default_categories = ["Sport", "Santé", "Relation", "Culture"]

    options_categorie = list(set(options_categorie + default_categories))

    categorie = st.selectbox(
        label="🗂️ Sélectionner la catégorie de la contribution :",
        options=options_categorie,
        accept_new_options=True,
        help="Les résultats sont agrégés par catégorie, il faut donc ranger cet accomplissement dans une catégorie.",
    )

    score = st.number_input(
        label="Saisissez le score de la contribution :",
        min_value=0,
        step=5,
        icon=icon("sports_score"),
        help="Le score est relatif et permet de comparer 2 accomplissements entre eux : plus un score est élevé plus l'accomplissement a de l'importance dans ma trajectoire.",
    )

    contribution = {"score": score, "categorie": categorie, "label": label}

    quantite = st.number_input(
        label="Sélectionner la quantité associée à la fréquence :",
        min_value=0,
        value=1,
        step=1,
    )

    dict_options = {
        f"{quantite} par jour": f"{quantite}d",
        f"{quantite} par semaine": f"{quantite}w",
        f"{quantite} par mois": f"{quantite}mo",
        f"{quantite} par année": f"{quantite}y",
    }

    options_frequence = dict_options.keys()

    frequence = st.radio(
        label="Sélectionner la fréquence d'accomplissement théorique :",
        options=options_frequence,
        index=3,
    )

    frequence = dict_options.get(frequence, "1y")

    if frequence is not None:
        contribution.update({"frequence": frequence})

    if frequence == "1y":
        echeance = st.date_input(
            label="📅 Saisissez l'échéance de la contribution :",
            format="DD/MM/YYYY",
            value=None,
            help="Laisser la date vide si la contribution n'a pas d'échéance particulière.",
        )

        if echeance is not None:
            contribution.update({"echeance": echeance.isoformat()})

    st.divider()

    if st.button(
        label="Modifier" if is_update else "Ajouter",
        icon=icon("edit") if is_update else icon("check_circle"),
        type="primary",
    ):
        with st.spinner(show_time=True, text="Enregistrement de la contribution..."):
            ajouter_nouvelle_contribution(contribution)
