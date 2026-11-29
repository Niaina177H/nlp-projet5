"""Taux d'erreur de mots (WER) entre une transcription de référence et une hypothèse.

Normalisation appliquée aux deux textes : minuscules, apostrophes unifiées, ponctuation
retirée. Les accents sont conservés (ils changent le sens en français). Limite connue :
« 15 » et « quinze » comptent comme une erreur ; à signaler dans le rapport.
"""

from __future__ import annotations

import re

import jiwer

_PONCTUATION = re.compile(r"[^\w\s'-]")
_ESPACES = re.compile(r"\s+")


def normaliser(texte: str) -> str:
    texte = texte.lower().replace("’", "'").replace("‘", "'")
    texte = _PONCTUATION.sub(" ", texte)
    return _ESPACES.sub(" ", texte).strip()


def wer(reference: str, hypothese: str) -> float:
    return jiwer.wer(normaliser(reference), normaliser(hypothese))


def detail_wer(reference: str, hypothese: str) -> dict[str, float | int]:
    r = jiwer.process_words(normaliser(reference), normaliser(hypothese))
    return {
        "wer": r.wer,
        "substitutions": r.substitutions,
        "suppressions": r.deletions,
        "insertions": r.insertions,
        "corrects": r.hits,
        "mots_reference": r.hits + r.substitutions + r.deletions,
    }
