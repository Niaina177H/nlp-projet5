"""API locale appelée par les workflows n8n (automatisation/api.py)."""

from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from compte_rendu.automatisation import charge_utile
from compte_rendu.automatisation.api import creer_app
from compte_rendu.exemple import charger_exemple


@pytest.fixture
def client(tmp_path):
    return TestClient(creer_app(tmp_path / "test.sqlite"))


@pytest.fixture
def charge():
    r = charger_exemple("reunion_01")
    return charge_utile(r.model_copy(update={"identifiant": "2026-11-30-point-hebdo"}))


def test_sante(client):
    assert client.get("/sante").json()["etat"] == "ok"


def test_enregistrer_puis_refuser_le_doublon(client, charge):
    reponse = client.post("/reunions", json=charge)
    assert reponse.status_code == 201
    assert reponse.json()["taches"] == len(charge["taches"])
    doublon = client.post("/reunions", json=charge)
    assert doublon.status_code == 409
    assert doublon.json()["detail"]["reunion_id"] == reponse.json()["reunion_id"]


def test_charge_invalide_refusee(client, charge):
    del charge["reunion"]["titre"]
    assert client.post("/reunions", json=charge).status_code == 422


def test_responsable_et_echeance_absents_restent_nuls(client, charge, tmp_path):
    from compte_rendu.stockage import connecter, lister_taches

    charge["taches"][0]["responsable"] = "non précisé"
    charge["taches"][0]["echeance"] = None
    assert client.post("/reunions", json=charge).status_code == 201
    conn = connecter(tmp_path / "test.sqlite")
    try:
        tache = next(t for t in lister_taches(conn)
                     if t["description"] == charge["taches"][0]["description"])
    finally:
        conn.close()
    assert tache["responsable"] is None and tache["echeance"] is None


def test_echeances_puis_signalements(client, charge):
    demain = (date.today() + timedelta(days=1)).isoformat()
    for tache in charge["taches"]:
        tache["echeance"] = None
    charge["taches"][0]["echeance"] = demain
    client.post("/reunions", json=charge)

    echeances = client.get("/echeances", params={"jours": 2}).json()
    assert [(x["echeance"], x["type"], x["jours_restants"]) for x in echeances] == [
        (demain, "proche", 1)]
    signalement = {"tache_id": echeances[0]["id"], "type": "proche"}
    assert client.post("/signalements", json=signalement).json() == {"cree": True}
    assert client.post("/signalements", json=signalement).json() == {"cree": False}
    assert client.get("/echeances").json() == []


def test_signalement_d_une_tache_inconnue(client):
    reponse = client.post("/signalements", json={"tache_id": 999, "type": "retard"})
    assert reponse.status_code == 404


def test_jours_hors_limites(client):
    assert client.get("/echeances", params={"jours": 365}).status_code == 422
