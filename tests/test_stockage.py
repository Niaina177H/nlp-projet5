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


def test_inserer_lister_et_changer_statut(tmp_path):
    import pytest

    from compte_rendu.exemple import charger_exemple
    from compte_rendu.stockage import changer_statut, inserer_reunion, lister_taches

    r = charger_exemple("reunion_01")
    conn = connecter(initialiser(tmp_path / "test.sqlite"))
    try:
        inserer_reunion(conn, r.titre, "2026-11-30", None, r.compte_rendu.taches)
        taches = lister_taches(conn)
        assert len(taches) == 4
        assert taches[0]["echeance"] == "2026-11-30"  # la plus proche d'abord
        assert taches[-1]["echeance"] is None and taches[-1]["responsable"] is None
        changer_statut(conn, taches[0]["id"], "terminee")
        assert lister_taches(conn)[0]["statut"] == "terminee"
        with pytest.raises(ValueError):
            changer_statut(conn, taches[0]["id"], "oubliee")
    finally:
        conn.close()


def _base_avec_taches(tmp_path, echeances):
    """Une réunion dont les tâches ont les échéances données (None : sans échéance)."""
    from compte_rendu.schemas import Tache
    from compte_rendu.stockage import inserer_reunion

    conn = connecter(initialiser(tmp_path / "test.sqlite"))
    taches = [Tache(description=f"Tâche {i}", echeance=e) for i, e in enumerate(echeances)]
    inserer_reunion(conn, "Point hebdo", "2026-12-01", None, taches)
    return conn


def test_une_reunion_n_est_enregistree_qu_une_fois(tmp_path):
    import pytest

    from compte_rendu.stockage import ReunionDejaEnregistree, inserer_reunion, lister_taches

    conn = _base_avec_taches(tmp_path, [])
    try:
        premiere = inserer_reunion(conn, "Point", None, None, [], identifiant="2026-12-01-point")
        with pytest.raises(ReunionDejaEnregistree) as erreur:
            inserer_reunion(conn, "Point", None, None, [], identifiant="2026-12-01-point")
        assert erreur.value.reunion_id == premiere
        # Sans identifiant (ancien envoi), pas de contrôle de doublon.
        inserer_reunion(conn, "Point", None, None, [])
        assert lister_taches(conn) == []
    finally:
        conn.close()


def test_migration_d_une_base_sans_identifiant(tmp_path):
    chemin = tmp_path / "ancienne.sqlite"
    with sqlite3.connect(chemin) as conn:
        conn.execute("CREATE TABLE reunions (id INTEGER PRIMARY KEY, titre TEXT NOT NULL,"
                     " date_reunion TEXT, fichier_audio TEXT, cree_le TEXT)")
        conn.execute("INSERT INTO reunions (titre) VALUES ('Ancienne')")
    initialiser(chemin)
    with sqlite3.connect(chemin) as conn:
        colonnes = {r[1] for r in conn.execute("PRAGMA table_info(reunions)")}
        assert conn.execute("SELECT titre, identifiant FROM reunions").fetchone() == (
            "Ancienne", None)
    assert "identifiant" in colonnes


def test_echeances_a_signaler_une_seule_fois_par_motif(tmp_path):
    from datetime import date

    from compte_rendu.stockage import (
        changer_statut,
        echeances_a_signaler,
        enregistrer_signalement,
        lister_taches,
    )

    jour = date(2026, 12, 10)
    conn = _base_avec_taches(tmp_path, [
        date(2026, 12, 8),   # en retard
        date(2026, 12, 11),  # dans un jour
        date(2026, 12, 20),  # plus tard : pas encore
        None,                # sans échéance : jamais
        date(2026, 12, 9),   # en retard, mais terminée
    ])
    try:
        ids = {t["description"]: t["id"] for t in lister_taches(conn)}
        changer_statut(conn, ids["Tâche 4"], "terminee")
        a_signaler = echeances_a_signaler(conn, jours=2, aujourd_hui=jour)
        assert [(x["description"], x["type"], x["jours_restants"]) for x in a_signaler] == [
            ("Tâche 0", "retard", -2), ("Tâche 1", "proche", 1),
        ]
        for x in a_signaler:
            assert enregistrer_signalement(conn, x["id"], x["type"])
        assert not enregistrer_signalement(conn, ids["Tâche 0"], "retard")
        assert echeances_a_signaler(conn, jours=2, aujourd_hui=jour) == []
        # Le lendemain de l'échéance, la tâche 1 est en retard : nouveau motif, nouveau signalement.
        plus_tard = echeances_a_signaler(conn, jours=2, aujourd_hui=date(2026, 12, 12))
        assert [(x["description"], x["type"]) for x in plus_tard] == [("Tâche 1", "retard")]
        assert lister_taches(conn)[0]["signale_le"] is not None
    finally:
        conn.close()
