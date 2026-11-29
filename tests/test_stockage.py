import sqlite3

from compte_rendu.stockage import connecter, initialiser


def test_initialiser_cree_les_tables(tmp_path):
    chemin = initialiser(tmp_path / "test.sqlite")
    with sqlite3.connect(chemin) as conn:
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert {"reunions", "taches"} <= tables


def test_initialiser_est_idempotent(tmp_path):
    chemin = tmp_path / "test.sqlite"
    initialiser(chemin)
    initialiser(chemin)


def test_tache_sans_responsable_ni_echeance(tmp_path):
    chemin = initialiser(tmp_path / "test.sqlite")
    conn = connecter(chemin)
    try:
        rid = conn.execute("INSERT INTO reunions (titre) VALUES ('Point hebdo')").lastrowid
        conn.execute("INSERT INTO taches (reunion_id, description) VALUES (?, 'Relancer')", (rid,))
        ligne = conn.execute("SELECT responsable, echeance, statut FROM taches").fetchone()
    finally:
        conn.close()
    assert (ligne["responsable"], ligne["echeance"], ligne["statut"]) == (None, None, "a_faire")
