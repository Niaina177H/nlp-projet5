"""Évaluation pour le rapport.

- wer : taux d'erreur de transcription par rapport à la transcription de référence.
- extraction des tâches : précision / rappel par rapport à data/reunions/<id>/annotations.json,
  en comptant à part les responsables et échéances inventés.
- fidélité des synthèses : décisions et points rattachés ou non à la transcription.
"""

from compte_rendu.evaluation.wer import detail_wer, normaliser, wer

__all__ = ["detail_wer", "normaliser", "wer"]
