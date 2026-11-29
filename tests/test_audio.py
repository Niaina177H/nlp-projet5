import wave

import pytest

from compte_rendu.transcription.audio import extraire, lire_horodatage


@pytest.mark.parametrize(
    ("valeur", "secondes"),
    [("754", 754), ("12:34", 754), ("1:02:34", 3754), ("0:05.5", 5.5)],
)
def test_lire_horodatage(valeur, secondes):
    assert lire_horodatage(valeur) == secondes


def test_horodatage_illisible():
    with pytest.raises(ValueError):
        lire_horodatage("12h34")


def test_extraire(tmp_path):
    # 3 s de silence en stéréo 44,1 kHz : l'extrait doit sortir en mono 16 kHz.
    source = tmp_path / "complet.wav"
    with wave.open(str(source), "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(44_100)
        f.writeframes(b"\x00\x00" * 2 * 44_100 * 3)

    sortie = tmp_path / "extrait" / "audio.wav"
    assert extraire(source, sortie, debut=1.0, fin=2.5) == pytest.approx(1.5, abs=0.01)
    with wave.open(str(sortie)) as f:
        assert (f.getnchannels(), f.getframerate()) == (1, 16_000)

    with pytest.raises(ValueError):
        extraire(source, sortie, debut=10.0, fin=None)
