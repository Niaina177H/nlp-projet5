# n8n (étape 4)

## Technologies

<p align="center">
  <img src="../docs/assets/tech/n8n-network.svg" alt="n8n" width="64" />
  <img src="../docs/assets/tech/python-colored.svg" alt="Python" width="64" />
  <img src="../docs/assets/tech/fastapi-lightning.svg" alt="FastAPI" width="64" />
  <img src="../docs/assets/tech/sqlite-dark-blue.svg" alt="SQLite" width="64" />
</p>

n8n orchestre les déclencheurs et les appels HTTP. Une API Python FastAPI valide les données, puis SQLite les conserve. Toute la chaîne reste sur la machine locale. Les logos sont les SVG officiels issus de [Simple Icons](https://github.com/simple-icons/simple-icons).

Deux workflows, exportés en JSON dans [workflows/](workflows/) :

| Workflow | Déclencheur | Rôle |
|---|---|---|
| [enregistrement-taches.json](workflows/enregistrement-taches.json) | Webhook `POST /webhook/taches` | Reçoit le compte rendu validé dans l'interface et l'enregistre (réunion + tâches) dans SQLite. |
| [rappel-echeances.json](workflows/rappel-echeances.json) | Chaque jour à 8 h (heure de Madagascar, `GENERIC_TIMEZONE` dans `scripts/start_n8n.ps1`), ou lancement manuel | Signale une fois chaque tâche ouverte dont l'échéance tombe dans les 2 jours, puis une fois si elle est dépassée. |

```text
Interface ──POST──▶ n8n Webhook ──POST /reunions──▶ API locale ──▶ SQLite
                         ◀── 201, 409 (déjà envoyée), 422 (JSON invalide), 503 (API arrêtée)

n8n Schedule 8 h ──GET /echeances?jours=2──▶ API locale ──▶ tâches à signaler
            └─ pour chacune : message de rappel ──POST /signalements──▶ table signalements
                                                        └─▶ « rappelée par n8n le … » dans la page Suivi
```

## Accès à la base : une API locale

n8n n'a pas de nœud SQLite intégré, et son nœud Execute Command est désactivé par défaut depuis la version 2 : il exécuterait des commandes avec, dans leurs arguments, du texte venu du LLM. Les workflows passent donc par le nœud HTTP Request vers une petite API Python ([automatisation/api.py](../src/compte_rendu/automatisation/api.py), FastAPI) :

- elle seule écrit dans la base, selon [schema.sql](../src/compte_rendu/stockage/schema.sql), qui fait foi ;
- elle valide le JSON avec les mêmes modèles Pydantic que l'application (`schemas.Tache`) : un responsable « non précisé » devient `NULL`, jamais un nom ;
- elle n'écoute que sur 127.0.0.1:8765 (`CR_API_URL`, refusée par `config.py` si elle n'est pas locale) ;
- une réunion déjà enregistrée (même `identifiant`) est refusée (409) : renvoyer un compte rendu ne duplique pas ses tâches et n'efface pas leurs statuts ;
- un signalement est unique par tâche et par motif (`proche`, `retard`) : n8n ne prévient pas tous les jours pour la même tâche.

| Route | Appelée par | Réponse |
|---|---|---|
| `GET /sante` | `compte-rendu verifier` | `{"etat": "ok"}` |
| `POST /reunions` | workflow 1 | 201 `{"reunion_id", "taches"}`, 409, 422 |
| `GET /echeances?jours=2` | workflow 2 | tâches à signaler, avec `type` et `jours_restants` |
| `POST /signalements` | workflow 2 | 201 `{"cree": true}` (`false` si déjà signalée), 404 si tâche inconnue |

Le signalement reste local (table `signalements`, affichée dans la page Suivi) : pas d'e-mail ni de messagerie externe, pour que rien de la réunion ne sorte de la machine.

## Installation (une fois)

```powershell
powershell -ExecutionPolicy Bypass -File scripts/importer_workflows.ps1
```

Le script importe les deux fichiers dans l'instance du projet (`n8n/.n8n/`, non versionnée) puis les publie : en mode normal, `n8n import:workflow --activeState=fromJson` est refusé et un workflow importé reste inactif jusqu'à `n8n publish:workflow`. À relancer après une modification des JSON, n8n arrêté.

## Lancer n8n pour ce projet

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start_n8n.ps1
```

Le script lance l'API locale si elle ne répond pas déjà (et l'arrête avec n8n), puis n8n :

- données isolées dans `n8n/.n8n/` : une instance séparée de `~/.n8n`. L'interface web (http://localhost:5678) demande de créer un compte propriétaire local au premier lancement ; les webhooks fonctionnent sans ;
- télémétrie, notifications de version et modèles en ligne coupés, ainsi que les modules qui interrogent api.n8n.io (catalogue MCP, assistants IA) ;
- écoute sur 127.0.0.1 seulement.

Les workflows sont actifs une trentaine de secondes après le lancement (ligne « Activated workflow » dans la console). Avant, le webhook répond 404.

## Contrat avec l'application Python

`POST` sur `CR_N8N_WEBHOOK_URL` (défaut `http://localhost:5678/webhook/taches`), construit par `automatisation.charge_utile()` :

```json
{
  "reunion": { "identifiant": "2026-11-16-point-hebdo", "titre": "Point hebdo",
               "date_reunion": "2026-11-16", "fichier_audio": "audio.wav" },
  "taches": [
    { "description": "Envoyer le devis", "responsable": "Paul", "echeance": "2026-11-20",
      "echeance_texte": "vendredi", "extrait_source": "..." },
    { "description": "Relancer le fournisseur", "responsable": null, "echeance": null,
      "echeance_texte": null, "extrait_source": "..." }
  ]
}
```

## Essai de bout en bout (17/12/2026)

Dans une instance n8n jetable (`N8N_USER_FOLDER` sur D:) et une base d'essai :

1. `envoyer()` de l'application avec la réunion 01 (4 tâches, dont une sans responsable ni échéance) : HTTP 201, 4 tâches en base, la tâche sans échéance avec `NULL`.
2. Second envoi de la même réunion : 409, message « déjà envoyée » dans l'interface.
3. `n8n execute --id=CRrappelEcheance` : 3 tâches signalées (deux en retard, une à J+1), la tâche sans échéance ignorée. Second passage : aucune tâche.

Les tests automatiques de l'API et de la base sont dans `tests/test_api.py` et `tests/test_stockage.py` (sans n8n).

## Modifier un workflow

Le modifier dans l'interface de n8n, puis l'exporter (menu du workflow, Download) à la place du fichier de `workflows/`, sans identifiants enregistrés. Garder les `id` `CRenregistrement` et `CRrappelEcheance`, utilisés par le script d'import.

Niaina Mamihasina
