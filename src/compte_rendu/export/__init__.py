"""Étape 5 : export du compte rendu validé en Markdown et en PDF.

Mêmes conventions que l'interface : ce qui a été dit (les passages cités) est en IBM Plex Serif
italique, ce que le système a rédigé en IBM Plex Sans ; un responsable ou une échéance absents
sont écrits « non précisé », jamais devinés. Les polices (licence OFL) sont dans app/static/polices.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass

from fpdf import FPDF, FontFace

from compte_rendu.config import RACINE
from compte_rendu.extraction import Passage, mots_transcription, trouver_passage
from compte_rendu.formats import date_courte, date_longue, horodatage
from compte_rendu.schemas import CompteRendu, Reunion, Tache

POLICES = RACINE / "app" / "static" / "polices"
NON_PRECISE = "non précisé"
NON_PRECISEE = "non précisée"


def provenance(reunion: Reunion) -> str:
    """D'où viennent la transcription et le compte rendu, en une phrase."""
    t = reunion.transcription
    if reunion.exemple:
        source = "Exemple du corpus fictif : dialogue du scénario (horodatage estimé)"
    else:
        source = f"Transcription faster-whisper « {t.modele} »" if t else "Sans transcription"
    if reunion.origine_compte_rendu == "annotation":
        redaction = "compte rendu écrit à la main (vérité terrain)"
    elif reunion.origine_compte_rendu == "modele":
        redaction = f"compte rendu rédigé par {reunion.modele_llm or 'le LLM local'}"
    else:
        redaction = "compte rendu pas encore rédigé"
    statut = "relu et validé" if reunion.valide else "non validé"
    return f"{source}, {redaction}, sur cet ordinateur ; {statut}."


@dataclass(frozen=True)
class Citation:
    repere: str  # « D1 », « T3 »
    extrait: str | None
    passage: Passage | None


def citations(reunion: Reunion) -> Iterator[Citation]:
    """Chaque décision et chaque tâche, avec le passage de la transcription qu'elle cite."""
    cr, t = reunion.compte_rendu, reunion.transcription
    mots = mots_transcription(t) if t else []
    elements = [("D", d) for d in cr.decisions] + [("T", x) for x in cr.taches]
    rangs = {"D": 0, "T": 0}
    for lettre, element in elements:
        rangs[lettre] += 1
        passage = trouver_passage(element.extrait_source, t, mots) if t else None
        yield Citation(f"{lettre}{rangs[lettre]}", element.extrait_source, passage)


def texte_echeance(tache: Tache, avec_annee: bool = True) -> str:
    if tache.echeance:
        jour = date_courte(tache.echeance)
        return f"{jour} {tache.echeance.year}" if avec_annee else jour
    return NON_PRECISEE


def _mention_passage(citation: Citation) -> str:
    if not citation.extrait:
        return "pas d'extrait cité"
    if citation.passage is None:
        return "passage introuvable dans la transcription"
    return horodatage(citation.passage.debut)


# --- Markdown ------------------------------------------------------------------------------


def _cellule(texte: str) -> str:
    return texte.replace("|", "\\|").replace("\n", " ")


def vers_markdown(reunion: Reunion) -> str:
    cr = reunion.compte_rendu
    if cr is None:
        raise ValueError("Pas de compte rendu à exporter")
    cites = {c.repere: c for c in citations(reunion)}
    lignes = [f"# {reunion.titre}", ""]
    if reunion.date_reunion:
        lignes.append(f"**Date** : {date_longue(reunion.date_reunion)}  ")
    if reunion.participants:
        lignes.append(f"**Participants** : {', '.join(reunion.participants)}  ")
    lignes += [f"*{provenance(reunion)}*", "", "## Contexte", "", cr.contexte or "—", ""]

    lignes += ["## Points discutés", ""]
    lignes += [f"- {p}" for p in cr.points_discutes] or ["Aucun."]

    lignes += ["", "## Décisions", ""]
    for i, d in enumerate(cr.decisions, start=1):
        c = cites[f"D{i}"]
        lignes.append(f"**D{i}.** {d.description}")
        if d.extrait_source:
            lignes += ["", f"> « {d.extrait_source} » ({_mention_passage(c)})"]
        lignes.append("")
    if not cr.decisions:
        lignes += ["Aucune.", ""]

    lignes += ["## Tâches", ""]
    if cr.taches:
        lignes += ["| N° | Tâche | Responsable | Échéance |", "|---|---|---|---|"]
        for i, t in enumerate(cr.taches, start=1):
            echeance = texte_echeance(t)
            if t.echeance_texte:
                echeance += f" (« {t.echeance_texte} »)"
            responsable = t.responsable or f"*{NON_PRECISE}*"
            if not t.echeance:
                echeance = echeance.replace(NON_PRECISEE, f"*{NON_PRECISEE}*")
            lignes.append(
                f"| T{i} | {_cellule(t.description)} | {_cellule(responsable)} "
                f"| {_cellule(echeance)} |"
            )
        lignes += ["", "### Passages cités", ""]
        for i, t in enumerate(cr.taches, start=1):
            c = cites[f"T{i}"]
            if t.extrait_source:
                lignes.append(f"- **T{i}** ({_mention_passage(c)}) : « {t.extrait_source} »")
            else:
                lignes.append(f"- **T{i}** : pas d'extrait cité")
    else:
        lignes.append("Aucune.")
    # Espaces insécables : « 80 % » ou « (« d'ici mercredi » » ne se coupent pas en fin de ligne.
    return _insecables("\n".join(lignes).rstrip()) + "\n"


# --- PDF -----------------------------------------------------------------------------------

ENCRE = (27, 35, 48)
GRIS = (90, 101, 117)
FILET = (217, 222, 230)
JAUNE = (255, 227, 110)  # surligneur des décisions
VERT = (189, 239, 198)  # surligneur des tâches
ROSE = (255, 214, 224)  # ce qui manque : responsable, échéance, passage
ROSE_TEXTE = (122, 18, 53)
_AVANT_SIGNE = re.compile(r" ([%:;!?»])")


def _insecables(texte: str) -> str:
    return _AVANT_SIGNE.sub(" \\1", texte).replace("« ", "« ")


class _Document(FPDF):
    def __init__(self, reunion: Reunion):
        super().__init__(format="A4")
        self.reunion = reunion
        self.add_font("plex", "", POLICES / "IBMPlexSans-Regular.ttf")
        self.add_font("plex", "B", POLICES / "IBMPlexSans-SemiBold.ttf")
        self.add_font("plexserif", "", POLICES / "IBMPlexSerif-Regular.ttf")
        self.add_font("plexserif", "I", POLICES / "IBMPlexSerif-Italic.ttf")
        self.set_margins(20, 18, 20)
        self.set_auto_page_break(True, margin=20)
        self.set_title(reunion.titre)
        self.set_creator("compte-rendu (local)")
        self.set_text_color(*ENCRE)

    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("plex", "", 8)
        self.set_text_color(*GRIS)
        jour = f" · {date_longue(self.reunion.date_reunion)}" if self.reunion.date_reunion else ""
        self.cell(0, 5, f"{self.reunion.titre}{jour}", new_x="LMARGIN", new_y="NEXT")
        self.ln(4)
        self.set_text_color(*ENCRE)

    def footer(self):
        self.set_y(-13)
        self.set_font("plex", "", 8)
        self.set_text_color(*GRIS)
        self.cell(0, 5, "Compte rendu produit sur cet ordinateur", align="L")
        self.set_x(self.l_margin)
        self.cell(0, 5, f"{self.page_no()} / {{nb}}", align="R")
        self.set_text_color(*ENCRE)

    def multi_cell(self, w, h=None, text="", *args, align="L", **kwargs):
        # Aligné à gauche (le justifié espace trop les mots des lignes courtes) et espaces
        # insécables de la typographie française : « 80 % » ne se coupe pas avant le « % ».
        return super().multi_cell(w, h, _insecables(text), *args, align=align, **kwargs)

    @property
    def largeur(self) -> float:
        return self.w - self.l_margin - self.r_margin

    def titre_section(self, texte: str, surligneur: tuple[int, int, int] | None = None):
        if self.get_y() > self.h - 45:
            self.add_page()
        self.ln(5)
        self.set_font("plex", "B", 12)
        if surligneur:
            largeur = self.get_string_width(texte) + 3
            self.set_fill_color(*surligneur)
            self.rect(self.l_margin - 1, self.get_y() + 1.2, largeur, 5.6, style="F")
            self.set_fill_color(255, 255, 255)
        self.cell(0, 8, texte, new_x="LMARGIN", new_y="NEXT")
        self.ln(1)

    def paragraphe(self, texte: str):
        self.set_font("plex", "", 10.5)
        self.multi_cell(0, 5.4, texte, new_x="LMARGIN", new_y="NEXT")

    def puce(self, texte: str):
        self.set_font("plex", "", 10.5)
        self.cell(5, 5.4, "–")
        self.multi_cell(self.largeur - 5, 5.4, texte, new_x="LMARGIN", new_y="NEXT")
        self.ln(0.8)

    def citation(self, extrait: str | None, mention: str, retrait: float):
        self.set_x(self.l_margin + retrait)
        if extrait:
            self.set_font("plexserif", "I", 10)
            self.set_text_color(*GRIS)
            self.multi_cell(
                self.largeur - retrait, 5, f"« {extrait} »", new_x="LMARGIN", new_y="NEXT"
            )
        self.set_x(self.l_margin + retrait)
        self.set_font("plex", "", 8.5)
        introuvable = not extrait or "introuvable" in mention
        self.set_text_color(*(ROSE_TEXTE if introuvable else GRIS))
        if introuvable:
            self.set_fill_color(*ROSE)
            self.cell(self.get_string_width(mention) + 2, 4.6, mention, fill=True)
            self.set_fill_color(255, 255, 255)
            self.ln(4.6)
        else:
            self.cell(0, 4.6, mention, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(*ENCRE)


def vers_pdf(reunion: Reunion) -> bytes:
    cr: CompteRendu | None = reunion.compte_rendu
    if cr is None:
        raise ValueError("Pas de compte rendu à exporter")
    cites = {c.repere: c for c in citations(reunion)}
    pdf = _Document(reunion)
    pdf.add_page()

    pdf.set_font("plex", "B", 8)
    pdf.set_text_color(*GRIS)
    pdf.set_char_spacing(0.8)
    pdf.cell(0, 5, "COMPTE RENDU DE RÉUNION", new_x="LMARGIN", new_y="NEXT")
    pdf.set_char_spacing(0)
    pdf.set_text_color(*ENCRE)
    pdf.set_font("plex", "B", 19)
    pdf.multi_cell(0, 9, reunion.titre, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(1)
    pdf.set_font("plex", "", 10)
    infos = []
    if reunion.date_reunion:
        infos.append(date_longue(reunion.date_reunion).capitalize())
    if reunion.participants:
        infos.append(f"Participants : {', '.join(reunion.participants)}")
    if infos:
        pdf.multi_cell(0, 5.2, "  ·  ".join(infos), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("plex", "", 8.5)
    pdf.set_text_color(*GRIS)
    pdf.multi_cell(0, 4.6, provenance(reunion), new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(*ENCRE)
    pdf.ln(2)
    pdf.set_draw_color(*FILET)
    pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())

    pdf.titre_section("Contexte")
    pdf.paragraphe(cr.contexte or "—")

    pdf.titre_section("Points discutés")
    for point in cr.points_discutes:
        pdf.puce(point)
    if not cr.points_discutes:
        pdf.paragraphe("Aucun.")

    pdf.titre_section("Décisions", JAUNE)
    for i, d in enumerate(cr.decisions, start=1):
        pdf.set_font("plex", "B", 9)
        pdf.cell(9, 5.4, f"D{i}")
        pdf.set_font("plex", "", 10.5)
        pdf.multi_cell(pdf.largeur - 9, 5.4, d.description, new_x="LMARGIN", new_y="NEXT")
        pdf.citation(d.extrait_source, _mention_passage(cites[f"D{i}"]), retrait=9)
        pdf.ln(2)
    if not cr.decisions:
        pdf.paragraphe("Aucune.")

    pdf.titre_section("Tâches", VERT)
    if cr.taches:
        manque = FontFace(color=ROSE_TEXTE, fill_color=ROSE)
        pdf.set_font("plex", "", 9.5)
        pdf.set_draw_color(*FILET)
        with pdf.table(
            col_widths=(9, 79, 33, 49),
            text_align=("LEFT", "LEFT", "LEFT", "LEFT"),
            line_height=5,
            padding=(1.6, 1.8),
            borders_layout="HORIZONTAL_LINES",
            headings_style=FontFace(emphasis="BOLD", color=GRIS, size_pt=8.5),
            first_row_as_headings=True,
        ) as table:
            table.row(["N°", "Tâche", "Responsable", "Échéance"])
            for i, t in enumerate(cr.taches, start=1):
                ligne = table.row()
                ligne.cell(f"T{i}", style=FontFace(emphasis="BOLD", size_pt=8.5))
                ligne.cell(t.description)
                ligne.cell(t.responsable or NON_PRECISE, style=None if t.responsable else manque)
                echeance = texte_echeance(t)
                if t.echeance_texte:
                    echeance += f"\n« {t.echeance_texte} »"
                ligne.cell(echeance, style=None if t.echeance else manque)

        pdf.ln(3)
        pdf.set_font("plex", "B", 9)
        pdf.set_text_color(*GRIS)
        pdf.cell(0, 6, "Passages cités", new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(*ENCRE)
        for i, t in enumerate(cr.taches, start=1):
            pdf.set_font("plex", "B", 9)
            pdf.cell(9, 5, f"T{i}")
            pdf.citation(t.extrait_source, _mention_passage(cites[f"T{i}"]), retrait=9)
            pdf.ln(1.5)
    else:
        pdf.paragraphe("Aucune.")

    return bytes(pdf.output())
