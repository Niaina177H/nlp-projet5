"""Transcription d'un fichier audio avec faster-whisper, sur la machine locale.

Le seul accès réseau est le téléchargement des poids du modèle au premier usage
(Hugging Face, sans télémétrie). L'audio ne quitte jamais la machine.
"""

from __future__ import annotations

import gc
import os
import time
from collections.abc import Callable
from functools import lru_cache
from pathlib import Path
from typing import TYPE_CHECKING

from compte_rendu.config import Settings, get_settings
from compte_rendu.schemas import Mot, Segment, Transcription
from compte_rendu.transcription.audio import charger_audio

if TYPE_CHECKING:
    from faster_whisper import WhisperModel

os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
# Sous Windows sans mode développeur, pas de liens symboliques : les fichiers sont copiés, ce qui
# fonctionne. On coupe juste l'avertissement qui le signale à chaque téléchargement.
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")


@lru_cache(maxsize=2)
def charger_modele(
    nom: str, device: str, compute_type: str, cpu_threads: int, dossier: str
) -> WhisperModel:
    """Charge (et télécharge au besoin) un modèle ; gardé en cache pour les appels suivants."""
    # Le cache de téléchargement Xet de Hugging Face irait sinon sur C: (~/.cache/huggingface).
    # À définir avant le premier import de huggingface_hub, qui lit la variable à l'import.
    os.environ.setdefault("HF_XET_CACHE", str(Path(dossier) / ".xet"))
    from faster_whisper import WhisperModel

    return WhisperModel(
        nom,
        device=device,
        compute_type=compute_type,
        cpu_threads=cpu_threads,
        download_root=dossier,
    )


def liberer_modeles() -> None:
    """Libère la RAM occupée par Whisper (environ 1 Go pour « small »).

    À appeler avant l'étape suivante (diarisation, LLM) : sur 8 Go de RAM, garder Whisper et le
    LLM chargés ensemble fait figer la machine.
    """
    charger_modele.cache_clear()
    gc.collect()


def modele_present(settings: Settings | None = None) -> bool:
    """Les poids du modèle Whisper configuré sont-ils déjà téléchargés ?"""
    s = settings or get_settings()
    motif = f"models--*--faster-whisper-{s.whisper_model}/snapshots/*/model.bin"
    return any(s.whisper_model_dir.glob(motif))


def transcrire(
    chemin_audio: str | Path,
    settings: Settings | None = None,
    progression: Callable[[float], None] | None = None,
) -> Transcription:
    """Transcrit l'audio. `progression` reçoit la part de l'audio déjà traitée, de 0 à 1."""
    s = settings or get_settings()
    modele = charger_modele(
        s.whisper_model,
        s.whisper_device,
        s.whisper_compute_type,
        s.whisper_cpu_threads,
        str(s.whisper_model_dir),
    )

    debut = time.perf_counter()
    # On décode nous-mêmes l'audio (voir transcription/audio.py) et on passe le tableau à Whisper.
    # `segments` est un générateur : le calcul a lieu pendant la boucle.
    segments, info = modele.transcribe(
        charger_audio(chemin_audio),
        language=s.langue,
        beam_size=s.whisper_beam_size,
        vad_filter=True,
        word_timestamps=s.whisper_mots,
    )
    resultat = []
    for seg in segments:
        resultat.append(
            Segment(
                debut=seg.start,
                fin=seg.end,
                texte=seg.text.strip(),
                mots=[Mot(debut=m.start, fin=m.end, texte=m.word) for m in seg.words]
                if seg.words
                else None,
            )
        )
        if progression and info.duration:
            progression(min(seg.end / info.duration, 1.0))

    return Transcription(
        fichier_audio=str(chemin_audio),
        modele=s.whisper_model,
        langue=info.language,
        duree_audio=info.duration,
        duree_traitement=time.perf_counter() - debut,
        segments=resultat,
    )
