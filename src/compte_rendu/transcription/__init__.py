"""Étape 2 : transcription locale de l'audio en français (faster-whisper)."""

from compte_rendu.transcription.transcriber import charger_modele, liberer_modeles, transcrire

__all__ = ["charger_modele", "liberer_modeles", "transcrire"]
