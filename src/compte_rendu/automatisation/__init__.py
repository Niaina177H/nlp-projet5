"""Étape 4 : envoi des tâches validées au webhook n8n (contrat dans n8n/README.md)."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass

from compte_rendu.config import Settings, get_settings
from compte_rendu.schemas import Reunion


@dataclass(frozen=True)
class Envoi:
    reussi: bool
    message: str


def charge_utile(reunion: Reunion) -> dict:
    """Le JSON attendu par le workflow n8n : la réunion et ses tâches, null quand c'est absent."""
    if reunion.compte_rendu is None:
        raise ValueError("Pas de compte rendu à envoyer")
    return {
        "reunion": {
            # Identifiant de la réunion dans l'application : la base refuse un second envoi.
            "identifiant": reunion.identifiant,
            "titre": reunion.titre,
            "date_reunion": reunion.date_reunion.isoformat() if reunion.date_reunion else None,
            "fichier_audio": reunion.fichier_audio,
        },
        "taches": [t.model_dump(mode="json") for t in reunion.compte_rendu.taches],
    }


def envoyer(reunion: Reunion, settings: Settings | None = None, delai: float = 10) -> Envoi:
    s = settings or get_settings()
    requete = urllib.request.Request(
        s.n8n_webhook_url,  # adresse locale, vérifiée par config.py
        data=json.dumps(charge_utile(reunion), ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    # Pas de proxy système entre l'application et n8n : la requête reste sur la machine.
    ouvreur = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with ouvreur.open(requete, timeout=delai) as reponse:
            return Envoi(True, f"Reçu par n8n (HTTP {reponse.status}).")
    except urllib.error.HTTPError as erreur:
        if erreur.code == 404:
            return Envoi(False, "n8n répond, mais le webhook n'existe pas ou n'est pas activé.")
        if erreur.code == 409:
            return Envoi(False, "Cette réunion a déjà été envoyée : ses tâches sont dans le suivi.")
        if erreur.code in (502, 503, 504):
            return Envoi(False, "n8n répond, mais pas l'API locale. La lancer avec "
                                "« compte-rendu api ».")
        return Envoi(False, f"n8n a répondu HTTP {erreur.code}.")
    except (urllib.error.URLError, OSError):
        return Envoi(False, "n8n ne répond pas. Le lancer avec scripts/start_n8n.ps1.")
