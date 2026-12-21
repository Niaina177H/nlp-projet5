"""Correction à la main du texte reconnu, segment par segment (étape Transcription)."""

from __future__ import annotations

from collections.abc import Sequence

from compte_rendu.schemas import Segment, Transcription


def corriger_textes(transcription: Transcription, textes: Sequence[str | None]) -> Transcription:
    """La transcription avec un texte par segment, dans l'ordre. Un texte vide supprime le segment
    (phrase inventée par Whisper sur un silence, par exemple). L'instant et le locuteur ne changent
    pas ; l'horodatage mot par mot d'un segment corrigé est retiré, il ne correspond plus."""
    if len(textes) != len(transcription.segments):
        raise ValueError("Il faut un texte par segment de la transcription.")
    segments: list[Segment] = []
    corrections = 0
    for segment, texte in zip(transcription.segments, textes, strict=True):
        propre = " ".join((texte or "").split())
        if propre == " ".join(segment.texte.split()):
            segments.append(segment)
            continue
        corrections += 1
        if propre:
            segments.append(segment.model_copy(update={"texte": propre, "mots": None}))
    if not segments:
        raise ValueError("Toutes les phrases sont vides : la transcription n'est pas modifiée.")
    if not corrections:
        return transcription
    return transcription.model_copy(update={
        "segments": segments, "corrections": transcription.corrections + corrections,
    })
