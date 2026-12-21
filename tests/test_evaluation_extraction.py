"""Complétion des tâches, baseline du lexique et évaluation de l'extraction."""

import json
from datetime import date

import pytest

from compte_rendu.evaluation.base_lexique import compte_rendu_par_lexique
from compte_rendu.evaluation.extraction import (
    apparier,
    evaluer,
    meme_personne,
    similarite,
)
from compte_rendu.exemple import charger_exemple
from compte_rendu.extraction.completion import completer, completer_tache
from compte_rendu.schemas import CompteRendu, Decision, Segment, Tache, Transcription

REUNION = date(2026, 11, 30)  # un lundi


def _transcription(*repliques: tuple[str, str]) -> Transcription:
    etiquettes: dict[str, str] = {}
    segments = []
    for i, (nom, texte) in enumerate(repliques):
        etiquette = etiquettes.setdefault(nom, f"Locuteur {len(etiquettes) + 1}")
        segments.append(Segment(debut=i * 5.0, fin=i * 5.0 + 4, texte=texte, locuteur=etiquette))
    return Transcription(
        fichier_audio="essai.wav", modele="essai", langue="fr", duree_audio=len(segments) * 5.0,
        segments=segments, noms_locuteurs={e: n for n, e in etiquettes.items()},
        origine_noms=dict.fromkeys(etiquettes.values(), "validation"),
    )


DIALOGUE = _transcription(
    ("Andry", "Bon, il reste le bug de connexion."),
    ("Andry", "Fanja, tu peux corriger ce bug d'ici mercredi ?"),
    ("Fanja", "Oui, d'ici mercredi c'est faisable."),
    ("Hery", "Pour les maquettes, je m'en occupe, avant le 10 décembre."),
    ("Andry", "La démo est vendredi. Je l'envoie aujourd'hui, ou demain."),
    ("Andry", "Quelqu'un devra mettre à jour la liste des arrêts."),
)


# --- Complétion ----------------------------------------------------------------------------


def test_completion_par_le_prenom_interpelle():
    tache = Tache(description="Corriger le bug", extrait_source=(
        "Fanja, tu peux corriger ce bug d'ici mercredi ? Fanja : Oui, d'ici mercredi c'est "
        "faisable."))
    complete = completer_tache(tache, DIALOGUE, REUNION)
    assert complete.responsable == "Fanja"
    assert complete.echeance == date(2026, 12, 2)
    assert complete.echeance_texte == "d'ici mercredi"


def test_completion_par_le_locuteur_qui_s_engage():
    tache = Tache(description="Maquettes", extrait_source="je m'en occupe, avant le 10 décembre")
    complete = completer_tache(tache, DIALOGUE, REUNION)
    assert (complete.responsable, complete.echeance) == ("Hery", date(2026, 12, 10))
    assert complete.echeance_texte == "10 décembre"


def test_completion_ne_choisit_pas_entre_deux_dates():
    tache = Tache(description="Invitation",
                  extrait_source="La démo est vendredi. Je l'envoie aujourd'hui, ou demain.")
    complete = completer_tache(tache, DIALOGUE, REUNION)
    assert complete.echeance is None and complete.responsable is None


def test_completion_sans_personne_designee():
    tache = Tache(description="Liste des arrêts",
                  extrait_source="Quelqu'un devra mettre à jour la liste des arrêts.")
    complete = completer_tache(tache, DIALOGUE, REUNION)
    assert complete.responsable is None and complete.echeance is None


def test_completion_garde_le_responsable_du_llm_et_recalcule_la_date():
    tache = Tache(description="Corriger le bug", responsable="Andry",
                  echeance=date(2026, 12, 3), echeance_texte="d'ici mercredi",
                  extrait_source="Fanja, tu peux corriger ce bug d'ici mercredi ?")
    complete = completer_tache(tache, DIALOGUE, REUNION)
    assert complete.responsable == "Andry"
    assert complete.echeance == date(2026, 12, 2)


def test_completion_d_un_extrait_introuvable():
    tache = Tache(description="Inventée", extrait_source="Rien de tel n'a été dit en réunion.")
    assert completer_tache(tache, DIALOGUE, REUNION) == tache


def test_completion_quand_l_interpelle_n_est_pas_celui_qui_s_engage():
    t = _transcription(
        ("Andry", "Fanja, le serveur a redémarré quand ?"),
        ("Fanja", "Hier soir, je crois."),
        ("Andry", "Il faut vérifier les journaux avant vendredi. Je m'en occupe."),
    )
    tache = Tache(description="Vérifier les journaux", extrait_source=(
        "Fanja, le serveur a redémarré quand ? Hier soir, je crois. Il faut vérifier les "
        "journaux avant vendredi. Je m'en occupe."))
    complete = completer_tache(tache, t, REUNION)
    assert complete.responsable is None  # Fanja ou Andry : on ne tranche pas
    assert complete.echeance == date(2026, 12, 4)


@pytest.mark.parametrize(("texte", "attendu"), [
    ("Fanja, tu peux corriger ce bug ?", True),
    ("Fanja tu peux corriger ce bug ?", True),  # Whisper oublie souvent la virgule
    ("Alors Fanja, c'est faisable ?", True),
    ("Tu peux le faire d'ici mercredi, Fanja ?", True),
    ("Il faudra former Fanja et son équipe.", False),
    ("On attend la réponse de Fanja, mardi.", False),
    ("Merci Fanja.", False),
])
def test_prenom_interpelle_ou_seulement_cite(texte, attendu):
    from compte_rendu.extraction.completion import _interpelle

    assert _interpelle("Fanja", texte) is attendu


def test_completion_quand_la_tache_change_de_main():
    t = _transcription(
        ("Andry", "Fanja, tu peux appeler le fournisseur jeudi ?"),
        ("Fanja", "Jeudi je ne suis pas là."),
        ("Andry", "Bon, Hery s'en charge alors."),
    )
    tache = Tache(description="Appeler le fournisseur", extrait_source=(
        "Fanja, tu peux appeler le fournisseur jeudi ? Jeudi je ne suis pas là. Bon, Hery "
        "s'en charge alors."))
    participants = ["Andry", "Fanja", "Hery"]
    assert completer_tache(tache, t, REUNION, participants).responsable is None


def test_un_prenom_seulement_cite_ne_sert_pas_de_responsable():
    t = _transcription(("Andry", "Il faudra former Fanja et son équipe sur le logiciel."))
    tache = Tache(description="Former Fanja", extrait_source="Il faudra former Fanja et son équipe")
    assert completer_tache(tache, t, REUNION).responsable is None


def test_un_prenom_seulement_deduit_ne_sert_pas_de_responsable():
    t = DIALOGUE.model_copy(update={"origine_noms": dict.fromkeys(DIALOGUE.noms_locuteurs,
                                                                  "deduction")})
    tache = Tache(description="Maquettes", extrait_source="je m'en occupe")
    assert completer_tache(tache, t, REUNION).responsable is None


# --- Appariement et scores -----------------------------------------------------------------


def test_similarite_et_personnes():
    assert similarite("Corriger le bug Android", "corriger le bug de connexion") > 0.5
    assert similarite("Faire les affiches", "Réserver la salle") == 0
    assert meme_personne("Fanja", "fanja Rakoto") and not meme_personne("Fanja", "Hery")


def test_annotations_contre_elles_memes():
    r = charger_exemple("reunion_01")
    ev = evaluer(r.compte_rendu, r.compte_rendu, r.transcription)
    assert (ev.taches.precision, ev.taches.rappel, ev.taches.f1) == (1, 1, 1)
    assert ev.responsable.invente == ev.echeance.invente == 0
    assert ev.fidelite.taux == 1


def test_champs_inventes_manquants_et_faux():
    r = charger_exemple("reunion_01")
    taches = r.compte_rendu.taches
    sortie = r.compte_rendu.model_copy(update={"taches": [
        taches[0].model_copy(update={"responsable": None}),             # manquant
        taches[1].model_copy(update={"echeance": date(2026, 12, 11)}),  # faux
        taches[3].model_copy(update={"responsable": "Hery"}),           # inventé
    ]})
    ev = evaluer(r.compte_rendu, sortie, r.transcription)
    assert (ev.taches.apparies, ev.taches.produits, ev.taches.attendus) == (3, 3, 4)
    assert (ev.responsable.manquant, ev.responsable.invente, ev.responsable.exact) == (1, 1, 1)
    assert (ev.echeance.faux, ev.echeance.exact, ev.echeance.juste_vide) == (1, 1, 1)


def test_une_tache_n_est_appariee_qu_une_fois():
    r = charger_exemple("reunion_01")
    doublon = r.compte_rendu.taches[0]
    paires = apparier([doublon], [doublon, doublon], r.transcription)
    assert len(paires) == 1


def test_fidelite_extrait_introuvable():
    r = charger_exemple("reunion_01")
    sortie = CompteRendu(contexte="", points_discutes=[], decisions=[
        Decision(description="Inventée", extrait_source="On part sur une fusée vers Mars."),
    ], taches=[Tache(description="Sans extrait")])
    ev = evaluer(r.compte_rendu, sortie, r.transcription)
    assert (ev.fidelite.introuvable, ev.fidelite.sans_extrait, ev.fidelite.taux) == (1, 1, 0)


# --- Baseline ------------------------------------------------------------------------------


def test_baseline_du_lexique():
    cr = compte_rendu_par_lexique(DIALOGUE, REUNION, ["Andry", "Fanja", "Hery"])
    taches = {t.extrait_source: t for t in cr.taches}
    fanja = taches["Fanja, tu peux corriger ce bug d'ici mercredi ?"]
    assert (fanja.responsable, fanja.echeance) == ("Fanja", date(2026, 12, 2))
    assert all(t.description == t.extrait_source for t in cr.taches)


@pytest.mark.parametrize("identifiant", ["reunion_01", "reunion_04"])
def test_baseline_n_invente_rien_sur_le_corpus(identifiant):
    r = charger_exemple(identifiant)
    cr = compte_rendu_par_lexique(r.transcription, r.date_reunion, r.participants)
    ev = evaluer(r.compte_rendu, cr, r.transcription)
    assert ev.fidelite.taux == 1  # la baseline cite toujours une phrase de la transcription
    assert ev.responsable.invente == ev.echeance.invente == 0


def test_completer_un_compte_rendu():
    r = charger_exemple("reunion_01")
    vide = r.compte_rendu.model_copy(update={"taches": [
        t.model_copy(update={"responsable": None, "echeance": None, "echeance_texte": None})
        for t in r.compte_rendu.taches
    ]})
    complete = completer(vide, r.transcription, r.date_reunion, r.participants)
    assert [t.echeance for t in complete.taches][:3] == [
        date(2026, 12, 2), date(2026, 12, 10), date(2026, 11, 30)]
    assert complete.taches[3].responsable is None and complete.taches[3].echeance is None


def test_variante_sur_transcription_manuelle(tmp_path):
    from compte_rendu.evaluation.campagne import Cas, chemin_sortie, sur_transcription_manuelle

    reference = _transcription(("Andry", "Fanja, tu peux corriger ce bug ?"))
    cas = Cas("reelle_09", "Essai", None, [], DIALOGUE,
              CompteRendu(contexte="", points_discutes=[], decisions=[], taches=[]),
              source_transcription="Whisper small", transcription_reference=reference)
    (manuel,) = sur_transcription_manuelle([cas])
    assert manuel.transcription is reference and manuel.transcription_reference is reference
    assert manuel.source_transcription == "transcription manuelle"
    assert chemin_sortie(manuel, "qwen2.5:3b", True, tmp_path).name == \
        "reelle_09-manuelle-qwen2.5-3b-indices.json"
    assert chemin_sortie(cas, "qwen2.5:3b", True, tmp_path).name == \
        "reelle_09-qwen2.5-3b-indices.json"


def test_responsable_designe_par_sa_voix():
    """Sans prénom connu, le LLM peut écrire « Locuteur 2 » : on vérifie la voix contre la piste
    annotée (responsable_piste) au lieu de compter un prénom inventé."""
    repliques = [("Locuteur 1", "Qui contacte le lycée ?"),
                 ("Locuteur 2", "Moi, je contacte le lycée."),
                 ("Locuteur 1", "Il faudra aussi des affiches.")]
    segments = [Segment(debut=5 * i, fin=5 * i + 4, texte=texte, locuteur=qui)
                for i, (qui, texte) in enumerate(repliques)]
    t = Transcription(fichier_audio="a.wav", modele="small", langue="fr", duree_audio=15.0,
                      segments=segments)
    reference = CompteRendu(contexte="", points_discutes=[], decisions=[], taches=[
        Tache(description="Contacter le lycée", extrait_source="Moi, je contacte le lycée."),
        Tache(description="Faire des affiches", extrait_source="Il faudra aussi des affiches."),
    ])

    def sortie(*responsables):
        return reference.model_copy(update={"taches": [
            x.model_copy(update={"responsable": r})
            for x, r in zip(reference.taches, responsables, strict=True)]})

    pistes = ["124", None]  # personne n'a pris les affiches
    association = {"Locuteur 1": "097", "Locuteur 2": "124"}
    ev = evaluer(reference, sortie("Locuteur 2", "Locuteur 1"), t, pistes=pistes,
                 association=association)
    assert (ev.responsable.voix_juste, ev.responsable.invente) == (1, 1)
    assert [d[0] for d in ev.detail_champs] == ["voix juste", "invente"]

    ev = evaluer(reference, sortie("Locuteur 1", None), t, pistes=pistes, association=association)
    assert (ev.responsable.voix_fausse, ev.responsable.juste_vide) == (1, 1)
    assert ev.responsable.total == 2

    # Un prénom reste comparé comme un prénom, même si la voix est annotée.
    ev = evaluer(reference, sortie("Haingo", None), t, pistes=pistes, association=association)
    assert ev.responsable.invente == 1


def test_association_sur_transcription_manuelle():
    from compte_rendu.evaluation.campagne import Cas, sur_transcription_manuelle

    reference = Transcription(fichier_audio="r.txt", modele="référence", langue="fr",
                              duree_audio=9.0, segments=[
                                  Segment(debut=0, fin=4, texte="Bonjour.", locuteur="097"),
                                  Segment(debut=5, fin=9, texte="Salut.", locuteur="124")])
    cas = Cas("reelle_09", "Essai", None, [], DIALOGUE,
              CompteRendu(contexte="", points_discutes=[], decisions=[], taches=[]),
              transcription_reference=reference, association={"Locuteur 1": "124"})
    (manuel,) = sur_transcription_manuelle([cas])
    assert manuel.association == {"097": "097", "124": "124"}


def test_paires_relues():
    from compte_rendu.evaluation.extraction import paires_relues

    attendus = [Tache(description="Réserver la salle"), Tache(description="Contacter les invités")]
    produits = [Tache(description="Réservation", extrait_source="a"),
                Tache(description="Réservation", extrait_source="b"),  # doublon : en trop
                Tache(description="Lister les tâches", extrait_source="c")]
    jugements = {("Réservation", "a"): 0, ("Réservation", "b"): 0, ("Lister les tâches", "c"): None}
    paires = paires_relues(attendus, produits, jugements)
    assert [(p.attendu, p.produit, p.lien) for p in paires] == [(0, 0, "relu")]
    del jugements[("Lister les tâches", "c")]
    assert paires_relues(attendus, produits, jugements) is None  # pas tout relu


def test_relecture_a_l_aveugle(tmp_path, monkeypatch):
    from compte_rendu.evaluation import campagne as cp

    t = _transcription(("Andry", "Fanja, tu peux réserver la salle ?"),
                       ("Fanja", "Oui, je réserve la salle."))
    reference = CompteRendu(contexte="", points_discutes=[], decisions=[], taches=[
        Tache(description="Réserver une salle au Palais des congrès pour les deux jours",
              responsable="Fanja", extrait_source="Oui, je réserve la salle.")])
    cas = cp.Cas("reelle_09", "Essai", None, ["Andry", "Fanja"], t, reference)
    sortie = CompteRendu(contexte="", points_discutes=[], decisions=[], taches=[
        Tache(description="Salle", extrait_source="Fanja, tu peux réserver la salle ?")])
    monkeypatch.setattr(cp, "sortie_llm", lambda *a, **k: cp.SortieLLM(sortie, 1.0))

    class Reglages:
        ollama_model = "essai"

    chemin = tmp_path / "relu.json"
    campagne = cp.lancer([cas], "reelles", Reglages(), sans_indices=False)
    paquet = cp.paquet_relecture(campagne, chemin)
    elements = paquet["reunions"]["reelle_09"]["taches"]
    assert {x["description"] for x in elements} >= {"Salle"}  # chaque élément une seule fois
    assert len(elements) == len({(x["description"], x["extrait_source"]) for x in elements})
    assert all(x["annotation"] == cp.A_RELIRE for x in elements)
    assert "llm" not in json.dumps(paquet) and "lexique" not in json.dumps(paquet)
    chemin.write_text(json.dumps(paquet), encoding="utf-8")
    assert cp.charger_relecture(chemin)["reelle_09"]["taches"] == {}  # rien de relu

    for x in elements:
        x["annotation"] = 0 if x["description"] == "Salle" else None
    chemin.write_text(json.dumps(paquet), encoding="utf-8")
    relecture = cp.charger_relecture(chemin)
    refait = cp.paquet_relecture(campagne, chemin)  # les jugements sont gardés
    assert [x["annotation"] for x in refait["reunions"]["reelle_09"]["taches"]] == \
        [x["annotation"] for x in elements]

    campagne = cp.lancer([cas], "reelles", Reglages(), sans_indices=False, relecture=relecture)
    relu = campagne.total_relu("llm+completion")
    assert (relu.taches.apparies, relu.taches.f1) == (1, 1.0)
    assert relu.responsable.exact == 1  # complété d'après le passage cité
    assert campagne.total_relu("lexique").taches.apparies == 0
    assert "Appariement relu" in cp.rapport_markdown(campagne)
    assert cp.resume_json(campagne)["systemes"]["llm"]["relu"]["taches"]["f1"] == 1.0


def test_reunions_fictives_passees_dans_l_application(tmp_path):
    """Compte rendu rédigé dans l'interface d'après l'audio : comparé aux annotations ; une
    réunion restée sans compte rendu compte comme un échec, pas comme une réunion absente."""
    from compte_rendu.evaluation import campagne as cp

    tours = json.loads((cp.DOSSIER_REUNIONS / "reunion_01/tours_reference.json").read_text("utf-8"))
    for identifiant in ("reunion_01", "reunion_02"):
        r = charger_exemple(identifiant).model_copy(update={"duree_synthese": 60.0})
        if identifiant == "reunion_01":
            r = r.model_copy(update={"transcription": cp.transcription_des_tours(tours)})
        else:
            r = r.model_copy(update={"compte_rendu": None})
        (tmp_path / f"{identifiant}.json").write_text(r.model_dump_json(), encoding="utf-8")

    cas = cp.cas_fictifs_audio(tmp_path)
    assert [c.identifiant for c in cas] == ["reunion_01", "reunion_02"]
    campagne = cp.lancer_application(cas, "fictif-audio")
    bon, echec = campagne.resultats["llm+completion"]
    assert bon.evaluation.taches.f1 == 1 and bon.erreur is None
    assert echec.erreur and echec.evaluation.taches.produits == 0
    assert "lexique" in campagne.resultats
    assert cp.mesures_transcription(cas)[0]["wer"] == 0
