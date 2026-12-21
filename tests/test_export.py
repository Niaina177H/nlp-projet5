"""Export Markdown et PDF, contrat du webhook n8n, enregistrement des réunions."""

from datetime import date

import pytest

from compte_rendu.automatisation import charge_utile
from compte_rendu.config import Settings
from compte_rendu.exemple import charger_exemple, reunions_corpus
from compte_rendu.export import citations, vers_markdown, vers_pdf
from compte_rendu.formats import date_courte, date_longue, duree, horodatage
from compte_rendu.schemas import Reunion
from compte_rendu.stockage import fichiers


@pytest.fixture
def reunion() -> Reunion:
    return charger_exemple("reunion_01")


def test_formats_francais():
    assert date_longue(date(2026, 12, 1)) == "mardi 1er décembre 2026"
    assert date_courte(date(2026, 2, 4)) == "mer. 4 févr."
    assert horodatage(3754) == "1:02:34" and horodatage(75.9) == "01:15"
    assert duree(42) == "42 s" and duree(250) == "4 min 10 s" and duree(3720) == "1 h 02 min"


@pytest.mark.parametrize("identifiant", list(reunions_corpus()))
def test_exemples_du_corpus(identifiant):
    """Chaque passage cité par les annotations est retrouvé dans le dialogue, tel quel."""
    r = charger_exemple(identifiant)
    assert r.exemple and r.origine_compte_rendu == "annotation"
    assert set(r.transcription.noms_locuteurs.values()) <= set(r.participants)
    for c in citations(r):
        assert c.passage is not None and c.passage.exact, c.repere


def test_markdown(reunion):
    md = vers_markdown(reunion)
    assert md.startswith("# Point hebdomadaire de l'application Fitaterana")
    for titre in ("## Contexte", "## Points discutés", "## Décisions", "## Tâches"):
        assert titre in md
    assert "| T4 | Mettre à jour la liste des arrêts | *non précisé* | *non précisée* |" in md
    assert "écrit à la main" in md  # la provenance est dite


def test_pdf(reunion):
    pdf = vers_pdf(reunion)
    assert pdf.startswith(b"%PDF") and len(pdf) > 10_000


def test_pdf_sans_tache_ni_decision(reunion):
    vide = reunion.compte_rendu.model_copy(update={"decisions": [], "taches": []})
    assert vers_pdf(reunion.model_copy(update={"compte_rendu": vide})).startswith(b"%PDF")


def test_charge_utile_n8n(reunion):
    donnees = charge_utile(reunion)
    assert donnees["reunion"] == {
        "identifiant": reunion.identifiant, "titre": reunion.titre,
        "date_reunion": "2026-11-30", "fichier_audio": None,
    }
    derniere = donnees["taches"][-1]
    assert derniere["responsable"] is None and derniere["echeance"] is None
    assert donnees["taches"][0]["echeance"] == "2026-12-02"


def test_enregistrer_et_relire(tmp_path, reunion):
    s = Settings(sorties_dir=tmp_path)
    identifiant = fichiers.nouvel_identifiant("Point hebdo : équipe", date(2026, 11, 30), s)
    assert identifiant == "2026-11-30-point-hebdo-equipe"
    r = reunion.model_copy(update={"identifiant": identifiant})
    fichiers.enregistrer(r, s)
    assert fichiers.lire(identifiant, s) == r
    assert [x.identifiant for x in fichiers.lister(s)] == [identifiant]
    assert fichiers.nouvel_identifiant("Point hebdo : équipe", date(2026, 11, 30), s).endswith("-2")
