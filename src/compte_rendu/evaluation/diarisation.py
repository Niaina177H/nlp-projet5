"""Mesurer la diarisation contre les tours de parole de référence (une piste micro par personne).

On découpe le temps en pas de 0,1 s. À chaque pas où une seule personne parle d'après la
référence et où le système a attribué la parole à un locuteur, on compte le couple
(personne, étiquette). Puis on associe chaque étiquette du système à une personne de façon à
maximiser le temps bien attribué (association un pour un, essayée en entier : il y a peu de
locuteurs). Score : part de ce temps attribué au bon locuteur.

Les chevauchements (deux personnes à la fois) sont laissés de côté : un seul locuteur par
segment est possible dans la sortie. C'est une version simplifiée du taux d'erreur de
diarisation (DER), qui ne compte ni la parole manquée ni la parole ajoutée.
"""

from __future__ import annotations

import itertools
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

from compte_rendu.schemas import Segment

PAS = 0.1  # s


@dataclass(frozen=True)
class Tour:
    debut: float
    fin: float
    locuteur: str


@dataclass
class ScoreDiarisation:
    locuteurs_reference: int
    locuteurs_systeme: int
    temps_compte: float  # s de parole d'une seule personne, attribuée par le système
    temps_juste: float  # dont attribué au bon locuteur, après association
    association: dict[str, str]  # étiquette du système -> piste de référence

    @property
    def taux(self) -> float | None:
        return self.temps_juste / self.temps_compte if self.temps_compte else None


def _qui(tours: Sequence[Tour], t: float) -> set[str]:
    return {x.locuteur for x in tours if x.debut <= t < x.fin}


def evaluer_diarisation(reference: Sequence[Tour], segments: Sequence[Segment]) -> ScoreDiarisation:
    systeme = [Tour(s.debut, s.fin, s.locuteur) for s in segments if s.locuteur]
    fin = max([x.fin for x in [*reference, *systeme]], default=0.0)
    couples: Counter[tuple[str, str]] = Counter()
    for pas in range(int(fin / PAS) + 1):
        t = pas * PAS + PAS / 2
        ref, sys = _qui(reference, t), _qui(systeme, t)
        if len(ref) == 1 and len(sys) == 1:
            couples[(next(iter(ref)), next(iter(sys)))] += 1

    pistes = sorted({x.locuteur for x in reference})
    etiquettes = sorted({x.locuteur for x in systeme})
    meilleure: tuple[int, dict[str, str]] = (0, {})
    # Chaque étiquette va vers une piste différente ; on essaie toutes les associations.
    petit, grand = (etiquettes, pistes) if len(etiquettes) <= len(pistes) else (pistes, etiquettes)
    for choix in itertools.permutations(grand, len(petit)):
        paires = dict(zip(petit, choix, strict=True))
        association = paires if petit is etiquettes else {v: k for k, v in paires.items()}
        juste = sum(couples[(piste, etiquette)] for etiquette, piste in association.items())
        if juste > meilleure[0]:
            meilleure = (juste, association)
    return ScoreDiarisation(
        locuteurs_reference=len(pistes),
        locuteurs_systeme=len(etiquettes),
        temps_compte=round(sum(couples.values()) * PAS, 1),
        temps_juste=round(meilleure[0] * PAS, 1),
        association=meilleure[1],
    )
