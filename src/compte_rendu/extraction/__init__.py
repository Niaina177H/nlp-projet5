"""Étape 3 (suite) : extraction des tâches (description, responsable, échéance).

Règle du MVP : un responsable ou une échéance qui n'ont pas été dits pendant la réunion
restent à None. Ils ne sont jamais devinés. Les échéances relatives (« vendredi prochain »)
ne sont converties en date que si la date de la réunion est connue.

`reperage` aide le LLM : il étiquette avec le lexique (`lexique.toml`) les phrases qui
signalent une décision, une tâche, une échéance, etc. `passages` retrouve dans la transcription
le passage cité par chaque décision et chaque tâche.
"""

from compte_rendu.extraction.passages import Passage, mots_transcription, trouver_passage
from compte_rendu.extraction.reperage import (
    charger_lexique,
    decouper_phrases,
    formater_indices,
    normaliser_recherche,
    reperer,
    resoudre_renvois,
)

__all__ = [
    "Passage",
    "charger_lexique",
    "decouper_phrases",
    "formater_indices",
    "mots_transcription",
    "normaliser_recherche",
    "reperer",
    "resoudre_renvois",
    "trouver_passage",
]
