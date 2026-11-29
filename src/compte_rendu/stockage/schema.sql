-- Schéma de la base des réunions et des tâches.
-- Il fait foi pour l'application Python comme pour le workflow n8n.
-- Idempotent : peut être rejoué sans perte de données.

CREATE TABLE IF NOT EXISTS reunions (
    id             INTEGER PRIMARY KEY,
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

CREATE INDEX IF NOT EXISTS idx_taches_reunion ON taches(reunion_id);
CREATE INDEX IF NOT EXISTS idx_taches_echeance ON taches(echeance) WHERE echeance IS NOT NULL;
