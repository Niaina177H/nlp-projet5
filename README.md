# Comptes rendus de réunions avec suivi des actions

Projet de fin d'année (Projet 5, énoncé dans [docs/projet5.txt](docs/projet5.txt)). L'application transforme l'enregistrement audio d'une réunion en compte rendu structuré (contexte, points discutés, décisions, actions) et en liste de tâches suivies.

## Technologies

<p align="center">
  <img src="docs/assets/tech/python.svg" alt="Python" width="64" />
  <img src="docs/assets/tech/faster-whisper.svg" alt="Whisper OpenAI" width="64" />
  <img src="docs/assets/tech/ollama.svg" alt="Ollama" width="64" />
  <img src="docs/assets/tech/qwen.svg" alt="Qwen" width="64" />
  <br />
  <img src="docs/assets/tech/n8n.svg" alt="n8n" width="64" />
  <img src="docs/assets/tech/sqlite.svg" alt="SQLite" width="64" />
  <img src="docs/assets/tech/streamlit.svg" alt="Streamlit" width="64" />
</p>

Les logos proviennent de [Simple Icons](https://github.com/simple-icons/simple-icons) et du [logomark OpenAI](https://github.com/openai/openai-cookbook/blob/main/examples/agents_sdk/deployment_manager/frontend/src/openai-logomark.svg). `faster-whisper` n'a pas de logo officiel distinct : son icône représente le modèle Whisper d'OpenAI sur lequel il repose.

La chaîne est conçue pour rester entièrement locale : Python orchestre la transcription, le LLM, l'interface et les exports ; Ollama exécute le modèle local Qwen `qwen2.5:3b` ; n8n automatise les tâches ; SQLite conserve les données. Aucun audio, aucune transcription et aucun compte rendu n'est envoyé à un service en ligne. La configuration refuse toute adresse Ollama, n8n ou API qui n'est pas locale.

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
powershell -ExecutionPolicy Bypass -File scripts/importer_workflows.ps1   # workflows n8n, une fois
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

Le nombre de threads, la taille du contexte, le plafond de tokens générés et la durée de maintien en mémoire sont envoyés par le projet à chaque requête (`CR_OLLAMA_NUM_THREAD`, `CR_OLLAMA_NUM_CTX`, `CR_OLLAMA_NUM_PREDICT`, `CR_OLLAMA_KEEP_ALIVE` dans `.env`).

## Utilisation

| Commande | Rôle |
|----------|------|
| `compte-rendu verifier` | Contrôle faster-whisper, la diarisation, Ollama, n8n, l'API locale et la base |
| `compte-rendu modeles` | Télécharge les modèles de diarisation |
| `compte-rendu transcrire data/reunions/reunion_01/audio.wav` | Transcrit un audio et enregistre le JSON dans `data/sorties/` |
| `compte-rendu transcrire audio.wav --modele base` | Même chose avec un autre modèle Whisper |
| `compte-rendu transcrire audio.wav --diariser --locuteurs 3 --participants "Andry,Fanja,Hery"` | Transcrit et indique qui parle ; les deux options sont facultatives |
| `compte-rendu diariser audio.wav sortie.transcription.json` | Ajoute les locuteurs à une transcription existante |
| `compte-rendu extraire complet.mp4 audio.wav --debut 12:30 --fin 18:30` | Découpe un extrait en WAV mono 16 kHz (réunions prises en ligne) |
| `compte-rendu wer reference.txt sortie.transcription.json` | Calcule le WER |
| `compte-rendu reperer sortie.transcription.json` | Étiquette les phrases avec le lexique (décision, tâche, échéance...) |
| `compte-rendu traiter audio.wav --titre "Point hebdo" --date 2026-11-30 --locuteurs 3` | Traite une réunion de bout en bout comme l'interface (transcription, locuteurs, compte rendu) ; elle s'ouvre ensuite dans l'interface pour la relecture |
| `compte-rendu evaluer [--corpus fictif\|fictif-audio\|reelles] [--generer]` | Évalue l'extraction (baseline, LLM avec et sans indices, complétion) et écrit les tableaux dans `docs/rapport/evaluation/` |
| `streamlit run app/streamlit_app.py` | Interface (http://localhost:8501) |
| `powershell -ExecutionPolicy Bypass -File scripts/start_n8n.ps1` | Lance l'API locale et n8n (http://localhost:5678) ; voir [n8n/README.md](n8n/README.md) |
| `compte-rendu api` | Lance seulement l'API locale (127.0.0.1:8765) par laquelle n8n écrit dans la base |
| `python scripts/captures.py --llm docs/notes/sorties-llm/reunion_01-qwen2.5-3b.json` | Captures d'écran de l'interface pour le rapport (voir plus bas) |
| `cd scripts; python captures_application.py [--validees]` | Captures des réunions fictives traitées dans l'application (voix de synthèse) : brouillons du LLM, ou réunions relues et validées |
| `python scripts/schemas.py` | Rend en PNG les schémas HTML de `docs/rapport/schemas/` (architecture), avec Edge |
| `pytest` / `ruff check .` | Tests et lint |

## Interface

`streamlit run app/streamlit_app.py` ouvre deux pages.

**Compte rendu** suit une réunion en quatre étapes, affichées en haut de la page :

1. **Enregistrement** : titre, date, participants et fichier audio, puis transcription (barre de progression, état de chaque brique sur cet ordinateur).
2. **Transcription** : texte réparti par locuteur ; un prénom est proposé pour chaque locuteur, avec son origine (échantillon de voix, indice dans le texte), et reste à confirmer. « Corriger le texte » permet de reprendre les phrases mal transcrites avant la rédaction (une réunion de test corrigée à la main est ignorée par `evaluer`).
3. **Compte rendu** : rédigé par le LLM, à relire à côté de la transcription. Chaque décision et chaque tâche renvoie au passage qu'elle cite ; un clic sur l'horodatage fait défiler la transcription jusqu'au passage surligné. Chaque section se corrige dans une fenêtre dédiée.
4. **Export et envoi** : aperçu, téléchargement en PDF ou en Markdown, envoi des tâches au webhook n8n.

**Suivi des tâches** lit la base SQLite remplie par n8n : tâches en retard, dans les 7 jours, plus tard, sans échéance ; le statut se change depuis la liste. Une tâche signalée par le workflow de rappel porte la mention « rappelée par n8n ».

Chaque réunion est enregistrée dans `data/sorties/<identifiant>/reunion.json` à chaque étape : la page peut être fermée ou rafraîchie (l'adresse garde la réunion et l'étape). Les 5 réunions du corpus s'ouvrent sans audio, avec leur dialogue et leur compte rendu annoté, pour découvrir l'interface.

Conventions visuelles, les mêmes dans l'interface et le PDF :

- trois surligneurs qui ont un sens : jaune pour une décision, vert pour une tâche, rose pour ce qui manque (responsable, échéance ou passage non précisés). Rien n'est jamais complété au hasard : un manque reste visible ;
- ce qui a été dit (transcription, citations) est en IBM Plex Serif italique, ce que le système écrit en IBM Plex Sans. Les polices sont fournies dans `app/static/polices/` (licence OFL) : rien n'est chargé depuis Internet ;
- fond blanc, pour des captures et des impressions lisibles.

### Captures pour le rapport

```powershell
pip install -e ".[captures]"     # Playwright, qui pilote le navigateur Edge déjà installé
python scripts/captures.py --llm docs/notes/sorties-llm/reunion_01-qwen2.5-3b.json
```

Le script prépare des réunions et une base fictives dans un dossier temporaire, lance Streamlit sur un port libre, parcourt les écrans et enregistre les captures et le PDF d'exemple dans `docs/rapport/captures/`. L'option `--llm` ajoute un compte rendu produit par le LLM local, pour montrer les contrôles sur une vraie sortie.

## Structure

```
app/
  streamlit_app.py      Point d'entrée Streamlit (navigation entre les deux pages)
  vues/                 Pages : reunion.py (les 4 étapes), suivi.py (suivi des tâches)
  interface/            État de session, rendu HTML (transcription, citations), style
  static/               Logo et polices IBM Plex (servis par Streamlit)
data/
  reunions/<id>/        Corpus fictif : scénario, audio, transcription de référence, annotations
  reelles/<id>/         Extraits de vraies réunions prises en ligne (jeu de test)
  sorties/              Résultats générés (non versionnés)
  db/                   Base SQLite (non versionnée)
docs/                   Énoncé, notes d'essais (notes/), rapport et captures (rapport/)
n8n/                    Workflows exportés (workflows/*.json) et notes d'intégration
scripts/                Lancement et import de n8n, captures d'écran et schémas du rapport
src/compte_rendu/
  config.py             Paramètres (.env, préfixe CR_)
  schemas.py            Modèles partagés : Transcription, CompteRendu, Tache, Decision
  transcription/        Étape 2 : faster-whisper, lecture et découpe de l'audio
  diarisation/          Étape 2 : qui parle (sherpa-onnx) et prénoms des locuteurs
  synthese/             Étape 3 : compte rendu via Ollama
  extraction/           Étape 3 : tâches, responsables, échéances ; lexique.toml (mots-clés des réunions)
  stockage/             SQLite (schema.sql), réunions en cours (fichiers.py)
  automatisation/       Étape 4 : envoi au webhook n8n, API locale pour les workflows (api.py)
  export/               Étape 5 : Markdown et PDF
  exemple.py            Réunions du corpus ouvertes sans audio (dialogue + annotations)
  diagnostic.py         État des briques locales (verifier, panneau de l'interface)
  evaluation/           WER, extraction (précision, rappel, champs inventés), fidélité,
                        locuteurs, baseline du lexique, campagne (compte-rendu evaluer)
  traitement.py         Traitement de bout en bout sans l'interface (compte-rendu traiter)
  cli.py                Commande compte-rendu
tests/
```

## Avancement

| Étape de l'énoncé | État |
|-------------------|------|
| 1. Corpus de 5 réunions et transcriptions de référence | 5 réunions fictives annotées, lues par des voix de synthèse en attendant un enregistrement par l'équipe ([data/README.md](data/README.md)) ; 5 extraits de vraies réunions avec audio, transcription manuelle et annotations à relire ([data/reelles/README.md](data/reelles/README.md)) |
| 2. Transcription locale en français | Fait (CLI et interface), avec identification des locuteurs |
| 3. Compte rendu et extraction des tâches | Fait : lexique, synthèse par le LLM, complétion des responsables et des échéances ; résultats encore faibles sur les vraies réunions ([essais](docs/notes/essais-llm.md)) |
| 4. Workflow n8n et SQLite | Fait : workflows d'enregistrement et de rappel des échéances, API locale ([n8n/README.md](n8n/README.md)) ; les 5 réunions fictives sont passées par toute la chaîne (23 tâches enregistrées, 12 rappels) |
| 5. Validation et export PDF/Markdown | Fait (interface en 4 étapes, page de suivi des tâches) |
| Évaluation : WER | Fait |
| Évaluation : extraction, fidélité | Fait : `compte-rendu evaluer`, voir « Évaluation » ci-dessous |

## Évaluation

`compte-rendu evaluer` compare cinq systèmes sur les mêmes réunions annotées et écrit les tableaux dans [docs/rapport/evaluation/](docs/rapport/evaluation/) (Markdown pour le rapport, JSON pour les graphiques) :

| Système | Rôle |
|---|---|
| Lexique seul | Baseline sans LLM : chaque phrase étiquetée « tâche » ou « décision » par le lexique ([evaluation/base_lexique.py](src/compte_rendu/evaluation/base_lexique.py)) |
| LLM, transcription seule | Le LLM sans les indices du lexique |
| LLM + indices | Le LLM avec les phrases repérées par le lexique |
| … + complétion | La sortie du LLM complétée d'après les passages qu'il cite : échéances dites converties en dates, prénom interpellé ou locuteur qui s'engage ([extraction/completion.py](src/compte_rendu/extraction/completion.py), [extraction/dates.py](src/compte_rendu/extraction/dates.py)) |

Mesures ([evaluation/extraction.py](src/compte_rendu/evaluation/extraction.py)) :

- tâches et décisions : précision, rappel, F1, après appariement avec les annotations (même moment de la réunion ou descriptions proches ; le détail des paires est dans le rapport, pour vérification à la main) ;
- responsable et date d'échéance des tâches appariées : exact, juste vide, manquant, faux, **inventé** (une valeur alors que la réunion n'en dit rien : critère du MVP) ;
- fidélité : part des décisions et tâches dont l'extrait cité se retrouve dans la transcription ;
- vraies réunions : WER, temps de calcul, part du temps de parole attribuée au bon locuteur ([evaluation/diarisation.py](src/compte_rendu/evaluation/diarisation.py)).

Trois jeux de données :

- `--corpus fictif` : les 5 dialogues de `data/reunions/`, qui servent de jeu de développement (les règles de complétion ont été mises au point dessus) ;
- `--corpus fictif-audio` : les mêmes réunions, lues par des voix de synthèse et traitées dans l'application ; lit les brouillons gardés dans `docs/notes/sorties-llm/application/` ;
- `--corpus reelles` : les extraits de vraies réunions de `data/reelles/` (SUMM-RE, transcriptions manuelles du LPL), annotés avant toute exécution du système et jamais utilisés pour régler le lexique ou les règles. À traiter d'abord avec `compte-rendu traiter data/reelles/reelle_NN/audio.wav --identifiant reelle_NN --sans-llm ...`.

Les sorties du LLM sont gardées dans `docs/notes/sorties-llm/evaluation/` avec leur durée : `--generer` n'appelle le LLM que pour celles qui manquent.

Résultats sur le corpus fictif (`qwen2.5:3b`, détail dans [extraction-fictif.md](docs/rapport/evaluation/extraction-fictif.md), lecture dans [essais-llm.md](docs/notes/essais-llm.md)) :

| Système | F1 tâches | Responsables justes | Échéances justes | Inventés | Fidélité |
|---|---:|---:|---:|---:|---:|
| Lexique seul (baseline) | 61 % | 12 / 15 | 12 / 15 | 0 | 100 % |
| LLM, transcription seule | 71 % | 1 / 15 | 5 / 15 | 0 | 81 % |
| LLM + indices | 82 % | 3 / 16 | 7 / 16 | 0 | 98 % |
| LLM + indices + complétion (application) | 82 % | 13 / 16 | 14 / 16 | 0 | 98 % |

Responsables et échéances sur les tâches appariées ; « juste » : la bonne valeur, ou vide quand la réunion n'en donne pas.

Le corpus fictif a servi à mettre au point la complétion : ces chiffres sont optimistes. Le jeu de test honnête est celui des réunions réelles.

À partir de l'audio (voix de synthèse, WER 13 %), l'application obtient un F1 de 60 % avec le même appariement automatique, et de 80 % après relecture des paires (relecture non aveugle, à vérifier). Les prénoms malgaches mal transcrits laissent 10 responsables vides sur 16 ; aucun n'est inventé. Détail dans [extraction-fictif-audio.md](docs/rapport/evaluation/extraction-fictif-audio.md) et [transcription-fictif-audio.md](docs/rapport/evaluation/transcription-fictif-audio.md).

Résultats sur les 5 réunions réelles, lues dans la transcription de Whisper small (WER 36 %), avec les paires relues à l'aveugle (détail dans [extraction-reelles.md](docs/rapport/evaluation/extraction-reelles.md)) :

| Système | F1 tâches (relu) | F1 tâches (automatique) | Responsables justes | Inventés | Fidélité | Échecs |
|---|---:|---:|---:|---:|---:|---:|
| Lexique seul (baseline) | 24 % | 16 % | 4 / 6 | 0 | 100 % | – |
| LLM, transcription seule | 60 % | 27 % | 6 / 9 | 0 | 97 % | 2 / 5 |
| LLM + indices | 42 % | 19 % | 5 / 9 | 1 | 78 % | 0 / 5 |
| LLM + indices + complétion (application) | 42 % | 19 % | 5 / 9 | 1 | 78 % | 0 / 5 |

Avec la transcription manuelle à la place de celle de Whisper (`--transcription manuelle`, détail dans [extraction-reelles-manuelle.md](docs/rapport/evaluation/extraction-reelles-manuelle.md)), l'application n'atteint que 48 % (7 tâches trouvées sur 16, 13 proposées, 1 échec sur 5) : les erreurs de Whisper n'expliquent pas à elles seules la baisse.

L'appariement automatique, réglé sur le corpus fictif, manque des paires évidentes sur les vraies réunions. `evaluer --corpus reelles` écrit donc aussi [appariement-relu-reelles.json](docs/rapport/evaluation/appariement-relu-reelles.json) : les éléments produits, mélangés et sans nom de système, dont on remplit le champ `annotation` (rang de l'élément annoté, ou `null`). La relecture actuelle a été faite par des sous-agents Claude et reste à vérifier.

