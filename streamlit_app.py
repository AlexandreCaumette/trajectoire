import streamlit as st

from src.components import metriques
from src.components.login import main_signout
from src.data import database
from src.pages.page_accomplissements import main_accomplissement
from src.pages.page_accueil import main_accueil
from src.pages.page_referentiel import main_referentiel
from src.pages.page_reset_password import main_reset_password
from src.pages.page_todo import main_todo
from src.pages.page_trajectoire import main_trajectoire


def main_app():
    st.title("Ma trajectoire annuelle")

    st.set_page_config(layout="wide")

    st.html(body="src/styles/style.css")

    st.logo(image="assets/logo/logo_big.svg", icon_image="assets/logo/logo.svg")

    with st.sidebar:
        if database.is_logged_in():
            st.text("Mes indicateurs d'avancement")

            metriques.metrique_annuelle()

            metriques.metrique_a_date()

            st.divider()

            main_signout()

    page_accueil = st.Page(
        page=main_accueil, title="Accueil", icon="🏡", default=True, url_path="accueil"
    )
    page_referentiel = st.Page(
        page=main_referentiel, title="Mon référentiel", icon="⚙️", url_path="referentiel"
    )
    page_accomplissement = st.Page(
        page=main_accomplissement,
        title="Mes accomplissements",
        icon="🎉",
        url_path="accomplissements",
    )
    page_trajectoire = st.Page(
        page=main_trajectoire, title="Ma trajectoire", icon="🚀", url_path="trajectoire"
    )

    page_todo = st.Page(page=main_todo, title="Ma to-do", icon="📋", url_path="todo")

    pages = [page_accueil]

    if "current_page" not in st.session_state:
        st.session_state["current_page"] = page_accueil.url_path

    if database.is_logged_in():
        if "df_referentiel" not in st.session_state:
            database.fetch_user_referentiel()

        pages.append(page_referentiel)

        if "df_contributions" not in st.session_state:
            database.fetch_user_accomplissements()

        if not st.session_state.df_referentiel.is_empty():
            pages.append(page_accomplissement)

        if not st.session_state.df_contributions.is_empty():
            pages.append(page_trajectoire)
            pages.append(page_todo)

    current_page = st.navigation(pages=pages)

    st.session_state["current_page"] = current_page.url_path

    current_page.run()


def main():
    url = st.context.url

    if url is not None and "reset-password" in url:
        main_reset_password()

    else:
        main_app()


if __name__ == "__main__":
    main()
