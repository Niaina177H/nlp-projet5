"""Étape 3 : rédaction du compte rendu par le LLM local (Ollama).

La sortie est contrainte par `schema_sortie()` (paramètre `format` d'Ollama), tiré de
`CompteRendu.model_json_schema()`, puis validée par Pydantic : jamais de texte libre parsé à la
main.
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date
from typing import Any

from compte_rendu.config import Settings, get_settings
from compte_rendu.extraction import formater_indices, reperer, resoudre_renvois
from compte_rendu.formats import date_longue
from compte_rendu.schemas import CompteRendu, Transcription

PRESENTATION_INDICES = (
    "Tu reçois la transcription complète et une liste de phrases repérées par mots-clés"
    " (indices).\n"
    "Les indices sont des PISTES à vérifier, pas des certitudes : une phrase peut contenir un"
    " mot-clé\nsans en avoir le sens, et une information peut se trouver dans une phrase non"
    " repérée."
)

PROMPT_SYSTEME = """Tu es un assistant qui rédige des comptes rendus de réunions en français.
{presentation}

RÈGLES ABSOLUES :
- Ne JAMAIS inventer un responsable ou une échéance absents de la réunion → null.
- Rattacher chaque décision et chaque tâche à l'extrait de la transcription
  qui la justifie (extrait_source).
- Une proposition rejetée n'est PAS une décision, elle va dans points_discutes.
- Une action déjà faite ("j'ai déjà envoyé…") n'est PAS une tâche.
- Si une tâche est répétée dans le récapitulatif final, ne la compter qu'une fois.
- Sortie UNIQUEMENT en JSON valide selon le schéma fourni. Pas de texte hors JSON."""


# Un petit modèle répète parfois la même phrase ou la même citation sans jamais fermer la liste ou
# le texte : la réponse atteint alors `num_predict`, le JSON est coupé et tout est perdu. Ces
# limites, plus hautes que toute réponse normale observée, l'obligent à passer au champ suivant.
ELEMENTS_MAX = 20
CARACTERES_MAX = {"contexte": 600, "points_discutes": 400, "description": 300, "responsable": 80,
                  "echeance_texte": 120, "extrait_source": 1200}


def schema_sortie() -> dict[str, Any]:
    """Schéma de `CompteRendu` avec une longueur maximale pour chaque liste et chaque texte. Les
    limites ne valent que pour le LLM : une correction saisie à la main n'est pas limitée."""
    schema = CompteRendu.model_json_schema()
    for objet in (schema, *schema["$defs"].values()):
        for nom, champ in objet["properties"].items():
            if champ.get("type") == "array":
                champ["maxItems"] = ELEMENTS_MAX
            for texte in (champ, champ.get("items", {}), *champ.get("anyOf", [])):
                if texte.get("type") == "string" and nom in CARACTERES_MAX:
                    texte["maxLength"] = CARACTERES_MAX[nom]
    return schema


def sans_repetitions(cr: CompteRendu) -> CompteRendu:
    """Retire les éléments recopiés à l'identique par le LLM (le premier est gardé)."""
    def uniques(elements: list) -> list:
        return [e for i, e in enumerate(elements) if e not in elements[:i]]

    return cr.model_copy(update={"points_discutes": uniques(cr.points_discutes),
                                 "decisions": uniques(cr.decisions),
                                 "taches": uniques(cr.taches)})


def prompt_systeme(indices: bool = True) -> str:
    presentation = PRESENTATION_INDICES if indices else "Tu reçois la transcription complète."
    return PROMPT_SYSTEME.format(presentation=presentation)


def construire_prompt(
    transcription: Transcription,
    indices_texte: str,
    date_reunion: date | None = None,
    participants: Sequence[str] = (),
) -> str:
    entete = []
    if date_reunion:
        # Sans la date, « d'ici mercredi » ne peut pas devenir une échéance AAAA-MM-JJ.
        entete.append(f"Date de la réunion : {date_longue(date_reunion)} ({date_reunion})")
    if participants:
        entete.append(f"Participants : {', '.join(participants)}")
    entete = "\n".join(entete) + "\n\n" if entete else ""
    return f"""{entete}TRANSCRIPTION COMPLÈTE :
{transcription.texte_avec_locuteurs()}

{indices_texte}

Produis le compte rendu en JSON selon le schéma."""


def generer_compte_rendu(
    transcription: Transcription,
    settings: Settings | None = None,
    date_reunion: date | None = None,
    participants: Sequence[str] = (),
    indices: bool = True,
) -> CompteRendu:
    """`indices=False` : sans les phrases repérées par le lexique (comparaison pour le rapport)."""
    import ollama

    s = settings or get_settings()
    indices_texte = formater_indices(reperer(transcription)) if indices else ""

    # host : l'adresse vérifiée par config.py (locale uniquement). trust_env=False : pas de proxy
    # système entre l'application et Ollama.
    client = ollama.Client(host=s.ollama_host, trust_env=False)
    reponse = client.chat(
        model=s.ollama_model,
        messages=[
            {"role": "system", "content": prompt_systeme(indices)},
            {
                "role": "user",
                "content": construire_prompt(
                    transcription, indices_texte, date_reunion, participants
                ),
            },
        ],
        format=schema_sortie(),
        options={
            "num_thread": s.ollama_num_thread,
            "num_ctx": s.ollama_num_ctx,
            "num_predict": s.ollama_num_predict,
            "temperature": 0,
        },
        keep_alive=s.ollama_keep_alive,
    )
    contenu = reponse.message.content or ""
    try:
        cr = CompteRendu.model_validate_json(contenu)
    except ValueError as erreur:
        raise RuntimeError(
            f"Le LLM a renvoyé un compte rendu invalide : {erreur}\nDébut : {contenu[:300]}"
        ) from erreur
    cr = sans_repetitions(cr)
    return resoudre_renvois(cr, transcription) if indices else cr


def rediger_compte_rendu(
    transcription: Transcription,
    settings: Settings | None = None,
    date_reunion: date | None = None,
    participants: Sequence[str] = (),
) -> CompteRendu:
    """Ce que fait l'application : le LLM rédige avec les indices du lexique, puis les
    responsables et les échéances sont complétés d'après les passages qu'il cite
    (extraction/completion.py). Le LLM de 3 milliards de paramètres laisse souvent ces champs
    vides alors que le passage cité les donne."""
    from compte_rendu.extraction.completion import completer

    cr = generer_compte_rendu(transcription, settings, date_reunion, participants)
    return completer(cr, transcription, date_reunion, participants)
