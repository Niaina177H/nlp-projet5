# Comptes rendus de réunions avec suivi des actions

Projet de fin d'année (Projet 5, énoncé dans [docs/projet5.txt](docs/projet5.txt)). L'application transforme l'enregistrement audio d'une réunion en compte rendu structuré (contexte, points discutés, décisions, actions) et en liste de tâches suivies.

Tout tourne sur la machine : transcription avec faster-whisper, LLM avec Ollama, automatisation avec n8n, base SQLite, interface Streamlit. Aucun audio, aucune transcription et aucun compte rendu n'est envoyé à un service en ligne. La configuration refuse toute adresse Ollama ou n8n qui n'est pas locale.

## Prérequis

- Python 3.11 ou plus (le venv du projet utilise 3.13)
- [Ollama](https://ollama.com) avec un modèle téléchargé, par exemple `ollama pull qwen2.5:3b`
- n8n (`npm install -g n8n`)
- Espace disque pour les modèles : environ 0,5 Go pour Whisper `small` et 2 Go pour un LLM de 3 milliards de paramètres

## Installation

```powershell
py -3.13 -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
copy .env.example .env      # puis adapter les chemins
compte-rendu init-db
compte-rendu verifier
```

Le premier appel à la transcription télécharge les poids du modèle Whisper dans `CR_WHISPER_MODEL_DIR`. Les modèles de diarisation (environ 40 Mo, depuis les releases GitHub de sherpa-onnx) se téléchargent une fois avec `compte-rendu modeles`.

### Réglages d'Ollama (machine à 8 Go de RAM)

Pour qu'Ollama ne garde qu'un modèle à la fois et ne traite qu'une requête à la fois :

```powershell
setx OLLAMA_MAX_LOADED_MODELS 1
setx OLLAMA_NUM_PARALLEL 1
```

Puis quitter Ollama (icône dans la barre des tâches) et le relancer. Dans les réglages de l'application :

- **Model location** : un dossier sur le disque qui a de la place. Ce réglage prime sur la variable `OLLAMA_MODELS`.
- **Airplane mode** : activé, pour que l'application ne propose pas de modèles exécutés en ligne.

Le nombre de threads, la taille du contexte et la durée de maintien en mémoire sont envoyés par le projet à chaque requête (`CR_OLLAMA_NUM_THREAD`, `CR_OLLAMA_NUM_CTX`, `CR_OLLAMA_KEEP_ALIVE` dans `.env`).

## Utilisation

| Commande | Rôle |
|----------|------|
| `compte-rendu verifier` | Contrôle faster-whisper, la diarisation, Ollama, n8n et la base |
| `compte-rendu modeles` | Télécharge les modèles de diarisation |
| `compte-rendu transcrire data/reunions/reunion_01/audio.wav` | Transcrit un audio et enregistre le JSON dans `data/sorties/` |
| `compte-rendu transcrire audio.wav --modele base` | Même chose avec un autre modèle Whisper |
| `compte-rendu transcrire audio.wav --diariser --locuteurs 3 --participants "Andry,Fanja,Hery"` | Transcrit et indique qui parle ; les deux options sont facultatives |
| `compte-rendu diariser audio.wav sortie.transcription.json` | Ajoute les locuteurs à une transcription existante |
| `compte-rendu extraire complet.mp4 audio.wav --debut 12:30 --fin 18:30` | Découpe un extrait en WAV mono 16 kHz (réunions prises en ligne) |
| `compte-rendu wer reference.txt sortie.transcription.json` | Calcule le WER |
| `compte-rendu reperer sortie.transcription.json` | Étiquette les phrases avec le lexique (décision, tâche, échéance...) |
| `streamlit run app/streamlit_app.py` | Interface (http://localhost:8501) |
| `powershell -ExecutionPolicy Bypass -File scripts/start_n8n.ps1` | Lance n8n (http://localhost:5678) |
| `pytest` / `ruff check .` | Tests et lint |

## Structure

```
app/                    Interface Streamlit (validation, correction, export)
data/
  reunions/<id>/        Corpus fictif : scénario, audio, transcription de référence, annotations
  reelles/<id>/         Extraits de vraies réunions prises en ligne (jeu de test)
  sorties/              Résultats générés (non versionnés)
  db/                   Base SQLite (non versionnée)
docs/                   Énoncé et rapport
n8n/                    Workflows exportés et notes d'intégration
scripts/                Scripts de lancement
src/compte_rendu/
  config.py             Paramètres (.env, préfixe CR_)
  schemas.py            Modèles partagés : Transcription, CompteRendu, Tache, Decision
  transcription/        Étape 2 : faster-whisper, lecture et découpe de l'audio
  diarisation/          Étape 2 : qui parle (sherpa-onnx) et prénoms des locuteurs
  synthese/             Étape 3 : compte rendu via Ollama
  extraction/           Étape 3 : tâches, responsables, échéances ; lexique.toml (mots-clés des réunions)
  stockage/             SQLite (schema.sql)
  automatisation/       Étape 4 : envoi au webhook n8n
  export/               Étape 5 : Markdown et PDF
  evaluation/           WER, précision d'extraction, fidélité
  cli.py                Commande compte-rendu
tests/
```

## Avancement

| Étape de l'énoncé | État |
|-------------------|------|
| 1. Corpus de 5 réunions et transcriptions de référence | 5 scénarios et annotations pré-remplies ([data/README.md](data/README.md)) ; enregistrements et transcriptions de référence à faire |
| 2. Transcription locale en français | Fait (CLI et interface), avec identification des locuteurs |
| 3. Compte rendu et extraction des tâches | Lexique et repérage faits ; synthèse par le LLM à faire |
| 4. Workflow n8n et SQLite | Schéma de base prêt, workflow à faire |
| 5. Validation et export PDF/Markdown | À faire |
| Évaluation : WER | Fait |
| Évaluation : extraction, fidélité | À faire |
