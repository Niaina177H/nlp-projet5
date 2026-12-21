"""Suivi des tâches enregistrées dans SQLite par le workflow n8n, classées par urgence."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from html import escape

import streamlit as st

from compte_rendu.config import RACINE, get_settings
from compte_rendu.formats import date_courte, date_longue
from compte_rendu.stockage import (
    OUVERTS,
    STATUTS,
    changer_statut,
    connecter,
    initialiser,
    lister_taches,
)
from interface import rendu, style

OUVERTES = OUVERTS
HORIZON = 7  # jours : au-delà, la tâche passe dans « Plus tard »


def _echeance_html(ligne, aujourd_hui: date) -> str:
    dite = (f' <span class="cr-dite">«&nbsp;{escape(ligne["echeance_texte"])}&nbsp;»</span>'
            if ligne["echeance_texte"] else "")
    if not ligne["echeance"]:
        return rendu.manque("non précisée") + dite
    jour = date.fromisoformat(ligne["echeance"])
    texte = escape(date_courte(jour))
    if ligne["statut"] in OUVERTES:
        ecart = (jour - aujourd_hui).days
        if ecart < 0:
            texte += f'<br><span class="cr-retard">en retard de {-ecart} j</span>'
        elif ecart == 0:
            texte += '<br><span class="cr-bientot">aujourd\'hui</span>'
        elif ecart <= HORIZON:
            texte += f'<br><span class="cr-bientot">dans {ecart} j</span>'
    if ligne["signale_le"]:
        # Rappel noté par le workflow n8n « rappel des échéances » (table signalements).
        signale = datetime.fromisoformat(ligne["signale_le"]).date()
        texte += (f'<br><span class="cr-dite">rappelée par n8n le '
                  f'{escape(date_courte(signale))}</span>')
    return texte


def _groupes(lignes, aujourd_hui: date) -> list[tuple[str, list]]:
    # Les tâches fermées sont affichées séparément dans un repli.
    limite = (aujourd_hui + timedelta(days=HORIZON)).isoformat()
    jour = aujourd_hui.isoformat()
    ouvertes = [x for x in lignes if x["statut"] in OUVERTES]
    return [
        ("En retard", [x for x in ouvertes if x["echeance"] and x["echeance"] < jour]),
        (f"Dans les {HORIZON} jours",
         [x for x in ouvertes if x["echeance"] and jour <= x["echeance"] <= limite]),
        ("Plus tard", [x for x in ouvertes if x["echeance"] and x["echeance"] > limite]),
        ("Sans échéance", [x for x in ouvertes if not x["echeance"]]),
    ]


def _ligne(conn, x, aujourd_hui: date) -> None:
    with st.container(key=f"ligne_{x['id']}"):
        tache, responsable, echeance, statut = st.columns(
            [6, 2, 2.2, 1.8], vertical_alignment="center"
        )
        reunion = escape(x["reunion"])
        if x["date_reunion"]:
            reunion += f" · {escape(date_courte(date.fromisoformat(x['date_reunion'])))}"
        tache.html(f'<div class="cr-suivi-tache">{escape(x["description"])}</div>'
                   f'<div class="cr-suivi-reunion">{reunion}</div>')
        responsable.html(escape(x["responsable"]) if x["responsable"]
                         else rendu.manque("non précisé"))
        echeance.html(_echeance_html(x, aujourd_hui))
        choix = statut.selectbox(
            "Statut", list(STATUTS), index=list(STATUTS).index(x["statut"]),
            format_func=STATUTS.get, key=f"statut_{x['id']}", label_visibility="collapsed",
        )
        if choix != x["statut"]:
            changer_statut(conn, x["id"], choix)
            st.toast(f"« {x['description']} » : {STATUTS[choix].lower()}")
            st.rerun()


def _entetes() -> None:
    colonnes = st.columns([6, 2, 2.2, 1.8])
    for colonne, nom in zip(colonnes, ["Tâche", "Responsable", "Échéance", "Statut"],
                            strict=True):
        colonne.html(f'<span class="cr-entete-colonne">{nom}</span>')


def afficher() -> None:
    style.appliquer()
    st.html("<style>[class*='st-key-ligne_'] { border-top: 1px solid var(--cr-filet);"
            " padding-top: 0.45rem; }</style>")
    st.html('<p class="cr-surtitre">Suivi des actions</p>')
    st.title("Suivi des tâches")

    s = get_settings()
    aujourd_hui = date.today()
    if not s.db_path.exists():
        st.info("La base n'existe pas encore : lancer `compte-rendu init-db`.")
        return
    initialiser(s.db_path)  # met à niveau une base créée par une version précédente
    conn = connecter(s.db_path)
    try:
        lignes = lister_taches(conn)
        reunions = {x["reunion"] for x in lignes}
        try:
            base = s.db_path.relative_to(RACINE).as_posix()
        except ValueError:
            base = s.db_path.name
        st.html(
            f'<p class="cr-infos">{len(lignes)} tâches issues de {len(reunions)} réunions'
            f" &nbsp;·&nbsp; {escape(date_longue(aujourd_hui))}</p>"
            f'<p class="cr-provenance">Tâches enregistrées par le workflow n8n dans {base}. '
            "Les responsables et échéances non précisés pendant la réunion restent vides. "
            "Chaque matin, n8n signale une fois les échéances proches ou dépassées."
            "</p>"
        )
        if not lignes:
            st.info("Aucune tâche pour l'instant. Elles arrivent ici quand un compte rendu "
                    "validé est envoyé à n8n, à la dernière étape de la page Compte rendu.")
            return

        for titre, groupe in _groupes(lignes, aujourd_hui):
            if not groupe:
                continue
            st.html(rendu.titre_section(titre, compte=len(groupe)))
            _entetes()
            for x in groupe:
                _ligne(conn, x, aujourd_hui)

        fermees = [x for x in lignes if x["statut"] not in OUVERTES]
        if fermees:
            with st.expander(f"Terminées ou annulées ({len(fermees)})"):
                for x in fermees:
                    _ligne(conn, x, aujourd_hui)
    finally:
        conn.close()
