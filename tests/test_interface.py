"""L'interface s'affiche sans erreur, de l'accueil à l'export (réunion d'exemple, sans audio)."""

import pytest
from streamlit.testing.v1 import AppTest

from compte_rendu.config import RACINE, get_settings
from compte_rendu.exemple import charger_exemple
from compte_rendu.stockage import fichiers, initialiser

APP = str(RACINE / "app" / "streamlit_app.py")


@pytest.fixture
def donnees(tmp_path, monkeypatch):
    monkeypatch.setenv("CR_SORTIES_DIR", str(tmp_path))
    monkeypatch.setenv("CR_DB_PATH", str(tmp_path / "base.sqlite"))
    get_settings.cache_clear()
    initialiser()
    fichiers.enregistrer(charger_exemple("reunion_01"))
    yield tmp_path
    get_settings.cache_clear()


def _app(**params) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=60)
    for cle, valeur in params.items():
        at.query_params[cle] = valeur
    return at.run()


def test_accueil(donnees):
    at = _app()
    assert not at.exception
    assert at.title[0].value == "Nouvelle réunion"


@pytest.mark.parametrize("etape", ["1", "2", "3"])
def test_etapes_de_la_reunion(donnees, etape):
    at = _app(reunion="exemple-reunion_01", etape=etape)
    assert not at.exception
    assert at.title[0].value == "Point hebdomadaire de l'application Fitaterana"


def test_corriger_la_transcription(donnees):
    at = _app(reunion="exemple-reunion_01", etape="2")
    next(x for x in at.toggle if x.label == "Corriger le texte").set_value(True).run()
    assert not at.exception
    next(b for b in at.button if b.label == "Enregistrer les corrections").click().run()
    assert not at.exception
    assert any("Aucune phrase" in x.value for x in at.info)
    assert fichiers.lire("exemple-reunion_01").transcription.corrections == 0


def test_validation_ouvre_l_export(donnees):
    at = _app(reunion="exemple-reunion_01", etape="3")
    next(b for b in at.button if b.label == "Valider le compte rendu").click().run()
    assert not at.exception
    assert fichiers.lire("exemple-reunion_01").valide
    assert any(s.value == "Exporter" for s in at.subheader)


def _page_suivi():
    from vues import suivi

    suivi.afficher()


def test_suivi_des_taches(donnees):
    from compte_rendu.stockage import (
        connecter,
        echeances_a_signaler,
        enregistrer_signalement,
        inserer_reunion,
    )

    vide = AppTest.from_function(_page_suivi, default_timeout=60).run()
    assert not vide.exception and vide.info  # message « aucune tâche »

    r = charger_exemple("reunion_01")
    conn = connecter()
    try:
        inserer_reunion(conn, r.titre, "2026-11-30", None, r.compte_rendu.taches)
        # Ce que fait le workflow n8n « rappel des échéances » pour une tâche en retard.
        premiere = echeances_a_signaler(conn)[0]
        enregistrer_signalement(conn, premiere["id"], premiere["type"])
    finally:
        conn.close()
    at = AppTest.from_function(_page_suivi, default_timeout=60).run()
    assert not at.exception
    assert at.title[0].value == "Suivi des tâches"
    assert len(at.selectbox) == 4  # un statut par tâche
    assert any("rappelée par n8n" in str(e.proto) for e in at.get("html"))
    at.selectbox[0].select("terminee").run()
    assert not at.exception


def test_prenom_suggere_et_garde_devient_valide(donnees):
    r = charger_exemple("reunion_01")
    t = r.transcription
    loc = next(iter(t.noms_locuteurs))
    fichiers.enregistrer(r.model_copy(update={"transcription": t.model_copy(
        update={"origine_noms": {**t.origine_noms, loc: "deduction"}})}))
    at = _app(reunion="exemple-reunion_01", etape="2")
    next(b for b in at.button if b.label == "Enregistrer les prénoms").click().run()
    assert not at.exception
    enregistree = fichiers.lire("exemple-reunion_01").transcription
    assert enregistree.noms_locuteurs == t.noms_locuteurs
    assert enregistree.origine_noms[loc] == "validation"
