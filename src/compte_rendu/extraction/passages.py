"""Retrouver dans la transcription le passage cité par une décision ou une tâche (`extrait_source`).

Sert à l'interface (surligner le passage, signaler un extrait introuvable) et à l'évaluation de
la fidélité : un extrait que l'on ne retrouve pas dans la transcription n'est rattaché à rien.

La comparaison se fait mot à mot, sans tenir compte des majuscules, des accents, de la
ponctuation ni du type d'apostrophe. Si l'extrait n'apparaît pas tel quel, on accepte un passage
approché quand au moins 60 % de ses mots s'y suivent (le LLM coupe ou reformule parfois un peu).
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from difflib import SequenceMatcher

from compte_rendu.extraction.reperage import normaliser_recherche
from compte_rendu.schemas import Transcription

_MOT = re.compile(r"\S+")
_BORDS = re.compile(r"^[^\w]+|[^\w]+$")
COUVERTURE_MIN = 0.6
MOTS_MIN_APPROCHE = 3


@dataclass(frozen=True)
class MotRepere:
    segment: int  # rang du segment dans la transcription
    debut: int  # position du mot dans le texte du segment
    fin: int
    forme: str  # forme normalisée, comparée à celle de l'extrait


@dataclass(frozen=True)
class Passage:
    premier: int  # rang du premier mot dans la liste des mots de la transcription
    dernier: int  # rang du dernier mot, inclus
    exact: bool
    couverture: float  # part des mots de l'extrait retrouvés à la suite
    debut: float  # instant du passage dans l'audio, en secondes


def _forme(mot: str) -> str:
    return _BORDS.sub("", normaliser_recherche(mot))


def formes(texte: str) -> list[str]:
    return [f for f in (_forme(m) for m in _MOT.findall(texte)) if f]


def sans_etiquettes(extrait: str, transcription: Transcription) -> str:
    """Retire les « Fanja : » que le LLM recopie dans ses citations.

    Le LLM lit la transcription sous la forme « Fanja : ... » (une ligne par tour de parole) et
    reprend parfois ces étiquettes, qui ne sont pas dans le texte prononcé.
    """
    etiquettes = {s.locuteur for s in transcription.segments if s.locuteur}
    noms = etiquettes | set(transcription.noms_locuteurs.values()) | {"Locuteur inconnu"}
    if not noms:
        return extrait
    motif = "|".join(re.escape(n) for n in sorted(noms, key=len, reverse=True))
    return re.sub(rf"(?<!\w)(?:{motif})\s*:\s+", " ", extrait)


def mots_transcription(transcription: Transcription) -> list[MotRepere]:
    mots = []
    for rang, segment in enumerate(transcription.segments):
        for m in _MOT.finditer(segment.texte):
            if forme := _forme(m.group()):
                mots.append(MotRepere(rang, m.start(), m.end(), forme))
    return mots


def trouver_passage(
    extrait: str | None,
    transcription: Transcription,
    mots: list[MotRepere] | None = None,
) -> Passage | None:
    """Le passage de la transcription qui correspond à l'extrait, ou None s'il est introuvable."""
    cherche = formes(sans_etiquettes(extrait or "", transcription))
    if not cherche:
        return None
    mots = mots if mots is not None else mots_transcription(transcription)
    texte = [m.forme for m in mots]
    n = len(cherche)

    def passage(premier: int, dernier: int, exact: bool, couverture: float) -> Passage:
        debut = transcription.segments[mots[premier].segment].debut
        return Passage(premier, dernier, exact, couverture, debut)

    for i in range(len(texte) - n + 1):
        if texte[i] == cherche[0] and texte[i : i + n] == cherche:
            return passage(i, i + n - 1, True, 1.0)

    bloc = SequenceMatcher(None, texte, cherche, autojunk=False).find_longest_match(
        0, len(texte), 0, n
    )
    if bloc.size < max(MOTS_MIN_APPROCHE, math.ceil(COUVERTURE_MIN * n)):
        return None
    # On étend le bloc retrouvé à la longueur de l'extrait, en restant dans la transcription.
    premier = max(0, bloc.a - bloc.b)
    dernier = min(len(texte) - 1, bloc.a + (n - bloc.b) - 1)
    return passage(premier, dernier, False, bloc.size / n)
