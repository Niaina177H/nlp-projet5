"""Diarisation : alignement des mots sur les tours de parole et prénoms des locuteurs.

Ces tests n'utilisent pas les modèles : les tours de parole sont donnés à la main.
"""

from compte_rendu.diarisation import Tour, associer_par_voix, attribuer_locuteurs, deduire_noms
from compte_rendu.schemas import Mot, Segment, Transcription


def _transcription(segments: list[Segment]) -> Transcription:
    return Transcription(
        fichier_audio="a.wav", modele="small", langue="fr", duree_audio=20, segments=segments
    )


def _mots(*mots: tuple[float, float, str]) -> list[Mot]:
    return [Mot(debut=d, fin=f, texte=t) for d, f, t in mots]


def _dialogue(*tours: tuple[str, str]) -> Transcription:
    """Transcription déjà diarisée : une liste de (locuteur, texte)."""
    return _transcription(
        [
            Segment(debut=i, fin=i + 1, texte=texte, locuteur=locuteur)
            for i, (locuteur, texte) in enumerate(tours)
        ]
    )


# --- Alignement --------------------------------------------------------------------------


def test_segment_coupe_au_changement_de_locuteur():
    # Whisper a mis la question et la réponse dans le même segment.
    t = _transcription([
        Segment(
            debut=0.0, fin=4.0, texte="Tu peux d'ici mercredi ? Oui.",
            mots=_mots((0.0, 0.5, " Tu"), (0.5, 0.9, " peux"), (0.9, 1.5, " d'ici"),
                       (1.5, 2.4, " mercredi ?"), (3.0, 3.5, " Oui.")),
        )
    ])
    tours = [Tour(0.0, 2.5, locuteur=7), Tour(2.8, 4.0, locuteur=3)]
    resultat = attribuer_locuteurs(t, tours)

    assert [(s.locuteur, s.texte) for s in resultat.segments] == [
        ("Locuteur 1", "Tu peux d'ici mercredi ?"),
        ("Locuteur 2", "Oui."),
    ]
    assert resultat.segments[1].debut == 3.0
    # Le texte entier ne change pas : le WER reste le même.
    assert resultat.texte == "Tu peux d'ici mercredi ? Oui."


def test_un_mot_n_est_jamais_coupe_entre_deux_locuteurs():
    # Whisper horodate « c'est » en deux morceaux ; la frontière du tour tombe entre les deux.
    t = _transcription([
        Segment(
            debut=0.0, fin=3.0, texte="Bon, c'est peut-être ça.",
            mots=_mots((0.0, 0.8, " Bon,"), (0.8, 0.9, " c"), (0.9, 1.5, "'est"),
                       (1.4, 2.0, " peut"), (2.0, 3.0, "-être ça.")),
        )
    ])
    tours = [Tour(0.0, 1.0, locuteur=0), Tour(1.0, 3.0, locuteur=1)]
    resultat = attribuer_locuteurs(t, tours)

    # Seul « c » tombe dans le premier tour ; « c'est » recouvre surtout le second et le suit.
    assert [(s.locuteur, s.texte) for s in resultat.segments] == [
        ("Locuteur 1", "Bon,"),
        ("Locuteur 2", "c'est peut-être ça."),
    ]
    assert resultat.texte == "Bon, c'est peut-être ça."


def test_diariser_a_nouveau_recolle_les_mots_coupes():
    # Une diarisation précédente a coupé « c'est » entre deux segments.
    t = _transcription([
        Segment(debut=0.0, fin=1.0, texte="Bon, c", locuteur="Locuteur 1",
                mots=_mots((0.0, 0.8, " Bon,"), (0.8, 1.0, " c"))),
        Segment(debut=1.0, fin=2.0, texte="'est ça.", locuteur="Locuteur 2",
                mots=_mots((1.0, 1.4, "'est"), (1.4, 2.0, " ça."))),
    ])
    resultat = attribuer_locuteurs(t, [Tour(0.0, 2.0, locuteur=0)])
    assert [(s.locuteur, s.texte) for s in resultat.segments] == [("Locuteur 1", "Bon, c'est ça.")]


def test_etiquettes_dans_l_ordre_d_apparition():
    t = _transcription([
        Segment(debut=0, fin=1, texte="A"), Segment(debut=1, fin=2, texte="B"),
        Segment(debut=2, fin=3, texte="C"),
    ])
    tours = [Tour(0, 1, 5), Tour(1, 2, 0), Tour(2, 3, 5)]
    assert [s.locuteur for s in attribuer_locuteurs(t, tours).segments] == [
        "Locuteur 1", "Locuteur 2", "Locuteur 1",
    ]


def test_mot_hors_de_tout_tour_prend_le_locuteur_voisin():
    t = _transcription([
        Segment(debut=0, fin=3, texte="Bon alors",
                mots=_mots((0.0, 0.4, " Bon"), (2.6, 3.0, " alors"))),
    ])
    # « alors » tombe dans un silence de la diarisation, à plus d'une seconde du tour.
    resultat = attribuer_locuteurs(t, [Tour(0.0, 0.5, 2)])
    assert [(s.locuteur, s.texte) for s in resultat.segments] == [("Locuteur 1", "Bon alors")]


def test_sans_horodatage_des_mots_un_locuteur_par_segment():
    t = _transcription([Segment(debut=0, fin=4, texte="Phrase entière.")])
    resultat = attribuer_locuteurs(t, [Tour(0, 1, 0), Tour(1, 4, 1)])
    assert [(s.locuteur, s.texte) for s in resultat.segments] == [("Locuteur 1", "Phrase entière.")]


def test_texte_avec_locuteurs():
    t = _dialogue(("Locuteur 1", "Bonjour."), ("Locuteur 1", "On commence ?"),
                  ("Locuteur 2", "Oui."))
    t = t.model_copy(update={"noms_locuteurs": {"Locuteur 1": "Andry"}})
    assert t.texte_avec_locuteurs() == "Andry : Bonjour. On commence ?\nLocuteur 2 : Oui."
    assert t.texte == "Bonjour. On commence ? Oui."


# --- Échantillons de voix ----------------------------------------------------------------


def test_associer_par_voix():
    locuteurs = {"Locuteur 1": [1.0, 0.1], "Locuteur 2": [0.1, 1.0], "Locuteur 3": [-1.0, 0.0]}
    voix = {"Fanja": [0.0, 1.0], "Andry": [1.0, 0.0]}
    # Le locuteur 3 ne ressemble à aucun échantillon : il reste sans nom.
    assert associer_par_voix(locuteurs, voix, seuil=0.8) == {
        "Locuteur 1": "Andry", "Locuteur 2": "Fanja",
    }


def test_un_prenom_ne_sert_qu_une_fois():
    locuteurs = {"Locuteur 1": [1.0, 0.0], "Locuteur 2": [0.95, 0.05]}
    assert associer_par_voix(locuteurs, {"Andry": [1.0, 0.0]}, seuil=0.5) == {
        "Locuteur 1": "Andry"
    }


# --- Déduction d'après le texte ----------------------------------------------------------


def test_interpellation_nomme_celui_qui_repond():
    t = _dialogue(
        ("Locuteur 1", "Fanja, tu peux corriger ce bug d'ici mercredi ?"),
        ("Locuteur 2", "Oui, d'ici mercredi c'est faisable."),
        ("Locuteur 2", "Andry, tu envoies l'invitation ?"),
        ("Locuteur 1", "Oui, je l'envoie aujourd'hui."),
    )
    assert deduire_noms(t) == {"Locuteur 2": "Fanja", "Locuteur 1": "Andry"}


def test_presentation():
    t = _dialogue(("Locuteur 1", "Bonjour, je suis Paul, chef de projet."), ("Locuteur 2", "Ok."))
    assert deduire_noms(t) == {"Locuteur 1": "Paul"}


def test_mots_de_debut_de_phrase_ne_sont_pas_des_prenoms():
    t = _dialogue(
        ("Locuteur 1", "Alors, tu en penses quoi ? Bon, tu verras."),
        ("Locuteur 2", "Oui, vous avez raison."),
        ("Locuteur 1", "D'accord."),
    )
    assert deduire_noms(t) == {}


def test_indices_contradictoires_pas_de_nom():
    t = _dialogue(
        ("Locuteur 1", "Fanja, tu peux ?"), ("Locuteur 2", "Oui."),
        ("Locuteur 1", "Hery, tu peux ?"), ("Locuteur 2", "Euh, oui."),
    )
    # Le locuteur 2 répond une fois à Fanja, une fois à Hery : on ne choisit pas.
    assert deduire_noms(t) == {}


def test_prenom_deja_connu_par_la_voix_et_elimination():
    t = _dialogue(
        ("Locuteur 1", "Mamy, tu configures l'alerte ?"),
        ("Locuteur 2", "Oui, demain matin."),
        ("Locuteur 3", "Je m'en occupe."),
    )
    deja = {"Locuteur 2": "Mamy"}
    # Le locuteur 1 n'est jamais nommé : sans liste des participants, on ne devine pas.
    assert deduire_noms(t, deja=deja) == {}
    # Avec la liste, il reste un seul prénom pour un seul locuteur... mais deux locuteurs restent.
    assert deduire_noms(t, deja=deja, participants=["Mamy", "Voahangy"]) == {}
    deja_2 = {"Locuteur 2": "Mamy", "Locuteur 3": "Haingo"}
    assert deduire_noms(t, deja=deja_2, participants=["Mamy", "Haingo", "Voahangy"]) == {
        "Locuteur 1": "Voahangy"
    }
