"""Étape 2 (suite) : diarisation, c'est-à-dire qui parle quand, puis qui est qui.

Whisper donne le texte sans savoir qui parle. Sans locuteurs, « je m'en charge » ne dit pas qui
est responsable de la tâche. sherpa-onnx découpe l'audio en tours de parole (`moteur`), les mots
de Whisper sont rattachés à ces tours (`alignement`), puis un prénom est mis sur chaque locuteur
quand c'est possible (`noms`) : échantillons de voix, indices dans le texte, élimination.
"""

from compte_rendu.diarisation.alignement import Tour, attribuer_locuteurs
from compte_rendu.diarisation.moteur import diariser, telecharger_modeles
from compte_rendu.diarisation.noms import associer_par_voix, deduire_noms

__all__ = [
    "Tour",
    "associer_par_voix",
    "attribuer_locuteurs",
    "deduire_noms",
    "diariser",
    "telecharger_modeles",
]
