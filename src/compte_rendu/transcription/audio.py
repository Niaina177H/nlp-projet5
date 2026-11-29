"""Lecture de l'audio en mono 16 kHz, et découpe d'un extrait (réunion trouvée en ligne).

Le décodage passe par PyAV, déjà installé avec faster-whisper : pas besoin de ffmpeg. On ne passe
pas par `faster_whisper.decode_audio` : la version 1.2.1 appelle `av.open` avec un argument
(`metadata_errors`) que PyAV 19 n'accepte plus.
"""

from __future__ import annotations

import re
import wave
from pathlib import Path

FREQUENCE = 16_000
_HORODATAGE = re.compile(r"^(?:(\d+):)?(\d{1,2}):(\d{2}(?:\.\d+)?)$")


def lire_horodatage(valeur: str) -> float:
    """« 754 », « 12:34 » ou « 1:02:34 » -> secondes."""
    valeur = valeur.strip()
    if re.fullmatch(r"\d+(?:\.\d+)?", valeur):
        return float(valeur)
    m = _HORODATAGE.match(valeur)
    if not m:
        raise ValueError(f"Horodatage illisible : {valeur!r} (attendu 12:34 ou 1:02:34)")
    heures, minutes, secondes = m.groups()
    return int(heures or 0) * 3600 + int(minutes) * 60 + float(secondes)


def charger_audio(chemin: str | Path):
    """Audio de n'importe quel format lu par PyAV -> tableau numpy float32, mono, 16 kHz."""
    import av
    import numpy as np

    reechantillonneur = av.AudioResampler(format="s16", layout="mono", rate=FREQUENCE)
    morceaux = []
    with av.open(str(chemin), mode="r") as conteneur:
        if not conteneur.streams.audio:
            raise ValueError(f"Pas de piste audio dans {chemin}")
        for trame in conteneur.decode(conteneur.streams.audio[0]):
            morceaux.extend(t.to_ndarray() for t in reechantillonneur.resample(trame))
        morceaux.extend(t.to_ndarray() for t in reechantillonneur.resample(None))
    if not morceaux:
        return np.zeros(0, dtype=np.float32)
    return np.concatenate(morceaux, axis=1).reshape(-1).astype(np.float32) / 32768.0


def extraire(source: str | Path, sortie: str | Path, debut: float, fin: float | None) -> float:
    """Écrit l'extrait [debut, fin] de `source` dans `sortie` (WAV 16 bits) ; renvoie sa durée."""
    import numpy as np

    audio = charger_audio(source)
    extrait = audio[int(debut * FREQUENCE) : int(fin * FREQUENCE) if fin else None]
    if not len(extrait):
        raise ValueError(f"Extrait vide : l'audio dure {len(audio) / FREQUENCE:.0f} s")

    sortie = Path(sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(sortie), "wb") as fichier:
        fichier.setnchannels(1)
        fichier.setsampwidth(2)
        fichier.setframerate(FREQUENCE)
        fichier.writeframes((np.clip(extrait, -1, 1) * 32767).astype("<i2").tobytes())
    return len(extrait) / FREQUENCE
