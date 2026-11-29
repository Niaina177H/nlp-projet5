# Réunion NN : <titre>

- Date fictive de la réunion : AAAA-MM-JJ, <jour de la semaine> (sert à calculer les échéances relatives)
- Durée visée : 3 à 8 min
- Type : point d'équipe / comité de pilotage / réunion client / ...
- Voix : N

## Participants

| Prénom | Rôle |
|--------|------|
|        |      |

## Ordre du jour

1.
2.

## Cas testés

Cocher ce qui est couvert. Chaque cas teste un point précis de l'évaluation. Les règles d'annotation (échéances ambiguës, propositions rejetées...) sont dans [data/README.md](../../README.md).

- [ ] Une tâche avec responsable et date explicite (« Paul envoie le devis avant le 12 décembre »)
- [ ] Une tâche avec échéance relative (« d'ici vendredi », « lundi prochain »)
- [ ] Une échéance floue (« rapidement », « dès que possible ») : `echeance` reste `null`
- [ ] Une tâche sans responsable (« il faudrait relancer le fournisseur »)
- [ ] Une tâche sans échéance
- [ ] Une décision explicite (« on part sur l'option B »)
- [ ] Une proposition rejetée, qui ne doit devenir ni une tâche ni une décision
- [ ] Une tâche attribuée puis réattribuée à quelqu'un d'autre
- [ ] Un sujet discuté mais non tranché (« on en reparle la semaine prochaine »)
- [ ] Une action déjà faite (« j'ai déjà envoyé le mail »), qui n'est pas une tâche
- [ ] Un récapitulatif final qui répète les tâches, sans créer de doublons
- [ ] Des chiffres, sigles, noms propres (difficiles pour la transcription)
- [ ] Des interruptions ou des hésitations naturelles

Whisper ne sait pas qui parle : pour qu'un responsable soit retrouvable, son prénom doit être prononcé près de la tâche (« Paul, tu peux... ? »).

## Phrases clés

À dire presque mot pour mot.

| Cas | Phrase | Ce que le système doit en tirer |
|-----|--------|---------------------------------|
|     |        |                                 |

## Dialogue proposé

À dire naturellement ; le reste peut être improvisé.
