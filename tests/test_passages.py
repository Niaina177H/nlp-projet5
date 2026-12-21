"""Repérage du passage cité par une décision ou une tâche dans la transcription."""

from compte_rendu.extraction import trouver_passage
from compte_rendu.schemas import Segment, Transcription


def _transcription() -> Transcription:
    repliques = [
        ("Locuteur 1", "Bon, on commence ? Fanja, tu peux corriger ce bug d'ici mercredi ?"),
        ("Locuteur 2", "Oui, d'ici mercredi c'est faisable."),
        ("Locuteur 1", "Donc on sort le paiement mobile de la version 1.2. C'est décidé."),
        ("Locuteur 2", "Ça me va, ça me laisse du temps pour la stabilité."),
    ]
    return Transcription(
        fichier_audio="test.wav", modele="test", langue="fr", duree_audio=40,
        segments=[
            Segment(debut=10.0 * i, fin=10.0 * i + 9, texte=texte, locuteur=loc)
            for i, (loc, texte) in enumerate(repliques)
        ],
        noms_locuteurs={"Locuteur 1": "Andry", "Locuteur 2": "Fanja"},
    )


def test_extrait_exact_malgre_casse_accents_et_ponctuation():
    p = trouver_passage("fanja tu peux corriger ce bug d’ici MERCREDI", _transcription())
    assert p is not None and p.exact and p.debut == 0.0


def test_extrait_sur_deux_segments():
    p = trouver_passage("d'ici mercredi ? Oui, d'ici mercredi c'est faisable.", _transcription())
    assert p is not None and p.exact


def test_etiquettes_de_locuteur_recopiees_par_le_llm_ignorees():
    extrait = "Fanja, tu peux corriger ce bug d'ici mercredi ? Fanja : Oui, d'ici mercredi"
    p = trouver_passage(extrait, _transcription())
    assert p is not None and p.exact


def test_extrait_approche():
    extrait = "on sort le paiement mobile de la version 1.2, c'est décidé pour de bon"
    p = trouver_passage(extrait, _transcription())
    assert p is not None and not p.exact and p.couverture >= 0.6 and p.debut == 20.0


def test_extrait_invente_introuvable():
    assert trouver_passage("On engage deux développeurs en janvier.", _transcription()) is None


def test_extrait_vide():
    assert trouver_passage(None, _transcription()) is None
    assert trouver_passage(" … ", _transcription()) is None
