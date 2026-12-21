"""Taux d'erreur de mots (WER) entre une transcription de référence et une hypothèse.

Normalisation appliquée aux deux textes : minuscules, ponctuation retirée, apostrophes et traits
d'union remplacés par une espace. Les accents sont conservés (ils changent le sens en français).

Apostrophes et traits d'union : les transcriptions manuelles ne les écrivent pas toutes de la même
façon (« qu on » chez le LPL pour SUMM-RE, « qu'on » chez Whisper ; « vingt deux » ou
« vingt-deux »). Les séparer évite de compter ces écarts d'écriture comme des erreurs de
reconnaissance. Limite connue : « 15 » et « quinze » comptent comme une erreur ; à signaler
dans le rapport.
"""

from __future__ import annotations

import re

import jiwer

_PONCTUATION = re.compile(r"[^\w\s]|_")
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
