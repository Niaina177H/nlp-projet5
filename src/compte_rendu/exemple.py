"""Ouvrir une réunion du corpus fictif sans audio, pour montrer l'interface ou tester le LLM seul.

La transcription est le dialogue proposé dans `scenario.md` (une réplique par segment, horodatage
estimé à partir du nombre de mots). Le compte rendu est celui de `annotations.json`, écrit à la
main : ce n'est pas une sortie du système, et l'interface le signale.
"""

from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

from compte_rendu.config import RACINE
from compte_rendu.schemas import CompteRendu, Reunion, Segment, Transcription

DOSSIER_CORPUS = RACINE / "data" / "reunions"
_REPLIQUE = re.compile(r"^\*\*(?P<nom>[^*]+)\*\*\s*:\s*(?P<texte>.+)$", re.MULTILINE)
MOTS_PAR_SECONDE = 2.6
PAUSE = 0.4


def reunions_corpus(dossier: Path = DOSSIER_CORPUS) -> dict[str, str]:
    """Identifiant -> titre des réunions fictives qui ont un dialogue et des annotations."""
    trouvees = {}
    for sous_dossier in sorted(dossier.glob("reunion_*")):
        annotations = sous_dossier / "annotations.json"
        if annotations.exists() and (sous_dossier / "scenario.md").exists():
            trouvees[sous_dossier.name] = json.loads(annotations.read_text("utf-8"))["titre"]
    return trouvees


def transcription_du_scenario(texte_scenario: str, fichier: str) -> Transcription:
    dialogue = texte_scenario.split("## Dialogue proposé", 1)[-1]
    etiquettes: dict[str, str] = {}
    segments, instant = [], 0.0
    for replique in _REPLIQUE.finditer(dialogue):
        nom, texte = replique["nom"].strip(), replique["texte"].strip()
        etiquette = etiquettes.setdefault(nom, f"Locuteur {len(etiquettes) + 1}")
        fin = instant + len(texte.split()) / MOTS_PAR_SECONDE
        segments.append(Segment(debut=instant, fin=fin, texte=texte, locuteur=etiquette))
        instant = fin + PAUSE
    return Transcription(
        fichier_audio=fichier,
        modele="dialogue du scénario",
        langue="fr",
        duree_audio=instant,
        segments=segments,
        noms_locuteurs={etiquette: nom for nom, etiquette in etiquettes.items()},
        origine_noms=dict.fromkeys(etiquettes.values(), "validation"),
    )


def charger_exemple(identifiant: str, dossier: Path = DOSSIER_CORPUS) -> Reunion:
    sous_dossier = dossier / identifiant
    annotations = json.loads((sous_dossier / "annotations.json").read_text("utf-8"))
    scenario = (sous_dossier / "scenario.md").read_text("utf-8")
    return Reunion(
        identifiant=f"exemple-{identifiant}",
        titre=annotations["titre"],
        date_reunion=date.fromisoformat(annotations["date_reunion"]),
        participants=[p["nom"] for p in annotations["participants"]],
        transcription=transcription_du_scenario(scenario, f"{identifiant}/scenario.md"),
        compte_rendu=CompteRendu.model_validate(annotations["compte_rendu"]),
        origine_compte_rendu="annotation",
        exemple=True,
    )
