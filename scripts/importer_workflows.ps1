# Importe les workflows de n8n/workflows/ dans l'instance n8n du projet et les publie (actifs).
# À lancer n8n arrêté, une fois après l'installation ou après une modification des fichiers JSON.
# Usage : powershell -ExecutionPolicy Bypass -File scripts/importer_workflows.ps1

$racine = Split-Path -Parent $PSScriptRoot
$env:N8N_USER_FOLDER = Join-Path $racine "n8n"
$env:N8N_DIAGNOSTICS_ENABLED = "false"
$env:N8N_VERSION_NOTIFICATIONS_ENABLED = "false"
$env:N8N_TEMPLATES_ENABLED = "false"
$env:N8N_PERSONALIZATION_ENABLED = "false"

n8n import:workflow --separate --input=(Join-Path $racine "n8n\workflows")
if (-not $?) { exit 1 }

# En mode normal (ni file d'attente ni multi-main), --activeState=fromJson est refusé :
# un workflow importé est inactif jusqu'à sa publication.
foreach ($id in "CRenregistrement", "CRrappelEcheance") {
    n8n publish:workflow --id=$id
    if (-not $?) { exit 1 }
}
n8n list:workflow
