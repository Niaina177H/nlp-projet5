"""Système de référence (baseline) : le lexique et des règles, sans LLM.

Chaque phrase que le lexique étiquette « tâche » devient une tâche, chaque phrase « décision »
une décision, sauf si la phrase est aussi étiquetée « proposition rejetée ». La description est
la phrase elle-même. Responsable et échéance : les règles de la complétion (completion.py),
appliquées à la phrase et à son locuteur.

C'est ce que ferait un système à mots-clés : il sert de point de comparaison pour le LLM.
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date

from compte_rendu.extraction.completion import (
    Morceau,
    echeance_du_passage,
    responsable_du_passage,
)
from compte_rendu.extraction.reperage import decouper_phrases, reperer
from compte_rendu.schemas import CompteRendu, Decision, Tache, Transcription


def compte_rendu_par_lexique(
    transcription: Transcription,
    date_reunion: date | None = None,
    participants: Sequence[str] = (),
) -> CompteRendu:
    taches: list[Tache] = []
    decisions: list[Decision] = []
    for segment in transcription.segments:
        for phrase, _ in decouper_phrases(segment.texte):
            reperes = {cle for indice in reperer(phrase) for cle in indice.reperes}
            if not reperes or "rejet" in reperes:
                continue
            if "tache" in reperes:
                morceaux = [Morceau(segment.locuteur, phrase)]
                echeance = echeance_du_passage(morceaux, date_reunion) if date_reunion else None
                taches.append(Tache(
                    description=phrase,
                    responsable=responsable_du_passage(morceaux, transcription, participants),
                    echeance=echeance[0] if echeance else None,
                    echeance_texte=echeance[1] if echeance else None,
                    extrait_source=phrase,
                ))
            if "decision" in reperes:
                decisions.append(Decision(description=phrase, extrait_source=phrase))
    return CompteRendu(contexte="", points_discutes=[], decisions=decisions, taches=taches)
