"""Campagne d'évaluation de l'extraction : plusieurs systèmes sur les réunions annotées.

Systèmes comparés (même transcription, mêmes annotations) :
- lexique : la baseline sans LLM (base_lexique.py) ;
- llm-sans-indices : le LLM avec la transcription seule ;
- llm : le LLM avec les indices du lexique, comme dans l'application ;
- « + complétion » : la sortie du LLM complétée par extraction/completion.py, sans nouvel appel.

Les sorties du LLM sont gardées dans docs/notes/sorties-llm/evaluation/ avec leur durée de calcul :
relancer l'évaluation ne relance pas le LLM. Un compte rendu invalide est gardé comme échec et
compté comme une sortie vide.

Relecture des appariements (vraies réunions) : chaque élément produit, tous systèmes confondus,
est écrit une seule fois et dans le désordre dans un fichier de relecture, sans le nom du système.
Le relecteur indique l'élément annoté qui lui correspond (ou null). Les scores « relus » sont
calculés avec ces paires, à côté des scores automatiques.
"""

from __future__ import annotations

import json
import random
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field, replace
from datetime import date, datetime
from pathlib import Path

from compte_rendu.config import RACINE, Settings, get_settings
from compte_rendu.evaluation.base_lexique import compte_rendu_par_lexique
from compte_rendu.evaluation.extraction import (
    FENETRE,
    SIM_SEULE,
    SIM_VOISINS,
    Evaluation,
    cumuler,
    evaluer,
    paires_relues,
)
from compte_rendu.extraction.completion import completer
from compte_rendu.extraction.reperage import resoudre_renvois
from compte_rendu.schemas import CompteRendu, Reunion, Segment, Transcription

DOSSIER_SORTIES = RACINE / "docs" / "notes" / "sorties-llm" / "evaluation"
# Réunions fictives enregistrées et traitées dans l'interface : copie de reunion.json juste après la
# rédaction, avant toute correction à la main.
DOSSIER_APPLICATION = RACINE / "docs" / "notes" / "sorties-llm" / "application"
DOSSIER_REUNIONS = RACINE / "data" / "reunions"
DOSSIER_REELLES = RACINE / "data" / "reelles"
FICHIER_RELECTURE = RACINE / "docs" / "rapport" / "evaluation" / "appariement-relu-reelles.json"
FICHIER_RELECTURE_AUDIO = FICHIER_RELECTURE.with_name("appariement-relu-fictif-audio.json")
A_RELIRE = "?"  # valeur de « annotation » tant que l'élément n'a pas été relu
VIDE = CompteRendu(contexte="", points_discutes=[], decisions=[], taches=[])

SYSTEMES = {
    "lexique": "Lexique seul (baseline, sans LLM)",
    "llm-sans-indices": "LLM, transcription seule",
    "llm-sans-indices+completion": "LLM, transcription seule + complétion",
    "llm": "LLM + indices du lexique",
    "llm+completion": "LLM + indices + complétion",
}


@dataclass
class Cas:
    identifiant: str
    titre: str
    date_reunion: date | None
    participants: list[str]
    transcription: Transcription  # celle que les systèmes lisent
    reference: CompteRendu  # annotations
    source_transcription: str = "dialogue du scénario"
    # Vraie réunion : la transcription manuelle (où sont les extraits des annotations), avec les
    # tours de parole de référence, et la réunion traitée par l'application.
    transcription_reference: Transcription | None = None
    reunion: Reunion | None = None
    variante: str = ""  # ajouté au nom des sorties gardées, ex. « -manuelle »
    # Piste micro du responsable de chaque tâche annotée (`responsable_piste`, None sinon), et
    # étiquette de locuteur du système -> piste, d'après la diarisation : pour vérifier un
    # responsable donné sous la forme « Locuteur 2 ».
    pistes_responsables: list[str | None] = field(default_factory=list)
    association: dict[str, str] = field(default_factory=dict)


@dataclass
class SortieLLM:
    compte_rendu: CompteRendu
    duree_s: float | None
    erreur: str | None = None


@dataclass
class Resultat:
    systeme: str
    cas: Cas
    sortie: CompteRendu
    evaluation: Evaluation
    duree_s: float | None = None
    erreur: str | None = None
    evaluation_relue: Evaluation | None = None  # avec les paires de la relecture


@dataclass
class Campagne:
    corpus: str
    modele: str
    cas: list[Cas]
    resultats: dict[str, list[Resultat]] = field(default_factory=dict)

    def total(self, systeme: str) -> Evaluation:
        return cumuler(r.evaluation for r in self.resultats.get(systeme, []))

    def total_relu(self, systeme: str) -> Evaluation | None:
        """None tant que toutes les réunions n'ont pas été relues pour ce système."""
        resultats = self.resultats.get(systeme, [])
        if not resultats or any(r.evaluation_relue is None for r in resultats):
            return None
        return cumuler(r.evaluation_relue for r in resultats)


def cas_fictifs() -> list[Cas]:
    from compte_rendu.exemple import charger_exemple, reunions_corpus

    cas = []
    for identifiant in reunions_corpus():
        r = charger_exemple(identifiant)
        cas.append(Cas(identifiant, r.titre, r.date_reunion, r.participants, r.transcription,
                       r.compte_rendu))
    return cas


def transcription_des_tours(tours: list[dict]) -> Transcription:
    """La transcription de référence d'une vraie réunion, avec ses tours de parole
    (tours_reference.json : debut, fin, locuteur, texte)."""
    segments = [Segment(debut=t["debut"], fin=t["fin"], texte=t["texte"], locuteur=t["locuteur"])
                for t in tours]
    return Transcription(
        fichier_audio="transcription_reference.txt", modele="référence manuelle", langue="fr",
        duree_audio=max((t["fin"] for t in tours), default=0.0), segments=segments,
    )


def cas_reels(settings: Settings | None = None, dossier: Path = DOSSIER_REELLES,
              journal: Callable[[str], None] = print) -> list[Cas]:
    """Les vraies réunions annotées et déjà traitées par l'application
    (`compte-rendu traiter ... --identifiant reelle_NN`)."""
    from compte_rendu.stockage import fichiers

    s = settings or get_settings()
    cas = []
    for sous_dossier in sorted(dossier.glob("reelle_*")):
        annotations = json.loads((sous_dossier / "annotations.json").read_text("utf-8"))
        tours = sous_dossier / "tours_reference.json"
        if annotations["id"].endswith("_NN") or not tours.exists():
            continue
        chemin = fichiers.dossier(sous_dossier.name, s) / fichiers.FICHIER
        if not chemin.exists():
            journal(f"{sous_dossier.name} : pas encore traitée par l'application, ignorée")
            continue
        r = Reunion.model_validate_json(chemin.read_text(encoding="utf-8"))
        if r.transcription is None:
            continue
        if r.transcription.corrections:  # ce ne serait plus Whisper qu'on mesure
            journal(f"{sous_dossier.name} : transcription corrigée à la main, ignorée")
            continue
        jour = annotations["date_reunion"]
        reference = transcription_des_tours(json.loads(tours.read_text(encoding="utf-8")))
        cas.append(Cas(
            sous_dossier.name, annotations["titre"], date.fromisoformat(jour) if jour else None,
            [p["nom"] for p in annotations["participants"]], r.transcription,
            CompteRendu.model_validate(annotations["compte_rendu"]),
            source_transcription=f"Whisper {r.transcription.modele}",
            transcription_reference=reference,
            reunion=r,
            pistes_responsables=[t.get("responsable_piste")
                                 for t in annotations["compte_rendu"]["taches"]],
            association=_association(reference, r.transcription),
        ))
    return cas


def cas_fictifs_audio(dossier: Path = DOSSIER_APPLICATION) -> list[Cas]:
    """Les réunions fictives lues par des voix de synthèse (scripts/voix_synthese.py) et passées
    dans l'application : l'audio est transcrit par Whisper, les prénoms des voix sont validés."""
    cas = []
    for c in cas_fictifs():
        chemin = dossier / f"{c.identifiant}.json"
        tours = DOSSIER_REUNIONS / c.identifiant / "tours_reference.json"
        if not chemin.exists() or not tours.exists():
            continue
        r = Reunion.model_validate_json(chemin.read_text(encoding="utf-8"))
        reference = transcription_des_tours(json.loads(tours.read_text(encoding="utf-8")))
        cas.append(replace(
            c, transcription=r.transcription, reunion=r, transcription_reference=reference,
            source_transcription=f"Whisper {r.transcription.modele}",
            association=_association(reference, r.transcription)))
    return cas


def _association(reference: Transcription, systeme: Transcription) -> dict[str, str]:
    """Étiquette de locuteur du système -> piste de référence (evaluation/diarisation.py)."""
    from compte_rendu.evaluation.diarisation import Tour, evaluer_diarisation

    if not any(s.locuteur for s in systeme.segments):
        return {}
    tours = [Tour(x.debut, x.fin, x.locuteur) for x in reference.segments]
    return evaluer_diarisation(tours, systeme.segments).association


def sur_transcription_manuelle(cas: Sequence[Cas]) -> list[Cas]:
    """Les mêmes réunions, mais le système lit la transcription manuelle au lieu de Whisper :
    l'écart avec l'évaluation normale est la part des erreurs due à la transcription."""
    return [replace(c, transcription=c.transcription_reference, reunion=None,
                    source_transcription="transcription manuelle", variante="-manuelle",
                    # les locuteurs y sont les pistes elles-mêmes
                    association={x.locuteur: x.locuteur
                                 for x in c.transcription_reference.segments if x.locuteur})
            for c in cas if c.transcription_reference is not None]


def chemin_sortie(cas: Cas, modele: str, indices: bool, dossier: Path = DOSSIER_SORTIES) -> Path:
    variante = "indices" if indices else "sans-indices"
    return dossier / f"{cas.identifiant}{cas.variante}-{modele.replace(':', '-')}-{variante}.json"


def sortie_llm(
    cas: Cas, settings: Settings, indices: bool, generer: bool,
    dossier: Path = DOSSIER_SORTIES, journal: Callable[[str], None] = print,
) -> SortieLLM | None:
    """La sortie gardée, ou générée si `generer` ; None si elle n'existe pas encore."""
    chemin = chemin_sortie(cas, settings.ollama_model, indices, dossier)
    if chemin.exists():
        donnees = json.loads(chemin.read_text(encoding="utf-8"))
        cr = CompteRendu.model_validate(donnees["compte_rendu"]) if donnees.get(
            "compte_rendu") else VIDE
        if indices:  # sorties gardées avant que synthese ne le fasse (idempotent)
            cr = resoudre_renvois(cr, cas.transcription)
        return SortieLLM(cr, donnees.get("duree_s"), donnees.get("erreur"))
    if not generer:
        return None

    from compte_rendu.synthese import generer_compte_rendu

    journal(f"{cas.identifiant} : {settings.ollama_model}, "
            f"{'avec' if indices else 'sans'} indices...")
    debut = time.perf_counter()
    erreur, cr = None, None
    try:
        cr = generer_compte_rendu(cas.transcription, settings, cas.date_reunion,
                                  cas.participants, indices=indices)
    except RuntimeError as e:  # JSON invalide : un échec du système, compté comme tel
        erreur = str(e)[:500]
    duree = round(time.perf_counter() - debut, 1)
    journal(f"    {duree} s{' (échec : ' + erreur[:80] + ')' if erreur else ''}")
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps({
        "reunion": cas.identifiant,
        "modele": settings.ollama_model,
        "indices": indices,
        "transcription": cas.source_transcription,
        "duree_s": duree,
        "genere_le": datetime.now().isoformat(timespec="seconds"),
        "num_thread": settings.ollama_num_thread,
        "num_ctx": settings.ollama_num_ctx,
        "num_predict": settings.ollama_num_predict,
        "erreur": erreur,
        "compte_rendu": cr.model_dump(mode="json") if cr else None,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    return SortieLLM(cr or VIDE, duree, erreur)


def lancer(
    cas: Sequence[Cas], corpus: str, settings: Settings | None = None, generer: bool = False,
    dossier: Path = DOSSIER_SORTIES, journal: Callable[[str], None] = print,
    sans_indices: bool = True, relecture: dict | None = None,
) -> Campagne:
    """`relecture` : les jugements lus par `charger_relecture`, pour les scores relus."""
    s = settings or get_settings()
    campagne = Campagne(corpus, s.ollama_model, list(cas))
    relecture = relecture or {}
    for c in cas:
        def ajouter(systeme: str, sortie: CompteRendu, duree=None, erreur=None, c=c) -> None:
            campagne.resultats.setdefault(systeme, []).append(
                _resultat(systeme, c, sortie, duree, erreur, relecture))

        ajouter("lexique", compte_rendu_par_lexique(c.transcription, c.date_reunion,
                                                    c.participants))
        variantes = ((False, "llm-sans-indices"), (True, "llm")) if sans_indices else \
            ((True, "llm"),)
        for indices, nom in variantes:
            llm = sortie_llm(c, s, indices, generer, dossier, journal)
            if llm is None:
                continue
            ajouter(nom, llm.compte_rendu, llm.duree_s, llm.erreur)
            complete = completer(llm.compte_rendu, c.transcription, c.date_reunion,
                                 c.participants)
            ajouter(f"{nom}+completion", complete, llm.duree_s, llm.erreur)
    return campagne


def _resultat(systeme: str, c: Cas, sortie: CompteRendu, duree: float | None,
              erreur: str | None, relecture: dict) -> Resultat:
    """Évaluation automatique, et relue quand tous les éléments produits ont été jugés."""
    def evaluation(paires_taches=None, paires_decisions=None) -> Evaluation:
        return evaluer(c.reference, sortie, c.transcription, c.transcription_reference,
                       c.pistes_responsables, c.association, paires_taches, paires_decisions)

    relue = None
    jugements = relecture.get(cle_relecture(c))
    if jugements:
        pt = paires_relues(c.reference.taches, sortie.taches, jugements["taches"])
        pd = paires_relues(c.reference.decisions, sortie.decisions, jugements["decisions"])
        if pt is not None and pd is not None:
            relue = evaluation(pt, pd)
    return Resultat(systeme, c, sortie, evaluation(), duree, erreur, relue)


def lancer_application(cas: Sequence[Cas], corpus: str, settings: Settings | None = None,
                       relecture: dict | None = None) -> Campagne:
    """Les comptes rendus rédigés dans l'interface, à côté de la baseline sur la même
    transcription. Une réunion sans compte rendu est un échec, compté comme une sortie vide."""
    s = settings or get_settings()
    modele = next((c.reunion.modele_llm for c in cas if c.reunion.modele_llm), s.ollama_model)
    campagne = Campagne(corpus, modele, list(cas))
    for c in cas:
        cr = c.reunion.compte_rendu
        for systeme, sortie, duree, erreur in (
            ("lexique", compte_rendu_par_lexique(c.transcription, c.date_reunion,
                                                 c.participants), None, None),
            ("llm+completion", cr or VIDE, c.reunion.duree_synthese,
             None if cr else "pas de compte rendu"),
        ):
            campagne.resultats.setdefault(systeme, []).append(
                _resultat(systeme, c, sortie, duree, erreur, relecture or {}))
    return campagne


# --- Relecture des appariements -----------------------------------------------------------


def cle_relecture(cas: Cas) -> str:
    return cas.identifiant + cas.variante


def fichier_relecture(corpus: str) -> Path:
    return FICHIER_RELECTURE_AUDIO if corpus == "fictif-audio" else FICHIER_RELECTURE


def charger_relecture(chemin: Path = FICHIER_RELECTURE) -> dict:
    """{réunion: {"taches"|"decisions": {(description, extrait): rang annoté ou None}}}, pour
    les seuls éléments déjà relus."""
    if not chemin.exists():
        return {}
    donnees = json.loads(chemin.read_text(encoding="utf-8"))
    relecture = {}
    for cle, reunion in donnees.get("reunions", {}).items():
        relecture[cle] = {
            genre: {(x["description"], x.get("extrait_source")): x["annotation"]
                    for x in reunion.get(genre, []) if x.get("annotation") != A_RELIRE}
            for genre in ("taches", "decisions")
        }
    return relecture


def paquet_relecture(campagne: Campagne, chemin: Path = FICHIER_RELECTURE) -> dict:
    """Le fichier de relecture, complété avec les éléments produits pas encore relus. Les
    éléments sont mélangés et donnés sans le nom du système, pour une relecture à l'aveugle."""
    donnees = json.loads(chemin.read_text(encoding="utf-8")) if chemin.exists() else {}
    donnees["consigne"] = (
        "Pour chaque élément produit (tâche ou décision), indiquer dans « annotation » le rang "
        "(à partir de 0) de l'élément annoté du même genre qui désigne la même action à faire "
        "ou la même décision, ou null s'il n'y en a pas. Ignorer le responsable, la date et le "
        "niveau de détail ; un élément trop général (« répartir les tâches ») ne correspond à "
        "rien. Plusieurs éléments produits peuvent désigner le même élément annoté. Les "
        "extraits produits viennent d'une transcription automatique, avec ses erreurs.")
    reunions = donnees.setdefault("reunions", {})
    for c in campagne.cas:
        cle = cle_relecture(c)
        anciens = reunions.get(cle, {})
        entree = {
            "taches_annotees": [f"{t.description} (extrait : {t.extrait_source})"
                                for t in c.reference.taches],
            "decisions_annotees": [f"{d.description} (extrait : {d.extrait_source})"
                                   for d in c.reference.decisions],
        }
        for genre in ("taches", "decisions"):
            deja = {(x["description"], x.get("extrait_source")): x
                    for x in anciens.get(genre, [])}
            elements = {}
            for resultats in campagne.resultats.values():
                for r in resultats:
                    if r.cas is c:
                        for x in getattr(r.sortie, genre):
                            cle_x = (x.description, x.extrait_source)
                            elements.setdefault(cle_x, deja.get(cle_x) or {
                                "description": x.description,
                                "extrait_source": x.extrait_source, "annotation": A_RELIRE})
            liste = sorted(elements.values(), key=lambda x: (x["description"],
                                                             x["extrait_source"] or ""))
            random.Random(f"{cle}-{genre}").shuffle(liste)
            entree[genre] = liste
        reunions[cle] = entree
    return donnees


# --- Rapport -------------------------------------------------------------------------------


def _pct(x: float | None) -> str:
    return "–" if x is None else f"{100 * x:.0f} %"


def _tableau(entetes: list[str], lignes: list[list]) -> list[str]:
    return [
        "| " + " | ".join(entetes) + " |",
        "|" + "|".join("---" if i == 0 else "---:" for i in range(len(entetes))) + "|",
        *("| " + " | ".join(str(x) for x in ligne) + " |" for ligne in lignes),
    ]


def rapport_markdown(campagne: Campagne) -> str:
    systemes = [s for s in SYSTEMES if s in campagne.resultats]
    nb_taches = sum(len(c.reference.taches) for c in campagne.cas)
    nb_decisions = sum(len(c.reference.decisions) for c in campagne.cas)
    md = [
        f"# Évaluation de l'extraction : corpus {campagne.corpus}",
        "",
        f"Généré le {date.today().isoformat()} par `compte-rendu evaluer`. LLM : "
        f"`{campagne.modele}` (Ollama, température 0). {len(campagne.cas)} réunions, "
        f"{nb_taches} tâches et {nb_decisions} décisions annotées. Transcription lue par les "
        f"systèmes : {', '.join(sorted({c.source_transcription for c in campagne.cas}))}.",
        "",
        f"Appariement : même passage cité, passages à moins de {FENETRE:.0f} s avec des "
        f"descriptions proches (Dice ≥ {SIM_VOISINS}), ou descriptions très proches "
        f"(Dice ≥ {SIM_SEULE}). Méthode dans `src/compte_rendu/evaluation/extraction.py` ; "
        "le détail des paires est en fin de fichier.",
        "",
        "## Tâches",
        "",
    ]
    lignes = []
    for s in systemes:
        t = campagne.total(s).taches
        lignes.append([SYSTEMES[s], t.attendus, t.produits, t.apparies, _pct(t.precision),
                       _pct(t.rappel), _pct(t.f1)])
    md += _tableau(["Système", "Annotées", "Produites", "Appariées", "Précision", "Rappel",
                    "F1"], lignes)

    for nom, titre in (("responsable", "Responsables"), ("echeance", "Échéances (date)")):
        md += ["", f"## {titre}, sur les tâches appariées", "",
               "Inventé : une valeur donnée alors que la réunion n'en dit rien (doit rester à 0)."
               " Juste vide : null des deux côtés."
               + (" Voix juste / fausse : responsable désigné par l'étiquette de sa voix "
                  "(« Locuteur 2 »), qui est ou n'est pas celle qui a pris la tâche."
                  if nom == "responsable" else ""), ""]
        voix = nom == "responsable"
        lignes = []
        for s in systemes:
            c = getattr(campagne.total(s), nom)
            lignes.append([SYSTEMES[s], c.total, c.exact, c.juste_vide, c.manquant, c.faux,
                           *((c.voix_juste, c.voix_fausse) if voix else ()),
                           f"**{c.invente}**"])
        md += _tableau(["Système", "Tâches", "Exact", "Juste vide", "Manquant", "Faux",
                        *(("Voix juste", "Voix fausse") if voix else ()), "Inventé"], lignes)

    md += ["", "## Décisions et fidélité", "",
           "Fidélité : part des décisions et tâches produites dont l'extrait cité se retrouve "
           "dans la transcription.", ""]
    lignes = []
    for s in systemes:
        ev = campagne.total(s)
        durees = [r.duree_s for r in campagne.resultats[s] if r.duree_s is not None]
        echecs = sum(1 for r in campagne.resultats[s] if r.erreur)
        lignes.append([
            SYSTEMES[s], _pct(ev.decisions.precision), _pct(ev.decisions.rappel),
            _pct(ev.decisions.f1), _pct(ev.fidelite.taux),
            f"{sum(durees) / len(durees):.0f} s" if durees else "< 1 s", echecs,
        ])
    md += _tableau(["Système", "Décisions P", "Décisions R", "Décisions F1", "Fidélité",
                    "Durée moyenne", "Échecs"], lignes)

    relus = {s: campagne.total_relu(s) for s in systemes}
    if any(relus.values()):
        fichier = fichier_relecture(campagne.corpus).relative_to(RACINE).as_posix()
        md += ["", "## Appariement relu", "",
               "Paires données par une relecture où chaque élément produit est présenté dans le "
               f"désordre, sans le nom du système (`{fichier}`). Mêmes "
               "règles de comptage : chaque élément annoté n'est pris qu'une fois.", ""]
        lignes = []
        for s in systemes:
            ev = relus[s]
            if ev is None:
                lignes.append([SYSTEMES[s], *["non relu"] * 7])
                continue
            r, e = ev.responsable, ev.echeance
            lignes.append([SYSTEMES[s], _pct(ev.taches.precision), _pct(ev.taches.rappel),
                           _pct(ev.taches.f1), _pct(ev.decisions.f1),
                           f"{r.exact} / {r.voix_juste} / {r.voix_fausse} / {r.faux}",
                           f"{e.exact} / {e.faux}", f"**{r.invente} / {e.invente}**"])
        md += _tableau(["Système", "Tâches P", "Tâches R", "Tâches F1", "Décisions F1",
                        "Responsables exacts / voix justes / voix fausses / faux",
                        "Échéances exactes / fausses", "Inventés (resp. / éch.)"], lignes)

    md += ["", "## F1 des tâches par réunion", ""]
    par_cas = {s: {r.cas.identifiant: r for r in campagne.resultats[s]} for s in systemes}
    lignes = []
    for c in campagne.cas:
        lignes.append([c.identifiant, *(
            _pct(par_cas[s][c.identifiant].evaluation.taches.f1) if c.identifiant in par_cas[s]
            else "non lancé" for s in systemes)])
    md += _tableau(["Réunion", *(SYSTEMES[s] for s in systemes)], lignes)

    md += ["", "## Détail des appariements", ""]
    for s in systemes:
        md += [f"### {SYSTEMES[s]}", ""]
        for r in campagne.resultats[s]:
            md += [f"**{r.cas.identifiant}**" + (f" (échec : {r.erreur[:120]})" if r.erreur
                                                  else ""), ""]
            produites = {p.produit for p in r.evaluation.paires_taches}
            paires = {p.attendu: (p, d) for p, d in zip(r.evaluation.paires_taches,
                                                        r.evaluation.detail_champs,
                                                        strict=True)}
            for i, attendue in enumerate(r.cas.reference.taches):
                if i in paires:
                    p, (resp, ech) = paires[i]
                    sortie = r.sortie.taches[p.produit]
                    md.append(f"- {attendue.description} ← « {sortie.description} » "
                              f"({p.lien}) ; responsable {resp} ({sortie.responsable}), "
                              f"échéance {ech} ({sortie.echeance})")
                else:
                    md.append(f"- {attendue.description} ← **non trouvée**")
            for j, sortie in enumerate(r.sortie.taches):
                if j not in produites:
                    md.append(f"- en trop : « {sortie.description} »")
            md.append("")
    return "\n".join(md)


def resume_json(campagne: Campagne) -> dict:
    """Les chiffres, pour les graphiques du rapport."""
    def champ(c) -> dict:
        return {k: getattr(c, k) for k in ("exact", "juste_vide", "manquant", "faux", "invente",
                                           "voix_juste", "voix_fausse")}

    def scores(ev: Evaluation) -> dict:
        return {
            "taches": {"attendues": ev.taches.attendus, "produites": ev.taches.produits,
                       "appariees": ev.taches.apparies, "precision": ev.taches.precision,
                       "rappel": ev.taches.rappel, "f1": ev.taches.f1},
            "decisions": {"attendues": ev.decisions.attendus, "produites": ev.decisions.produits,
                          "appariees": ev.decisions.apparies,
                          "precision": ev.decisions.precision, "rappel": ev.decisions.rappel,
                          "f1": ev.decisions.f1},
            "responsable": champ(ev.responsable),
            "echeance": champ(ev.echeance),
        }

    sortie = {"corpus": campagne.corpus, "modele": campagne.modele,
              "genere_le": date.today().isoformat(), "systemes": {}}
    for s in SYSTEMES:
        if s not in campagne.resultats:
            continue
        ev = campagne.total(s)
        relu = campagne.total_relu(s)
        sortie["systemes"][s] = {
            "libelle": SYSTEMES[s],
            **scores(ev),
            "fidelite": ev.fidelite.taux,
            "echecs": sum(1 for r in campagne.resultats[s] if r.erreur),
            "relu": scores(relu) if relu else None,
            "par_reunion": {r.cas.identifiant: {
                "f1": r.evaluation.taches.f1,
                "f1_relu": r.evaluation_relue.taches.f1 if r.evaluation_relue else None,
                "duree_s": r.duree_s, "erreur": r.erreur}
                for r in campagne.resultats[s]},
        }
    return sortie


def mesures_transcription(cas: Sequence[Cas]) -> list[dict]:
    """WER, temps de calcul et locuteurs des vraies réunions traitées par l'application."""
    from compte_rendu.evaluation.diarisation import Tour, evaluer_diarisation
    from compte_rendu.evaluation.wer import detail_wer

    mesures = []
    for c in cas:
        t = c.transcription
        ref = c.transcription_reference
        w = detail_wer(ref.texte, t.texte)
        tours = [Tour(x.debut, x.fin, x.locuteur) for x in ref.segments]
        d = evaluer_diarisation(tours, t.segments) if any(x.locuteur for x in t.segments) else None
        mesures.append({
            "reunion": c.identifiant, "duree_audio_s": t.duree_audio, "modele": t.modele,
            "duree_transcription_s": t.duree_traitement,
            "duree_diarisation_s": t.duree_diarisation,
            "wer": w["wer"], "mots_reference": w["mots_reference"],
            "substitutions": w["substitutions"], "suppressions": w["suppressions"],
            "insertions": w["insertions"],
            "locuteurs_reference": d.locuteurs_reference if d else None,
            "locuteurs_trouves": d.locuteurs_systeme if d else None,
            "temps_bien_attribue": d.taux if d else None,
        })
    return mesures


def rapport_transcription(mesures: Sequence[dict], corpus: str = "reelles") -> str:
    titre = ("vraies réunions" if corpus == "reelles"
             else "réunions fictives lues par des voix de synthèse")
    md = [f"# Transcription et locuteurs : {titre}", "",
          f"Généré le {date.today().isoformat()} par `compte-rendu evaluer --corpus {corpus}`. "
          "WER : minuscules, ponctuation retirée, accents gardés (`evaluation/wer.py`). "
          "Locuteurs : part du temps de parole d'une seule personne attribuée au bon locuteur, "
          "après la meilleure association étiquette ↔ piste (`evaluation/diarisation.py`).", ""]
    lignes = []
    for m in mesures:
        dt, da = m["duree_transcription_s"], m["duree_audio_s"]
        lignes.append([
            m["reunion"], f"{da / 60:.1f} min", m["modele"],
            f"{dt:.0f} s" if dt else "–", f"{dt / da:.1f}" if dt else "–",
            f"{100 * m['wer']:.1f} %", m["mots_reference"],
            f"{m['locuteurs_reference']} / {m['locuteurs_trouves']}"
            if m["locuteurs_trouves"] is not None else "–",
            _pct(m["temps_bien_attribue"]) if m["temps_bien_attribue"] is not None else "–",
            f"{m['duree_diarisation_s']:.0f} s" if m["duree_diarisation_s"] else "–",
        ])
    md += _tableau(["Réunion", "Audio", "Whisper", "Transcription", "Temps / durée", "WER",
                    "Mots (réf.)", "Locuteurs réf. / trouvés", "Temps bien attribué",
                    "Diarisation"], lignes)
    return "\n".join(md)
