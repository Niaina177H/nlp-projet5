"""Requête envoyée à Ollama, vérifiée avec un faux client (aucun modèle chargé)."""

import json
import sys
import types

from compte_rendu.config import Settings
from compte_rendu.schemas import CompteRendu, Decision, Segment, Tache, Transcription
from compte_rendu.synthese import (
    CARACTERES_MAX,
    ELEMENTS_MAX,
    generer_compte_rendu,
    sans_repetitions,
    schema_sortie,
)

REPONSE = {
    "titre": "Point hebdomadaire", "contexte": "Réunion d'équipe.", "participants": [],
    "points_discutes": ["Planning"], "decisions": [], "taches": [],
}


def _faux_ollama(monkeypatch, appels):
    class Client:
        def __init__(self, host, trust_env):
            appels.append({"host": host, "trust_env": trust_env})

        def chat(self, **kwargs):
            appels.append(kwargs)
            return types.SimpleNamespace(
                message=types.SimpleNamespace(content=json.dumps(REPONSE)))

    monkeypatch.setitem(sys.modules, "ollama", types.SimpleNamespace(Client=Client))


def test_options_de_la_requete(monkeypatch):
    appels = []
    _faux_ollama(monkeypatch, appels)
    s = Settings(ollama_num_thread=2, ollama_num_ctx=4096, ollama_num_predict=1000)
    t = Transcription(fichier_audio="a.wav", modele="small", langue="fr", duree_audio=5.0,
                      segments=[Segment(debut=0.0, fin=5.0, texte="On valide le planning.")])

    cr = generer_compte_rendu(t, s, indices=False)

    assert cr.points_discutes == ["Planning"]
    assert appels[0] == {"host": s.ollama_host, "trust_env": False}
    options = appels[1]["options"]
    assert options["num_predict"] == 1000  # plafond : un modèle qui boucle s'arrête
    assert (options["num_thread"], options["num_ctx"], options["temperature"]) == (2, 4096, 0)
    assert appels[1]["keep_alive"] == s.ollama_keep_alive


def test_schema_impose_au_llm_est_borne():
    """Sans limite, un modèle qui se répète remplit toute la réponse et le JSON est coupé."""
    schema = schema_sortie()
    for liste in ("points_discutes", "decisions", "taches"):
        assert schema["properties"][liste]["maxItems"] == ELEMENTS_MAX
    point = schema["properties"]["points_discutes"]["items"]
    assert point["maxLength"] == CARACTERES_MAX["points_discutes"]
    tache = schema["$defs"]["Tache"]["properties"]
    assert tache["extrait_source"]["anyOf"] == [
        {"type": "string", "maxLength": CARACTERES_MAX["extrait_source"]}, {"type": "null"}]
    assert tache["echeance"]["anyOf"][0] == {"type": "string", "format": "date"}
    # Le modèle de données n'est pas limité : une correction à la main peut être plus longue.
    assert "maxItems" not in CompteRendu.model_json_schema()["properties"]["taches"]


def test_repetitions_du_llm_retirees():
    cr = CompteRendu(
        contexte="", points_discutes=["Budget", "Planning", "Budget", "Budget"],
        decisions=[Decision(description="Acheter"), Decision(description="Acheter")],
        taches=[Tache(description="Appeler", responsable="Rado"), Tache(description="Appeler")],
    )
    propre = sans_repetitions(cr)
    assert propre.points_discutes == ["Budget", "Planning"]
    assert len(propre.decisions) == 1
    assert len(propre.taches) == 2  # responsables différents : ce n'est pas une recopie
