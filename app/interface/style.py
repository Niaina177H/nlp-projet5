"""Feuille de style de l'interface (couleurs et polices du thème : .streamlit/config.toml)."""

from __future__ import annotations

import streamlit as st

CSS = """
<style>
:root {
  --cr-encre: #1B2330;
  --cr-gris: #5A6575;
  --cr-gris-clair: #8B95A3;
  --cr-filet: #D9DEE6;
  --cr-fond2: #F3F5F8;
  --cr-bleu: #2443A6;
  --cr-jaune: #FFE36E;
  --cr-vert: #BDEFC6;
  --cr-rose: #FFD6E0;
  --cr-rose-texte: #7A1235;
  --cr-serif: "plex-serif", Georgia, serif;
  --cr-sans: "plex-sans", "Segoe UI", sans-serif;
}

/* 4.6rem : la barre de navigation du haut recouvre le début de la page */
.stMainBlockContainer { max-width: 1380px; padding-top: 4.6rem; padding-bottom: 4rem; }

/* Zone d'import : textes de Streamlit en français */
[data-testid="stFileUploaderDropzone"] button p { font-size: 0; }
[data-testid="stFileUploaderDropzone"] button p::after { content: "Choisir un fichier";
  font-size: 0.95rem; }
[data-testid="stFileUploaderDropzoneInstructions"] span { font-size: 0; }
[data-testid="stFileUploaderDropzoneInstructions"] span::after {
  content: "WAV, MP3, M4A, OGG, FLAC ou WEBM · 200 Mo au plus"; font-size: 0.85rem; }
h1 { letter-spacing: -0.01em; }

/* Surtitre et informations de la réunion */
.cr-surtitre { font: 600 0.72rem/1.2 var(--cr-sans); letter-spacing: 0.09em;
  text-transform: uppercase; color: var(--cr-gris); margin: 0 0 0.35rem; }
.cr-infos { color: var(--cr-gris); font-size: 0.95rem; margin: -0.4rem 0 0.2rem; }
.cr-provenance { color: var(--cr-gris-clair); font-size: 0.8rem; margin: 0; }

/* Étapes */
.st-key-etapes { gap: 0.25rem; border-bottom: 1px solid var(--cr-filet);
  margin-bottom: 0.6rem; }
.st-key-etapes button { border-radius: 0; padding: 0.35rem 0.8rem 0.5rem;
  border-bottom: 2px solid transparent; min-height: 0; }
.st-key-etapes button p { font-size: 0.92rem; color: var(--cr-gris); }
.st-key-etapes button:disabled p { color: #B7BEC9; }

/* Titres de section du compte rendu : le surligneur sert de légende */
.cr-section { font: 600 1.08rem/1.3 var(--cr-sans); color: var(--cr-encre);
  margin: 1.6rem 0 0.5rem; padding: 0; display: flex; align-items: baseline; gap: 0.5rem; }
.cr-surligne { padding: 0 0.3rem; margin-left: -0.3rem; border-radius: 2px; }
.cr-surligne-d { background: var(--cr-jaune); }
.cr-surligne-t { background: var(--cr-vert); }
.cr-compte { font: 400 0.85rem var(--cr-sans); color: var(--cr-gris); }
.cr-texte { font-size: 1rem; line-height: 1.55; margin: 0; }
.cr-points { margin: 0; padding-left: 1.1rem; }
.cr-points li { margin: 0.25rem 0; line-height: 1.5; }
.cr-vide { color: var(--cr-gris); font-style: italic; margin: 0; }

/* Décisions et tâches */
.cr-element { display: grid; grid-template-columns: 2.3rem 1fr; gap: 0.2rem;
  padding: 0.75rem 0 0.8rem; border-top: 1px solid var(--cr-filet); }
.cr-code { font: 600 0.78rem/1.6 var(--cr-sans); color: var(--cr-gris);
  font-variant-numeric: tabular-nums; padding-top: 0.12rem; }
.cr-description { font-size: 1.02rem; line-height: 1.45; color: var(--cr-encre); }
.cr-meta { display: flex; flex-wrap: wrap; gap: 0.3rem 1.6rem; margin-top: 0.35rem;
  font-size: 0.93rem; }
.cr-etiquette { color: var(--cr-gris); font-size: 0.78rem; margin-right: 0.45rem; }
.cr-dite { color: var(--cr-gris); font-size: 0.85rem; }
.cr-cite { margin-top: 0.4rem; font-size: 0.93rem; line-height: 1.5; }
.cr-citation { font-family: var(--cr-serif); font-style: italic; color: #3D4757; }
.cr-temps { font: 500 0.78rem var(--cr-sans); font-variant-numeric: tabular-nums;
  color: var(--cr-bleu) !important; text-decoration: none; margin-left: 0.35rem;
  white-space: nowrap; }
.cr-temps:hover { text-decoration: underline; }
.cr-approche { font-size: 0.75rem; color: var(--cr-gris); margin-left: 0.45rem; }
.cr-manque { background: var(--cr-rose); color: var(--cr-rose-texte); padding: 0.02rem 0.35rem;
  border-radius: 3px; font-size: 0.88em; white-space: nowrap; }

/* Bouton crayon à droite des éléments */
[class*="st-key-modifier"] button { min-height: 0; padding: 0.2rem 0.3rem; margin-top: 0.55rem; }
[class*="st-key-modifier"] button p { color: var(--cr-gris); }
[class*="st-key-modifier"] button:hover p { color: var(--cr-bleu); }

/* Transcription : la parole est en serif */
.cr-transcription { font-family: var(--cr-serif); font-size: 0.98rem; line-height: 1.62;
  color: var(--cr-encre); }
.cr-tour { display: grid; grid-template-columns: 6.2rem 1fr; gap: 0.9rem;
  padding: 0.6rem 0.2rem 0.65rem 0; border-top: 1px solid var(--cr-filet); }
.cr-tour:first-child { border-top: none; padding-top: 0.1rem; }
.cr-qui { font: 600 0.84rem/1.4 var(--cr-sans); color: var(--cr-encre);
  overflow-wrap: anywhere; }
.cr-quand { font: 400 0.76rem/1.4 var(--cr-sans); color: var(--cr-gris-clair);
  font-variant-numeric: tabular-nums; }
.cr-m { color: inherit; padding: 0.05rem 0; border-radius: 2px;
  box-decoration-break: clone; -webkit-box-decoration-break: clone; }
.cr-m-d { background: var(--cr-jaune); }
.cr-m-t { background: var(--cr-vert); }
.cr-m-dt { background: linear-gradient(var(--cr-jaune) 50%, var(--cr-vert) 50%); }
.cr-repere { font: 600 0.62rem var(--cr-sans); color: var(--cr-encre); margin-left: 0.15rem;
  letter-spacing: 0.02em; }
.cr-ancre { scroll-margin-top: 1.2rem; }
/* Passage atteint depuis l'horodatage d'une décision ou d'une tâche */
.cr-m:has(.cr-ancre:target) { outline: 2px solid var(--cr-bleu); outline-offset: 1px; }

/* La colonne de la transcription reste visible quand on fait défiler le compte rendu */
[data-testid="stColumn"]:has(.cr-transcription) { position: sticky; top: 3.8rem;
  align-self: flex-start; }

/* Locuteurs */
.cr-locuteur-exemples { font-family: var(--cr-serif); font-style: italic; color: var(--cr-gris);
  font-size: 0.88rem; line-height: 1.45; margin: -0.3rem 0 0.2rem; }

/* Panneau d'état des briques locales */
.cr-etat { list-style: none; padding: 0 !important; margin: 0 !important; font-size: 0.88rem; }
.cr-etat li { margin: 0 !important; display: grid; grid-template-columns: 0.9rem 7.5rem 1fr;
  gap: 0.4rem;
  padding: 0.3rem 0; border-top: 1px solid var(--cr-filet); }
.cr-etat li:first-child { border-top: none; }
.cr-pastille { width: 0.55rem; height: 0.55rem; border-radius: 50%; margin-top: 0.42rem; }
.cr-pastille-ok { background: #2E9150; }
.cr-pastille-attention { background: #D99A00; }
.cr-pastille-erreur { background: #C2334D; }
.cr-etat-brique { color: var(--cr-encre); font-weight: 600; }
.cr-etat-detail { color: var(--cr-gris); }

/* Suivi des tâches */
.cr-suivi-tache { font-size: 0.98rem; line-height: 1.4; }
.cr-suivi-reunion { color: var(--cr-gris); font-size: 0.8rem; margin-top: 0.1rem; }
.cr-retard { color: var(--cr-rose-texte); font-size: 0.82rem; }
.cr-bientot { color: #8A6D00; font-size: 0.82rem; }
.cr-entete-colonne { color: var(--cr-gris); font-size: 0.78rem; font-weight: 600; }
</style>
"""


def appliquer() -> None:
    st.html(CSS)


def etape_courante(n: int) -> None:
    """Souligne l'étape courante dans la barre des étapes."""
    st.html(
        f"<style>.st-key-etape_{n} button {{ border-bottom-color: var(--cr-bleu); }}"
        f".st-key-etape_{n} button p {{ color: var(--cr-encre); font-weight: 600; }}</style>"
    )
