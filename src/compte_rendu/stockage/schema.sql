-- Schéma de la base des réunions et des tâches.
-- Il fait foi pour l'application Python comme pour le workflow n8n.
-- Idempotent : peut être rejoué sans perte de données.

CREATE TABLE IF NOT EXISTS reunions (
    id             INTEGER PRIMARY KEY,
    identifiant    TEXT,                    -- celui de l'application ; un envoi par réunion
    titre          TEXT NOT NULL,
    date_reunion   TEXT,                    -- AAAA-MM-JJ
    fichier_audio  TEXT,
    cree_le        TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS taches (
    id              INTEGER PRIMARY KEY,
    reunion_id      INTEGER NOT NULL REFERENCES reunions(id) ON DELETE CASCADE,
    description     TEXT NOT NULL,
    responsable     TEXT,                   -- NULL si personne n'a été désigné pendant la réunion
    echeance        TEXT,                   -- AAAA-MM-JJ ; NULL si aucune date n'est déductible
    echeance_texte  TEXT,                   -- formulation entendue, ex. « vendredi prochain »
    extrait_source  TEXT,
    statut          TEXT NOT NULL DEFAULT 'a_faire'
                    CHECK (statut IN ('a_faire', 'en_cours', 'terminee', 'annulee')),
    cree_le         TEXT NOT NULL DEFAULT (datetime('now')),
    maj_le          TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Signalements d'échéance faits par le workflow n8n : un seul par tâche et par type.
CREATE TABLE IF NOT EXISTS signalements (
    id          INTEGER PRIMARY KEY,
    tache_id    INTEGER NOT NULL REFERENCES taches(id) ON DELETE CASCADE,
    type        TEXT NOT NULL CHECK (type IN ('proche', 'retard')),
    signale_le  TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    UNIQUE (tache_id, type)
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_reunions_identifiant ON reunions(identifiant);
CREATE INDEX IF NOT EXISTS idx_taches_reunion ON taches(reunion_id);
CREATE INDEX IF NOT EXISTS idx_taches_echeance ON taches(echeance) WHERE echeance IS NOT NULL;
