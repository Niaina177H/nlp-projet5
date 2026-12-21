"""Conversion des échéances dites en dates (extraction/dates.py)."""

from datetime import date

import pytest

from compte_rendu.extraction.dates import resoudre_echeance

LUNDI = date(2026, 11, 30)
MARDI = date(2026, 12, 8)
MERCREDI = date(2026, 12, 2)
JEUDI = date(2026, 12, 10)


@pytest.mark.parametrize(("texte", "reunion", "attendue"), [
    ("aujourd'hui", LUNDI, date(2026, 11, 30)),
    ("je l'envoie ce soir", LUNDI, date(2026, 11, 30)),
    ("demain matin", JEUDI, date(2026, 12, 11)),
    ("après-demain", JEUDI, date(2026, 12, 12)),
    ("d'ici mercredi", LUNDI, date(2026, 12, 2)),
    ("mardi après-midi", JEUDI, date(2026, 12, 15)),
    ("lundi", LUNDI, date(2026, 12, 7)),  # le même jour : la semaine suivante
    ("pour lundi prochain", MERCREDI, date(2026, 12, 7)),
    ("avant le 10 décembre", LUNDI, date(2026, 12, 10)),
    ("le 1er décembre", LUNDI, date(2026, 12, 1)),
    ("avant le 15 janvier", MERCREDI, date(2027, 1, 15)),  # janvier qui suit
    ("le 3 mars 2027", LUNDI, date(2027, 3, 3)),
    ("pour le 12/12", LUNDI, date(2026, 12, 12)),
    ("dans deux semaines", MERCREDI, date(2026, 12, 16)),
    ("dans 3 jours", LUNDI, date(2026, 12, 3)),
    ("d'ici la fin du mois", JEUDI, date(2026, 12, 31)),
    ("mercredi de la semaine prochaine", LUNDI, date(2026, 12, 9)),
])
def test_echeances_resolues(texte, reunion, attendue):
    assert resoudre_echeance(texte, reunion) == attendue


@pytest.mark.parametrize(("texte", "reunion"), [
    ("vendredi prochain", MARDI),  # ce vendredi ou le suivant ?
    ("rapidement", LUNDI),
    ("dès que possible", LUNDI),
    ("la semaine prochaine", LUNDI),
    ("pour la prochaine réunion", MARDI),
    ("lundi dernier", JEUDI),
    ("le 31 février", LUNDI),
    ("", LUNDI),
    (None, LUNDI),
])
def test_echeances_non_resolues(texte, reunion):
    assert resoudre_echeance(texte, reunion) is None


def test_sans_date_de_reunion():
    assert resoudre_echeance("demain", None) is None
