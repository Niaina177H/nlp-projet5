# Données

## Corpus de réunions fictives (étape 1)

Un dossier par réunion dans `reunions/`, avec des noms de fichiers fixes pour que les scripts d'évaluation les retrouvent :

```
reunions/
└── reunion_01/
    ├── scenario.md                 # participants, ordre du jour, dialogue proposé, cas testés
    ├── audio.wav                   # enregistrement de 3 à 8 min (non versionné)
    ├── transcription_reference.txt # transcription exacte, relue à l'écoute
    └── annotations.json            # vérité terrain : contexte, points, décisions, tâches
```

Pour créer une réunion, copier `reunions/_modele/` en `reunions/reunion_NN/` et remplir les fichiers.

Il en faut au moins 5. Formats audio acceptés : WAV, MP3, M4A, OGG, FLAC, WEBM. Une prise par réunion, plusieurs voix.

## Les 5 réunions

| Réunion | Type | Date fictive | Voix | Durée visée |
|---|---|---|---|---|
| [reunion_01](reunions/reunion_01/scenario.md) : point hebdomadaire de l'application Fitaterana | point d'équipe | lundi 30/11/2026 | 3 | 4 min |
| [reunion_02](reunions/reunion_02/scenario.md) : organisation de la journée portes ouvertes | réunion d'association | mercredi 02/12/2026 | 4 | 4 à 5 min |
| [reunion_03](reunions/reunion_03/scenario.md) : refonte du site de Vanille Mazava | réunion client | mardi 08/12/2026 | 3 | 4 à 5 min |
| [reunion_04](reunions/reunion_04/scenario.md) : comité informatique après la panne du serveur | comité technique | jeudi 10/12/2026 | 3 | 5 à 6 min |
| [reunion_05](reunions/reunion_05/scenario.md) : recrutement d'un stagiaire | point RH à deux | jeudi 03/12/2026 | 2 | 3 à 4 min |

Cas couverts (chaque cas apparaît dans au moins deux réunions, sauf les cas limites volontaires) :

| Cas testé | 01 | 02 | 03 | 04 | 05 |
|---|---|---|---|---|---|
| Tâche avec responsable et date explicite | ✓ | ✓ | | | ✓ |
| Tâche avec échéance relative (« demain », « lundi prochain ») | ✓ | ✓ | ✓ | ✓ | ✓ |
| Échéance déduite d'une autre information (« pour la prochaine réunion », dont la date est fixée) | | | ✓ | | |
| Échéance ambiguë : `echeance` doit rester `null` | | | ✓ | | |
| Échéance floue (« rapidement », « dès que possible ») | | ✓ | | ✓ | |
| Tâche sans responsable | ✓ | ✓ | ✓ | ✓ | ✓ |
| Tâche sans échéance | ✓ | ✓ | ✓ | ✓ | ✓ |
| Décision explicite | ✓ | ✓ | ✓ | ✓ | ✓ |
| Proposition rejetée (ne doit devenir ni tâche ni décision) | ✓ | ✓ | ✓ | ✓ | ✓ |
| Tâche réattribuée à quelqu'un d'autre | | ✓ | | ✓ | |
| Sujet discuté mais non tranché | ✓ | ✓ | ✓ | ✓ | |
| Action déjà faite (ce n'est pas une tâche) | ✓ | ✓ | ✓ | ✓ | ✓ |
| Récapitulatif final qui répète les tâches (pas de doublons) | ✓ | ✓ | ✓ | ✓ | |
| Responsable absent de la réunion | | | | ✓ | |
| Responsable jamais nommé à voix haute (limite : Whisper ne sait pas qui parle) | | | | ✓ | |
| Chiffres, sigles, noms propres | ✓ | ✓ | ✓ | ✓ | ✓ |
| Interruptions, hésitations | ✓ | ✓ | ✓ | ✓ | ✓ |

## Audio actuel : voix de synthèse

Les `audio.wav` des cinq réunions sont lus par des **voix de synthèse**, pas par des personnes : `scripts/voix_synthese.py` lit le dialogue de `scenario.md` avec des modèles Piper, hors ligne (sherpa-onnx 1.13.8, dans un environnement à part). Chaque dossier contient alors aussi `source_audio.md` (quelle voix joue quel rôle) et `tours_reference.json` (qui parle et quand). Les dialogues et les annotations ont été écrits avec un assistant IA (Claude).

Ces fichiers servent à essayer toute la chaîne à partir d'un fichier audio. Une voix de synthèse est nette, parle seule et n'hésite pas : la transcription y est plus facile que sur une vraie réunion. Les comptes rendus obtenus dans l'interface sont gardés dans `docs/notes/sorties-llm/application/`, avant toute correction, et mesurés par `python -m compte_rendu evaluer --corpus fictif-audio`.

De vrais enregistrements par l'équipe, en suivant les consignes ci-dessous, restent préférables.

## Enregistrer une réunion

- Le dialogue de `scenario.md` est une proposition. Le dire naturellement, sans le lire d'une voix monotone. Les hésitations, les « euh » et les reformulations sont bienvenues.
- Les phrases du tableau « Phrases clés » doivent être dites presque mot pour mot : ce sont elles qui portent les cas testés.
- Une seule prise, dans une pièce calme, avec le téléphone ou le micro posé au milieu des participants. Pas de musique de fond.
- Nommer le fichier `audio.wav` (ou `.m4a`, `.mp3`...) dans le dossier de la réunion. Il n'est pas versionné.
- Une personne différente par rôle dans une même réunion : la diarisation reconnaît les voix, pas les personnages.

Facultatif : des échantillons de voix, pour que les locuteurs soient nommés à coup sûr. Juste avant la réunion, chaque participant enregistre environ 10 secondes de parole dans son rôle, dans `voix/<Prénom>.wav` (par exemple `reunion_01/voix/Fanja.wav`). La commande `transcrire --diariser` trouve ce dossier toute seule. Ces échantillons sont des données biométriques : ils ne sont pas versionnés et ne quittent pas la machine. On peut enregistrer certaines réunions avec échantillons et d'autres sans, pour comparer.

Après l'enregistrement :

1. Écrire `transcription_reference.txt` à l'écoute (voir les règles ci-dessous).
2. Relire `annotations.json` : il est pré-rempli à partir du dialogue proposé. Remplacer chaque `extrait_source` par la phrase réellement dite, et corriger ce qui a changé (une tâche oubliée, une date dite autrement).
3. Lancer `python -m pytest tests/test_corpus.py` : le test vérifie que chaque `extrait_source` se trouve bien dans la transcription de référence.

## Règles d'annotation

- La transcription de référence se fait à l'écoute de l'audio réel, pas en copiant le scénario : les acteurs s'en écartent toujours.
- Dans `annotations.json`, un responsable ou une échéance qui n'ont pas été dits valent `null`. C'est la référence qui permet de mesurer si le système invente.
- Le responsable est la personne qui fera réellement la tâche, même si elle est absente de la réunion ou si son nom n'est pas prononcé (cas de la réunion 04).
- Une proposition rejetée ne va pas dans `decisions` : elle est mentionnée dans `points_discutes`.
- Une action déjà faite (« j'ai déjà envoyé... ») n'est pas une tâche.
- Une tâche répétée dans le récapitulatif final n'est comptée qu'une fois.

### Échéances

`echeance_texte` garde la formulation entendue. `echeance` est une date AAAA-MM-JJ calculée à partir de `date_reunion` (J), seulement si elle est sans ambiguïté :

| Formulation | `echeance` |
|---|---|
| « aujourd'hui », « ce soir » | J |
| « demain », « demain matin » | J + 1 |
| « après-demain » | J + 2 |
| « lundi », « d'ici mercredi », « ce vendredi » | le prochain jour de ce nom après J |
| « lundi prochain », quand ce jour est déjà passé dans la semaine de J | le prochain jour de ce nom (dit un mercredi, « lundi prochain » = le lundi qui suit) |
| « vendredi prochain », quand ce jour est encore à venir dans la semaine de J | **ambigu** (cette semaine ou la suivante) : `null` |
| « dans deux semaines », « dans 10 jours » | J + 14, J + 10 |
| « le 12 décembre », « avant le 12 décembre », « d'ici le 12 » | cette date (l'année suivante si elle est déjà passée) |
| « d'ici la fin du mois » | dernier jour du mois de J |
| « pour la prochaine réunion » | la date de la prochaine réunion si elle est fixée pendant la réunion, sinon `null` |
| « la semaine prochaine », « fin de semaine », « rapidement », « dès que possible », « bientôt » | `null` |

## Dossiers générés (non versionnés)

- `sorties/` : transcriptions et comptes rendus produits par le pipeline.
- `db/` : base SQLite des réunions et des tâches.
