"""Page principale : de l'enregistrement au compte rendu validé, en quatre étapes."""

from __future__ import annotations

import time
from datetime import date
from html import escape

import streamlit as st

from compte_rendu import diagnostic
from compte_rendu.config import RACINE, get_settings
from compte_rendu.exemple import charger_exemple, reunions_corpus
from compte_rendu.export import citations, provenance, vers_markdown, vers_pdf
from compte_rendu.formats import date_longue, duree, horodatage
from compte_rendu.schemas import Decision, Reunion, Tache
from compte_rendu.stockage import fichiers
from interface import etat, rendu, style

FORMATS_AUDIO = ["wav", "mp3", "m4a", "ogg", "flac", "webm"]
ORIGINES = {
    "voix": ":green[reconnu à la voix]",
    "deduction": ":orange[déduit du texte, à vérifier]",
    "validation": ":gray[validé]",
}


def _relatif(chemin) -> str:
    try:
        return str(chemin.relative_to(RACINE)).replace("\\", "/")
    except ValueError:
        return str(chemin)


def _liste(texte: str) -> list[str]:
    return [p.strip() for p in texte.split(",") if p.strip()]


def _court(texte: str, limite: int = 90) -> str:
    if len(texte) <= limite:
        return texte
    return texte[:limite].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def _prenoms(r: Reunion) -> list[str]:
    """Prénoms proposés dans les listes : participants annoncés et locuteurs nommés."""
    noms = list(r.participants)
    if r.transcription:
        noms += [n for n in r.transcription.noms_locuteurs.values() if n not in noms]
    return noms


# --- Accueil ----------------------------------------------------------------------------------


@st.cache_data(ttl=20, show_spinner=False)
def _controles() -> list[diagnostic.Controle]:
    return diagnostic.controles(delai=1)


def panneau_etat() -> None:
    st.subheader("Sur cet ordinateur")
    lignes = "".join(
        f'<li><span class="cr-pastille cr-pastille-{c.etat}"></span>'
        f'<span class="cr-etat-brique">{escape(c.brique)}</span>'
        f'<span class="cr-etat-detail">{escape(c.detail)}</span></li>'
        for c in _controles()
    )
    st.html(f'<ul class="cr-etat">{lignes}</ul>')
    st.caption("Audio, transcriptions et comptes rendus ne quittent pas cette machine.")


def _etat_reunion(r: Reunion) -> str:
    if r.compte_rendu:
        etat_cr = "validé" if r.valide else "à relire"
        if r.origine_compte_rendu == "modele":
            return f"compte rendu {r.modele_llm or 'du LLM'}, {etat_cr}"
        return f"compte rendu annoté, {etat_cr}"
    if r.transcription:
        return "transcrite"
    return "audio importé"


def panneau_reprendre() -> None:
    st.subheader("Reprendre")
    reunions = fichiers.lister()
    if not reunions:
        st.caption("Aucune réunion enregistrée pour l'instant.")
        return
    for r in reunions[:6]:
        texte, bouton = st.columns([5, 1.3], vertical_alignment="center")
        jour = date_longue(r.date_reunion) if r.date_reunion else "date inconnue"
        texte.html(
            f'<div class="cr-suivi-tache">{escape(r.titre)}</div>'
            f'<div class="cr-suivi-reunion">{"exemple · " if r.exemple else ""}{jour}'
            f" · {escape(_etat_reunion(r))}</div>"
        )
        if bouton.button("Ouvrir", key=f"ouvrir_{r.identifiant}", type="tertiary"):
            etat.ouvrir(r)
            st.rerun()


def panneau_exemples() -> None:
    corpus = reunions_corpus()
    if not corpus:
        return
    st.subheader("Exemples du corpus")
    st.caption(
        "Réunions fictives ouvertes sans audio : dialogue du scénario et compte rendu écrit à la "
        "main. Pour découvrir l'interface ou tester le LLM sur un texte sans erreur de "
        "transcription."
    )
    choix, bouton = st.columns([5, 1.3], vertical_alignment="bottom")
    identifiant = choix.selectbox(
        "Réunion du corpus",
        list(corpus),
        format_func=lambda k: f"{k.removeprefix('reunion_')} · {corpus[k]}",
        label_visibility="collapsed",
    )
    if bouton.button("Ouvrir", key="ouvrir_exemple", type="tertiary"):
        exemple = charger_exemple(identifiant)
        try:  # déjà ouvert : on garde les modifications (prénoms, compte rendu du LLM)
            exemple = fichiers.lire(exemple.identifiant)
        except OSError:
            fichiers.enregistrer(exemple)
        etat.ouvrir(exemple, 3)
        st.rerun()


def accueil() -> None:
    st.html('<p class="cr-surtitre">Comptes rendus de réunion</p>')
    st.title("Nouvelle réunion")
    st.html(
        '<p class="cr-infos">De l\'enregistrement audio au compte rendu validé et aux tâches '
        "suivies, sans rien envoyer hors de cet ordinateur.</p>"
    )
    gauche, droite = st.columns([3, 2], gap="large")
    with gauche:
        formulaire()
    with droite:
        panneau_reprendre()
        panneau_exemples()
        panneau_etat()


def formulaire() -> None:
    with st.form("nouvelle_reunion"):
        titre = st.text_input("Titre", placeholder="Point hebdomadaire de l'équipe")
        c1, c2 = st.columns([1, 2])
        jour = c1.date_input("Date de la réunion", value=date.today(), format="DD/MM/YYYY")
        participants = c2.text_input(
            "Participants",
            placeholder="Andry, Fanja, Hery",
            help="Séparés par des virgules. Aide à nommer les locuteurs et les responsables ; "
            "un prénom n'est jamais attribué au hasard.",
        )
        audio = st.file_uploader(
            "Enregistrement",
            type=FORMATS_AUDIO,
            help="Le fichier est copié dans data/sorties/ et reste sur cet ordinateur.",
        )
        c3, c4 = st.columns(2, vertical_alignment="bottom")
        avec_locuteurs = c3.toggle("Identifier qui parle", value=True)
        nb = c4.number_input(
            "Nombre de locuteurs", min_value=1, max_value=10, value=None,
            placeholder="Automatique", help="Laisser vide pour l'estimer d'après l'audio.",
        )
        envoye = st.form_submit_button(
            "Transcrire", type="primary", icon=":material/graphic_eq:", width="stretch"
        )
    st.caption(
        "La transcription tourne sur le processeur : compter plusieurs minutes pour une réunion "
        "de 5 minutes. Chaque étape est enregistrée, la page peut être fermée ou rafraîchie."
    )
    if not envoye:
        return
    if not audio or not titre.strip():
        st.error("Il faut un titre et un fichier audio.")
        return
    r = Reunion(
        identifiant=fichiers.nouvel_identifiant(titre, jour),
        titre=titre.strip(),
        date_reunion=jour,
        participants=_liste(participants),
        fichier_audio=f"audio.{audio.name.rsplit('.', 1)[-1].lower()}",
    )
    dossier = fichiers.dossier(r.identifiant)
    dossier.mkdir(parents=True, exist_ok=True)
    (dossier / r.fichier_audio).write_bytes(audio.getvalue())
    fichiers.enregistrer(r)
    etat.ouvrir(r, 1)
    if (r := transcrire_reunion(r, avec_locuteurs, nb)) is not None:
        etat.aller(2)
        st.rerun()


def transcrire_reunion(r: Reunion, avec_locuteurs: bool, nb: int | None) -> Reunion | None:
    from compte_rendu.transcription import liberer_modeles, modele_present, transcrire

    s = get_settings()
    chemin = fichiers.chemin_audio(r)
    if chemin is None:
        st.error("Fichier audio introuvable dans le dossier de la réunion.")
        return None
    with st.status("Transcription en cours…", expanded=True) as statut:
        try:
            if not modele_present(s):
                st.write(f"Premier lancement : téléchargement du modèle « {s.whisper_model} ».")
            barre = st.progress(0.0, text="Chargement du modèle Whisper…")
            t = transcrire(
                chemin, s, progression=lambda p: barre.progress(p, f"{p:.0%} de l'audio transcrit")
            )
            barre.progress(1.0, f"Audio de {duree(t.duree_audio)} transcrit en "
                                f"{duree(t.duree_traitement or 0)}")
            liberer_modeles()  # Whisper et la suite ne tiennent pas ensemble en RAM (8 Go).
            if avec_locuteurs:
                from compte_rendu.diarisation import diariser

                statut.update(label="Identification des locuteurs…")
                t = diariser(chemin, t, s, nb_locuteurs=nb, participants=r.participants or None)
                st.write(f"Locuteurs identifiés en {duree(t.duree_diarisation or 0)}.")
        except Exception as erreur:  # noqa: BLE001 : on affiche toute erreur à l'utilisateur
            statut.update(label="La transcription a échoué", state="error")
            st.error(str(erreur))
            return None
        statut.update(label="Transcription terminée", state="complete")
    return etat.maj(r, transcription=t)


# --- En-tête et étapes ------------------------------------------------------------------------


@st.dialog("Informations sur la réunion")
def dialogue_infos(r: Reunion) -> None:
    titre = st.text_input("Titre", r.titre)
    jour = st.date_input("Date de la réunion", r.date_reunion, format="DD/MM/YYYY",
                         help="Sert à convertir « d'ici mercredi » en date.")
    participants = st.text_input("Participants", ", ".join(r.participants))
    if st.button("Enregistrer", type="primary"):
        etat.maj(r, titre=titre.strip() or r.titre, date_reunion=jour,
                 participants=_liste(participants))
        st.rerun()


def entete(r: Reunion, courante: int) -> None:
    texte, actions = st.columns([5, 2], vertical_alignment="top")
    with texte:
        st.html('<p class="cr-surtitre">Compte rendu de réunion</p>')
        st.title(r.titre)
        infos = []
        if r.date_reunion:
            infos.append(date_longue(r.date_reunion).capitalize())
        if r.participants:
            infos.append(", ".join(r.participants))
        st.html(
            f'<p class="cr-infos">{escape("  ·  ".join(infos))}</p>'
            f'<p class="cr-provenance">{escape(provenance(r))}</p>'
        )
    with actions, st.container(horizontal=True, horizontal_alignment="right"):
        if st.button("Modifier", icon=":material/edit:", type="tertiary"):
            dialogue_infos(r)
        if st.button("Nouvelle réunion", icon=":material/add:", type="tertiary"):
            etat.fermer()
            st.rerun()

    with st.container(horizontal=True, key="etapes"):
        for n, nom in etat.ETAPES.items():
            if st.button(f"{n} · {nom}", key=f"etape_{n}", type="tertiary",
                         disabled=n > etat.etape_max(r)):
                etat.aller(n)
                st.rerun()
    style.etape_courante(courante)


def afficher() -> None:
    style.appliquer()
    r = etat.reunion()
    if r is None:
        accueil()
        return
    n = etat.etape()
    entete(r, n)
    {1: etape_enregistrement, 2: etape_transcription, 3: etape_compte_rendu, 4: etape_envoi}[n](r)


# --- 1. Enregistrement ------------------------------------------------------------------------


def etape_enregistrement(r: Reunion) -> None:
    gauche, droite = st.columns([3, 2], gap="large")
    with gauche:
        st.subheader("Enregistrement")
        chemin = fichiers.chemin_audio(r)
        if r.exemple:
            st.write("Exemple du corpus, sans audio : la transcription est le dialogue proposé "
                     "dans le scénario de la réunion.")
        elif chemin:
            st.audio(str(chemin))
            st.caption(_relatif(chemin))
        else:
            st.warning("Le fichier audio de cette réunion est introuvable.")
        if chemin:
            with st.expander("Transcrire à nouveau", expanded=r.transcription is None):
                st.caption("Remplace la transcription et les prénoms des locuteurs.")
                avec_locuteurs = st.toggle("Identifier qui parle", value=True)
                nb = st.number_input("Nombre de locuteurs", 1, 10, None,
                                     placeholder="Automatique")
                if st.button("Transcrire", type="primary", icon=":material/graphic_eq:"):
                    if transcrire_reunion(r, avec_locuteurs, nb) is not None:
                        etat.aller(2)
                        st.rerun()
    with droite:
        panneau_etat()


# --- 2. Transcription et locuteurs ------------------------------------------------------------


def _formulaire_prenoms(r: Reunion) -> None:
    t = r.transcription
    locuteurs = list(dict.fromkeys(s.locuteur for s in t.segments if s.locuteur))
    if not locuteurs:
        return
    temps: dict[str, float] = {}
    for s in t.segments:
        if s.locuteur:
            temps[s.locuteur] = temps.get(s.locuteur, 0.0) + s.fin - s.debut
    options = _prenoms(r)
    st.subheader("Locuteurs")
    st.caption("Vérifier le prénom de chaque voix. Dans le doute, laisser « Inconnu » : un "
               "prénom faux attribuerait des tâches à la mauvaise personne.")
    with st.form(f"prenoms_{r.identifiant}", border=False):
        choix = {}
        for loc in locuteurs:
            nom = t.noms_locuteurs.get(loc)
            origine = t.origine_noms.get(loc)
            choix[loc] = st.selectbox(
                f"{loc} · {duree(temps.get(loc, 0))} de parole"
                + (f" · {ORIGINES[origine]}" if origine else ""),
                options,
                index=options.index(nom) if nom in options else None,
                placeholder="Inconnu",
                accept_new_options=True,
                key=f"nom_{r.identifiant}_{loc}",
            )
            phrases = [s.texte for s in t.segments if s.locuteur == loc and len(s.texte) > 25][:2]
            if phrases:
                st.html('<p class="cr-locuteur-exemples">'
                        + " ".join(f"«&nbsp;{escape(_court(p))}&nbsp;»" for p in phrases)
                        + "</p>")
        if st.form_submit_button("Enregistrer les prénoms"):
            noms = {loc: n.strip() for loc, n in choix.items() if n and n.strip()}
            if len(set(noms.values())) < len(noms):
                st.error("Le même prénom est donné à deux voix différentes.")
                return
            # Un prénom suggéré et gardé par l'utilisateur est validé : il peut alors servir de
            # responsable (extraction/completion.py ignore les prénoms seulement déduits).
            origines = {
                loc: "voix" if (t.origine_noms.get(loc) == "voix"
                                and t.noms_locuteurs.get(loc) == nom) else "validation"
                for loc, nom in noms.items()
            }
            etat.maj(r, transcription=t.model_copy(
                update={"noms_locuteurs": noms, "origine_noms": origines}))
            st.toast("Prénoms enregistrés.")
            st.rerun()


def rediger(r: Reunion) -> None:
    from compte_rendu.synthese import rediger_compte_rendu
    from compte_rendu.transcription import liberer_modeles

    s = get_settings()
    participants = r.participants or list(r.transcription.noms_locuteurs.values())
    with st.status(f"Rédaction par {s.ollama_model}…", expanded=True) as statut:
        st.write("Repérage des phrases clés avec le lexique, rédaction contrainte par le "
                 "schéma du compte rendu, puis responsables et échéances complétés d'après "
                 "les passages cités. Compter plusieurs minutes.")
        debut = time.perf_counter()
        try:
            liberer_modeles()
            cr = rediger_compte_rendu(r.transcription, s, r.date_reunion, participants)
            ecoule = time.perf_counter() - debut
            # Enregistré avant tout affichage : si le navigateur a mis l'onglet en veille pendant
            # la rédaction, le résultat est sur le disque quand l'utilisateur rouvre la réunion.
            fichiers.enregistrer(r.model_copy(update=dict(
                compte_rendu=cr, origine_compte_rendu="modele", modele_llm=s.ollama_model,
                duree_synthese=ecoule, valide=False)))
        except Exception as erreur:  # noqa: BLE001
            statut.update(label="La rédaction a échoué", state="error")
            st.error(f"{erreur}")
            return
        statut.update(label=f"Compte rendu rédigé en {duree(ecoule)}", state="complete")
    etat.maj(r, compte_rendu=cr, origine_compte_rendu="modele", modele_llm=s.ollama_model,
             duree_synthese=ecoule, valide=False)
    etat.aller(3)
    st.rerun()


def panneau_transcription(r: Reunion, hauteur: int) -> None:
    t = r.transcription
    cites = list(citations(r)) if r.compte_rendu else []
    st.html(rendu.titre_section("Transcription"))
    if cites:
        st.html('<p class="cr-provenance">Passages cités : <span class="cr-m cr-m-d">'
                'décision</span> · <span class="cr-m cr-m-t">tâche</span></p>')
    if chemin := fichiers.chemin_audio(r):
        st.audio(str(chemin))
    # Zone défilante pour une vraie réunion ; une transcription courte garde sa hauteur naturelle.
    with st.container(height=hauteur if len(t.segments) > 12 else "content", border=True):
        st.html(rendu.transcription_html(t, cites))


def etape_transcription(r: Reunion) -> None:
    t = r.transcription
    if t is None:
        st.info("Cette réunion n'est pas encore transcrite.")
        etape_enregistrement(r)
        return
    gauche, droite = st.columns([2, 3], gap="large")
    with gauche:
        mesures = [f"audio de {duree(t.duree_audio)}"]
        if t.duree_traitement:
            mesures.append(f"transcrit en {duree(t.duree_traitement)} (Whisper « {t.modele} »)")
        if t.duree_diarisation:
            mesures.append(f"locuteurs en {duree(t.duree_diarisation)}")
        if t.corrections:
            s_ = "s" if t.corrections > 1 else ""
            mesures.append(f"{t.corrections} phrase{s_} corrigée{s_} à la main")
        if not r.exemple:
            st.caption(" · ".join(mesures).capitalize())
        _formulaire_prenoms(r)

        s = get_settings()
        st.subheader("Compte rendu")
        if r.compte_rendu:
            st.caption(provenance(r))
            if st.button("Voir le compte rendu", type="primary", icon=":material/arrow_forward:"):
                etat.aller(3)
                st.rerun()
            with st.popover("Rédiger à nouveau avec le LLM", icon=":material/refresh:"):
                st.write("Le compte rendu actuel et vos corrections seront remplacés.")
                if st.button("Remplacer", type="primary"):
                    rediger(r)
        else:
            st.caption(f"Rédigé par {s.ollama_model} sur cet ordinateur, à partir de la "
                       "transcription et des phrases repérées par le lexique.")
            if st.button("Rédiger le compte rendu", type="primary", icon=":material/edit_note:"):
                rediger(r)
    with droite:
        if st.toggle("Corriger le texte", key=f"corriger_{r.identifiant}"):
            _editeur_transcription(r, 560)
        else:
            panneau_transcription(r, 640)


def _editeur_transcription(r: Reunion, hauteur: int) -> None:
    from compte_rendu.transcription import corriger_textes

    t = r.transcription
    st.html(rendu.titre_section("Correction de la transcription"))
    st.caption("Double-cliquer sur une phrase pour la corriger ; une phrase vidée est supprimée. "
               "L'instant et le locuteur ne changent pas.")
    if chemin := fichiers.chemin_audio(r):
        st.audio(str(chemin))
    lignes = st.data_editor(
        {
            "instant": [horodatage(s.debut) for s in t.segments],
            "locuteur": [t.nom(s.locuteur) or "" for s in t.segments],
            "texte": [s.texte for s in t.segments],
        },
        # Une nouvelle clé après chaque enregistrement : les modifications en attente sont oubliées.
        key=f"textes_{r.identifiant}_{t.corrections}",
        height=hauteur, width="stretch", hide_index=True, num_rows="fixed", row_height=66,
        disabled=["instant", "locuteur"],
        column_config={
            "instant": st.column_config.TextColumn("Instant", width=70),
            "locuteur": st.column_config.TextColumn("Locuteur", width=100),
            "texte": st.column_config.TextColumn("Texte", width="large"),
        },
    )
    if r.compte_rendu:
        st.caption("Le compte rendu déjà rédigé ne change pas : le rédiger à nouveau pour tenir "
                   "compte des corrections.")
    if st.button("Enregistrer les corrections", type="primary", icon=":material/save:"):
        try:
            corrigee = corriger_textes(t, list(lignes["texte"]))
        except ValueError as erreur:
            st.error(str(erreur))
            return
        if corrigee is t:
            st.info("Aucune phrase n'a été modifiée.")
            return
        etat.maj(r, transcription=corrigee)
        st.toast("Corrections enregistrées.")
        st.rerun()


# --- 3. Compte rendu --------------------------------------------------------------------------


@st.dialog("Contexte")
def dialogue_contexte(r: Reunion) -> None:
    texte = st.text_area("Contexte de la réunion", r.compte_rendu.contexte, height=140)
    if st.button("Enregistrer", type="primary"):
        etat.maj(r, compte_rendu=r.compte_rendu.model_copy(update={"contexte": texte.strip()}))
        st.rerun()


@st.dialog("Points discutés", width="large")
def dialogue_points(r: Reunion) -> None:
    texte = st.text_area("Un point par ligne", "\n".join(r.compte_rendu.points_discutes),
                         height=280)
    if st.button("Enregistrer", type="primary"):
        points = [p.strip(" -–•\t") for p in texte.splitlines() if p.strip(" -–•\t")]
        etat.maj(r, compte_rendu=r.compte_rendu.model_copy(update={"points_discutes": points}))
        st.rerun()


def _remplacer(r: Reunion, champ: str, i: int | None, element) -> None:
    elements = list(getattr(r.compte_rendu, champ))
    if element is None:
        elements.pop(i)
    elif i is None:
        elements.append(element)
    else:
        elements[i] = element
    etat.maj(r, compte_rendu=r.compte_rendu.model_copy(update={champ: elements}))
    st.rerun()


@st.dialog("Décision", width="large")
def dialogue_decision(r: Reunion, i: int | None) -> None:
    d = r.compte_rendu.decisions[i] if i is not None else Decision(description="")
    description = st.text_area("Description", d.description, height=90)
    extrait = st.text_area("Passage cité", d.extrait_source or "", height=90,
                           help="Phrase de la transcription qui montre que la décision a été "
                           "prise.")
    enregistrer, supprimer = st.columns(2)
    if enregistrer.button("Enregistrer", type="primary", width="stretch"):
        _remplacer(r, "decisions", i, Decision(description=description.strip(),
                                               extrait_source=extrait))
    if i is not None and supprimer.button("Supprimer la décision", width="stretch"):
        _remplacer(r, "decisions", i, None)


@st.dialog("Tâche", width="large")
def dialogue_tache(r: Reunion, i: int | None) -> None:
    t = r.compte_rendu.taches[i] if i is not None else Tache(description="")
    description = st.text_area("Description", t.description, height=80)
    options = _prenoms(r)
    if t.responsable and t.responsable not in options:
        options.append(t.responsable)
    responsable = st.selectbox(
        "Responsable", options,
        index=options.index(t.responsable) if t.responsable else None,
        placeholder="Non précisé", accept_new_options=True,
        help="Laisser « Non précisé » si personne n'a été désigné pendant la réunion.",
    )
    c1, c2 = st.columns(2)
    sans_date = c1.checkbox("Pas de date précise", value=t.echeance is None,
                            help="Cocher si aucune date ne se déduit sans ambiguïté de ce qui "
                            "a été dit (« la semaine prochaine », « rapidement »).")
    echeance = c1.date_input("Échéance", t.echeance, format="DD/MM/YYYY", disabled=sans_date)
    echeance_texte = c2.text_input("Échéance telle qu'elle a été dite", t.echeance_texte or "")
    extrait = st.text_area("Passage cité", t.extrait_source or "", height=80,
                           help="Phrase de la transcription qui justifie la tâche.")
    enregistrer, supprimer = st.columns(2)
    if enregistrer.button("Enregistrer", type="primary", width="stretch"):
        _remplacer(r, "taches", i, Tache(
            description=description.strip(),
            responsable=responsable,
            echeance=None if sans_date else echeance,
            echeance_texte=echeance_texte,
            extrait_source=extrait,
        ))
    if i is not None and supprimer.button("Supprimer la tâche", width="stretch"):
        _remplacer(r, "taches", i, None)


def _ligne(contenu_html: str, cle: str) -> bool:
    """Un élément du compte rendu avec son crayon ; renvoie True si on clique sur le crayon."""
    texte, bouton = st.columns([0.95, 0.05], gap="small")
    texte.html(contenu_html)
    return bouton.button(":material/edit:", key=f"modifier_{cle}", type="tertiary",
                         help="Modifier")


def _titre_avec_crayon(titre_html: str, cle: str) -> bool:
    texte, bouton = st.columns([0.95, 0.05], gap="small", vertical_alignment="bottom")
    texte.html(titre_html)
    return bouton.button(":material/edit:", key=f"modifier_{cle}", type="tertiary",
                         help="Modifier")


def _controles_html(r: Reunion, cites) -> str:
    cr = r.compte_rendu
    cites_avec_extrait = [c for c in cites if c.extrait]
    retrouves = sum(1 for c in cites_avec_extrait if c.passage)
    perdus = len(cites) - retrouves
    sans_resp = sum(1 for t in cr.taches if not t.responsable)
    sans_date = sum(1 for t in cr.taches if not t.echeance)
    passages = f"{retrouves} sur {len(cites)}"
    if perdus:
        passages = rendu.manque(passages)
    return (
        '<p class="cr-infos" style="margin:0.2rem 0 0">'
        f"Passages retrouvés : {passages}"
        f" &nbsp;·&nbsp; Responsables non précisés : {sans_resp}"
        f" &nbsp;·&nbsp; Échéances non précisées : {sans_date}</p>"
        '<p class="cr-provenance">« Non précisé » est la bonne réponse quand rien n\'a été dit '
        "pendant la réunion ; à corriger seulement si l'information a été donnée.</p>"
    )


def etape_compte_rendu(r: Reunion) -> None:
    cr = r.compte_rendu
    if cr is None:
        st.info("Le compte rendu n'est pas encore rédigé.")
        return
    cites = list(citations(r))
    par_code = {c.repere: c for c in cites}
    document, source = st.columns([11, 9], gap="large")

    with document:
        st.html(_controles_html(r, cites))
        if _titre_avec_crayon(rendu.titre_section("Contexte"), "contexte"):
            dialogue_contexte(r)
        st.html(f'<p class="cr-texte">{escape(cr.contexte)}</p>')

        if _titre_avec_crayon(rendu.titre_section("Points discutés",
                                                  compte=len(cr.points_discutes)), "points"):
            dialogue_points(r)
        st.html(rendu.liste_html(cr.points_discutes))

        st.html(rendu.titre_section("Décisions", "d", len(cr.decisions)))
        for i, d in enumerate(cr.decisions):
            code = f"D{i + 1}"
            if _ligne(rendu.decision_html(code, d, par_code[code]), code):
                dialogue_decision(r, i)
        if st.button("Ajouter une décision", icon=":material/add:", type="tertiary"):
            dialogue_decision(r, None)

        st.html(rendu.titre_section("Tâches", "t", len(cr.taches)))
        for i, t in enumerate(cr.taches):
            code = f"T{i + 1}"
            if _ligne(rendu.tache_html(code, t, par_code[code]), code):
                dialogue_tache(r, i)
        if st.button("Ajouter une tâche", icon=":material/add:", type="tertiary"):
            dialogue_tache(r, None)

        st.divider()
        if r.valide:
            st.caption("Compte rendu validé. Toute modification annule la validation.")
        if st.button("Valider le compte rendu", type="primary", icon=":material/check:"):
            etat.maj(r, valide=True)
            etat.aller(4)
            st.rerun()

    with source:
        panneau_transcription(r, 820)


# --- 4. Export et envoi -----------------------------------------------------------------------


def etape_envoi(r: Reunion) -> None:
    from compte_rendu.automatisation import envoyer

    markdown = vers_markdown(r)
    apercu, actions = st.columns([3, 2], gap="large")
    with apercu:
        st.html(rendu.titre_section("Aperçu du document"))
        with st.container(border=True):
            st.markdown(markdown)
    with actions:
        st.subheader("Exporter")
        st.download_button(
            "Télécharger le PDF", vers_pdf(r), f"{r.identifiant}.pdf", "application/pdf",
            type="primary", icon=":material/picture_as_pdf:", width="stretch",
        )
        st.download_button(
            "Télécharger le Markdown", markdown.encode("utf-8"), f"{r.identifiant}.md",
            "text/markdown", icon=":material/article:", width="stretch",
        )

        st.subheader("Suivi des tâches")
        nb = len(r.compte_rendu.taches)
        st.write(f"Envoie les {nb} tâches au workflow n8n, qui les enregistre dans la base et "
                 "signale les échéances connues.")
        cle = f"envoi_{r.identifiant}"
        if st.button("Envoyer à n8n", icon=":material/send:", width="stretch",
                     disabled=r.exemple or nb == 0):
            st.session_state[cle] = envoyer(r)
        if r.exemple:
            st.caption("Les exemples du corpus ne sont pas envoyés au suivi des tâches.")
        if resultat := st.session_state.get(cle):
            (st.success if resultat.reussi else st.warning)(resultat.message)

        st.subheader("Fichiers")
        st.caption(f"Réunion enregistrée dans {_relatif(fichiers.dossier(r.identifiant))}/")
        if st.button("Revenir au compte rendu", icon=":material/arrow_back:", type="tertiary"):
            etat.aller(3)
            st.rerun()
