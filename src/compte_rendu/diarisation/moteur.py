"""Diarisation sur CPU avec sherpa-onnx : segmentation pyannote 3.0 et empreintes vocales.

Tout tourne en local. Le seul accès réseau est le téléchargement des modèles depuis les
releases GitHub de sherpa-onnx (`compte-rendu modeles`), une fois pour toutes.
"""

from __future__ import annotations

import tarfile
import time
import urllib.request
from collections.abc import Sequence
from pathlib import Path
from urllib.parse import urlparse

from compte_rendu.config import Settings, get_settings
from compte_rendu.diarisation.alignement import Tour, attribuer_locuteurs
from compte_rendu.diarisation.noms import associer_par_voix, deduire_noms
from compte_rendu.schemas import Transcription
from compte_rendu.transcription.audio import FREQUENCE, charger_audio

URL_SEGMENTATION = (
    "https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-segmentation-models/"
    "sherpa-onnx-pyannote-segmentation-3-0.tar.bz2"
)
# « recongition » (sic) : c'est le nom de la release chez sherpa-onnx.
URL_EMPREINTES = (
    "https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-recongition-models/"
)
EXTENSIONS_AUDIO = {".wav", ".mp3", ".m4a", ".ogg", ".flac", ".webm"}
# Durée de parole prise par locuteur pour calculer son empreinte.
DUREE_EMPREINTE = 30.0


def chemins_modeles(s: Settings) -> tuple[Path, Path]:
    return s.diarisation_model_dir / s.diarisation_segmentation, (
        s.diarisation_model_dir / s.diarisation_empreinte
    )


def _telecharger(url: str, destination: Path) -> None:
    if urlparse(url).hostname != "github.com":
        raise ValueError(f"Téléchargement refusé hors de github.com : {url}")
    partiel = destination.with_name(destination.name + ".partiel")
    urllib.request.urlretrieve(url, partiel)
    partiel.replace(destination)


def telecharger_modeles(settings: Settings | None = None) -> list[Path]:
    """Télécharge les modèles absents dans `CR_DIARISATION_MODEL_DIR` ; renvoie leurs chemins."""
    s = settings or get_settings()
    segmentation, empreinte = chemins_modeles(s)
    s.diarisation_model_dir.mkdir(parents=True, exist_ok=True)
    if not segmentation.exists():
        archive = s.diarisation_model_dir / "segmentation.tar.bz2"
        _telecharger(URL_SEGMENTATION, archive)
        with tarfile.open(archive) as tar:
            tar.extractall(s.diarisation_model_dir, filter="data")
        archive.unlink()
    if not empreinte.exists():
        _telecharger(URL_EMPREINTES + s.diarisation_empreinte, empreinte)
    return [segmentation, empreinte]


def _config_empreinte(s: Settings):
    import sherpa_onnx

    _, empreinte = chemins_modeles(s)
    return sherpa_onnx.SpeakerEmbeddingExtractorConfig(
        model=str(empreinte), num_threads=s.diarisation_threads
    )


def diariser_audio(audio, s: Settings, nb_locuteurs: int | None = None) -> list[Tour]:
    """Tours de parole de l'audio. Sans `nb_locuteurs`, il est estimé avec le seuil configuré."""
    import sherpa_onnx

    segmentation, empreinte = chemins_modeles(s)
    manquants = [str(p) for p in (segmentation, empreinte) if not p.exists()]
    if manquants:
        raise FileNotFoundError(
            f"Modèles de diarisation absents ({', '.join(manquants)}) : compte-rendu modeles"
        )
    config = sherpa_onnx.OfflineSpeakerDiarizationConfig(
        segmentation=sherpa_onnx.OfflineSpeakerSegmentationModelConfig(
            pyannote=sherpa_onnx.OfflineSpeakerSegmentationPyannoteModelConfig(
                model=str(segmentation)
            ),
            num_threads=s.diarisation_threads,
        ),
        embedding=_config_empreinte(s),
        clustering=sherpa_onnx.FastClusteringConfig(
            # -1 demande à sherpa-onnx d'estimer le nombre de locuteurs.
            num_clusters=nb_locuteurs or -1, threshold=s.diarisation_seuil
        ),
    )
    if not config.validate():
        raise ValueError("Configuration de diarisation invalide (voir les chemins des modèles)")
    resultat = sherpa_onnx.OfflineSpeakerDiarization(config).process(audio).sort_by_start_time()
    return [Tour(r.start, r.end, r.speaker) for r in resultat]


def _empreinte(extracteur, echantillons) -> list[float]:
    flux = extracteur.create_stream()
    flux.accept_waveform(FREQUENCE, echantillons)
    flux.input_finished()
    return list(extracteur.compute(flux))


def empreintes_locuteurs(audio, transcription: Transcription, extracteur) -> dict[str, list[float]]:
    """Empreinte de chaque locuteur, calculée sur ses premières secondes de parole."""
    import numpy as np

    morceaux: dict[str, list] = {}
    durees: dict[str, float] = {}
    for segment in transcription.segments:
        if not segment.locuteur or durees.get(segment.locuteur, 0.0) >= DUREE_EMPREINTE:
            continue
        debut, fin = int(segment.debut * FREQUENCE), int(segment.fin * FREQUENCE)
        morceaux.setdefault(segment.locuteur, []).append(audio[debut:fin])
        durees[segment.locuteur] = durees.get(segment.locuteur, 0.0) + segment.fin - segment.debut
    return {
        locuteur: _empreinte(extracteur, np.concatenate(parties))
        for locuteur, parties in morceaux.items()
        if sum(len(p) for p in parties) > FREQUENCE  # au moins une seconde de parole
    }


def empreintes_voix(dossier: Path, extracteur) -> dict[str, list[float]]:
    """Empreinte de chaque échantillon `voix/<Prénom>.wav` (le nom du fichier donne le prénom)."""
    return {
        fichier.stem: _empreinte(extracteur, charger_audio(fichier))
        for fichier in sorted(dossier.iterdir())
        if fichier.suffix.lower() in EXTENSIONS_AUDIO
    }


def diariser(
    chemin_audio: str | Path,
    transcription: Transcription,
    settings: Settings | None = None,
    nb_locuteurs: int | None = None,
    dossier_voix: Path | None = None,
    participants: Sequence[str] | None = None,
) -> Transcription:
    """Ajoute à la transcription les locuteurs, et leurs prénoms quand on peut les trouver."""
    import sherpa_onnx

    s = settings or get_settings()
    debut = time.perf_counter()
    audio = charger_audio(chemin_audio)
    resultat = attribuer_locuteurs(transcription, diariser_audio(audio, s, nb_locuteurs))

    noms: dict[str, str] = {}
    origines: dict[str, str] = {}
    if dossier_voix and dossier_voix.is_dir():
        extracteur = sherpa_onnx.SpeakerEmbeddingExtractor(_config_empreinte(s))
        voix = empreintes_voix(dossier_voix, extracteur)
        if voix:
            noms = associer_par_voix(
                empreintes_locuteurs(audio, resultat, extracteur), voix, s.identification_seuil
            )
            origines = dict.fromkeys(noms, "voix")
    for locuteur, nom in deduire_noms(resultat, deja=noms, participants=participants).items():
        noms[locuteur] = nom
        origines[locuteur] = "deduction"

    return resultat.model_copy(
        update={
            "noms_locuteurs": noms,
            "origine_noms": origines,
            "duree_diarisation": time.perf_counter() - debut,
        }
    )
