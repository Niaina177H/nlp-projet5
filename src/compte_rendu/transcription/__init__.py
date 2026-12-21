"""Étape 2 : transcription locale de l'audio en français (faster-whisper)."""

from compte_rendu.transcription.correction import corriger_textes
from compte_rendu.transcription.transcriber import (
    charger_modele,
    liberer_modeles,
    modele_present,
    transcrire,
)

__all__ = ["charger_modele", "corriger_textes", "liberer_modeles", "modele_present", "transcrire"]
