"""Convertir une échéance dite (« d'ici mercredi », « avant le 10 décembre ») en date.

Le LLM de 3 milliards de paramètres recopie l'échéance mais calcule mal les dates : c'est fait
ici, par des règles générales du français appliquées à la date de la réunion. Une expression
vague (« rapidement », « la semaine prochaine ») ou ambiguë donne None : on ne devine pas.

« vendredi prochain » dit un mardi peut désigner ce vendredi ou celui de la semaine suivante :
None. Dit un samedi, il n'y a qu'un vendredi possible.
"""

from __future__ import annotations

import calendar
import re
from datetime import date, timedelta

from compte_rendu.extraction.reperage import normaliser_recherche

JOURS = ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche")
MOIS = ("janvier", "fevrier", "mars", "avril", "mai", "juin", "juillet", "aout", "septembre",
        "octobre", "novembre", "decembre")
NOMBRES = {"un": 1, "une": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6,
           "sept": 7, "huit": 8, "dix": 10, "quinze": 15}

_DATE_ECRITE = re.compile(rf"\b(\d{{1,2}})(?:er)? ({'|'.join(MOIS)})(?: (\d{{4}}))?\b")
_DATE_CHIFFRES = re.compile(r"\b(\d{1,2})/(\d{1,2})(?:/(\d{2}|\d{4}))?\b")
_DANS = re.compile(rf"\bdans (\d+|{'|'.join(NOMBRES)}) (jours?|semaines?)\b")
_JOUR = re.compile(rf"\b({'|'.join(JOURS)})\b(?: (?:matin|soir|apres-midi|midi))?"
                   r"(?: (prochain|dernier))?")
_AUJOURD_HUI = re.compile(r"\b(aujourd'hui|ce soir|ce matin|cet apres-midi|dans la journee)\b")
_FIN_DU_MOIS = re.compile(r"\bfin (du|de) mois\b")


def _annee_suivante_si_passee(jour: int, mois: int, reunion: date) -> date | None:
    # Une date sans année est interprétée comme la prochaine occurrence.
    try:
        candidate = date(reunion.year, mois, jour)
        if candidate < reunion:
            candidate = date(reunion.year + 1, mois, jour)
    except ValueError:
        return None
    return candidate


def _date_explicite(texte: str, reunion: date) -> date | None:
    if m := _DATE_ECRITE.search(texte):
        jour, mois = int(m[1]), MOIS.index(m[2]) + 1
        if m[3]:
            try:
                return date(int(m[3]), mois, jour)
            except ValueError:
                return None
        return _annee_suivante_si_passee(jour, mois, reunion)
    if m := _DATE_CHIFFRES.search(texte):
        jour, mois = int(m[1]), int(m[2])
        if not 1 <= mois <= 12:
            return None
        if m[3]:
            annee = int(m[3]) + (2000 if len(m[3]) == 2 else 0)
            try:
                return date(annee, mois, jour)
            except ValueError:
                return None
        return _annee_suivante_si_passee(jour, mois, reunion)
    return None


def _jour_de_semaine(texte: str, reunion: date) -> date | None:
    m = _JOUR.search(texte)
    if not m or m[2] == "dernier":
        return None
    cible = JOURS.index(m[1])
    if "semaine prochaine" in texte:
        lundi_suivant = reunion + timedelta(days=7 - reunion.weekday())
        return lundi_suivant + timedelta(days=cible)
    ecart = (cible - reunion.weekday()) % 7 or 7
    if m[2] == "prochain" and cible > reunion.weekday():
        return None  # ce jour-là cette semaine, ou la semaine suivante ?
    return reunion + timedelta(days=ecart)


def resoudre_echeance(texte: str | None, date_reunion: date | None) -> date | None:
    """La date désignée par `texte`, dite le jour `date_reunion` ; None si elle n'est pas sûre."""
    if not texte or date_reunion is None:
        return None
    t = normaliser_recherche(texte)
    if (explicite := _date_explicite(t, date_reunion)) is not None:
        return explicite
    if re.search(r"\bapres-demain\b", t):
        return date_reunion + timedelta(days=2)
    if re.search(r"\bdemain\b", t):
        return date_reunion + timedelta(days=1)
    if _AUJOURD_HUI.search(t):
        return date_reunion
    if m := _DANS.search(t):
        nombre = int(m[1]) if m[1].isdigit() else NOMBRES[m[1]]
        return date_reunion + timedelta(days=nombre * (7 if m[2].startswith("semaine") else 1))
    if _FIN_DU_MOIS.search(t):
        dernier = calendar.monthrange(date_reunion.year, date_reunion.month)[1]
        return date_reunion.replace(day=dernier)
    return _jour_de_semaine(t, date_reunion)
