"""Fabrique l'audio des réunions fictives avec des voix de synthèse françaises hors ligne.

    python scripts/voix_synthese.py --voix D:/nlp-arato/voix-synthese [reunion_01 ...]

Remplace un enregistrement joué par des personnes quand il n'y en a pas : chaque réplique du
dialogue de `scenario.md` est lue par une voix Piper (sherpa-onnx, sur le processeur), une voix par
participant. Écrit dans data/reunions/<id>/ :

- audio.wav (mono 16 kHz, non versionné) ;
- transcription_reference.txt : le texte lu, donc la référence exacte pour le WER ;
- tours_reference.json : début, fin et locuteur de chaque réplique ;
- source_audio.md : rappelle que ce sont des voix de synthèse.

Les voix (archives « tts-models » des releases de k2-fsa/sherpa-onnx, dossiers upmc, siwis et tom)
ne sont pas fournies. À lancer avec sherpa-onnx 1.13.8, dans un environnement à part : la version 2
du projet ne convertit plus le texte en phonèmes.

Une voix de synthèse articule bien et ne coupe pas la parole : le WER obtenu est meilleur que sur
de vraies voix.
"""

from __future__ import annotations

import argparse
import json
import re
import tempfile
import wave
from pathlib import Path

import numpy as np

from compte_rendu.exemple import DOSSIER_CORPUS, charger_exemple, reunions_corpus
from compte_rendu.transcription.audio import charger_audio

FREQUENCE = 16_000
PAUSE = 0.6  # entre deux répliques, en secondes
# Voix : dossier de l'archive, numéro du locuteur dans le modèle.
VOIX = {"Jessica": ("upmc", 0), "Pierre": ("upmc", 1), "Siwis": ("siwis", 0), "Tom": ("tom", 0)}
ROLES = {
    "reunion_01": {"Andry": "Pierre", "Fanja": "Jessica", "Hery": "Tom"},
    "reunion_02": {"Miora": "Jessica", "Tsiry": "Pierre", "Lalaina": "Siwis", "Rado": "Tom"},
    "reunion_03": {"Julie": "Siwis", "Nirina": "Jessica", "Toky": "Tom"},
    "reunion_04": {"Voahangy": "Jessica", "Mamy": "Pierre", "Haingo": "Siwis"},
    "reunion_05": {"Faly": "Pierre", "Nomena": "Siwis"},
}
# Sigles que l'on épelle : sans cela, la synthèse les lit comme des mots.
EPELES = ("API", "BDE", "HTTPS", "SEO", "RH", "VPN")


def texte_a_dire(texte: str) -> str:
    texte = re.sub(r"\b(" + "|".join(EPELES) + r")\b", lambda m: " ".join(m[0]), texte)
    texte = re.sub(r"\bOK\b", "okay", texte)
    return texte.replace("«", "").replace("»", "").replace("…", "...")


def charger_voix(dossier: Path, threads: int) -> dict:
    import sherpa_onnx

    modeles = {}
    for nom in sorted({d for d, _ in VOIX.values()}):
        racine = next(p for p in (dossier / nom).iterdir() if p.is_dir())
        modeles[nom] = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(
            model=sherpa_onnx.OfflineTtsModelConfig(
                vits=sherpa_onnx.OfflineTtsVitsModelConfig(
                    model=str(next(racine.glob("*.onnx"))),
                    tokens=str(racine / "tokens.txt"),
                    data_dir=str(racine / "espeak-ng-data"),
                ),
                num_threads=threads,
            ),
        ))
    return modeles


def ecrire_wav(chemin: Path, echantillons: np.ndarray, frequence: int) -> None:
    with wave.open(str(chemin), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(frequence)
        w.writeframes((np.clip(echantillons, -1, 1) * 32767).astype("<i2").tobytes())


def lire_replique(modele, sid: int, texte: str, vitesse: float, tampon: Path) -> np.ndarray:
    """La réplique en mono 16 kHz, au même niveau sonore quelle que soit la voix."""
    audio = modele.generate(texte_a_dire(texte), sid=sid, speed=vitesse)
    ecrire_wav(tampon, np.asarray(audio.samples, dtype=np.float32), audio.sample_rate)
    son = charger_audio(tampon)
    rms = float(np.sqrt(np.mean(son**2))) or 1.0
    return son * min(0.07 / rms, 0.95 / max(float(np.abs(son).max()), 1e-6))


def fabriquer(identifiant: str, modeles: dict, vitesse: float) -> float:
    t = charger_exemple(identifiant).transcription
    roles = ROLES[identifiant]
    silence = np.zeros(int(PAUSE * FREQUENCE), dtype=np.float32)
    morceaux, tours, position = [silence], [], len(silence)
    with tempfile.TemporaryDirectory() as tmp:
        for s in t.segments:
            nom = t.noms_locuteurs[s.locuteur]
            dossier, sid = VOIX[roles[nom]]
            son = lire_replique(modeles[dossier], sid, s.texte, vitesse, Path(tmp) / "r.wav")
            fin = position + len(son)
            tours.append({"debut": round(position / FREQUENCE, 2), "fin": round(fin / FREQUENCE, 2),
                          "locuteur": nom, "texte": s.texte})
            morceaux += [son, silence]
            position = fin + len(silence)
    sortie = DOSSIER_CORPUS / identifiant
    ecrire_wav(sortie / "audio.wav", np.concatenate(morceaux), FREQUENCE)
    (sortie / "transcription_reference.txt").write_text(
        "\n".join(x["texte"] for x in tours) + "\n", encoding="utf-8")
    (sortie / "tours_reference.json").write_text(
        json.dumps(tours, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (sortie / "source_audio.md").write_text(
        "# Origine de l'audio\n\n"
        "`audio.wav` est lu par des **voix de synthèse** (`scripts/voix_synthese.py`, modèles "
        "Piper exécutés hors ligne avec sherpa-onnx), pas par des personnes : "
        + ", ".join(f"{nom} = {voix}" for nom, voix in roles.items())
        + ".\n\nLe texte lu est le dialogue de `scenario.md`, recopié dans "
        "`transcription_reference.txt`. Pour le remplacer par un vrai enregistrement, remplacer "
        "`audio.wav`, refaire la transcription de référence à l'écoute et supprimer "
        "`tours_reference.json` et ce fichier.\n", encoding="utf-8")
    return position / FREQUENCE


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("reunions", nargs="*", help="par défaut : toutes celles du corpus fictif")
    p.add_argument("--voix", type=Path, required=True, help="dossier des voix extraites")
    p.add_argument("--vitesse", type=float, default=0.8)
    p.add_argument("--threads", type=int, default=3)
    args = p.parse_args()
    modeles = charger_voix(args.voix, args.threads)
    for identifiant in args.reunions or reunions_corpus():
        duree = fabriquer(identifiant, modeles, args.vitesse)
        print(f"{identifiant} : {duree / 60:.1f} min", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
