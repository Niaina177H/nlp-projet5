"""Mettre un prénom sur chaque locuteur (calcul pur, sans modèle).

Trois sources, de la plus sûre à la moins sûre :
1. les échantillons de voix des participants, comparés aux empreintes de chaque locuteur ;
2. le texte : « Fanja, tu peux… ? » laisse penser que la personne qui répond est Fanja ;
   « je suis Paul » désigne celui qui parle ;
3. l'élimination : s'il reste un seul participant et un seul locuteur sans nom, c'est lui.

Les prénoms trouvés par 2 et 3 sont des suggestions à confirmer lors de la validation : un
prénom faux ferait attribuer une tâche à la mauvaise personne.
"""

from __future__ import annotations

import math
import re
from collections import defaultdict
from collections.abc import Sequence

from compte_rendu.schemas import Transcription

_MAJ = "A-ZÀ-ÖØ-Ý"
_MIN = "a-zà-öø-ÿ"
_PRENOM = rf"[{_MAJ}][{_MIN}]+(?:-[{_MAJ}][{_MIN}]+)?"

# « Fanja, tu peux… », « Julie, vous pouvez… », « Faly, c'est toi qui… »
_INTERPELLATION = re.compile(rf"\b({_PRENOM}), (?:tu|vous|toi|t'|c'est toi|c'est vous)\b")
# « Bonjour Julie », « merci Nomena » : la personne saluée parle souvent juste après.
_SALUTATION = re.compile(rf"\b(?:[Bb]onjour|[Mm]erci|[Ss]alut) ({_PRENOM})\b")
# « je suis Paul », « moi c'est Paul », « ici Paul » : celui qui parle se présente.
_PRESENTATION = re.compile(rf"\b(?:je suis|moi c'est|ici|je m'appelle) ({_PRENOM})\b")

# Mots qui commencent une phrase avec une majuscule et une virgule sans être des prénoms.
MOTS_NON_PRENOMS = {
    "Ah", "Allez", "Alors", "Attends", "Aujourd'hui", "Bah", "Ben", "Bien", "Bon", "Bonjour",
    "Bref", "Ça", "Ca", "Coucou", "D'accord", "Demain", "Désolé", "Désolée", "Dis", "Donc",
    "Écoute", "Ecoute", "Écoutez", "Ecoutez", "Effectivement", "Eh", "Elle", "Enfin", "Ensuite",
    "Et", "Euh", "Excuse", "Excusez", "Franchement", "Hein", "Hmm", "Honnêtement", "Ici",
    "Justement", "Là", "Lui", "Madame", "Mais", "Maintenant", "Merci", "Moi", "Monsieur",
    "Non", "Normalement", "Oh", "Ok", "Okay", "Oui", "Parfait", "Pardon", "Puis", "Regarde",
    "Sinon", "Super", "Tiens", "Toi", "Très", "Vous", "Voilà", "Vraiment",
}

POIDS_PRESENTATION = 2.0
POIDS_INTERPELLATION = 1.0
POIDS_SALUTATION = 0.5


def _cosinus(a: Sequence[float], b: Sequence[float]) -> float:
    produit = sum(x * y for x, y in zip(a, b, strict=True))
    normes = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return produit / normes if normes else 0.0


def associer_par_voix(
    empreintes_locuteurs: dict[str, Sequence[float]],
    empreintes_voix: dict[str, Sequence[float]],
    seuil: float,
) -> dict[str, str]:
    """Associe chaque locuteur à l'échantillon de voix le plus proche, au-dessus du seuil.

    Chaque prénom ne sert qu'une fois : les paires les plus ressemblantes sont choisies d'abord.
    """
    paires = sorted(
        (
            (_cosinus(emp_loc, emp_voix), locuteur, nom)
            for locuteur, emp_loc in empreintes_locuteurs.items()
            for nom, emp_voix in empreintes_voix.items()
        ),
        reverse=True,
    )
    return _affecter(paires, seuil)


def _affecter(paires: list[tuple[float, str, str]], seuil: float) -> dict[str, str]:
    resultat: dict[str, str] = {}
    pris: set[str] = set()
    for score, locuteur, nom in paires:
        if score >= seuil and locuteur not in resultat and nom not in pris:
            resultat[locuteur] = nom
            pris.add(nom)
    return resultat


def _prenoms(motif: re.Pattern[str], texte: str) -> list[str]:
    return [p for p in motif.findall(texte) if p not in MOTS_NON_PRENOMS]


def deduire_noms(
    transcription: Transcription,
    deja: dict[str, str] | None = None,
    participants: Sequence[str] | None = None,
) -> dict[str, str]:
    """Prénoms déduits du texte pour les locuteurs qui n'en ont pas encore (`deja`).

    Un locuteur ne reçoit un prénom que si celui-ci l'emporte nettement sur les autres pour ce
    locuteur, et jamais un prénom qu'il a lui-même prononcé en s'adressant à quelqu'un.
    """
    deja = deja or {}
    segments = [s for s in transcription.segments if s.locuteur]
    votes: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    prononces: dict[str, set[str]] = defaultdict(set)  # un locuteur ne s'appelle pas lui-même

    for i, segment in enumerate(segments):
        auteur = segment.locuteur
        for prenom in _prenoms(_PRESENTATION, segment.texte):
            votes[auteur][prenom] += POIDS_PRESENTATION

        suivant = next((s.locuteur for s in segments[i + 1 :] if s.locuteur != auteur), None)
        appels = ((_INTERPELLATION, POIDS_INTERPELLATION), (_SALUTATION, POIDS_SALUTATION))
        for motif, poids in appels:
            for prenom in _prenoms(motif, segment.texte):
                prononces[auteur].add(prenom)
                if suivant:
                    votes[suivant][prenom] += poids

    paires = []
    for locuteur, scores in votes.items():
        if locuteur in deja:
            continue
        exclus = prononces[locuteur]
        classement = sorted(
            ((score, prenom) for prenom, score in scores.items() if prenom not in exclus),
            reverse=True,
        )
        if not classement:
            continue
        # Le premier prénom doit l'emporter nettement sur le deuxième.
        if len(classement) > 1 and classement[0][0] < 2 * classement[1][0]:
            continue
        paires.append((classement[0][0], locuteur, classement[0][1]))

    noms_pris = set(deja.values())
    resultat = _affecter(
        sorted((p for p in paires if p[2] not in noms_pris), reverse=True), POIDS_INTERPELLATION
    )

    if participants:
        tous = {s.locuteur for s in segments}
        restants_locuteurs = tous - set(deja) - set(resultat)
        restants_noms = set(participants) - noms_pris - set(resultat.values())
        if len(restants_locuteurs) == 1 and len(restants_noms) == 1:
            resultat[restants_locuteurs.pop()] = restants_noms.pop()
    return resultat
