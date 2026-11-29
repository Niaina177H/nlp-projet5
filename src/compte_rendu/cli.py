"""Ligne de commande : `compte-rendu <commande>` (ou `python -m compte_rendu <commande>`)."""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

from compte_rendu.config import get_settings


def _get_json(url: str, timeout: float = 3) -> dict | None:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as reponse:
            return json.loads(reponse.read() or b"{}")
    except (urllib.error.URLError, OSError, ValueError):
        return None


def cmd_verifier(_: argparse.Namespace) -> int:
    """Contrôle que chaque brique locale est en place."""
    s = get_settings()
    ok = True

    def ligne(etat: bool, texte: str) -> None:
        nonlocal ok
        ok = ok and etat
        print(f"[{'OK' if etat else '!!'}] {texte}")

    try:
        import faster_whisper

        ligne(True, f"faster-whisper {faster_whisper.__version__} installé")
    except ImportError:
        ligne(False, "faster-whisper absent : pip install -e .")

    print(f"     modèle Whisper « {s.whisper_model} », {s.whisper_cpu_threads} threads, "
          f"poids dans {s.whisper_model_dir}")
    print(f"     LLM : {s.ollama_num_thread} threads, contexte {s.ollama_num_ctx} tokens, "
          f"gardé en RAM {s.ollama_keep_alive}")

    try:
        import sherpa_onnx

        from compte_rendu.diarisation.moteur import chemins_modeles

        modeles_ok = all(p.exists() for p in chemins_modeles(s))
        ligne(modeles_ok, f"diarisation sherpa-onnx {sherpa_onnx.__version__}, modèles "
              + ("présents" if modeles_ok else "absents : compte-rendu modeles"))
    except ImportError:
        ligne(False, "sherpa-onnx absent : pip install -e .")

    tags = _get_json(f"{s.ollama_host}/api/tags")
    if tags is None:
        ligne(False, f"Ollama injoignable sur {s.ollama_host} (lancer l'application Ollama)")
    else:
        noms = {m["name"] for m in tags.get("models", [])}
        present = s.ollama_model in noms or f"{s.ollama_model}:latest" in noms
        ligne(present, f"modèle Ollama « {s.ollama_model} » "
              + ("présent" if present else f"absent : ollama pull {s.ollama_model}"))

    n8n = urlparse(s.n8n_webhook_url)
    n8n_ok = _get_json(f"{n8n.scheme}://{n8n.netloc}/healthz") is not None
    ligne(n8n_ok, f"n8n {'joignable' if n8n_ok else 'non lancé'} sur {n8n.netloc}"
          + ("" if n8n_ok else " (scripts/start_n8n.ps1)"))

    ligne(s.db_path.exists(), f"base SQLite {s.db_path}"
          + ("" if s.db_path.exists() else " absente : compte-rendu init-db"))
    return 0 if ok else 1


def cmd_init_db(_: argparse.Namespace) -> int:
    from compte_rendu.stockage import initialiser

    print(f"Base initialisée : {initialiser()}")
    return 0


def cmd_modeles(_: argparse.Namespace) -> int:
    from compte_rendu.diarisation import telecharger_modeles

    for chemin in telecharger_modeles():
        print(f"[OK] {chemin}")
    print("Les poids de Whisper se téléchargent à la première transcription.")
    return 0


def _diariser(args: argparse.Namespace, chemin_audio: Path, transcription, s):
    from compte_rendu.diarisation import diariser

    # Sans --voix, on prend le dossier voix/ à côté de l'audio s'il existe.
    voix = Path(args.voix) if args.voix else chemin_audio.parent / "voix"
    participants = None
    if args.participants:
        participants = [p.strip() for p in args.participants.split(",") if p.strip()]
    return diariser(
        chemin_audio,
        transcription,
        s,
        nb_locuteurs=args.locuteurs,
        dossier_voix=voix if voix.is_dir() else None,
        participants=participants,
    )


def _afficher(t, sortie: Path) -> None:
    print(t.texte_avec_locuteurs())
    resume = f"\n{len(t.segments)} segments, audio {t.duree_audio:.0f} s"
    if t.duree_traitement is not None:
        resume += f", transcription {t.duree_traitement:.0f} s"
    if t.duree_diarisation is not None:
        locuteurs = sorted({seg.locuteur for seg in t.segments if seg.locuteur})
        noms = ", ".join(
            f"{loc} = {t.noms_locuteurs[loc]} ({t.origine_noms[loc]})"
            if loc in t.noms_locuteurs
            else f"{loc} = ?"
            for loc in locuteurs
        )
        resume += f", diarisation {t.duree_diarisation:.0f} s\n{noms}"
    print(f"{resume}\n-> {sortie}", file=sys.stderr)


def cmd_transcrire(args: argparse.Namespace) -> int:
    from compte_rendu.transcription import liberer_modeles, transcrire

    s = get_settings()
    if args.modele:
        s = s.model_copy(update={"whisper_model": args.modele})

    audio = Path(args.audio)
    t = transcrire(audio, s)
    if args.diariser:
        liberer_modeles()  # Whisper et la diarisation ne tiennent pas ensemble en RAM.
        t = _diariser(args, audio, t, s)

    sortie = Path(args.sortie) if args.sortie else (
        s.sorties_dir / f"{audio.stem}.{s.whisper_model}.transcription.json"
    )
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(t.model_dump_json(indent=2), encoding="utf-8")
    _afficher(t, sortie)
    return 0


def cmd_extraire(args: argparse.Namespace) -> int:
    from compte_rendu.transcription.audio import extraire, lire_horodatage

    debut = lire_horodatage(args.debut) if args.debut else 0.0
    fin = lire_horodatage(args.fin) if args.fin else None
    duree = extraire(args.source, args.sortie, debut, fin)
    print(f"Extrait de {duree / 60:.1f} min écrit dans {args.sortie}")
    if not 180 <= duree <= 480:
        print("Attention : l'énoncé demande des réunions de 3 à 8 min.", file=sys.stderr)
    return 0


def cmd_diariser(args: argparse.Namespace) -> int:
    from compte_rendu.schemas import Transcription

    entree = Path(args.transcription)
    t = Transcription.model_validate_json(entree.read_text(encoding="utf-8"))
    t = _diariser(args, Path(args.audio), t, get_settings())
    sortie = Path(args.sortie) if args.sortie else entree
    sortie.write_text(t.model_dump_json(indent=2), encoding="utf-8")
    _afficher(t, sortie)
    return 0


def cmd_wer(args: argparse.Namespace) -> int:
    from compte_rendu.evaluation import detail_wer
    from compte_rendu.schemas import Transcription

    reference = Path(args.reference).read_text(encoding="utf-8")
    chemin_hyp = Path(args.hypothese)
    contenu = chemin_hyp.read_text(encoding="utf-8")
    if chemin_hyp.suffix == ".json":
        hypothese = Transcription.model_validate_json(contenu).texte
    else:
        hypothese = contenu
    for cle, valeur in detail_wer(reference, hypothese).items():
        print(f"{cle:>15} : {valeur:.4f}" if isinstance(valeur, float) else f"{cle:>15} : {valeur}")
    return 0


def cmd_reperer(args: argparse.Namespace) -> int:
    from collections import Counter

    from compte_rendu.extraction import charger_lexique, formater_indices, reperer
    from compte_rendu.schemas import Transcription

    chemin = Path(args.transcription)
    contenu = chemin.read_text(encoding="utf-8")
    source = Transcription.model_validate_json(contenu) if chemin.suffix == ".json" else contenu
    indices = reperer(source)
    print(formater_indices(indices) or "Aucune phrase repérée.", flush=True)

    lexique = charger_lexique()
    compte = Counter(cle for indice in indices for cle in indice.reperes)
    print("\nPhrases par étiquette :", file=sys.stderr)
    for cle, categorie in lexique.items():
        print(f"{categorie.nom:>26} : {compte.get(cle, 0)}", file=sys.stderr)
    return 0


def main(argv: list[str] | None = None) -> int:
    for flux in (sys.stdout, sys.stderr):
        flux.reconfigure(errors="replace")

    parser = argparse.ArgumentParser(prog="compte-rendu", description=__doc__)
    sous = parser.add_subparsers(dest="commande", required=True)

    p = sous.add_parser("verifier", help="contrôler l'environnement local")
    p.set_defaults(func=cmd_verifier)
    p = sous.add_parser("init-db", help="créer la base SQLite")
    p.set_defaults(func=cmd_init_db)
    p = sous.add_parser("modeles", help="télécharger les modèles de diarisation")
    p.set_defaults(func=cmd_modeles)

    def options_diarisation(p: argparse.ArgumentParser) -> None:
        p.add_argument("--locuteurs", type=int, help="nombre de locuteurs, s'il est connu")
        p.add_argument("--voix", help="dossier d'échantillons <Prénom>.wav (défaut : voix/ à côté)")
        p.add_argument("--participants", help="prénoms séparés par des virgules")

    p = sous.add_parser("transcrire", help="transcrire un fichier audio")
    p.add_argument("audio")
    p.add_argument("--modele", help="surcharge CR_WHISPER_MODEL (tiny, base, small, medium...)")
    p.add_argument("--sortie", help="fichier JSON de sortie (défaut : data/sorties/)")
    p.add_argument("--diariser", action="store_true", help="identifier aussi qui parle")
    options_diarisation(p)
    p.set_defaults(func=cmd_transcrire)

    p = sous.add_parser("diariser", help="ajouter les locuteurs à une transcription existante")
    p.add_argument("audio")
    p.add_argument("transcription", help="fichier .transcription.json (mis à jour sur place)")
    p.add_argument("--sortie", help="écrire ailleurs que dans le fichier d'entrée")
    options_diarisation(p)
    p.set_defaults(func=cmd_diariser)

    p = sous.add_parser("extraire", help="découper un extrait en WAV mono 16 kHz")
    p.add_argument("source", help="enregistrement complet (mp3, m4a, mp4, webm, wav...)")
    p.add_argument("sortie", help="fichier .wav à écrire, par exemple data/reelles/x/audio.wav")
    p.add_argument("--debut", help="début de l'extrait : 12:34 ou 1:02:34")
    p.add_argument("--fin", help="fin de l'extrait")
    p.set_defaults(func=cmd_extraire)

    p = sous.add_parser("wer", help="calculer le WER d'une transcription")
    p.add_argument("reference", help="transcription de référence (.txt)")
    p.add_argument("hypothese", help="transcription produite (.txt ou .transcription.json)")
    p.set_defaults(func=cmd_wer)

    p = sous.add_parser("reperer", help="étiqueter les phrases d'une transcription avec le lexique")
    p.add_argument("transcription", help="transcription (.txt ou .transcription.json)")
    p.set_defaults(func=cmd_reperer)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
