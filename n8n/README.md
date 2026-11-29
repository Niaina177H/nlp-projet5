# n8n (étape 4)

Le workflow reçoit les tâches validées dans l'interface, les enregistre dans SQLite et signale les échéances connues.

## Lancer n8n pour ce projet

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start_n8n.ps1
```

Puis ouvrir http://localhost:5678. Le script :

- isole les données de n8n dans `n8n/.n8n/` (non versionné). C'est une instance séparée de celle de `~/.n8n` : au premier lancement, n8n demande de créer un compte propriétaire local ;
- coupe la télémétrie, les notifications de version et les modèles en ligne ;
- n'écoute que sur 127.0.0.1.

## Contrat avec l'application Python

`POST` sur `CR_N8N_WEBHOOK_URL` (défaut `http://localhost:5678/webhook/taches`) :

```json
{
  "reunion": { "titre": "Point hebdo", "date_reunion": "2026-11-16", "fichier_audio": "reunion_01/audio.wav" },
  "taches": [
    { "description": "Envoyer le devis", "responsable": "Paul", "echeance": "2026-11-20",
      "echeance_texte": "vendredi", "extrait_source": "..." },
    { "description": "Relancer le fournisseur", "responsable": null, "echeance": null,
      "echeance_texte": null, "extrait_source": "..." }
  ]
}
```

Les tables cibles sont définies dans [src/compte_rendu/stockage/schema.sql](../src/compte_rendu/stockage/schema.sql). Ce schéma fait foi : le workflow ne crée pas ses propres tables.

## Workflows prévus

1. Enregistrement : Webhook, puis insertion de la réunion et des tâches dans SQLite, puis réponse avec les identifiants créés.
2. Échéances : déclenchement planifié, puis sélection des tâches non terminées dont l'échéance est proche ou dépassée, puis signalement. Le signalement reste local (fichier, table, page de l'interface) : pas d'e-mail ni de messagerie externe.

## Point à trancher : accès à SQLite depuis n8n

n8n n'a pas de nœud SQLite intégré. Options :

- un nœud communautaire SQLite ;
- le nœud Execute Command qui appelle un script Python du projet (selon la version de n8n, il est désactivé par défaut et se réactive via `NODES_EXCLUDE`) ;
- un nœud HTTP Request vers un petit service Python local qui écrit dans la base.

## Versionner les workflows

Exporter chaque workflow en JSON dans `workflows/` (menu du workflow, Download), sans identifiants enregistrés.
