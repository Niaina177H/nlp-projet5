"""Traitement de bout en bout sans l'interface (traitement.py), modèles remplacés par doublures."""

from datetime import date

import pytest

from compte_rendu.config import Settings
from compte_rendu.exemple import charger_exemple
from compte_rendu.stockage import fichiers


@pytest.fixture
def doublures(monkeypatch):
    """Whisper, diarisation et LLM remplacés : on vérifie l'enchaînement et l'enregistrement."""
    import compte_rendu.diarisation as diarisation
    import compte_rendu.synthese as synthese
    import compte_rendu.transcription as transcription

    exemple = charger_exemple("reunion_01")
    appels = []

    def transcrire(chemin, s):
        appels.append("transcrire")
        sans_locuteurs = [x.model_copy(update={"locuteur": None})
                          for x in exemple.transcription.segments]
        return exemple.transcription.model_copy(update={
            "segments": sans_locuteurs, "noms_locuteurs": {}, "origine_noms": {},
            "duree_traitement": 12.0})

    def diariser(chemin, t, s, nb_locuteurs=None, participants=None):
        appels.append(("diariser", nb_locuteurs, tuple(participants or ())))
        return exemple.transcription.model_copy(update={"duree_diarisation": 3.0})

    def rediger(t, s, jour, participants):
        appels.append(("rediger", jour))
        return exemple.compte_rendu

    monkeypatch.setattr(transcription, "transcrire", transcrire)
    monkeypatch.setattr(transcription, "liberer_modeles", lambda: appels.append("liberer"))
    monkeypatch.setattr(diarisation, "diariser", diariser)
    monkeypatch.setattr(synthese, "rediger_compte_rendu", rediger)
    return appels


def test_traiter_enchaine_les_etapes_et_enregistre(tmp_path, doublures):
    from compte_rendu.traitement import traiter

    audio = tmp_path / "source.wav"
    audio.write_bytes(b"RIFF")
    s = Settings(sorties_dir=tmp_path / "sorties")
    r = traiter(audio, "Point hebdo", date(2026, 11, 30), ["Andry", "Fanja", "Hery"],
                nb_locuteurs=3, identifiant="reelle_99", settings=s, journal=lambda m: None)

    # Whisper est libéré avant la diarisation et le LLM (8 Go de RAM).
    assert doublures == ["transcrire", "liberer", ("diariser", 3, ("Andry", "Fanja", "Hery")),
                         ("rediger", date(2026, 11, 30))]
    relue = fichiers.lire("reelle_99", s)
    assert relue == r and relue.compte_rendu is not None
    assert relue.origine_compte_rendu == "modele" and not relue.valide
    assert (tmp_path / "sorties" / "reelle_99" / "audio.wav").exists()


def test_traiter_sans_llm(tmp_path, doublures):
    from compte_rendu.traitement import traiter

    audio = tmp_path / "source.wav"
    audio.write_bytes(b"RIFF")
    s = Settings(sorties_dir=tmp_path / "sorties")
    r = traiter(audio, "Point hebdo", None, rediger=False, identifiant="essai", settings=s,
                journal=lambda m: None)
    assert r.transcription is not None and r.compte_rendu is None
    assert not any(isinstance(a, tuple) and a[0] == "rediger" for a in doublures)
