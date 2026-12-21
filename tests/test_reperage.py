import pytest

from compte_rendu.extraction import (
    charger_lexique,
    decouper_phrases,
    formater_indices,
    normaliser_recherche,
    reperer,
    resoudre_renvois,
)
from compte_rendu.schemas import CompteRendu, Decision, Segment, Tache, Transcription

DIALOGUE = (
    "Réunion du mardi 18 novembre 2026. Sarah : On doit finir la maquette de l'application. "
    "Marc, tu peux t'en charger pour vendredi ? Marc : Oui, je la termine pour vendredi. "
    "Sarah : Il faudrait aussi mettre à jour la documentation, mais on verra qui s'en occupe. "
    "Marc : D'accord. On garde PostgreSQL ou on passe à SQLite ? "
    "Sarah : On passe à SQLite, c'est décidé."
)


def _par_debut(indices, debut):
    return next(i for i in indices if i.phrase.startswith(debut))


def test_lexique_complet():
    lexique = charger_lexique()
    assert {"decision", "tache", "echeance", "sans_responsable", "rejet"} <= set(lexique)
    for categorie in lexique.values():
        assert categorie.nom and categorie.consigne and categorie.recherches


def test_normalisation_accents_apostrophes():
    assert normaliser_recherche("  C’est  DÉCIDÉ ") == "c'est decide"


def test_dialogue_etiquete():
    indices = reperer(DIALOGUE)
    marc = _par_debut(indices, "Marc, tu peux")
    assert {"tache", "echeance"} <= set(marc.reperes)

    doc = _par_debut(indices, "Sarah : Il faudrait")
    assert {"tache", "en_suspens", "sans_responsable"} <= set(doc.reperes)
    # « on verra qui s'en occupe » : « s'en occupe » ne désigne personne ici.
    assert "attribution" not in doc.reperes

    sqlite = _par_debut(indices, "Sarah : On passe à SQLite")
    assert "decision" in sqlite.reperes


def test_une_question_n_est_pas_une_decision():
    assert reperer("On garde PostgreSQL ou on passe à SQLite ?") == []
    # Une demande sous forme de question reste une tâche.
    (indice,) = reperer("Tu peux valider le devis ?")
    assert "tache" in indice.reperes and "decision" not in indice.reperes


def test_mots_entiers_seulement():
    # « validé » ne doit pas être trouvé dans « validation », ni « acté » dans « contacté ».
    assert reperer("La validation du contrat. Il a contacté le client.") == []


def test_accents_absents_dans_la_transcription():
    (indice,) = reperer("Bon, c'est decide, on part sur la version deux.")
    assert "decision" in indice.reperes


@pytest.mark.parametrize(
    "phrase",
    [
        "Tu me l'envoies d'ici jeudi.",
        "On rend le rapport le 3 décembre.",
        "Ce sera prêt dans deux semaines.",
        "Livraison prévue le 05/12.",
    ],
)
def test_echeances(phrase):
    (indice,) = reperer(phrase)
    assert "echeance" in indice.reperes


def test_chiffres_sans_faux_positif():
    (indice,) = reperer("Le devis est à 1 500 000 ariary, soit 20 % de plus.")
    assert "chiffre" in indice.reperes
    assert reperer("Il a lu 2 articles.") == []


def test_phrase_coupee_entre_deux_segments():
    t = Transcription(
        fichier_audio="a.wav", modele="small", langue="fr", duree_audio=10,
        segments=[
            Segment(debut=0.0, fin=2.0, texte=" Bonjour à tous."),
            Segment(debut=2.0, fin=4.0, texte=" Marc, tu peux t'en charger"),
            Segment(debut=4.0, fin=5.0, texte=" pour vendredi ?"),
        ],
    )
    phrases = decouper_phrases(t)
    assert phrases[1] == ("Marc, tu peux t'en charger pour vendredi ?", 2.0)
    (indice,) = reperer(t)
    assert indice.numero == 2 and indice.debut == 2.0
    assert {"tache", "echeance"} <= set(indice.reperes)


def test_formatage_pour_le_prompt():
    texte = formater_indices(reperer(DIALOGUE))
    assert "Signification des étiquettes" in texte
    assert "aucun responsable : " in texte
    assert "rejet" not in texte  # seules les étiquettes présentes sont expliquées
    assert formater_indices([]) == ""


def test_renvois_aux_numeros_des_indices():
    texte = "Bonjour à tous. Marc, tu peux t'en charger pour vendredi ? Oui. On garde la salle B."
    cr = CompteRendu(
        contexte="Essai", points_discutes=[],
        decisions=[Decision(description="Salle B", extrait_source="[4]")],
        taches=[
            Tache(description="Charge", extrait_source="[2], [3]"),
            Tache(description="Recopie", extrait_source="[2] (Tâche, Échéance) Marc, tu peux"),
            Tache(description="Hors liste", extrait_source="[99]"),
            Tache(description="Normale", extrait_source="On garde la salle B."),
        ],
    )
    resolu = resoudre_renvois(cr, texte)
    assert resolu.decisions[0].extrait_source == "On garde la salle B."
    assert [t.extrait_source for t in resolu.taches] == [
        "Marc, tu peux t'en charger pour vendredi ? Oui.",
        "Marc, tu peux",
        "[99]",
        "On garde la salle B.",
    ]
    assert resoudre_renvois(resolu, texte) == resolu
