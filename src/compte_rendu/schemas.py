"""Modèles de données partagés par tout le pipeline.

`CompteRendu.model_json_schema()` donne aussi le schéma de sortie imposé au LLM
(`synthese.schema_sortie`).
"""

from __future__ import annotations

from datetime import date
from typing import Annotated, Any, Literal

from pydantic import BaseModel, BeforeValidator, Field

# Formulations qu'un LLM utilise pour dire « absent » : on les ramène toutes à None.
VALEURS_ABSENTES = {
    "", "?", "-", "n/a", "na", "null", "none", "aucun", "aucune", "inconnu", "inconnue",
    "non précisé", "non precise", "non précisée", "non spécifié", "non specifie", "non défini",
}


def _vide_vers_none(valeur: Any) -> Any:
    if isinstance(valeur, str):
        valeur = valeur.strip()
        if valeur.lower() in VALEURS_ABSENTES:
            return None
    return valeur


TexteOptionnel = Annotated[str | None, BeforeValidator(_vide_vers_none)]
DateOptionnelle = Annotated[date | None, BeforeValidator(_vide_vers_none)]


# --- Transcription -------------------------------------------------------------------------


class Mot(BaseModel):
    debut: float
    fin: float
    texte: str = Field(description="Le mot tel que Whisper le renvoie, espace initiale comprise")


class Segment(BaseModel):
    debut: float = Field(description="Début du segment, en secondes")
    fin: float = Field(description="Fin du segment, en secondes")
    texte: str
    locuteur: str | None = Field(
        default=None, description="Étiquette du locuteur (« Locuteur 1 »), après la diarisation"
    )
    mots: list[Mot] | None = Field(
        default=None, description="Horodatage mot par mot, qui sert à la diarisation"
    )


OrigineNom = Literal["voix", "deduction", "validation"]


class Transcription(BaseModel):
    fichier_audio: str
    modele: str
    langue: str
    duree_audio: float = Field(description="Durée de l'audio, en secondes")
    duree_traitement: float | None = Field(default=None, description="Temps de calcul, en secondes")
    duree_diarisation: float | None = Field(
        default=None, description="Temps de calcul de la diarisation, en secondes"
    )
    segments: list[Segment]
    noms_locuteurs: dict[str, str] = Field(
        default_factory=dict, description="Étiquette du locuteur -> prénom, quand il est connu"
    )
    origine_noms: dict[str, OrigineNom] = Field(
        default_factory=dict,
        description="Comment chaque prénom a été trouvé : échantillon de voix, déduction "
        "d'après le texte, ou saisie lors de la validation",
    )
    corrections: int = Field(default=0, description="Nombre de phrases corrigées à la main")

    @property
    def texte(self) -> str:
        """Texte seul, sans locuteurs : c'est lui qui sert au WER."""
        return " ".join(s.texte for s in self.segments)

    def nom(self, locuteur: str | None) -> str | None:
        return self.noms_locuteurs.get(locuteur, locuteur) if locuteur else None

    def texte_avec_locuteurs(self) -> str:
        """Une ligne par tour de parole (« Fanja : ... »), ou le texte seul sans diarisation."""
        if not any(s.locuteur for s in self.segments):
            return self.texte
        tours: list[list[str]] = []
        precedent = object()
        for segment in self.segments:
            if segment.locuteur != precedent:
                tours.append([f"{self.nom(segment.locuteur) or 'Locuteur inconnu'} :"])
                precedent = segment.locuteur
            tours[-1].append(segment.texte)
        return "\n".join(" ".join(tour) for tour in tours)


# --- Repérage par le lexique ---------------------------------------------------------------


class Indice(BaseModel):
    """Phrase de la transcription qui contient au moins une expression du lexique."""

    numero: int = Field(description="Rang de la phrase dans la transcription, à partir de 1")
    phrase: str
    debut: float | None = Field(default=None, description="Début dans l'audio, en secondes")
    reperes: dict[str, list[str]] = Field(
        description="Catégorie du lexique -> expressions trouvées dans la phrase"
    )


# --- Compte rendu --------------------------------------------------------------------------


class Decision(BaseModel):
    description: str
    extrait_source: TexteOptionnel = Field(
        default=None, description="Passage de la transcription qui justifie la décision"
    )


class Tache(BaseModel):
    description: str
    responsable: TexteOptionnel = Field(
        default=None,
        description="Personne nommée dans la réunion ; null si personne n'a été désigné",
    )
    echeance: DateOptionnelle = Field(
        default=None,
        description="Date AAAA-MM-JJ si elle est déductible sans ambiguïté ; sinon null",
    )
    echeance_texte: TexteOptionnel = Field(
        default=None, description="Échéance telle qu'elle a été dite, ex. « vendredi prochain »"
    )
    extrait_source: TexteOptionnel = Field(
        default=None, description="Passage de la transcription qui justifie la tâche"
    )


class CompteRendu(BaseModel):
    contexte: str
    points_discutes: list[str]
    decisions: list[Decision]
    taches: list[Tache]


# --- Réunion traitée dans l'interface ------------------------------------------------------

OrigineCompteRendu = Literal["modele", "annotation"]


class Reunion(BaseModel):
    """Tout ce que l'interface sait d'une réunion. Enregistrée dans `data/sorties/<identifiant>/`
    après chaque étape, pour qu'un rafraîchissement de la page ne fasse pas perdre les minutes
    de calcul de la transcription."""

    identifiant: str = Field(description="Nom du dossier, ex. « 2026-11-30-point-hebdo »")
    titre: str
    date_reunion: date | None = None
    participants: list[str] = Field(default_factory=list)
    fichier_audio: str | None = Field(default=None, description="Nom du fichier importé")
    transcription: Transcription | None = None
    compte_rendu: CompteRendu | None = None
    origine_compte_rendu: OrigineCompteRendu | None = Field(
        default=None,
        description="« modele » : rédigé par le LLM local ; « annotation » : écrit à la main "
        "(vérité terrain du corpus)",
    )
    modele_llm: str | None = None
    duree_synthese: float | None = Field(default=None, description="Temps de calcul du LLM, en s")
    exemple: bool = Field(
        default=False,
        description="Réunion du corpus fictif ouverte sans audio : la transcription est le "
        "dialogue du scénario, pas une sortie de Whisper",
    )
    valide: bool = Field(default=False, description="Compte rendu relu et validé")
