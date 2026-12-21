"""Accès à la base SQLite locale."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterable
from datetime import date, timedelta
from importlib import resources
from pathlib import Path

from compte_rendu.config import get_settings
from compte_rendu.schemas import Tache

STATUTS = {
    "a_faire": "À faire",
    "en_cours": "En cours",
    "terminee": "Terminée",
    "annulee": "Annulée",
}
OUVERTS = ("a_faire", "en_cours")


class ReunionDejaEnregistree(Exception):
    """La réunion a déjà été envoyée : ses tâches sont en base, avec leurs statuts."""

    def __init__(self, reunion_id: int):
        super().__init__(f"Réunion déjà enregistrée (n° {reunion_id})")
        self.reunion_id = reunion_id


def connecter(chemin: Path | None = None) -> sqlite3.Connection:
    chemin = chemin or get_settings().db_path
    chemin.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(chemin)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialiser(chemin: Path | None = None) -> Path:
    """Crée les tables si elles n'existent pas et renvoie le chemin de la base."""
    chemin = chemin or get_settings().db_path
    schema = resources.files("compte_rendu.stockage").joinpath("schema.sql").read_text("utf-8")
    conn = connecter(chemin)
    try:
        # Base créée avant l'ajout de reunions.identifiant : CREATE TABLE IF NOT EXISTS ne
        # modifie pas une table existante, et l'index de schema.sql a besoin de la colonne.
        colonnes = {x["name"] for x in conn.execute("PRAGMA table_info(reunions)")}
        if colonnes and "identifiant" not in colonnes:
            conn.execute("ALTER TABLE reunions ADD COLUMN identifiant TEXT")
        conn.executescript(schema)
    finally:
        conn.close()
    return chemin


def inserer_reunion(
    conn: sqlite3.Connection,
    titre: str,
    date_reunion: str | None,
    fichier_audio: str | None,
    taches: Iterable[Tache],
    identifiant: str | None = None,
) -> int:
    """Enregistre une réunion et ses tâches ; renvoie le numéro de la réunion en base.

    Appelée par l'API locale quand le workflow n8n reçoit un compte rendu validé. Avec un
    `identifiant` déjà présent, rien n'est écrit (ReunionDejaEnregistree) : renvoyer la même
    réunion ne doit ni dupliquer ses tâches ni effacer leurs statuts.
    """
    if identifiant:
        existante = conn.execute(
            "SELECT id FROM reunions WHERE identifiant = ?", (identifiant,)
        ).fetchone()
        if existante:
            raise ReunionDejaEnregistree(existante["id"])
    with conn:
        curseur = conn.execute(
            "INSERT INTO reunions (identifiant, titre, date_reunion, fichier_audio)"
            " VALUES (?, ?, ?, ?)",
            (identifiant, titre, date_reunion, fichier_audio),
        )
        reunion_id = curseur.lastrowid
        conn.executemany(
            "INSERT INTO taches (reunion_id, description, responsable, echeance, echeance_texte,"
            " extrait_source) VALUES (?, ?, ?, ?, ?, ?)",
            [
                (
                    reunion_id,
                    t.description,
                    t.responsable,
                    t.echeance.isoformat() if t.echeance else None,
                    t.echeance_texte,
                    t.extrait_source,
                )
                for t in taches
            ],
        )
    return reunion_id


def lister_taches(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    """Toutes les tâches, avec leur réunion et le dernier signalement fait par n8n."""
    return conn.execute(
        "SELECT t.id, t.description, t.responsable, t.echeance, t.echeance_texte,"
        " t.extrait_source, t.statut, r.titre AS reunion, r.date_reunion,"
        " (SELECT MAX(s.signale_le) FROM signalements s WHERE s.tache_id = t.id) AS signale_le"
        " FROM taches t JOIN reunions r ON r.id = t.reunion_id"
        " ORDER BY t.echeance IS NULL, t.echeance, r.date_reunion, t.id"
    ).fetchall()


def echeances_a_signaler(
    conn: sqlite3.Connection, jours: int = 2, aujourd_hui: date | None = None
) -> list[dict]:
    """Tâches ouvertes en retard, ou dont l'échéance tombe dans les `jours` qui viennent.

    Une tâche déjà signalée pour le même motif n'est pas renvoyée : n8n ne prévient qu'une
    fois qu'une échéance approche, puis une fois qu'elle est dépassée. Les tâches sans
    échéance ne sont jamais signalées.
    """
    jour = aujourd_hui or date.today()
    lignes = conn.execute(
        "SELECT t.id, t.description, t.responsable, t.echeance, t.echeance_texte,"
        " r.titre AS reunion"
        " FROM taches t JOIN reunions r ON r.id = t.reunion_id"
        " WHERE t.statut IN (?, ?) AND t.echeance IS NOT NULL AND t.echeance <= ?"
        " ORDER BY t.echeance, t.id",
        (*OUVERTS, (jour + timedelta(days=jours)).isoformat()),
    ).fetchall()
    deja = {(x["tache_id"], x["type"]) for x in conn.execute(
        "SELECT tache_id, type FROM signalements")}
    resultat = []
    for x in lignes:
        ecart = (date.fromisoformat(x["echeance"]) - jour).days
        motif = "retard" if ecart < 0 else "proche"
        if (x["id"], motif) not in deja:
            resultat.append({**dict(x), "type": motif, "jours_restants": ecart})
    return resultat


def enregistrer_signalement(conn: sqlite3.Connection, tache_id: int, motif: str) -> bool:
    """Note qu'une tâche a été signalée ; renvoie False si elle l'était déjà pour ce motif."""
    with conn:
        curseur = conn.execute(
            "INSERT OR IGNORE INTO signalements (tache_id, type) VALUES (?, ?)",
            (tache_id, motif),
        )
    return curseur.rowcount == 1


def changer_statut(conn: sqlite3.Connection, tache_id: int, statut: str) -> None:
    if statut not in STATUTS:
        raise ValueError(f"Statut inconnu : {statut}")
    with conn:
        conn.execute(
            "UPDATE taches SET statut = ?, maj_le = datetime('now') WHERE id = ?",
            (statut, tache_id),
        )
