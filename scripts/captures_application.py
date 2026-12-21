"""Captures des réunions fictives enregistrées (voix de synthèse) et traitées dans l'application.

    python scripts/captures_application.py [--sortie docs/rapport/captures]

Complète scripts/captures.py, qui montre les écrans sur un dialogue sans audio. Ici, chaque
réunion est montrée telle que l'application l'a produite, avant toute correction à la main :
docs/notes/sorties-llm/application/<reunion>.json est la copie de reunion.json gardée juste après
la rédaction. Les réunions sont copiées dans un dossier temporaire : data/sorties/ et la base ne
sont pas modifiés.

- audio-prenoms.png : prénoms suggérés, à vérifier (si --avant-validation donne une copie de
  reunion.json prise juste après la transcription) ;
- audio-reunion_0N.png : compte rendu rédigé par le LLM, à relire ;
- app-accueil.png, app-transcription.png, app-compte-rendu.png, app-export.png, app-suivi.png (avec
  --validees) : les écrans de la première réunion une fois relue, validée et envoyée à n8n, sur une
  copie de data/sorties/ et de la base.
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
import tempfile
from pathlib import Path

import captures

RACINE = captures.RACINE


def preparer(
    dossier: Path, avant_validation: Path | None, validees: bool
) -> tuple[dict[str, str], list[str], str | None]:
    """Copies des réunions dans `dossier` ; renvoie l'environnement, les brouillons et, avec
    `validees`, l'identifiant de la première réunion validée."""
    from compte_rendu.config import get_settings
    from compte_rendu.evaluation.campagne import DOSSIER_APPLICATION
    from compte_rendu.schemas import Reunion
    from compte_rendu.stockage import fichiers, initialiser

    origine = get_settings()
    env = {"CR_SORTIES_DIR": str(dossier), "CR_DB_PATH": str(dossier / "compte_rendu.sqlite")}
    os.environ.update(env)
    get_settings.cache_clear()

    def copier(chemin: Path, identifiant: str) -> None:
        r = Reunion.model_validate_json(chemin.read_text(encoding="utf-8"))
        audio = fichiers.chemin_audio(r, origine)
        r = r.model_copy(update={"identifiant": identifiant})
        fichiers.enregistrer(r)
        if audio:
            shutil.copy(audio, fichiers.dossier(identifiant) / r.fichier_audio)

    brouillons = sorted(DOSSIER_APPLICATION.glob("reunion_*.json"))
    if validees:
        # Mêmes réunions dans data/sorties/, après relecture : même titre et même date.
        cles = [(r.titre, r.date_reunion) for r in (
            Reunion.model_validate_json(b.read_text(encoding="utf-8")) for b in brouillons)]
        trouvees = {}
        for chemin in Path(origine.sorties_dir).glob("*/reunion.json"):
            r = Reunion.model_validate_json(chemin.read_text(encoding="utf-8"))
            if (r.titre, r.date_reunion) in cles and not r.identifiant.startswith("exemple-"):
                trouvees[(r.titre, r.date_reunion)] = (chemin, r.identifiant)
        for chemin, identifiant in trouvees.values():
            copier(chemin, identifiant)
        shutil.copy(origine.db_path, dossier / "compte_rendu.sqlite")
        return env, [], trouvees[cles[0]][1]

    for chemin in brouillons:
        copier(chemin, chemin.stem)
    if avant_validation:
        copier(avant_validation, "avant-validation")
    initialiser()
    return env, [b.stem for b in brouillons], None


def capturer(adresse: str, sortie: Path, reunions: list[str], avant_validation: bool,
             validee: str | None) -> None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        navigateur = p.chromium.launch(channel="msedge", headless=True)
        page = navigateur.new_page(
            viewport={"width": captures.LARGEUR, "height": captures.HAUTEUR},
            device_scale_factor=2, locale="fr-FR")
        page.on("pageerror", lambda e: captures.ERREURS.append(str(e)))
        if avant_validation:
            page.goto(f"{adresse}/?reunion=avant-validation&etape=2")
            captures.attendre(page, ".cr-transcription")
            captures.capture_entiere(page, sortie / "audio-prenoms.png")
        for reunion in reunions:
            page.goto(f"{adresse}/?reunion={reunion}&etape=3")
            captures.attendre(page, ".cr-transcription")
            captures.capture_entiere(page, sortie / f"audio-{reunion}.png")
        if validee:
            page.goto(adresse)
            captures.attendre(page, ".cr-etat")
            page.screenshot(path=sortie / "app-accueil.png")
            for etape, nom, repere in ((2, "app-transcription.png", ".cr-transcription"),
                                       (3, "app-compte-rendu.png", ".cr-element"),
                                       (4, "app-export.png", "text=Télécharger le PDF")):
                page.goto(f"{adresse}/?reunion={validee}&etape={etape}")
                captures.attendre(page, repere)
                if etape == 2:
                    page.screenshot(path=sortie / nom)
                else:
                    captures.capture_entiere(page, sortie / nom)
            page.goto(f"{adresse}/suivi")
            captures.attendre(page, ".cr-entete-colonne")
            captures.capture_entiere(page, sortie / "app-suivi.png")
        navigateur.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--sortie", default=str(RACINE / "docs" / "rapport" / "captures"))
    parser.add_argument("--avant-validation", type=Path,
                        help="reunion.json pris avant la validation des prénoms")
    parser.add_argument("--validees", action="store_true",
                        help="montrer les réunions relues et validées de data/sorties/")
    args = parser.parse_args()
    sortie = Path(args.sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".captures-",
                                     dir=RACINE / "data" / "sorties") as temporaire:
        env, reunions, validee = preparer(
            Path(temporaire), args.avant_validation, args.validees)
        port = captures._port_libre()
        streamlit = captures.lancer_streamlit(env, port, Path(temporaire) / "streamlit.log")
        try:
            capturer(f"http://localhost:{port}", sortie, reunions, bool(args.avant_validation),
                     validee)
        finally:
            captures.arreter(streamlit)
    for erreur in captures.ERREURS:
        print(f"Erreur dans la page : {erreur}", file=sys.stderr)
    print(f"Captures dans {sortie}")
    return 1 if captures.ERREURS else 0


if __name__ == "__main__":
    raise SystemExit(main())
