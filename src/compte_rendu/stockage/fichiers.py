"""Réunions en cours de traitement, enregistrées en JSON dans `data/sorties/<identifiant>/`.

Chaque dossier contient `reunion.json` (modèle `Reunion`) et, s'il y en a un, l'audio importé.
Rien n'est versionné (data/sorties/ est dans .gitignore) et rien ne quitte la machine.
"""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path

from compte_rendu.config import Settings, get_settings
from compte_rendu.extraction.reperage import normaliser_recherche
from compte_rendu.schemas import Reunion

FICHIER = "reunion.json"
_NON_ALPHANUM = re.compile(r"[^a-z0-9]+")


def nouvel_identifiant(titre: str, jour: date | None, settings: Settings | None = None) -> str:
    """« 2026-11-30-point-hebdomadaire », suffixé d'un numéro s'il est déjà pris."""
    s = settings or get_settings()
    mots = _NON_ALPHANUM.sub("-", normaliser_recherche(titre)).strip("-")[:48].strip("-")
    base = "-".join(p for p in ((jour.isoformat() if jour else ""), mots or "reunion") if p)
    identifiant, numero = base, 2
    while (s.sorties_dir / identifiant).exists():
        identifiant, numero = f"{base}-{numero}", numero + 1
    return identifiant


def dossier(identifiant: str, settings: Settings | None = None) -> Path:
    return (settings or get_settings()).sorties_dir / identifiant


def enregistrer(reunion: Reunion, settings: Settings | None = None) -> Path:
    chemin = dossier(reunion.identifiant, settings) / FICHIER
    chemin.parent.mkdir(parents=True, exist_ok=True)
    temporaire = chemin.with_suffix(".tmp")
    temporaire.write_text(reunion.model_dump_json(indent=2), encoding="utf-8")
    temporaire.replace(chemin)  # pas de fichier à moitié écrit si le PC s'arrête
    return chemin


def lire(identifiant: str, settings: Settings | None = None) -> Reunion:
    chemin = dossier(identifiant, settings) / FICHIER
    return Reunion.model_validate_json(chemin.read_text(encoding="utf-8"))


def lister(settings: Settings | None = None) -> list[Reunion]:
    """Réunions enregistrées, de la plus récemment modifiée à la plus ancienne."""
    s = settings or get_settings()
    if not s.sorties_dir.is_dir():
        return []
    fichiers = sorted(
        s.sorties_dir.glob(f"*/{FICHIER}"), key=lambda p: p.stat().st_mtime, reverse=True
    )
    reunions = []
    for fichier in fichiers:
        try:
            reunions.append(Reunion.model_validate_json(fichier.read_text(encoding="utf-8")))
        except ValueError:
            continue  # fichier d'une ancienne version du schéma : ignoré
    return reunions


def chemin_audio(reunion: Reunion, settings: Settings | None = None) -> Path | None:
    if not reunion.fichier_audio:
        return None
    chemin = dossier(reunion.identifiant, settings) / reunion.fichier_audio
    return chemin if chemin.exists() else None
