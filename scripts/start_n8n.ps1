# Lance n8n pour ce projet : données dans n8n/.n8n (non versionné), écoute locale, sans télémétrie.
# Usage : powershell -ExecutionPolicy Bypass -File scripts/start_n8n.ps1

$racine = Split-Path -Parent $PSScriptRoot

# n8n crée son dossier .n8n (base interne, identifiants) dans N8N_USER_FOLDER.
$env:N8N_USER_FOLDER = Join-Path $racine "n8n"

# Rien ne part vers les serveurs de n8n.
$env:N8N_DIAGNOSTICS_ENABLED = "false"
$env:N8N_VERSION_NOTIFICATIONS_ENABLED = "false"
$env:N8N_TEMPLATES_ENABLED = "false"
$env:N8N_PERSONALIZATION_ENABLED = "false"

# Accessible uniquement depuis cette machine.
$env:N8N_HOST = "localhost"
$env:N8N_LISTEN_ADDRESS = "127.0.0.1"
$env:N8N_PORT = "5678"

# Chemin de la base SQLite du projet, lisible depuis les nœuds du workflow ($env.CR_DB_PATH).
$env:CR_DB_PATH = Join-Path $racine "data\db\compte_rendu.sqlite"

n8n start
