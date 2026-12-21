"""Captures d'écran de l'interface pour le rapport, sur les réunions fictives du corpus.

    python scripts/captures.py [--sortie docs/rapport/captures] [--llm sortie_llm.json]
                               [--modele-llm qwen2.5:3b]

Le script prépare des réunions et une base SQLite fictives dans un dossier temporaire de
data/sorties/ (supprimé à la fin, les vraies réunions ne sont pas touchées), lance Streamlit
sur un port libre, parcourt les écrans avec le navigateur Edge déjà installé (Playwright,
`pip install -e ".[captures]"`, sans télécharger de navigateur) et enregistre :

- 01-accueil.png, 02-transcription.png, 03-compte-rendu.png, 04-passage-cite.png,
  05-modifier-tache.png, 06-export.png, 08-suivi.png, 09-corriger-transcription.png ;
- 07-compte-rendu-llm.png si --llm est donné : un compte rendu produit par le LLM local (JSON
  `CompteRendu`) sur le dialogue de la réunion, pour montrer les contrôles sur une vraie sortie ;
- le PDF exporté de la réunion d'exemple.

Tout reste local : Streamlit écoute sur localhost et le navigateur n'ouvre que cette adresse.
"""

from __future__ import annotations

import argparse
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]


def _port_libre() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def preparer(
    dossier: Path, reunion: str, sortie_llm: Path | None, modele_llm: str
) -> dict[str, str]:
    """Réunions et base fictives dans `dossier` ; renvoie les variables d'environnement."""
    env = {"CR_SORTIES_DIR": str(dossier), "CR_DB_PATH": str(dossier / "compte_rendu.sqlite")}
    os.environ.update(env)

    from compte_rendu.config import get_settings
    from compte_rendu.exemple import charger_exemple, reunions_corpus
    from compte_rendu.schemas import CompteRendu
    from compte_rendu.stockage import (
        changer_statut,
        connecter,
        fichiers,
        initialiser,
        inserer_reunion,
    )

    get_settings.cache_clear()
    exemple = charger_exemple(reunion)
    fichiers.enregistrer(exemple)
    if sortie_llm:
        cr = CompteRendu.model_validate_json(sortie_llm.read_text(encoding="utf-8"))
        fichiers.enregistrer(exemple.model_copy(update={
            "identifiant": f"essai-llm-{reunion}", "compte_rendu": cr,
            "origine_compte_rendu": "modele", "modele_llm": modele_llm,
        }))

    initialiser()
    conn = connecter()
    try:
        for identifiant in reunions_corpus():
            r = charger_exemple(identifiant)
            inserer_reunion(conn, r.titre, r.date_reunion.isoformat(), None, r.compte_rendu.taches)
        # Quelques statuts différents, pour montrer la page de suivi en cours d'usage.
        changer_statut(conn, 1, "terminee")
        changer_statut(conn, 2, "en_cours")
    finally:
        conn.close()
    return env


def lancer_streamlit(env: dict[str, str], port: int, journal: Path) -> subprocess.Popen:
    commande = [
        sys.executable, "-m", "streamlit", "run", "app/streamlit_app.py",
        "--server.port", str(port), "--server.headless", "true",
    ]
    # Le processus fils garde sa copie du fichier journal ; on ferme la nôtre tout de suite, sinon
    # Windows refuse ensuite de supprimer le dossier temporaire.
    with journal.open("w", encoding="utf-8") as flux:
        processus = subprocess.Popen(
            commande, cwd=RACINE, env={**os.environ, **env, "PYTHONUTF8": "1"},
            stdout=subprocess.DEVNULL, stderr=flux,
        )
    for _ in range(60):
        try:
            urllib.request.urlopen(f"http://localhost:{port}/_stcore/health", timeout=1)
            return processus
        except OSError:
            time.sleep(1)
    processus.kill()
    raise RuntimeError(journal.read_text(encoding="utf-8", errors="replace"))


def arreter(processus: subprocess.Popen) -> None:
    """Arrête Streamlit et attend qu'il ait lâché ses fichiers.

    Sous Windows, le python.exe d'un venv n'est qu'un lanceur qui démarre le vrai interpréteur
    dans un processus fils : terminate() n'arrêterait que le lanceur. On arrête donc l'arbre.
    """
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(processus.pid), "/T", "/F"],
                       capture_output=True, check=False)
    else:
        processus.terminate()
    processus.wait(timeout=20)


ERREURS: list[str] = []
LARGEUR, HAUTEUR = 1440, 920


def attendre(page, selecteur: str) -> None:
    """Attend l'élément propre à l'écran, puis la fin du script Streamlit."""
    page.locator(selecteur).first.wait_for(timeout=60_000)
    page.wait_for_function(
        "() => document.querySelector('[data-testid=\"stApp\"]')"
        "?.getAttribute('data-test-script-state') === 'notRunning'",
        timeout=120_000,
    )
    page.wait_for_timeout(900)  # polices et mise en page
    for exception in page.locator("[data-testid='stException']").all_inner_texts():
        ERREURS.append(f"{page.url} : {exception[:800]}")


def capture_entiere(page, chemin: Path) -> None:
    """Toute la page : c'est la zone principale de Streamlit qui défile, pas le document."""
    hauteur = page.evaluate(
        "() => document.querySelector('[data-testid=\"stMain\"]').scrollHeight"
    )
    page.set_viewport_size({"width": LARGEUR, "height": max(hauteur, HAUTEUR)})
    page.wait_for_timeout(700)
    page.screenshot(path=chemin)
    page.set_viewport_size({"width": LARGEUR, "height": HAUTEUR})
    page.wait_for_timeout(300)


def capturer(adresse: str, sortie: Path, reunion: str, avec_llm: bool, erreurs: list[str]):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        navigateur = p.chromium.launch(channel="msedge", headless=True)
        page = navigateur.new_page(viewport={"width": LARGEUR, "height": HAUTEUR},
                                   device_scale_factor=2, locale="fr-FR")
        page.on("pageerror", lambda e: erreurs.append(str(e)))
        page.on("console", lambda m: m.type == "error" and "Failed to load resource" not in m.text
                and erreurs.append(m.text))
        # Streamlit sonde /suivi/_stcore/... avant de trouver sa racine : 404 sans conséquence.
        page.on("response", lambda r: r.status >= 400 and "/_stcore/" not in r.url
                and erreurs.append(f"HTTP {r.status} {r.url}"))

        page.goto(adresse)
        attendre(page, ".cr-etat")
        page.screenshot(path=sortie / "01-accueil.png")

        page.goto(f"{adresse}/?reunion=exemple-{reunion}&etape=2")
        attendre(page, ".cr-transcription")
        page.screenshot(path=sortie / "02-transcription.png")

        page.get_by_text("Corriger le texte").click()
        attendre(page, "[data-testid='stDataFrame']")
        page.screenshot(path=sortie / "09-corriger-transcription.png")

        page.goto(f"{adresse}/?reunion=exemple-{reunion}&etape=3")
        attendre(page, ".cr-element")
        capture_entiere(page, sortie / "03-compte-rendu.png")

        # Clic sur l'horodatage de la dernière tâche : la transcription montre le passage cité.
        page.locator("a.cr-temps[href^='#passage-T']").last.click()
        page.wait_for_timeout(800)
        page.screenshot(path=sortie / "04-passage-cite.png")

        page.locator("[class*='st-key-modifier_T']").last.locator("button").first.click()
        attendre(page, "[role='dialog'] textarea")
        page.screenshot(path=sortie / "05-modifier-tache.png")
        page.keyboard.press("Escape")
        page.wait_for_timeout(500)

        page.get_by_role("button", name="Valider le compte rendu").click()
        attendre(page, "text=Télécharger le PDF")
        capture_entiere(page, sortie / "06-export.png")

        if avec_llm:
            page.goto(f"{adresse}/?reunion=essai-llm-{reunion}&etape=3")
            attendre(page, ".cr-element")
            capture_entiere(page, sortie / "07-compte-rendu-llm.png")

        page.goto(f"{adresse}/suivi")
        attendre(page, ".cr-entete-colonne")
        capture_entiere(page, sortie / "08-suivi.png")
        navigateur.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--sortie", default=str(RACINE / "docs" / "rapport" / "captures"))
    parser.add_argument("--reunion", default="reunion_01", help="réunion du corpus à montrer")
    parser.add_argument("--llm", type=Path, help="compte rendu JSON produit par le LLM")
    parser.add_argument("--modele-llm", default="qwen2.5:3b", help="modèle qui a produit --llm")
    args = parser.parse_args()
    sortie = Path(args.sortie)
    sortie.mkdir(parents=True, exist_ok=True)

    # Dossier temporaire dans data/sorties/ (non versionné) : les chemins affichés par
    # l'interface restent relatifs au projet. Les vraies réunions ne sont pas touchées.
    racine_temporaire = RACINE / "data" / "sorties"
    racine_temporaire.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".captures-", dir=racine_temporaire) as temporaire:
        env = preparer(Path(temporaire), args.reunion, args.llm, args.modele_llm)
        from compte_rendu.export import vers_pdf
        from compte_rendu.stockage import fichiers

        exemple = fichiers.lire(f"exemple-{args.reunion}")
        (sortie / f"exemple-{args.reunion}.pdf").write_bytes(vers_pdf(exemple))

        port = _port_libre()
        journal = Path(temporaire) / "streamlit.log"
        streamlit = lancer_streamlit(env, port, journal)
        erreurs = ERREURS
        try:
            capturer(f"http://localhost:{port}", sortie, args.reunion, bool(args.llm), erreurs)
        finally:
            arreter(streamlit)
            log = journal.read_text(encoding="utf-8", errors="replace")
            # ConnectionResetError : bruit de Windows quand le navigateur ferme sa connexion.
            if "Traceback" in log.replace("ConnectionResetError", "") and (
                log.count("Traceback") > log.count("ConnectionResetError")
            ):
                erreurs.append(log[-3000:])
    for erreur in erreurs:
        print(f"Erreur dans la page : {erreur}", file=sys.stderr)
    print(f"Captures dans {sortie}")
    return 1 if erreurs else 0


if __name__ == "__main__":
    raise SystemExit(main())
