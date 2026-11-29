import pytest
from pydantic import ValidationError

from compte_rendu.config import RACINE, Settings


@pytest.mark.parametrize("url", ["https://api.example.com", "http://192.168.1.10:11434"])
def test_ollama_distant_refuse(url):
    with pytest.raises(ValidationError):
        Settings(ollama_host=url)


def test_webhook_n8n_distant_refuse():
    with pytest.raises(ValidationError):
        Settings(n8n_webhook_url="https://mon-instance.app.n8n.cloud/webhook/taches")


@pytest.mark.parametrize("url", ["http://localhost:11434", "http://127.0.0.1:11434", "http://[::1]:11434"])
def test_hotes_locaux_acceptes(url):
    assert Settings(ollama_host=url).ollama_host == url


@pytest.mark.parametrize("modele", ["gpt-oss:120b-cloud", "qwen3-coder:480b-Cloud"])
def test_modele_ollama_cloud_refuse(modele):
    with pytest.raises(ValidationError):
        Settings(ollama_model=modele)


@pytest.mark.parametrize("modele", ["qwen2.5:3b", "llama3.2:3b", "gemma3:4b"])
def test_modele_ollama_local_accepte(modele):
    assert Settings(ollama_model=modele).ollama_model == modele


def test_chemins_relatifs_resolus_depuis_la_racine():
    assert Settings(db_path="data/db/x.sqlite").db_path == RACINE / "data/db/x.sqlite"
