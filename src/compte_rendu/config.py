"""Configuration du projet, lue depuis l'environnement et le fichier .env (préfixe CR_)."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from urllib.parse import urlparse

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

RACINE = Path(__file__).resolve().parents[2]
HOTES_LOCAUX = {"localhost", "127.0.0.1", "::1"}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="CR_",
        env_file=RACINE / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Transcription (faster-whisper). 3 threads sur 4 : on en laisse un à Windows.
    whisper_model: str = "small"
    whisper_device: str = "cpu"
    whisper_compute_type: str = "int8"
    whisper_cpu_threads: int = 3
    whisper_beam_size: int = 5
    whisper_model_dir: Path = Path("models/whisper")
    # Horodatage mot par mot : nécessaire pour couper les segments aux changements de locuteur.
    whisper_mots: bool = True
    langue: str = "fr"

    # Diarisation (sherpa-onnx) : qui parle quand. Modèles téléchargés par `compte-rendu modeles`.
    diarisation_model_dir: Path = Path("models/diarisation")
    diarisation_segmentation: str = "sherpa-onnx-pyannote-segmentation-3-0/model.onnx"
    diarisation_empreinte: str = "3dspeaker_speech_campplus_sv_en_voxceleb_16k.onnx"
    diarisation_threads: int = 3
    # Seuil de regroupement quand le nombre de locuteurs n'est pas donné : plus haut, moins de
    # locuteurs distincts.
    diarisation_seuil: float = 0.5
    # Similarité cosinus minimale entre un locuteur et un échantillon de voix pour le nommer.
    identification_seuil: float = 0.5

    # LLM local (Ollama). Options passées à chaque requête pour ménager la RAM et le CPU.
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:3b"
    ollama_num_thread: int = 3
    ollama_num_ctx: int = 8192
    ollama_keep_alive: str = "2m"
    # Plafond de tokens générés. Un compte rendu en fait 1 500 à 2 500 ; sans plafond, un modèle qui
    # boucle (température 0) continue indéfiniment, Ollama décalant le contexte quand il est plein.
    ollama_num_predict: int = 4096

    # Automatisation (n8n). Les workflows lisent et écrivent la base par l'API locale.
    n8n_webhook_url: str = "http://localhost:5678/webhook/taches"
    api_url: str = "http://127.0.0.1:8765"

    # Stockage
    db_path: Path = Path("data/db/compte_rendu.sqlite")
    sorties_dir: Path = Path("data/sorties")

    @field_validator("whisper_model_dir", "diarisation_model_dir", "db_path", "sorties_dir")
    @classmethod
    def _relatif_a_la_racine(cls, chemin: Path) -> Path:
        return chemin if chemin.is_absolute() else RACINE / chemin

    @field_validator("ollama_host", "n8n_webhook_url", "api_url")
    @classmethod
    def _local_uniquement(cls, url: str) -> str:
        if urlparse(url).hostname not in HOTES_LOCAUX:
            raise ValueError(
                f"{url!r} n'est pas une adresse locale : "
                "ce projet n'envoie rien hors de la machine."
            )
        return url

    @field_validator("ollama_model")
    @classmethod
    def _pas_de_modele_cloud(cls, modele: str) -> str:
        # Les modèles « -cloud » passent par l'Ollama local mais tournent sur ollama.com.
        if "cloud" in modele.lower():
            raise ValueError(
                f"{modele!r} est un modèle Ollama exécuté en ligne : "
                "ce projet n'utilise que des modèles téléchargés sur la machine."
            )
        return modele


@lru_cache
def get_settings() -> Settings:
    return Settings()
