"""Accès à la base SQLite locale."""

from __future__ import annotations

import sqlite3
from importlib import resources
from pathlib import Path

from compte_rendu.config import get_settings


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
        conn.executescript(schema)
    finally:
        conn.close()
    return chemin
