"""Évaluer l'extraction des décisions et des tâches contre les annotations.

Appariement. Une tâche produite correspond à une tâche annotée si :
- elles citent le même moment de la réunion (passages qui se chevauchent dans le temps) et leurs
  descriptions ont au moins un mot plein en commun ;
- ou leurs passages sont voisins (moins de FENETRE secondes d'écart) et les descriptions se
  ressemblent un peu (SIM_VOISINS) ;
- ou les descriptions se ressemblent nettement (SIM_SEULE), où que soient les passages.
La ressemblance est le coefficient de Dice sur les racines (5 premières lettres) des mots pleins.
Les passages sont comparés dans le temps : celui d'une annotation est cherché dans la
transcription de référence, celui d'une sortie dans la transcription que le système a lue
(Whisper pour une vraie réunion). Les deux textes diffèrent, les instants se correspondent.
Chaque tâche n'est appariée qu'une fois, les paires les plus sûres d'abord. Le détail des paires
est écrit dans le rapport d'évaluation pour pouvoir le vérifier à la main.

Champs, sur les tâches appariées. Le responsable et la date d'échéance sont classés en :
exact (même valeur), juste vide (null des deux côtés), manquant (annoté, pas trouvé),
faux (deux valeurs différentes), inventé (valeur donnée alors que la réunion n'en dit rien).
L'inventé est le critère du MVP : il doit rester à zéro.

Quand aucun prénom n'est connu, le LLM peut désigner le responsable par l'étiquette de sa voix
(« Locuteur 2 »). Ce n'est pas un prénom inventé : l'utilisateur nomme les voix dans l'interface.
L'annotation donne alors la piste micro de la personne qui a pris la tâche (`responsable_piste`) ;
l'étiquette est une voix juste si la diarisation l'associe à cette piste, une voix fausse sinon.
Une étiquette donnée pour une tâche que personne n'a prise compte comme inventée.

Fidélité : part des décisions et tâches produites dont l'extrait cité se retrouve dans la
transcription (tel quel ou approché, voir extraction/passages.py).

Appariement relu. Sur une vraie réunion, une même tâche est proposée, discutée, attribuée puis
récapitulée à plusieurs minutes d'écart, et les annotations la décrivent en détail : l'appariement
automatique, mis au point sur le corpus fictif, en manque. Les paires peuvent alors être données
par une relecture faite à l'aveugle (`paires_relues`), sans savoir quel système a produit quoi.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field, fields

from compte_rendu.extraction.passages import MotRepere, mots_transcription, trouver_passage
from compte_rendu.extraction.reperage import normaliser_recherche
from compte_rendu.schemas import CompteRendu, Transcription

FENETRE = 12.0  # secondes, environ 30 mots
SIM_SEULE = 0.5
SIM_VOISINS = 0.25
SIM_MEME_PASSAGE = 0.01  # au moins un mot plein en commun

MOTS_VIDES = frozenset("""
a ai as au aux avec c ca ce ces cet cette d de des du elle elles en est et etre eux il ils j je
l la le les leur leurs lui m ma me mes moi mon n ne nos notre nous on ou par pas pour qu que qui
s sa se ses son sur t ta te tes toi ton tu un une vos votre vous y oui non bon alors donc bien
tres plus tout tous toute toutes ici faire fait fais va vais vas peux peut pourrais dois doit
faut faudrait faudra sera seront avoir ont avant apres demain aujourd'hui dici d'ici
""".split())
_SEPARATEURS = re.compile(r"[\s'’\-]+")
_BORDS = re.compile(r"^\W+|\W+$")


def racines(texte: str | None) -> set[str]:
    mots = (_BORDS.sub("", m) for m in _SEPARATEURS.split(normaliser_recherche(texte or "")))
    return {m[:5] for m in mots if len(m) > 1 and m not in MOTS_VIDES}


def similarite(a: str | None, b: str | None) -> float:
    ra, rb = racines(a), racines(b)
    if not ra or not rb:
        return 0.0
    return 2 * len(ra & rb) / (len(ra) + len(rb))


def meme_personne(a: str, b: str) -> bool:
    """« Fanja » et « Fanja Rakoto » désignent la même personne ; la casse et les accents
    ne comptent pas."""
    ma, mb = (set(normaliser_recherche(x).split()) for x in (a, b))
    return bool(ma) and bool(mb) and (ma <= mb or mb <= ma)


@dataclass
class Comptage:
    """Résultat d'un appariement : P, R et F1 se calculent sur les sommes."""

    attendus: int = 0
    produits: int = 0
    apparies: int = 0

    @property
    def precision(self) -> float | None:
        return self.apparies / self.produits if self.produits else None

    @property
    def rappel(self) -> float | None:
        return self.apparies / self.attendus if self.attendus else None

    @property
    def f1(self) -> float | None:
        p, r = self.precision, self.rappel
        if not p or not r:
            return 0.0 if p is not None and r is not None else None
        return 2 * p * r / (p + r)


@dataclass
class Champ:
    exact: int = 0
    juste_vide: int = 0
    manquant: int = 0
    faux: int = 0
    invente: int = 0
    voix_juste: int = 0  # étiquette de la voix qui a pris la tâche (« Locuteur 2 »)
    voix_fausse: int = 0  # étiquette d'une autre voix

    def noter(self, attendu, produit, egal) -> str:
        if attendu is None and produit is None:
            self.juste_vide += 1
            return "juste_vide"
        if attendu is None:
            self.invente += 1
            return "invente"
        if produit is None:
            self.manquant += 1
            return "manquant"
        if egal(attendu, produit):
            self.exact += 1
            return "exact"
        self.faux += 1
        return "faux"

    def noter_voix(self, attendu: str | None, piste: str | None,
                   piste_de_l_etiquette: str | None) -> str:
        """Le système a donné une étiquette de locuteur au lieu d'un prénom. `piste` : celle de la
        personne qui a pris la tâche d'après l'annotation ; `piste_de_l_etiquette` : celle que la
        diarisation associe à l'étiquette."""
        if piste is not None:
            if piste_de_l_etiquette == piste:
                self.voix_juste += 1
                return "voix juste"
            self.voix_fausse += 1
            return "voix fausse"
        if attendu is None:  # personne n'a pris la tâche
            self.invente += 1
            return "invente"
        self.manquant += 1  # prénom annoté sans piste : la voix ne peut pas être vérifiée
        return "manquant"

    @property
    def total(self) -> int:
        return (self.exact + self.juste_vide + self.manquant + self.faux + self.invente
                + self.voix_juste + self.voix_fausse)


@dataclass
class Fidelite:
    exact: int = 0
    approche: int = 0
    introuvable: int = 0
    sans_extrait: int = 0

    @property
    def total(self) -> int:
        return self.exact + self.approche + self.introuvable + self.sans_extrait

    @property
    def taux(self) -> float | None:
        return (self.exact + self.approche) / self.total if self.total else None


@dataclass
class Paire:
    attendu: int  # rang dans les annotations
    produit: int  # rang dans la sortie du système
    similarite: float
    lien: str  # « même passage », « passages voisins » ou « description »


@dataclass
class Evaluation:
    taches: Comptage = field(default_factory=Comptage)
    decisions: Comptage = field(default_factory=Comptage)
    responsable: Champ = field(default_factory=Champ)
    echeance: Champ = field(default_factory=Champ)
    fidelite: Fidelite = field(default_factory=Fidelite)
    paires_taches: list[Paire] = field(default_factory=list)
    paires_decisions: list[Paire] = field(default_factory=list)
    detail_champs: list[tuple[str, str]] = field(default_factory=list)  # par paire de tâches


def _instant(transcription: Transcription, mot: MotRepere, fin: bool) -> float:
    """Instant d'un mot, interpolé dans son segment d'après sa position dans le texte."""
    segment = transcription.segments[mot.segment]
    part = (mot.fin if fin else mot.debut) / max(1, len(segment.texte))
    return segment.debut + part * (segment.fin - segment.debut)


def intervalle(extrait: str | None, transcription: Transcription,
               mots: list[MotRepere]) -> tuple[float, float] | None:
    """Début et fin (s) du passage cité, ou None s'il est introuvable."""
    passage = trouver_passage(extrait, transcription, mots)
    if passage is None:
        return None
    return (_instant(transcription, mots[passage.premier], False),
            _instant(transcription, mots[passage.dernier], True))


def _ecart(a: tuple[float, float] | None, b: tuple[float, float] | None) -> float | None:
    if a is None or b is None:
        return None
    return max(0.0, max(a[0], b[0]) - min(a[1], b[1]))


def apparier(
    attendus: Sequence, produits: Sequence, transcription: Transcription,
    mots: list[MotRepere] | None = None,
    reference: Transcription | None = None,
) -> list[Paire]:
    """Paires (annotation, sortie) ; chaque élément a une description et un extrait_source.

    `reference` : la transcription où chercher les extraits des annotations, si ce n'est pas
    celle que le système a lue."""
    mots = mots if mots is not None else mots_transcription(transcription)
    if reference is None:
        reference, mots_ref = transcription, mots
    else:
        mots_ref = mots_transcription(reference)
    zones_a = [intervalle(x.extrait_source, reference, mots_ref) for x in attendus]
    zones_p = [intervalle(x.extrait_source, transcription, mots) for x in produits]
    candidates = []
    for i, a in enumerate(attendus):
        for j, p in enumerate(produits):
            sim = similarite(a.description, p.description)
            ecart = _ecart(zones_a[i], zones_p[j])
            if ecart == 0 and sim >= SIM_MEME_PASSAGE:
                candidates.append((sim + 1.0, Paire(i, j, sim, "même passage")))
            elif ecart is not None and ecart <= FENETRE and sim >= SIM_VOISINS:
                candidates.append((sim + 0.5, Paire(i, j, sim, "passages voisins")))
            elif sim >= SIM_SEULE:
                candidates.append((sim, Paire(i, j, sim, "description")))
    paires, pris_a, pris_p = [], set(), set()
    for _, paire in sorted(candidates, key=lambda c: -c[0]):
        if paire.attendu not in pris_a and paire.produit not in pris_p:
            paires.append(paire)
            pris_a.add(paire.attendu)
            pris_p.add(paire.produit)
    return sorted(paires, key=lambda x: x.attendu)


def etiquettes_sans_nom(transcription: Transcription) -> set[str]:
    """Les étiquettes de locuteur que le LLM a lues faute de prénom (« Locuteur 2 »)."""
    return {s.locuteur for s in transcription.segments
            if s.locuteur and s.locuteur not in transcription.noms_locuteurs} | {"Locuteur inconnu"}


def paires_relues(attendus: Sequence, produits: Sequence,
                   jugements: dict[tuple[str, str | None], int | None]) -> list[Paire] | None:
    """Paires d'après une relecture : `jugements` donne, pour chaque élément produit (clé :
    description et extrait cité), le rang de l'élément annoté qui lui correspond, ou None.
    Comme pour l'appariement automatique, chaque élément annoté n'est pris qu'une fois : un
    doublon compte comme produit en trop. None si un élément produit n'a pas été relu."""
    paires, pris = [], set()
    for j, p in enumerate(produits):
        cle = (p.description, p.extrait_source)
        if cle not in jugements:
            return None
        i = jugements[cle]
        if i is not None and i < len(attendus) and i not in pris:
            pris.add(i)
            paires.append(Paire(i, j, similarite(attendus[i].description, p.description), "relu"))
    return sorted(paires, key=lambda x: x.attendu)


def evaluer(reference: CompteRendu, sortie: CompteRendu, transcription: Transcription,
            transcription_reference: Transcription | None = None,
            pistes: Sequence[str | None] = (),
            association: dict[str, str] | None = None,
            paires_taches: list[Paire] | None = None,
            paires_decisions: list[Paire] | None = None) -> Evaluation:
    """`transcription` : celle que le système a lue ; `transcription_reference` : celle où les
    annotations ont été faites, si elle est différente (vraie réunion transcrite par Whisper).
    `pistes` : la piste du responsable de chaque tâche annotée (`responsable_piste`, ou None) ;
    `association` : étiquette du système -> piste, d'après la diarisation.
    `paires_taches`, `paires_decisions` : paires relues, à la place de l'appariement automatique."""
    mots = mots_transcription(transcription)
    etiquettes = etiquettes_sans_nom(transcription)
    association = association or {}
    ev = Evaluation()

    ev.paires_taches = paires_taches if paires_taches is not None else apparier(
        reference.taches, sortie.taches, transcription, mots, transcription_reference)
    ev.taches = Comptage(len(reference.taches), len(sortie.taches), len(ev.paires_taches))
    for paire in ev.paires_taches:
        a, p = reference.taches[paire.attendu], sortie.taches[paire.produit]
        if p.responsable in etiquettes:
            piste = pistes[paire.attendu] if paire.attendu < len(pistes) else None
            responsable = ev.responsable.noter_voix(a.responsable, piste,
                                                    association.get(p.responsable))
        else:
            responsable = ev.responsable.noter(a.responsable, p.responsable, meme_personne)
        ev.detail_champs.append((
            responsable,
            ev.echeance.noter(a.echeance, p.echeance, lambda x, y: x == y),
        ))

    ev.paires_decisions = paires_decisions if paires_decisions is not None else apparier(
        reference.decisions, sortie.decisions, transcription, mots, transcription_reference)
    ev.decisions = Comptage(len(reference.decisions), len(sortie.decisions),
                            len(ev.paires_decisions))

    for element in [*sortie.decisions, *sortie.taches]:
        if not element.extrait_source:
            ev.fidelite.sans_extrait += 1
            continue
        passage = trouver_passage(element.extrait_source, transcription, mots)
        if passage is None:
            ev.fidelite.introuvable += 1
        elif passage.exact:
            ev.fidelite.exact += 1
        else:
            ev.fidelite.approche += 1
    return ev


def cumuler(evaluations: Iterable[Evaluation]) -> Evaluation:
    """Somme des comptages de plusieurs réunions (micro-moyenne)."""
    total = Evaluation()
    for ev in evaluations:
        for nom in ("taches", "decisions", "responsable", "echeance", "fidelite"):
            cible, source = getattr(total, nom), getattr(ev, nom)
            for f in fields(source):
                setattr(cible, f.name, getattr(cible, f.name) + getattr(source, f.name))
    return total
