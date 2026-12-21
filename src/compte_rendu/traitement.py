"""Traiter une réunion de bout en bout sans l'interface : `compte-rendu traiter`.

Mêmes étapes et mêmes fonctions que la page Réunion de l'interface : transcription, locuteurs,
rédaction par le LLM puis complétion. La réunion est enregistrée dans `data/sorties/<id>/` après
chaque étape : elle s'ouvre ensuite dans l'interface pour la relecture, la validation et
l'envoi à n8n, qui restent des gestes humains.
"""

from __future__ import annotations

import shutil
import time
from collections.abc import Callable, Sequence
from datetime import date
from pathlib import Path

from compte_rendu.config import Settings, get_settings
from compte_rendu.schemas import Reunion
from compte_rendu.stockage import fichiers


def traiter(
    audio: Path,
    titre: str,
    date_reunion: date | None,
    participants: Sequence[str] = (),
    nb_locuteurs: int | None = None,
    diariser: bool = True,
    identifiant: str | None = None,
    rediger: bool = True,
    settings: Settings | None = None,
    journal: Callable[[str], None] = print,
) -> Reunion:
    s = settings or get_settings()
    identifiant = identifiant or fichiers.nouvel_identifiant(titre, date_reunion, s)
    dossier = fichiers.dossier(identifiant, s)
    dossier.mkdir(parents=True, exist_ok=True)
    nom_audio = f"audio{audio.suffix.lower()}"
    if audio.resolve() != (dossier / nom_audio).resolve():
        shutil.copyfile(audio, dossier / nom_audio)
    # La réunion est enregistrée après chaque étape pour pouvoir reprendre la relecture.
    r = Reunion(identifiant=identifiant, titre=titre, date_reunion=date_reunion,
                participants=list(participants), fichier_audio=nom_audio)
    fichiers.enregistrer(r, s)

    from compte_rendu.transcription import liberer_modeles, transcrire

    journal(f"{identifiant} : transcription ({s.whisper_model})...")
    t = transcrire(dossier / nom_audio, s)
    journal(f"    {t.duree_audio:.0f} s d'audio en {t.duree_traitement:.0f} s")
    liberer_modeles()  # Whisper et la suite ne tiennent pas ensemble en RAM (8 Go).
    if diariser:
        from compte_rendu.diarisation import diariser as diariser_audio

        journal("    locuteurs...")
        t = diariser_audio(dossier / nom_audio, t, s, nb_locuteurs=nb_locuteurs,
                           participants=list(participants) or None)
        journal(f"    {len({x.locuteur for x in t.segments})} locuteurs en "
                f"{t.duree_diarisation:.0f} s")
    r = r.model_copy(update={"transcription": t})
    fichiers.enregistrer(r, s)
    if not rediger:
        return r

    from compte_rendu.synthese import rediger_compte_rendu

    journal(f"    rédaction ({s.ollama_model})...")
    debut = time.perf_counter()
    cr = rediger_compte_rendu(t, s, date_reunion, list(participants))
    ecoule = time.perf_counter() - debut
    journal(f"    {len(cr.decisions)} décisions, {len(cr.taches)} tâches en {ecoule:.0f} s")
    r = r.model_copy(update={"compte_rendu": cr, "origine_compte_rendu": "modele",
                             "modele_llm": s.ollama_model, "duree_synthese": ecoule})
    fichiers.enregistrer(r, s)
    return r
