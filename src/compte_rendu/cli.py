"""Ligne de commande : `compte-rendu <commande>` (ou `python -m compte_rendu <commande>`)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from compte_rendu.config import get_settings


def cmd_verifier(_: argparse.Namespace) -> int:
    """Contrôle que chaque brique locale est en place."""
    from compte_rendu.diagnostic import controles

    s = get_settings()
    resultats = controles(s)
    for c in resultats:
        print(f"[{'OK' if c.etat == 'ok' else '!!'}] {c.brique} : {c.detail}")
    print(f"     Whisper : {s.whisper_cpu_threads} threads, poids dans {s.whisper_model_dir}")
    print(f"     LLM : {s.ollama_num_thread} threads, contexte {s.ollama_num_ctx} tokens, "
          f"gardé en RAM {s.ollama_keep_alive}")
    print(f"     Base : {s.db_path}")
    return 0 if all(c.etat == "ok" for c in resultats) else 1


def cmd_init_db(_: argparse.Namespace) -> int:
    from compte_rendu.stockage import initialiser

    print(f"Base initialisée : {initialiser()}")
    return 0


def cmd_api(_: argparse.Namespace) -> int:
    from compte_rendu.automatisation.api import lancer

    lancer()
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


def _enregistrer_comptes_rendus(resultat, s) -> None:
    """Range dans data/sorties/<id>/ le compte rendu que l'application aurait produit (LLM avec
    indices, puis complétion), pour l'ouvrir dans l'interface. Un compte rendu déjà présent
    (relu, peut-être modifié) n'est pas remplacé."""
    from compte_rendu.stockage import fichiers

    for r in resultat.resultats.get("llm+completion", []):
        reunion = r.cas.reunion
        if reunion is None or reunion.compte_rendu is not None or r.erreur:
            continue
        fichiers.enregistrer(reunion.model_copy(update={
            "compte_rendu": r.sortie, "origine_compte_rendu": "modele",
            "modele_llm": resultat.modele, "duree_synthese": r.duree_s,
        }), s)
        print(f"{reunion.identifiant} : compte rendu enregistré pour l'interface")


def cmd_evaluer(args: argparse.Namespace) -> int:
    import json
    from datetime import date

    from compte_rendu.evaluation import campagne as cp

    s = get_settings()
    if args.modele:
        s = s.model_copy(update={"ollama_model": args.modele})
    cas = {"fictif": cp.cas_fictifs, "fictif-audio": cp.cas_fictifs_audio,
           "reelles": lambda: cp.cas_reels(s)}[args.corpus]()
    if args.reunions:
        voulues = {x.strip() for x in args.reunions.split(",")}
        cas = [c for c in cas if c.identifiant in voulues]
    manuelle = args.corpus == "reelles" and args.transcription == "manuelle"
    if manuelle:
        cas = cp.sur_transcription_manuelle(cas)
    # Ce processus ne charge jamais Whisper : le LLM est seul en RAM pendant --generer.
    reelles = args.corpus == "reelles"
    if args.corpus == "fictif-audio":  # déjà rédigés dans l'interface : rien à générer ici
        resultat = cp.lancer_application(cas, args.corpus, s,
                                         cp.charger_relecture(cp.FICHIER_RELECTURE_AUDIO))
    else:
        resultat = cp.lancer(cas, args.corpus, s, generer=args.generer,
                             journal=lambda m: print(m, flush=True), sans_indices=not manuelle,
                             relecture=cp.charger_relecture() if reelles else None)
    if args.corpus != "fictif":  # éléments produits à relire (les jugements faits sont gardés)
        relecture = cp.fichier_relecture(args.corpus)
        relecture.parent.mkdir(parents=True, exist_ok=True)
        relecture.write_text(json.dumps(cp.paquet_relecture(resultat, relecture),
                                        ensure_ascii=False, indent=2), encoding="utf-8")
    sortie = Path(args.sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    nom = f"extraction-{args.corpus}" + ("-manuelle" if manuelle else "")
    (sortie / f"{nom}.md").write_text(cp.rapport_markdown(resultat), encoding="utf-8")
    (sortie / f"{nom}.json").write_text(
        json.dumps(cp.resume_json(resultat), ensure_ascii=False, indent=2), encoding="utf-8")
    if args.corpus != "fictif" and not manuelle:
        mesures = cp.mesures_transcription(cas)
        (sortie / f"transcription-{args.corpus}.md").write_text(
            cp.rapport_transcription(mesures, args.corpus), encoding="utf-8")
        (sortie / f"transcription-{args.corpus}.json").write_text(
            json.dumps({"genere_le": date.today().isoformat(), "reunions": mesures},
                       ensure_ascii=False, indent=2), encoding="utf-8")
    if reelles and not manuelle:
        _enregistrer_comptes_rendus(resultat, s)
    for systeme in cp.SYSTEMES:
        if systeme in resultat.resultats:
            t = resultat.total(systeme).taches
            f1 = "-" if t.f1 is None else f"{t.f1:.2f}"
            print(f"{cp.SYSTEMES[systeme]:>40} : F1 tâches {f1}")
    print(f"Rapport : {sortie / (nom + '.md')}")
    return 0


def cmd_traiter(args: argparse.Namespace) -> int:
    from datetime import date

    from compte_rendu.traitement import traiter

    s = get_settings()
    if args.modele:
        s = s.model_copy(update={"whisper_model": args.modele})
    participants = [p.strip() for p in (args.participants or "").split(",") if p.strip()]
    r = traiter(
        Path(args.audio), args.titre, date.fromisoformat(args.date) if args.date else None,
        participants, nb_locuteurs=args.locuteurs, diariser=not args.sans_locuteurs,
        identifiant=args.identifiant, rediger=not args.sans_llm, settings=s,
        journal=lambda m: print(m, flush=True),
    )
    print(f"Réunion enregistrée : {s.sorties_dir / r.identifiant}. À relire et valider dans "
          "l'interface.")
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
    p = sous.add_parser("api", help="lancer l'API locale utilisée par les workflows n8n")
    p.set_defaults(func=cmd_api)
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

    p = sous.add_parser("traiter", help="traiter une réunion de bout en bout (comme l'interface)")
    p.add_argument("audio")
    p.add_argument("--titre", required=True)
    p.add_argument("--date", help="date de la réunion AAAA-MM-JJ (pour les échéances relatives)")
    p.add_argument("--participants", help="prénoms séparés par des virgules")
    p.add_argument("--locuteurs", type=int, help="nombre de locuteurs, s'il est connu")
    p.add_argument("--sans-locuteurs", action="store_true", help="ne pas identifier qui parle")
    p.add_argument("--sans-llm", action="store_true", help="s'arrêter après la transcription")
    p.add_argument("--identifiant", help="nom du dossier dans data/sorties/ (défaut : date-titre)")
    p.add_argument("--modele", help="surcharge CR_WHISPER_MODEL")
    p.set_defaults(func=cmd_traiter)

    p = sous.add_parser("evaluer", help="évaluer l'extraction (baseline, LLM, complétion)")
    p.add_argument("--corpus", default="fictif", choices=["fictif", "fictif-audio", "reelles"],
                   help="fictif : data/reunions (dialogues) ; fictif-audio : les mêmes, lues "
                        "par des voix de synthèse et traitées dans l'interface ; reelles : "
                        "data/reelles, déjà traitées avec « compte-rendu traiter »")
    p.add_argument("--reunions", help="identifiants séparés par des virgules (défaut : toutes)")
    p.add_argument("--generer", action="store_true",
                   help="appeler le LLM pour les sorties manquantes (sinon : sorties gardées)")
    p.add_argument("--modele", help="surcharge CR_OLLAMA_MODEL")
    p.add_argument("--transcription", default="whisper", choices=["whisper", "manuelle"],
                   help="réunions réelles : le système lit la transcription de Whisper (défaut) "
                        "ou la transcription manuelle, pour isoler les erreurs de transcription "
                        "(LLM avec indices seulement)")
    p.add_argument("--sortie", default="docs/rapport/evaluation",
                   help="dossier des tableaux (Markdown et JSON)")
    p.set_defaults(func=cmd_evaluer)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
