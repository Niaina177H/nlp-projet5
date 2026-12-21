"""Rend en PNG les schémas HTML de docs/rapport/schemas/ pour le rapport.

Chaque fichier `<nom>.html` doit contenir un élément `#schema` ; l'image `<nom>.png` est écrite à
côté, en résolution double (pour l'impression). Les polices viennent de app/static/polices : rien
n'est chargé en ligne. Utilise le navigateur Edge déjà installé (extra « captures »).

Usage : python scripts/schemas.py [nom ...]   (sans nom : tous les schémas)
"""

from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

DOSSIER = Path(__file__).resolve().parent.parent / "docs" / "rapport" / "schemas"


def main(noms: list[str]) -> int:
    fichiers = [DOSSIER / f"{n.removesuffix('.html')}.html" for n in noms] or sorted(
        DOSSIER.glob("*.html"))
    with sync_playwright() as p:
        navigateur = p.chromium.launch(channel="msedge", headless=True)
        try:
            for html in fichiers:
                page = navigateur.new_page(viewport={"width": 1700, "height": 1000},
                                           device_scale_factor=2)
                page.goto(html.as_uri())
                page.evaluate("document.fonts.ready")
                page.locator("#schema").screenshot(path=html.with_suffix(".png"))
                page.close()
                print(f"{html.with_suffix('.png').name}")
        finally:
            navigateur.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
