"""Réunion ouverte et étape courante.

La réunion est enregistrée sur disque à chaque changement et son identifiant est gardé dans
l'adresse de la page (?reunion=...&etape=...) : un rafraîchissement du navigateur la rouvre au
même endroit au lieu de faire perdre les minutes de calcul de la transcription.
"""

from __future__ import annotations

import streamlit as st

from compte_rendu.schemas import Reunion
from compte_rendu.stockage import fichiers

ETAPES = {1: "Enregistrement", 2: "Transcription", 3: "Compte rendu", 4: "Export et envoi"}


def reunion() -> Reunion | None:
    courante = st.session_state.get("reunion")
    if courante is None and (identifiant := st.query_params.get("reunion")):
        try:
            courante = fichiers.lire(identifiant)
        except (OSError, ValueError):
            st.query_params.clear()
            return None
        st.session_state["reunion"] = courante
    return courante


def etape() -> int:
    r = reunion()
    if r is None:
        return 1
    try:
        demandee = int(st.query_params.get("etape", 0))
    except ValueError:
        demandee = 0
    return demandee if 1 <= demandee <= etape_max(r) else etape_max(r)


def etape_max(r: Reunion) -> int:
    """Dernière étape accessible pour cette réunion."""
    if r.compte_rendu is not None:
        return 4 if r.valide else 3
    return 2


def ouvrir(r: Reunion, etape_voulue: int | None = None) -> None:
    st.session_state["reunion"] = r
    st.query_params["reunion"] = r.identifiant
    st.query_params["etape"] = str(etape_voulue or etape_max(r))


def aller(n: int) -> None:
    st.query_params["etape"] = str(n)


def fermer() -> None:
    st.session_state.pop("reunion", None)
    st.query_params.clear()


def maj(r: Reunion, **champs) -> Reunion:
    """Modifie la réunion ouverte et l'enregistre. Toute modification annule la validation."""
    if "valide" not in champs and any(c in champs for c in ("compte_rendu", "titre")):
        champs["valide"] = False
    nouvelle = r.model_copy(update=champs)
    fichiers.enregistrer(nouvelle)
    st.session_state["reunion"] = nouvelle
    return nouvelle
