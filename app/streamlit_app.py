"""Interface de validation des comptes rendus.

Lancer : streamlit run app/streamlit_app.py
Pour l'instant : import d'un audio, transcription locale et identification des locuteurs.
"""

from __future__ import annotations

import tempfile
from pathlib import Path

import streamlit as st

from compte_rendu.config import get_settings
from compte_rendu.transcription import liberer_modeles, transcrire

ORIGINES = {"voix": "échantillon de voix", "deduction": "déduit du texte, à vérifier",
            "validation": "saisi"}

st.set_page_config(page_title="Compte rendu de réunion", layout="wide")
st.title("Compte rendu de réunion")

settings = get_settings()
st.caption(
    f"Transcription locale : faster-whisper « {settings.whisper_model} » "
    f"({settings.whisper_device}, {settings.whisper_compute_type})"
)

fichier = st.file_uploader(
    "Enregistrement de la réunion", type=["wav", "mp3", "m4a", "ogg", "flac", "webm"]
)
colonne_1, colonne_2, colonne_3 = st.columns([1, 1, 2])
avec_locuteurs = colonne_1.checkbox("Identifier qui parle", value=True)
nb_locuteurs = colonne_2.number_input(
    "Nombre de locuteurs (0 : inconnu)", min_value=0, max_value=10, value=0,
    disabled=not avec_locuteurs,
)
participants = colonne_3.text_input(
    "Participants, séparés par des virgules (facultatif)", disabled=not avec_locuteurs
)

if fichier and st.button("Transcrire", type="primary"):
    with tempfile.TemporaryDirectory() as dossier:
        chemin = Path(dossier) / fichier.name
        chemin.write_bytes(fichier.getvalue())
        with st.spinner("Transcription en cours. Sur CPU, compter plusieurs minutes."):
            transcription = transcrire(chemin, settings)
        if avec_locuteurs:
            from compte_rendu.diarisation import diariser

            liberer_modeles()  # Whisper et la diarisation ne tiennent pas ensemble en RAM.
            with st.spinner("Identification des locuteurs…"):
                transcription = diariser(
                    chemin, transcription, settings,
                    nb_locuteurs=nb_locuteurs or None,
                    participants=[p.strip() for p in participants.split(",") if p.strip()],
                )
        st.session_state["transcription"] = transcription

transcription = st.session_state.get("transcription")
if transcription:
    locuteurs = list(dict.fromkeys(s.locuteur for s in transcription.segments if s.locuteur))
    if locuteurs:
        st.subheader("Locuteurs")
        st.caption("Vérifier ou saisir le prénom de chaque locuteur ; vide s'il est inconnu.")
        with st.form("noms"):
            saisis = {}
            for locuteur in locuteurs:
                exemples = [s.texte for s in transcription.segments if s.locuteur == locuteur][:2]
                origine = transcription.origine_noms.get(locuteur)
                saisis[locuteur] = st.text_input(
                    f"{locuteur}" + (f" ({ORIGINES[origine]})" if origine else ""),
                    value=transcription.noms_locuteurs.get(locuteur, ""),
                    help=" / ".join(exemples),
                )
            if st.form_submit_button("Enregistrer les prénoms"):
                noms = {loc: nom.strip() for loc, nom in saisis.items() if nom.strip()}
                origines = {
                    loc: transcription.origine_noms[loc]
                    if transcription.noms_locuteurs.get(loc) == nom
                    and loc in transcription.origine_noms
                    else "validation"
                    for loc, nom in noms.items()
                }
                transcription = transcription.model_copy(
                    update={"noms_locuteurs": noms, "origine_noms": origines}
                )
                st.session_state["transcription"] = transcription

    st.subheader("Transcription")
    infos = [
        f"{len(transcription.segments)} segments",
        f"audio {transcription.duree_audio:.0f} s",
        f"transcription {transcription.duree_traitement:.0f} s",
    ]
    if transcription.duree_diarisation is not None:
        infos.append(f"locuteurs {transcription.duree_diarisation:.0f} s")
    st.caption(" · ".join(infos))
    st.text_area("Texte", transcription.texte_avec_locuteurs(), height=360)
    with st.expander("Segments horodatés"):
        st.dataframe(
            [
                {"début": s.debut, "fin": s.fin, "locuteur": transcription.nom(s.locuteur),
                 "texte": s.texte}
                for s in transcription.segments
            ]
        )
