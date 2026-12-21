"""État des briques locales (Whisper, diarisation, Ollama, n8n, API locale, base).

Utilisé par `compte-rendu verifier` et par le panneau « Sur cet ordinateur » de l'interface.
"""

from __future__ import annotations

import importlib.util
import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Literal
from urllib.parse import urlparse

from compte_rendu.config import Settings, get_settings

Etat = Literal["ok", "attention", "erreur"]


@dataclass(frozen=True)
class Controle:
    brique: str
    etat: Etat
    detail: str


def _get_json(url: str, delai: float) -> dict | None:
    # Pas de proxy système : ces adresses sont locales (vérifiées par config.py).
    ouvreur = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with ouvreur.open(url, timeout=delai) as reponse:
            return json.loads(reponse.read() or b"{}")
    except (urllib.error.URLError, OSError, ValueError):
        return None


def controler_whisper(s: Settings) -> Controle:
    # find_spec et non import : importer faster-whisper prend plusieurs secondes sur ce PC.
    if importlib.util.find_spec("faster_whisper") is None:
        return Controle("Transcription", "erreur", "faster-whisper absent : pip install -e .")
    from compte_rendu.transcription import modele_present

    if modele_present(s):
        return Controle("Transcription", "ok", f"faster-whisper « {s.whisper_model} », sur CPU")
    return Controle(
        "Transcription",
        "attention",
        f"modèle « {s.whisper_model} » téléchargé au premier lancement",
    )


def controler_diarisation(s: Settings) -> Controle:
    if importlib.util.find_spec("sherpa_onnx") is None:
        return Controle("Locuteurs", "erreur", "sherpa-onnx absent : pip install -e .")
    from compte_rendu.diarisation.moteur import chemins_modeles

    if all(p.exists() for p in chemins_modeles(s)):
        return Controle("Locuteurs", "ok", "sherpa-onnx, modèles présents")
    return Controle("Locuteurs", "erreur", "modèles absents : compte-rendu modeles")


def controler_ollama(s: Settings, delai: float = 3) -> Controle:
    tags = _get_json(f"{s.ollama_host}/api/tags", delai)
    if tags is None:
        return Controle("LLM", "erreur", "Ollama ne répond pas : lancer l'application Ollama")
    noms = {m["name"] for m in tags.get("models", [])}
    if s.ollama_model in noms or f"{s.ollama_model}:latest" in noms:
        return Controle("LLM", "ok", f"{s.ollama_model} via Ollama")
    return Controle("LLM", "erreur", f"modèle absent : ollama pull {s.ollama_model}")


def controler_n8n(s: Settings, delai: float = 3) -> Controle:
    adresse = urlparse(s.n8n_webhook_url)
    if _get_json(f"{adresse.scheme}://{adresse.netloc}/healthz", delai) is not None:
        return Controle("Suivi des tâches", "ok", f"n8n sur {adresse.netloc}")
    return Controle(
        "Suivi des tâches", "attention", "n8n non lancé : scripts/start_n8n.ps1"
    )


def controler_api(s: Settings, delai: float = 3) -> Controle:
    if _get_json(f"{s.api_url}/sante", delai) is not None:
        adresse = urlparse(s.api_url).netloc
        return Controle("API locale", "ok", f"base accessible à n8n sur {adresse}")
    return Controle("API locale", "attention", "API non lancée : compte-rendu api")


def controler_base(s: Settings) -> Controle:
    if s.db_path.exists():
        return Controle("Base", "ok", "SQLite présente")
    return Controle("Base", "erreur", "base absente : compte-rendu init-db")


def controles(settings: Settings | None = None, delai: float = 3) -> list[Controle]:
    s = settings or get_settings()
    return [
        controler_whisper(s),
        controler_diarisation(s),
        controler_ollama(s, delai),
        controler_n8n(s, delai),
        controler_api(s, delai),
        controler_base(s),
    ]
