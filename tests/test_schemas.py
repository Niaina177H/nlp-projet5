from datetime import date

import pytest

from compte_rendu.schemas import CompteRendu, Tache


@pytest.mark.parametrize("absent", ["", "  ", "non précisé", "Inconnu", "N/A", "null", "aucun"])
def test_responsable_absent_devient_none(absent):
    assert Tache(description="Envoyer le devis", responsable=absent).responsable is None


def test_echeance_absente_devient_none():
    assert Tache(description="Relancer le client", echeance="non précisé").echeance is None


def test_valeurs_reelles_conservees():
    t = Tache(description="Préparer la démo", responsable=" Sarah ", echeance="2026-12-04")
    assert t.responsable == "Sarah"
    assert t.echeance == date(2026, 12, 4)


def test_schema_llm_autorise_responsable_et_echeance_nuls():
    tache = CompteRendu.model_json_schema()["$defs"]["Tache"]
    assert "responsable" not in tache.get("required", [])
    assert "echeance" not in tache.get("required", [])
