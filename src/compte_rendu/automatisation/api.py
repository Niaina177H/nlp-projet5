"""API locale entre les workflows n8n et la base SQLite (`compte-rendu api`).

n8n n'a pas de nœud SQLite, et son nœud Execute Command est désactivé par défaut depuis la
version 2 (il exécuterait n'importe quelle commande, avec du texte venu du LLM dans ses
arguments). Les workflows appellent donc ce service avec le nœud HTTP Request. Lui seul écrit
dans la base, selon schema.sql.

Le service n'écoute que sur 127.0.0.1. La page de documentation de FastAPI est coupée : elle
chargerait ses scripts depuis un CDN.
"""

from __future__ import annotations

import sqlite3
from datetime import date
from pathlib import Path
from typing import Literal
from urllib.parse import urlparse

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

from compte_rendu.config import get_settings
from compte_rendu.schemas import Tache
from compte_rendu.stockage import db


class ReunionRecue(BaseModel):
    identifiant: str | None = None
    titre: str
    date_reunion: date | None = None
    fichier_audio: str | None = None


class ChargeUtile(BaseModel):
    """Le JSON envoyé par l'application au webhook n8n, transmis tel quel par le workflow."""

    reunion: ReunionRecue
    taches: list[Tache]


class Signalement(BaseModel):
    tache_id: int
    type: Literal["proche", "retard"]


def creer_app(chemin_base: Path | None = None) -> FastAPI:
    chemin = chemin_base or get_settings().db_path
    db.initialiser(chemin)
    app = FastAPI(
        title="Comptes rendus de réunion : API locale pour n8n",
        docs_url=None, redoc_url=None,
    )

    def connexion() -> sqlite3.Connection:
        return db.connecter(chemin)

    @app.get("/sante")
    def sante() -> dict:
        return {"etat": "ok", "base": chemin.name}

    @app.post("/reunions", status_code=201)
    def enregistrer(charge: ChargeUtile) -> dict:
        """Workflow « Enregistrement des tâches » : la réunion validée et ses tâches."""
        r = charge.reunion
        conn = connexion()
        try:
            reunion_id = db.inserer_reunion(
                conn, r.titre, r.date_reunion.isoformat() if r.date_reunion else None,
                r.fichier_audio, charge.taches, identifiant=r.identifiant,
            )
        except db.ReunionDejaEnregistree as deja:
            raise HTTPException(409, {
                "message": "Cette réunion a déjà été enregistrée : ses tâches sont dans le "
                           "suivi, avec leurs statuts.",
                "reunion_id": deja.reunion_id,
            }) from None
        finally:
            conn.close()
        return {"reunion_id": reunion_id, "taches": len(charge.taches)}

    @app.get("/echeances")
    def echeances(jours: int = Query(2, ge=0, le=30)) -> list[dict]:
        """Workflow « Rappel des échéances » : tâches en retard ou proches, pas encore signalées."""
        conn = connexion()
        try:
            return db.echeances_a_signaler(conn, jours)
        finally:
            conn.close()

    @app.post("/signalements", status_code=201)
    def signaler(signalement: Signalement) -> dict:
        conn = connexion()
        try:
            cree = db.enregistrer_signalement(conn, signalement.tache_id, signalement.type)
        except sqlite3.IntegrityError:
            raise HTTPException(404, {"message": "Tâche inconnue"}) from None
        finally:
            conn.close()
        return {"cree": cree}

    return app


def lancer(settings=None) -> None:
    """Démarre l'API sur l'adresse locale de `CR_API_URL` (127.0.0.1:8765 par défaut)."""
    import uvicorn

    s = settings or get_settings()
    adresse = urlparse(s.api_url)
    uvicorn.run(creer_app(s.db_path), host=adresse.hostname, port=adresse.port or 80,
                log_level="info")
