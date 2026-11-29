"""Étape 3 : compte rendu (contexte, points discutés, décisions) généré par un LLM local.

Appels à Ollama uniquement (CR_OLLAMA_HOST, forcément local). La sortie est contrainte par
le schéma JSON de `compte_rendu.schemas.CompteRendu` puis validée par Pydantic.
"""
