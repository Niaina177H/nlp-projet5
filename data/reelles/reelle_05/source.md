# Réelle 05 : planification d'une journée de l'écologie dans un lycée (SUMM-RE, réunion 050c_EEPH)

- Adresse : https://huggingface.co/datasets/linagora/SUMM-RE, split `test`, réunion `050c_EEPH` (pistes 097, 123 et 124 ; une copie est sur `D:\nlp-arato\telechargements\summ-re\test\050c_EEPH\`)
- Organisateur : corpus SUMM-RE, enregistré et transcrit à la main par le Laboratoire Parole et Langage (LPL, Aix-Marseille Université), partagé par LINAGORA, projet ANR-20-CE23-0017. Référence : Hunter et al. (2024), « SUMM-RE: A corpus of French meeting-style conversations », https://hal.science/hal-04623038/
- Date de la réunion : inconnue (`null`). Rien de ce qui est dit ne permet de la déduire : « le dix mai » est la date choisie pour l'événement, pas celle de la réunion ; « ça doit être dans trois semaines […] minimum » dit seulement que la réunion a lieu au plus tard vers le 19 avril, d'une année jamais dite ; « le bac » situe la réunion dans l'année scolaire ; aucun jour de la semaine ni aucune date du jour n'est prononcé. La suite de la réunion, hors de l'extrait, ne donne que des délais relatifs (« cette semaine », « la semaine prochaine »). La date réelle de l'enregistrement n'est pas publiée. Toutes les échéances valent donc `null`.
- Consulté le : 2026-12-18
- Conditions de réutilisation : licence CC BY-SA 4.0. Créditer LINAGORA et le LPL. La transcription de référence, les tours de parole et les annotations de ce dossier sont des œuvres dérivées : elles restent sous CC BY-SA 4.0.
- Extrait : de 00:00:00 à 00:06:45 (durée : 6 min 45 s) d'une réunion de 17,6 min. Coupé entre deux prises de parole : le dernier mot gardé finit à 06:42, la prise de parole suivante (« et hum pour le repas… ») commence à 06:48.
- Nombre de locuteurs dans l'extrait : 3 (pistes 097, 123 et 124 du corpus, d'après `tours_reference.json`). La piste 123 anime la réunion et prononce 61 % des mots (575 sur 942) ; 097 : 201 mots, 124 : 166 mots.
- Prénoms ou noms prononcés : aucun prénom ni nom de participant. Seule une organisation est citée : Greenpeace (exemple d'association à inviter, pas un participant).

## Nature de l'enregistrement

- Parole spontanée, non écrite à l'avance. Les participants reçoivent un scénario (organiser une journée de l'écologie) et en discutent librement, enregistrés en studio. Ce n'est pas une réunion d'entreprise, mais c'est une vraie conversation de réunion, avec ses hésitations, ses rires et ses chevauchements.
- Chaque participant avait son propre micro. Les 3 pistes ont été additionnées puis normalisées dans `melange.wav` (48 kHz, sur D:) pour imiter un enregistreur unique posé sur la table, puis `compte-rendu extraire` a produit `audio.wav` (mono 16 kHz, non versionné). Chaque micro capte aussi les voisins : le mélange a un léger écho.
- `transcription_reference.txt` vient de la transcription manuelle du LPL, horodatée au mot : mots dont le début tombe dans l'extrait, segments de toutes les pistes dans l'ordre où ils commencent. Conventions du LPL ramenées à l'écriture courante :
  - `_` remplacé par une espace (`il_y`, `en_tout_cas`) ;
  - espace après l'apostrophe retirée (`j' en` devient `j'en`, comme l'écrit Whisper) ;
  - marques `+` (pause), `@` (rire) et `*` retirées ; les segments qui ne contenaient qu'un rire disparaissent.

  Les hésitations (« euh », « mh », « hum ») et les erreurs de parole (« des jeux drôles » pour « jeux de rôles », « le première chose », « si c'est nous qui font tout ») sont gardées, comme elles sont dites. Les apostrophes non écrites par le LPL le restent (« l écologie », « m en charger »).
- `tours_reference.json` donne qui parle quand (temps relatifs à l'extrait), pour mesurer la diarisation.
- Limites pour le WER : quand deux personnes parlent en même temps, l'ordre des segments suit leur début, ce que Whisper ne restitue pas forcément ; les nombres sont écrits en lettres (« dix mai ») alors que Whisper écrit souvent des chiffres.

## Pourquoi cet extrait

- C'est le début de la réunion, où le travail se répartit : chacun prend une tâche en se désignant lui-même (« ça je peux m'en charger », « ça m'intéresserait de contacter les intervenants », « je m'occupe de les faire », « je m'occupe de regarder le prix »).
- Une décision nette : la date de l'événement, le 10 mai (« voilà dix mai »). Une seconde : le matériel des jeux de rôle et des fresques sera acheté et fabriqué par les bénévoles (« donc envoyer les bénévoles »).
- Des propositions qui ne deviennent pas des décisions : conférences le matin et activités l'après-midi (approuvé, mais « il faut voir si c'est possible avec le temps et la place ») ; posters sur tissu, à condition que le prix le permette.
- La fin de la réunion (13:30 à 17:35) fixe des délais pour chaque tâche, mais elle ne fait que reprendre des tâches attribuées plus tôt et ses délais ne sont pas convertibles en dates faute de date de réunion. Le début a été préféré pour l'attribution des tâches.
- Difficultés attendues :
  - aucun prénom n'est prononcé : les quatre tâches prises par un participant ont `"responsable": null` et un champ `responsable_piste` (097, 124, 123, 123). Le système doit laisser le responsable vide ; seule la diarisation peut dire quelle voix a pris la tâche ;
  - pas de date de réunion : toute échéance en date est inventée. « Le dix mai » est la date de l'événement, pas l'échéance d'une tâche ;
  - une voix dominante (l'animateur, qui prend des notes à voix haute : « attendez je finis d'écrire »), beaucoup de répliques très courtes (« mh », « ok », « ouais »), des rires et de longs silences ;
  - une tâche floue sans responsable (« faudrait peut-être la prévenir un peu en avance », pour la ferme) et une tâche confiée à des bénévoles qui ne sont pas des participants.
