"""Mesure de la diarisation contre les tours de référence (evaluation/diarisation.py)."""

import pytest

from compte_rendu.evaluation.diarisation import Tour, evaluer_diarisation
from compte_rendu.schemas import Segment

REFERENCE = [Tour(0, 10, "042"), Tour(10, 20, "043"), Tour(20, 30, "042")]


def _segments(*tours: tuple[float, float, str]) -> list[Segment]:
    return [Segment(debut=d, fin=f, texte="x", locuteur=loc) for d, f, loc in tours]


def test_diarisation_parfaite_quelles_que_soient_les_etiquettes():
    score = evaluer_diarisation(REFERENCE, _segments(
        (0, 10, "Locuteur 2"), (10, 20, "Locuteur 1"), (20, 30, "Locuteur 2")))
    assert score.taux == 1
    assert score.association == {"Locuteur 2": "042", "Locuteur 1": "043"}


def test_un_locuteur_coupe_en_deux_etiquettes():
    score = evaluer_diarisation(REFERENCE, _segments(
        (0, 10, "Locuteur 1"), (10, 20, "Locuteur 2"), (20, 30, "Locuteur 3")))
    assert (score.locuteurs_reference, score.locuteurs_systeme) == (2, 3)
    assert score.taux == pytest.approx(2 / 3, abs=0.01)  # une étiquette reste sans piste


def test_les_chevauchements_ne_comptent_pas():
    reference = [Tour(0, 10, "042"), Tour(5, 10, "043")]
    score = evaluer_diarisation(reference, _segments((0, 10, "Locuteur 1")))
    assert score.temps_compte == pytest.approx(5, abs=0.2)
    assert score.taux == 1
