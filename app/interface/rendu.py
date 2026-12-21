"""Fragments HTML de l'interface : transcription surlignée, décisions et tâches.

Conventions, reprises dans le PDF :
- ce qui a été dit (transcription, passages cités) est en serif ; ce que le système a rédigé,
  en sans-serif ;
- surligneur jaune = décision, vert = tâche, rose = ce qui manque (responsable ou échéance
  non précisés, passage introuvable). Le rose n'est pas une erreur : un responsable qui n'a pas
  été désigné pendant la réunion doit rester non précisé.
"""

from __future__ import annotations

from html import escape

from compte_rendu.export import Citation
from compte_rendu.extraction import mots_transcription
from compte_rendu.formats import date_longue, horodatage
from compte_rendu.schemas import Decision, Tache, Transcription


def manque(texte: str) -> str:
    return f'<span class="cr-manque">{escape(texte)}</span>'


def _classe_marque(codes: tuple[str, ...]) -> str:
    genres = {c[0] for c in codes}
    if genres == {"D"}:
        return "cr-m cr-m-d"
    if genres == {"T"}:
        return "cr-m cr-m-t"
    return "cr-m cr-m-dt"


def _segment_html(
    texte: str,
    mots: list[tuple[int, int, int]],
    marques: dict[int, tuple[str, ...]],
    debuts: dict[int, list[str]],
    fins: dict[int, list[str]],
) -> str:
    """Texte d'un segment, avec <mark> autour des mots cités. `mots` : (rang, début, fin)."""
    morceaux: list[str] = []
    ouvert: tuple[str, ...] = ()
    position = 0
    for rang, debut, fin in mots:
        codes = marques.get(rang, ())
        if codes != ouvert and ouvert:
            morceaux.append("</mark>")
        morceaux.append(escape(texte[position:debut]))
        if codes != ouvert and codes:
            titre = ", ".join(codes)
            morceaux.append(f'<mark class="{_classe_marque(codes)}" title="{titre}">')
        ouvert = codes
        for code in debuts.get(rang, []):
            morceaux.append(f'<span class="cr-ancre" id="passage-{code}"></span>')
        morceaux.append(escape(texte[debut:fin]))
        for code in fins.get(rang, []):
            morceaux.append(f'<sup class="cr-repere">{code}</sup>')
        position = fin
    if ouvert:
        morceaux.append("</mark>")
    morceaux.append(escape(texte[position:]))
    return "".join(morceaux)


def transcription_html(t: Transcription, citations: list[Citation] = ()) -> str:
    """La transcription par tours de parole, avec les passages cités surlignés et numérotés."""
    mots = mots_transcription(t)
    marques: dict[int, tuple[str, ...]] = {}
    debuts: dict[int, list[str]] = {}
    fins: dict[int, list[str]] = {}
    for c in citations:
        if c.passage is None:
            continue
        for rang in range(c.passage.premier, c.passage.dernier + 1):
            marques[rang] = (*marques.get(rang, ()), c.repere)
        debuts.setdefault(c.passage.premier, []).append(c.repere)
        fins.setdefault(c.passage.dernier, []).append(c.repere)

    par_segment: dict[int, list[tuple[int, int, int]]] = {}
    for rang, m in enumerate(mots):
        par_segment.setdefault(m.segment, []).append((rang, m.debut, m.fin))

    avec_locuteurs = any(s.locuteur for s in t.segments)
    tours: list[tuple[str | None, float, list[str]]] = []
    precedent: object = object()
    for i, segment in enumerate(t.segments):
        texte = _segment_html(segment.texte, par_segment.get(i, []), marques, debuts, fins)
        if avec_locuteurs and segment.locuteur == precedent:
            tours[-1][2].append(texte)
        else:
            nom = t.nom(segment.locuteur) if avec_locuteurs else None
            tours.append((nom or ("Locuteur inconnu" if avec_locuteurs else None), segment.debut,
                          [texte]))
            precedent = segment.locuteur

    lignes = ['<div class="cr-transcription">']
    for nom, debut, textes in tours:
        qui = f'<div class="cr-qui">{escape(nom)}</div>' if nom else ""
        lignes.append(
            f'<div class="cr-tour"><div class="cr-tour-tete">{qui}'
            f'<div class="cr-quand">{horodatage(debut)}</div></div>'
            f'<div class="cr-tour-texte">{" ".join(textes)}</div></div>'
        )
    lignes.append("</div>")
    return "".join(lignes)


def citation_html(c: Citation) -> str:
    if not c.extrait:
        return f'<div class="cr-cite">{manque("aucun passage cité")}</div>'
    cite = f'<span class="cr-citation">«&nbsp;{escape(c.extrait)}&nbsp;»</span>'
    if c.passage is None:
        return f'<div class="cr-cite">{cite} {manque("introuvable dans la transcription")}</div>'
    lien = f'<a class="cr-temps" href="#passage-{c.repere}">{horodatage(c.passage.debut)}</a>'
    approche = "" if c.passage.exact else '<span class="cr-approche">passage approché</span>'
    return f'<div class="cr-cite">{cite} {lien}{approche}</div>'


def _element(code: str, description: str, details: str) -> str:
    return (
        f'<div class="cr-element"><div class="cr-code">{code}</div>'
        f'<div class="cr-corps"><div class="cr-description">{escape(description)}</div>'
        f"{details}</div></div>"
    )


def decision_html(code: str, d: Decision, c: Citation) -> str:
    return _element(code, d.description or "(sans description)", citation_html(c))


def tache_html(code: str, t: Tache, c: Citation) -> str:
    responsable = escape(t.responsable) if t.responsable else manque("non précisé")
    if t.echeance:
        echeance = escape(date_longue(t.echeance))
    else:
        echeance = manque("non précisée")
    if t.echeance_texte:
        echeance += f' <span class="cr-dite">«&nbsp;{escape(t.echeance_texte)}&nbsp;»</span>'
    meta = (
        '<div class="cr-meta">'
        f'<div><span class="cr-etiquette">Responsable</span>{responsable}</div>'
        f'<div><span class="cr-etiquette">Échéance</span>{echeance}</div>'
        "</div>"
    )
    return _element(code, t.description or "(sans description)", meta + citation_html(c))


def titre_section(texte: str, genre: str | None = None, compte: int | None = None) -> str:
    classe = f"cr-surligne cr-surligne-{genre}" if genre else ""
    nombre = f'<span class="cr-compte">{compte}</span>' if compte is not None else ""
    return f'<h3 class="cr-section"><span class="{classe}">{escape(texte)}</span>{nombre}</h3>'


def liste_html(points: list[str]) -> str:
    if not points:
        return '<p class="cr-vide">Aucun point.</p>'
    return '<ul class="cr-points">' + "".join(f"<li>{escape(p)}</li>" for p in points) + "</ul>"
