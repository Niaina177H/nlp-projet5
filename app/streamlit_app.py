"""Interface de l'application : de l'enregistrement d'une réunion au compte rendu validé.

Lancer depuis la racine du projet : streamlit run app/streamlit_app.py
Pages : vues/reunion.py (import, transcription, compte rendu, export) et vues/suivi.py (tâches).
"""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from vues import reunion, suivi

STATIQUE = Path(__file__).parent / "static"

st.set_page_config(
    page_title="Comptes rendus de réunion",
    page_icon=str(STATIQUE / "logo.svg"),
    layout="wide",
)
st.logo(str(STATIQUE / "logo.svg"), size="medium")

st.navigation(
    [
        st.Page(reunion.afficher, title="Compte rendu", icon=":material/description:",
                url_path="reunion", default=True),
        st.Page(suivi.afficher, title="Suivi des tâches", icon=":material/checklist:",
                url_path="suivi"),
    ],
    position="top",
).run()
