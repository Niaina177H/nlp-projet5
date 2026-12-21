"""Cohérence du corpus : annotations valides et rattachées au texte de la réunion.

Tant que `transcription_reference.txt` n'est pas écrite, les extraits sont cherchés dans le
dialogue proposé de `scenario.md`. Une fois la réunion enregistrée et transcrite, ils doivent se
trouver dans la transcription de référence.
"""

import json
from datetime import date
from pathlib import Path

import pytest

from compte_rendu.config import RACINE
from compte_rendu.evaluation import normaliser
from compte_rendu.schemas import CompteRendu

FICTIVES = sorted((RACINE / "data" / "reunions").glob("reunion_*"))
REELLES = sorted((RACINE / "data" / "reelles").glob("reelle_*"))
PAS_ENCORE_TRANSCRITE = "Remplacer ce texte"


def _texte_source(dossier: Path) -> tuple[str, str] | None:
    transcription = (dossier / "transcription_reference.txt").read_text(encoding="utf-8")
    if not transcription.startswith(PAS_ENCORE_TRANSCRITE):
        return "transcription_reference.txt", transcription
    scenario = dossier / "scenario.md"
    if scenario.exists():  # réunion fictive pas encore enregistrée
        texte = scenario.read_text(encoding="utf-8")
        return "scenario.md (dialogue proposé)", texte.split("## Dialogue proposé", 1)[1]
    return None  # réunion réelle pas encore transcrite


def test_au_moins_cinq_reunions():
    assert len(FICTIVES) >= 5


@pytest.mark.parametrize("dossier", FICTIVES + REELLES, ids=lambda d: d.name)
def test_annotations(dossier):
    annotations = json.loads((dossier / "annotations.json").read_text(encoding="utf-8"))
    if annotations["id"].endswith("_NN"):
        pytest.skip("annotations.json pas encore rempli (copie de _modele)")
    assert annotations["id"] == dossier.name
    reelle = dossier in REELLES
    # Une réunion prise en ligne peut n'avoir ni date déductible ni prénom prononcé.
    jour = date.fromisoformat(annotations["date_reunion"]) if annotations["date_reunion"] else None
    participants = {p["nom"] for p in annotations["participants"]}
    assert participants or reelle
    assert jour or reelle

    cr = CompteRendu.model_validate(annotations["compte_rendu"])
    assert cr.contexte and cr.points_discutes and cr.decisions and cr.taches

    trouve = _texte_source(dossier)
    nom_source, source = trouve or ("", "")
    for element in [*cr.decisions, *cr.taches]:
        assert element.extrait_source, f"{element.description} : extrait_source manquant"
        if trouve:
            assert normaliser(element.extrait_source) in normaliser(source), (
                f"« {element.extrait_source} » introuvable dans {nom_source}"
            )

    for tache in cr.taches:
        if tache.responsable and trouve:
            # Un responsable absent de la réunion doit au moins être nommé pendant celle-ci.
            assert tache.responsable in participants or tache.responsable in source
        if tache.echeance:
            assert jour is None or tache.echeance >= jour, (
                f"{tache.description} : échéance avant la réunion")
            assert tache.echeance_texte, f"{tache.description} : échéance sans formulation"
