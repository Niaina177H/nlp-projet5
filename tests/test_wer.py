import pytest

from compte_rendu.evaluation import detail_wer, normaliser, wer


def test_normalisation_ignore_casse_et_ponctuation():
    assert normaliser("Bonjour, l’équipe !  On commence ?") == "bonjour l équipe on commence"


def test_accents_conserves():
    assert normaliser("Côté é à") == "côté é à"


def test_textes_identiques_apres_normalisation():
    assert wer("On valide le budget.", "on valide le budget") == 0.0


def test_une_substitution_sur_quatre_mots():
    assert wer("on valide le budget", "on valide le projet") == pytest.approx(0.25)


def test_detail():
    d = detail_wer("a b c d", "a x c")
    assert (d["substitutions"], d["suppressions"], d["insertions"]) == (1, 1, 0)
    assert d["mots_reference"] == 4


def test_ecritures_des_elisions_et_des_traits_d_union():
    # « qu on » (transcription manuelle du LPL) et « qu'on » (Whisper) : même chose dite.
    assert wer("parce qu on a vingt deux ans", "Parce qu'on a vingt-deux ans.") == 0.0
