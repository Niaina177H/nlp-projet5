"""Mise en forme en français des dates et des durées, sans dépendre de la locale de Windows."""

from __future__ import annotations

from datetime import date

JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MOIS = [
    "janvier", "février", "mars", "avril", "mai", "juin",
    "juillet", "août", "septembre", "octobre", "novembre", "décembre",
]
MOIS_ABREGES = [
    "janv.", "févr.", "mars", "avr.", "mai", "juin",
    "juil.", "août", "sept.", "oct.", "nov.", "déc.",
]


def date_longue(jour: date) -> str:
    """« lundi 30 novembre 2026 »."""
    numero = "1er" if jour.day == 1 else str(jour.day)
    return f"{JOURS[jour.weekday()]} {numero} {MOIS[jour.month - 1]} {jour.year}"


def date_courte(jour: date) -> str:
    """« lun. 30 nov. » : pour les listes, où l'année est connue."""
    return f"{JOURS[jour.weekday()][:3]}. {jour.day} {MOIS_ABREGES[jour.month - 1]}"


def horodatage(secondes: float) -> str:
    """« 03:12 », ou « 1:03:12 » au-delà d'une heure."""
    total = int(secondes)
    heures, reste = divmod(total, 3600)
    minutes, sec = divmod(reste, 60)
    return f"{heures}:{minutes:02d}:{sec:02d}" if heures else f"{minutes:02d}:{sec:02d}"


def duree(secondes: float) -> str:
    """« 45 s », « 4 min 10 s », « 1 h 02 min »."""
    total = round(secondes)
    if total < 60:
        return f"{total} s"
    minutes, sec = divmod(total, 60)
    if minutes < 60:
        return f"{minutes} min {sec:02d} s" if sec else f"{minutes} min"
    heures, minutes = divmod(minutes, 60)
    return f"{heures} h {minutes:02d} min"
