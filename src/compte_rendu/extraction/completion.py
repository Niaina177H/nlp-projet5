"""Compléter les tâches du LLM avec ce que dit le passage qu'il cite.

Le LLM de 3 milliards de paramètres écrit souvent « Fanja corrige le bug d'ici mercredi » dans la
description, mais laisse le responsable, l'échéance et l'échéance dite à null. On reprend le
passage cité (extrait_source), retrouvé dans la transcription, et on y applique des règles
simples. Tout vient de ce qui a été dit dans ce passage : rien n'est deviné. Un champ déjà rempli
par le LLM n'est pas remplacé, sauf la date, recalculée quand l'échéance dite le permet (le LLM
compte mal les jours).

- Échéance : la date de l'échéance dite par le LLM (dates.py) ; sinon, la date désignée dans le
  passage, s'il n'en désigne qu'une.
- Responsable : le participant interpellé par son prénom dans le passage (« Fanja, tu peux… ») ;
  sinon le locuteur qui s'y engage à la première personne (« je m'en occupe »), si son prénom est
  connu et n'est pas une simple déduction. Deux candidats ou plus : on laisse vide.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date

from compte_rendu.extraction.dates import resoudre_echeance
from compte_rendu.extraction.passages import MotRepere, mots_transcription, trouver_passage
from compte_rendu.extraction.reperage import decouper_phrases, normaliser_recherche, reperer
from compte_rendu.schemas import CompteRendu, Tache, Transcription

_VARIANTES = {"a": "aàâä", "e": "eéèêë", "i": "iîï", "o": "oôö", "u": "uùûü", "c": "cç",
              "'": "'’"}


@dataclass(frozen=True)
class Morceau:
    """Partie d'un segment comprise dans le passage cité."""

    locuteur: str | None
    texte: str


def morceaux_du_passage(
    transcription: Transcription, mots: list[MotRepere], premier: int, dernier: int
) -> list[Morceau]:
    morceaux: list[Morceau] = []
    rang = premier
    while rang <= dernier:
        segment = mots[rang].segment
        fin = rang
        while fin + 1 <= dernier and mots[fin + 1].segment == segment:
            fin += 1
        s = transcription.segments[segment]
        morceaux.append(Morceau(s.locuteur, s.texte[mots[rang].debut : mots[fin].fin]))
        rang = fin + 1
    return morceaux


def _cite(nom: str, texte: str) -> bool:
    return re.search(rf"(?<!\w){re.escape(normaliser_recherche(nom))}(?!\w)",
                     normaliser_recherche(texte)) is not None


_MARQUEURS = r"(?:et|alors|bon|ok|okay|donc|euh|oui|d'accord)"


def _interpelle(nom: str, texte: str) -> bool:
    """Le prénom est adressé à quelqu'un (« Fanja, tu peux… », « …, Fanja ? »), pas seulement
    cité (« il faudra former Haingo »)."""
    n = re.escape(normaliser_recherche(nom))
    t = normaliser_recherche(texte)
    motifs = (
        rf"(?<!\w){n},? (?:tu|vous|toi)(?!\w)",
        rf"(?:^|[.?!…:;] |(?<!\w){_MARQUEURS},? ){n} ?[,?!]",
        rf", {n} ?(?:[?!.…]|$)",
    )
    return any(re.search(m, t) for m in motifs)


def _s_engage(texte: str) -> bool:
    """Le locuteur prend la tâche pour lui : « je m'en occupe », « je vais… », « c'est moi qui »."""
    for indice in reperer(texte):
        for cle in ("attribution", "tache"):
            for terme in indice.reperes.get(cle, []):
                if terme.startswith(("je ", "j'", "c'est moi", "moi je")):
                    return True
    return False


def responsable_du_passage(
    morceaux: list[Morceau], transcription: Transcription, participants: Sequence[str]
) -> str | None:
    connus = {
        etiquette: nom for etiquette, nom in transcription.noms_locuteurs.items()
        if transcription.origine_noms.get(etiquette) != "deduction"
    }
    noms = list(dict.fromkeys([*participants, *connus.values()]))
    cites, interpelles = set(), set()
    for m in morceaux:
        for nom in noms:
            if connus.get(m.locuteur) == nom:  # on ne s'interpelle pas soi-même
                continue
            if _cite(nom, m.texte):
                cites.add(nom)
            if _interpelle(nom, m.texte):
                interpelles.add(nom)
    engages = {connus[m.locuteur] for m in morceaux
               if m.locuteur in connus and _s_engage(m.texte)}
    candidats = interpelles or engages
    if len(candidats) != 1:
        return None
    nom = candidats.pop()
    # Dans le doute, pas de responsable plutôt qu'un mauvais :
    # « Mamy, c'était quand ? … Je m'en occupe. » (l'interpellée n'est pas celle qui s'engage) ;
    # « Mamy, tu peux ? … Je suis en congé. … Alors c'est Sitraka. » (un autre prénom est cité).
    if engages - {nom} or cites - {nom}:
        return None
    return nom


def _retrouver(terme: str, texte: str) -> str:
    """Le terme normalisé (« 10 decembre ») tel qu'il est écrit dans le texte (« 10 décembre »)."""
    motif = "".join(
        r"\s+" if c == " " else f"[{re.escape(_VARIANTES[c])}]" if c in _VARIANTES
        else re.escape(c)
        for c in terme
    )
    trouve = re.search(motif, texte, re.IGNORECASE)
    return trouve.group(0) if trouve else terme


def echeance_du_passage(morceaux: list[Morceau], date_reunion: date) -> tuple[date, str] | None:
    """La date que le passage désigne, et l'expression qui la dit ; None si zéro ou plusieurs."""
    trouvees: dict[date, str] = {}
    for morceau in morceaux:
        for phrase, _ in decouper_phrases(morceau.texte):
            jour = resoudre_echeance(phrase, date_reunion)
            if jour is None:
                continue
            termes = [t for i in reperer(phrase) for t in i.reperes.get("echeance", [])]
            dite = max(termes, key=len) if termes else phrase
            trouvees.setdefault(jour, _retrouver(dite, phrase))
    if len(trouvees) != 1:
        return None
    return next(iter(trouvees.items()))


def completer_tache(
    tache: Tache,
    transcription: Transcription,
    date_reunion: date | None,
    participants: Sequence[str] = (),
    mots: list[MotRepere] | None = None,
) -> Tache:
    mots = mots if mots is not None else mots_transcription(transcription)
    maj: dict = {}
    if tache.echeance_texte and (jour := resoudre_echeance(tache.echeance_texte, date_reunion)):
        maj["echeance"] = jour

    passage = trouver_passage(tache.extrait_source, transcription, mots)
    if passage is not None:
        morceaux = morceaux_du_passage(transcription, mots, passage.premier, passage.dernier)
        if tache.responsable is None:
            maj["responsable"] = responsable_du_passage(morceaux, transcription, participants)
        if tache.echeance is None and "echeance" not in maj and date_reunion is not None:
            if trouvee := echeance_du_passage(morceaux, date_reunion):
                maj["echeance"], dite = trouvee
                if tache.echeance_texte is None:
                    maj["echeance_texte"] = dite
    return tache.model_copy(update=maj)


def completer(
    compte_rendu: CompteRendu,
    transcription: Transcription,
    date_reunion: date | None,
    participants: Sequence[str] = (),
) -> CompteRendu:
    """Le compte rendu, avec les responsables et échéances que les passages cités permettent de
    remplir."""
    mots = mots_transcription(transcription)
    taches = [completer_tache(t, transcription, date_reunion, participants, mots)
              for t in compte_rendu.taches]
    return compte_rendu.model_copy(update={"taches": taches})
