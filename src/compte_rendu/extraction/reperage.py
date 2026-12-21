"""Repérage par mots-clés : étiqueter les phrases de la transcription avec le lexique.

Le LLM local est petit (3 milliards de paramètres) et laisse passer des décisions ou des tâches.
On lui donne donc, en plus de la transcription, la liste des phrases qui contiennent une
expression du lexique (`lexique.toml`) : décision, tâche, échéance, personne désignée, etc.
Ce sont des pistes que le LLM doit vérifier, pas des réponses.
"""

from __future__ import annotations

import re
import tomllib
import unicodedata
from bisect import bisect_right
from dataclasses import dataclass
from functools import lru_cache
from importlib import resources
from pathlib import Path

from compte_rendu.schemas import CompteRendu, Indice, Transcription

_APOSTROPHES = str.maketrans({"’": "'", "‘": "'", "ʼ": "'", "´": "'"})
_ESPACES = re.compile(r"\s+")
# Fin de phrase : ponctuation finale suivie d'un espace, ou saut de ligne.
_FIN_PHRASE = re.compile(r"(?<=[.!?…])\s+|\n+")


def normaliser_recherche(texte: str) -> str:
    """Minuscules, apostrophes unifiées, accents retirés, espaces réduits.

    Les accents sont retirés pour la recherche seulement : une transcription manuelle ou
    Whisper peut écrire « decide » ou « décidé », les deux doivent être trouvés.
    """
    texte = texte.lower().translate(_APOSTROPHES)
    texte = "".join(
        c for c in unicodedata.normalize("NFD", texte) if not unicodedata.combining(c)
    )
    return _ESPACES.sub(" ", texte).strip()


@dataclass(frozen=True)
class Categorie:
    cle: str
    nom: str
    consigne: str
    # (libellé affiché, motif compilé). Le libellé est l'expression du lexique, ou None pour
    # un motif : on affiche alors le texte trouvé.
    recherches: tuple[tuple[str | None, re.Pattern[str]], ...]
    exclut: tuple[str, ...] = ()
    hors_question: bool = False


def _compiler(cle: str, donnees: dict) -> Categorie:
    recherches: list[tuple[str | None, re.Pattern[str]]] = []
    for expression in donnees.get("expressions", []):
        motif = rf"(?<!\w){re.escape(normaliser_recherche(expression))}(?!\w)"
        recherches.append((expression, re.compile(motif)))
    for motif in donnees.get("motifs", []):
        recherches.append((None, re.compile(motif)))
    return Categorie(
        cle,
        donnees["nom"],
        donnees["consigne"],
        tuple(recherches),
        exclut=tuple(donnees.get("exclut", [])),
        hors_question=donnees.get("hors_question", False),
    )


@lru_cache
def charger_lexique(chemin: Path | None = None) -> dict[str, Categorie]:
    """Lit le lexique (celui du paquet par défaut) et compile ses expressions."""
    if chemin is None:
        contenu = resources.files("compte_rendu.extraction").joinpath("lexique.toml").read_text(
            encoding="utf-8"
        )
    else:
        contenu = Path(chemin).read_text(encoding="utf-8")
    return {cle: _compiler(cle, donnees) for cle, donnees in tomllib.loads(contenu).items()}


def decouper_phrases(source: str | Transcription) -> list[tuple[str, float | None]]:
    """Découpe en phrases. Avec une Transcription, chaque phrase garde l'instant où elle commence.

    Les segments de Whisper coupent parfois une phrase en deux (« tu peux t'en charger » /
    « pour vendredi ? ») : on recolle tout le texte avant de découper, pour que la tâche et
    son échéance restent dans la même phrase.
    """
    if isinstance(source, Transcription):
        morceaux, positions, instants, longueur = [], [], [], 0
        for segment in source.segments:
            texte = segment.texte.strip()
            if not texte:
                continue
            positions.append(longueur)
            instants.append(segment.debut)
            morceaux.append(texte)
            longueur += len(texte) + 1
        texte = " ".join(morceaux)
    else:
        texte, positions, instants = source, [], []

    phrases: list[tuple[str, float | None]] = []
    debut = 0
    for fin in [*_FIN_PHRASE.finditer(texte), None]:
        brut = texte[debut : fin.start() if fin else len(texte)]
        phrase = brut.strip()
        if phrase:
            position = debut + (len(brut) - len(brut.lstrip()))
            rang = bisect_right(positions, position) - 1
            phrases.append((phrase, instants[rang] if rang >= 0 else None))
        if fin:
            debut = fin.end()
    return phrases


def reperer(
    source: str | Transcription, lexique: dict[str, Categorie] | None = None
) -> list[Indice]:
    """Renvoie les phrases qui contiennent au moins une expression du lexique."""
    lexique = lexique or charger_lexique()
    indices = []
    for numero, (phrase, debut) in enumerate(decouper_phrases(source), start=1):
        normalisee = normaliser_recherche(phrase)
        question = normalisee.endswith("?")
        reperes: dict[str, list[str]] = {}
        for cle, categorie in lexique.items():
            if question and categorie.hors_question:
                continue
            trouves = []
            for libelle, motif in categorie.recherches:
                resultat = motif.search(normalisee)
                if resultat and (terme := libelle or resultat.group(0)) not in trouves:
                    trouves.append(terme)
            if trouves:
                reperes[cle] = trouves
        for cle in list(reperes):
            for exclue in lexique[cle].exclut:
                reperes.pop(exclue, None)
        if reperes:
            indices.append(Indice(numero=numero, phrase=phrase, debut=debut, reperes=reperes))
    return indices


def formater_indices(indices: list[Indice], lexique: dict[str, Categorie] | None = None) -> str:
    """Texte à joindre au prompt du LLM : la signification des étiquettes, puis les phrases."""
    if not indices:
        return ""
    lexique = lexique or charger_lexique()
    presentes = [cle for cle in lexique if any(cle in i.reperes for i in indices)]
    lignes = [
        "Phrases repérées automatiquement par mots-clés. Ce sont des pistes à vérifier dans la "
        "transcription : une phrase peut contenir un mot-clé sans en avoir le sens, et une "
        "information peut se trouver dans une phrase non repérée.",
        "",
        "Signification des étiquettes :",
        *(f"- {lexique[cle].nom} : {lexique[cle].consigne}" for cle in presentes),
        "",
        "Phrases :",
    ]
    for indice in indices:
        etiquettes = ", ".join(lexique[cle].nom for cle in indice.reperes)
        lignes.append(f"[{indice.numero}] ({etiquettes}) {indice.phrase}")
    return "\n".join(lignes)


_RENVOI = re.compile(r"\[(\d+)\]\s*(?:\([^)\n]*\)\s*)?")


def resoudre_renvois(compte_rendu: CompteRendu, source: str | Transcription) -> CompteRendu:
    """Remet le texte des phrases que le LLM cite par leur numéro dans les indices.

    Les indices sont numérotés (« [44] (Tâche) Rado, tu peux… ») et le LLM recopie parfois le
    numéro au lieu de la phrase : `extrait_source` vaut alors « [44] » ou « [44], [48] ». Le
    numéro est celui de `decouper_phrases`, on retrouve donc la phrase exacte. Un numéro recopié
    devant la phrase est seulement retiré.
    """
    phrases = [phrase for phrase, _ in decouper_phrases(source)]

    def resoudre(extrait: str | None) -> str | None:
        if not extrait or not _RENVOI.search(extrait):
            return extrait
        reste = _RENVOI.sub("", extrait)
        if re.search(r"\w", reste):
            return reste.strip()
        cites = [phrases[int(n) - 1] for n in re.findall(r"\[(\d+)\]", extrait)
                 if 1 <= int(n) <= len(phrases)]
        return " ".join(cites) or extrait

    return compte_rendu.model_copy(update={
        "decisions": [d.model_copy(update={"extrait_source": resoudre(d.extrait_source)})
                      for d in compte_rendu.decisions],
        "taches": [t.model_copy(update={"extrait_source": resoudre(t.extrait_source)})
                   for t in compte_rendu.taches],
    })
