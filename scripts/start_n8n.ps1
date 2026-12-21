# Lance n8n pour ce projet, avec l'API locale par laquelle ses workflows lisent et écrivent la base.
# Données de n8n dans n8n/.n8n (non versionné), écoute locale, sans télémétrie.
# Usage : powershell -ExecutionPolicy Bypass -File scripts/start_n8n.ps1
# Les workflows s'importent une fois avec scripts/importer_workflows.ps1.

$racine = Split-Path -Parent $PSScriptRoot
$python = Join-Path $racine ".venv\Scripts\python.exe"

# n8n crée son dossier .n8n (base interne, identifiants) dans N8N_USER_FOLDER.
$env:N8N_USER_FOLDER = Join-Path $racine "n8n"

# Rien ne part vers les serveurs de n8n.
$env:N8N_DIAGNOSTICS_ENABLED = "false"
$env:N8N_VERSION_NOTIFICATIONS_ENABLED = "false"
$env:N8N_TEMPLATES_ENABLED = "false"
$env:N8N_PERSONALIZATION_ENABLED = "false"
# Modules qui interrogent les serveurs de n8n (catalogue MCP sur api.n8n.io, assistants IA en
# ligne). Les workflows du projet n'utilisent que des nœuds de base.
$env:N8N_DISABLED_MODULES = "mcp-registry,workflow-builder,instance-ai"

# Sans ce réglage, n8n prend l'heure de New York : le rappel « chaque jour à 8 h » partait à 16 h.
$env:GENERIC_TIMEZONE = "Indian/Antananarivo"

# Accessible uniquement depuis cette machine.
$env:N8N_HOST = "localhost"
$env:N8N_LISTEN_ADDRESS = "127.0.0.1"
$env:N8N_PORT = "5678"

# L'API locale (compte-rendu api, 127.0.0.1:8765) est la seule à écrire dans SQLite. On la lance
# si elle ne répond pas déjà, et on l'arrête avec n8n.
function Test-PortLocal([int]$port) {
    # Connexion TCP directe : pas de proxy système, à la différence d'Invoke-RestMethod en 5.1.
    $client = New-Object Net.Sockets.TcpClient
    try { $client.Connect("127.0.0.1", $port); return $true } catch { return $false }
    finally { $client.Close() }
}

$api = $null
if (Test-PortLocal 8765) {
    Write-Host "API locale déjà lancée."
} else {
    $api = Start-Process -FilePath $python -ArgumentList "-m", "compte_rendu", "api" `
        -WorkingDirectory $racine -NoNewWindow -PassThru
    Write-Host "API locale lancée (processus $($api.Id))."
}

try {
    n8n start
} finally {
    if ($api) {
        # Le python.exe du venv est un lanceur : /T arrête aussi l'interpréteur qu'il a démarré.
        taskkill /PID $api.Id /T /F | Out-Null
        Write-Host "API locale arrêtée."
    }
}
