"""Rattacher les mots de Whisper aux tours de parole de la diarisation (calcul pur, sans modèle).

Whisper découpe le texte en segments sans savoir qui parle. Un segment peut contenir deux
locuteurs (« … d'ici mercredi ? Oui, c'est faisable. »). On attribue donc chaque mot au tour de
parole qui le recouvre le plus, puis on recoupe les segments à chaque changement de locuteur.
"""

from __future__ import annotations

from dataclasses import dataclass

from compte_rendu.schemas import Mot, Segment, Transcription

# Un mot qui ne recouvre aucun tour prend le tour le plus proche, s'il est à moins de cet écart.
ECART_MAX = 1.0


@dataclass(frozen=True)
class Tour:
    """Tour de parole renvoyé par la diarisation : de `debut` à `fin`, le locuteur n° `locuteur`."""

    debut: float
    fin: float
    locuteur: int


def locuteur_de(debut: float, fin: float, tours: list[Tour]) -> int | None:
    """Locuteur dont le tour recouvre le plus l'intervalle ; à défaut, le tour le plus proche."""
    meilleur, recouvrement_max = None, 0.0
    for tour in tours:
        recouvrement = min(fin, tour.fin) - max(debut, tour.debut)
        if recouvrement > recouvrement_max:
            meilleur, recouvrement_max = tour.locuteur, recouvrement
    if meilleur is not None:
        return meilleur

    milieu = (debut + fin) / 2
    ecarts = [(min(abs(milieu - t.debut), abs(milieu - t.fin)), t.locuteur) for t in tours]
    ecart, locuteur = min(ecarts, default=(None, None))
    return locuteur if ecart is not None and ecart <= ECART_MAX else None


def _combler(numeros: list[int | None]) -> list[int | None]:
    """Un mot sans locuteur prend celui du mot précédent, ou du suivant en début de liste."""
    resultat = list(numeros)
    for i in range(1, len(resultat)):
        if resultat[i] is None:
            resultat[i] = resultat[i - 1]
    for i in range(len(resultat) - 2, -1, -1):
        if resultat[i] is None:
            resultat[i] = resultat[i + 1]
    return resultat


def attribuer_locuteurs(transcription: Transcription, tours: list[Tour]) -> Transcription:
    """Renvoie une copie de la transcription, recoupée par locuteur (« Locuteur 1 », « 2 »...).

    Les étiquettes sont numérotées dans l'ordre où chaque voix apparaît. Sans horodatage mot par
    mot (`CR_WHISPER_MOTS=false`), chaque segment entier reçoit un seul locuteur.
    """
    etiquettes: dict[int, str] = {}

    def etiquette(numero: int | None) -> str | None:
        if numero is None:
            return None
        if numero not in etiquettes:
            etiquettes[numero] = f"Locuteur {len(etiquettes) + 1}"
        return etiquettes[numero]

    nouveaux: list[Segment] = []
    for segment in transcription.segments:
        unites = segment.mots or [Mot(debut=segment.debut, fin=segment.fin, texte=segment.texte)]
        numeros = _combler([locuteur_de(u.debut, u.fin, tours) for u in unites])

        groupes: list[tuple[int | None, list[Mot]]] = []
        for unite, numero in zip(unites, numeros, strict=True):
            if groupes and groupes[-1][0] == numero:
                groupes[-1][1].append(unite)
            else:
                groupes.append((numero, [unite]))

        for numero, mots in groupes:
            nouveaux.append(
                Segment(
                    debut=mots[0].debut,
                    fin=mots[-1].fin,
                    texte="".join(m.texte for m in mots).strip() if segment.mots else segment.texte,
                    locuteur=etiquette(numero),
                    mots=mots if segment.mots else None,
                )
            )

    return transcription.model_copy(
        update={"segments": nouveaux, "noms_locuteurs": {}, "origine_noms": {}}
    )
