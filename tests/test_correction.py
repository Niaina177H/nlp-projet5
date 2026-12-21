"""Correction à la main du texte reconnu."""

import pytest

from compte_rendu.schemas import Mot, Segment, Transcription
from compte_rendu.transcription import corriger_textes


def _transcription() -> Transcription:
    textes = ["Il faut la réserver Simon avant.", "Sous-titrage ST' 501", "D'accord."]
    segments = [
        Segment(debut=10 * i, fin=10 * i + 8, texte=t, locuteur=f"Locuteur {i + 1}",
                mots=[Mot(debut=10 * i, fin=10 * i + 8, texte=t)])
        for i, t in enumerate(textes)
    ]
    return Transcription(fichier_audio="a.wav", modele="small", langue="fr", duree_audio=30,
                         segments=segments)


def test_corriger_et_supprimer():
    t = _transcription()
    c = corriger_textes(t, ["Il faut la réserver  six mois avant. ", None, "D'accord."])
    assert [s.texte for s in c.segments] == ["Il faut la réserver six mois avant.", "D'accord."]
    assert (c.segments[0].debut, c.segments[0].locuteur) == (0, "Locuteur 1")
    assert c.segments[0].mots is None  # l'ancien horodatage ne correspond plus au texte
    assert c.segments[1].mots is not None
    assert c.corrections == 2
    assert t.corrections == 0 and len(t.segments) == 3  # l'original est intact
    assert corriger_textes(c, ["Autre.", "D'accord."]).corrections == 3


def test_sans_changement_ou_invalide():
    t = _transcription()
    assert corriger_textes(t, [s.texte for s in t.segments]) is t
    with pytest.raises(ValueError):
        corriger_textes(t, ["une seule"])
    with pytest.raises(ValueError):
        corriger_textes(t, ["", " ", None])
