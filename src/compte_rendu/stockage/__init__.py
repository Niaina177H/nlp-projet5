"""Base SQLite des réunions et des tâches (schéma : schema.sql)."""

from compte_rendu.stockage.db import connecter, initialiser

__all__ = ["connecter", "initialiser"]
