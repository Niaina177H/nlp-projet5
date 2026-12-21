# Réelle 03 : choix des genres et de la durée d'un festival de musique (SUMM-RE, réunion 039b_EDDH)

- Adresse : https://huggingface.co/datasets/linagora/SUMM-RE, split `test`, réunion `039b_EDDH` (pistes 104, 105, 106 et 107 ; une copie est sur `D:\nlp-arato\telechargements\summ-re\test\039b_EDDH\`)
- Organisateur : corpus SUMM-RE, enregistré et transcrit à la main par le Laboratoire Parole et Langage (LPL, Aix-Marseille Université), partagé par LINAGORA, projet ANR-20-CE23-0017. Référence : Hunter et al. (2024), « SUMM-RE: A corpus of French meeting-style conversations », https://hal.science/hal-04623038/
- Date de la réunion : inconnue (`null` dans `annotations.json`). Rien de ce qui est dit ne permet de la déduire : aucune date ni aucun jour de la semaine n'est prononcé ; « les vacances d'été » sont une période envisagée pour le festival, pas la date de la réunion ; « fin des années deux mille » et « plus de dix ans » (à propos d'un groupe) ne donnent qu'un ordre de grandeur. Le reste de la réunion n'en dit pas plus (« on se retrouve aujourd'hui », sans date). La date réelle de l'enregistrement n'est pas publiée. Aucune échéance n'étant dite dans l'extrait, cela ne change pas les annotations.
- Consulté le : 2026-12-18
- Conditions de réutilisation : licence CC BY-SA 4.0. Créditer LINAGORA et le LPL. La transcription de référence, les tours de parole et les annotations de ce dossier sont des œuvres dérivées : elles restent sous CC BY-SA 4.0.
- Extrait : de 00:05:17 à 00:11:34 de la réunion (durée : 6 min 17 s, 317 s à 694 s ; la réunion entière dure 23 min 30 s)
- Nombre de locuteurs dans l'extrait : 4 (pistes 104, 105, 106 et 107 du corpus, d'après `tours_reference.json` ; mots par piste : 104 : 585, 107 : 436, 105 : 410, 106 : 257)
- Prénoms ou noms prononcés : aucun prénom de participant. Noms propres extérieurs, qui ne sont pas des participants : BTS, David Guetta, Nirvana (artistes), « Spring Off » puis « Off Spring » (un groupe de rock, sans doute The Offspring), « Delta Festival » / « Positif Festival » (festivals).

## Nature de l'enregistrement

- Parole spontanée, non écrite à l'avance. Les participants reçoivent un scénario (organiser un festival de musique : choisir deux genres parmi ceux proposés, le lieu, la date et le nombre de jours) et en discutent librement. Le corpus la classe comme réunion de décision. Ce n'est pas une réunion d'entreprise, mais c'est une vraie conversation de réunion, avec ses hésitations et ses chevauchements.
- Enregistrement en studio, chaque participant avec son propre micro. Les 4 pistes ont été additionnées puis normalisées dans `melange.wav` (48 kHz, sur D:) pour imiter un enregistreur unique posé sur la table, puis `compte-rendu extraire` a produit `audio.wav` (mono 16 kHz, non versionné). Chaque micro capte aussi les voisins : le mélange a un léger écho.
- `transcription_reference.txt` vient de la transcription manuelle du LPL (`preparer_summre.py extrait ... 317 694`) : mots dont le début tombe dans la fenêtre, segments de toutes les pistes dans l'ordre où ils commencent. `tours_reference.json` donne qui parle quand (temps relatifs à l'extrait), pour mesurer la diarisation. Ces deux fichiers n'ont pas été retouchés à la main. Conventions du LPL ramenées à l'écriture courante :
  - `_` remplacé par une espace (`du_coup`, `parce_que`) ;
  - espace après l'apostrophe retirée (`j' ai` devient `j'ai`, comme l'écrit Whisper) ;
  - marques `+` (pause), `@` (rire) et `*` retirées.

  Les hésitations (« euh », « mh ») et les mots coupés (« rég- », « prin- ») sont gardés, comme ils sont dits.
- Limites pour le WER :
  - quand deux personnes parlent en même temps, l'ordre des segments suit leur début, ce que Whisper ne restitue pas forcément ;
  - les nombres sont écrits en lettres (« deux mille », « vingt cinq ») alors que Whisper écrit souvent des chiffres ; à l'inverse « 10h », « 14h » et « 1h » sont en chiffres ;
  - la transcription du LPL omet souvent l'apostrophe des élisions (« qu on », « d avoir », « l endroit », « j y », environ 38 cas sur 1 688 mots) ; Whisper écrira « qu'on », « d'avoir » : la normalisation du WER garde les apostrophes, donc chaque cas compte comme une erreur ;
  - quelques coquilles de la source sont gardées (« en soit », « repertoire »).

## Pourquoi cet extrait

- Deux des objectifs du scénario y sont tranchés : les genres (jazz et rock) et la durée (« deux jours deux jours » au lieu de trois jours par genre). L'ordre des genres (le rock à la fin) et le principe d'un roulement des groupes y sont aussi acceptés par tous.
- Une tâche, imposée par le scénario : inviter six artistes, trois par genre, sans responsable ni échéance. Le système doit laisser `responsable` et `echeance` à `null`.
- Pièges pour l'extraction :
  - « il faut les inviter ils sont super » : une participante propose un groupe de rock, la discussion dérive sur les styles de rock et rien n'est décidé. Ce n'est ni une tâche ni une décision ;
  - concerts le matin, « jazz lunch », « trois artistes par soir », plage horaire « 14h […] 1h du matin » : propositions discutées sans décision ;
  - « faut voir aussi comment fait notre emploi du temps de la journée » : sujet ouvert puis discuté aussitôt, sans conclusion ;
  - « trois jours de jazz trois jours de rock », d'abord évoqué, est remis en débat (« trois jours c'est encore à débattre ») puis remplacé : ce n'est pas une décision ;
  - les vraies décisions sont souvent au conditionnel ou en question (« on partirait sur deux jours », « du coup on part on part sur jazz rock »), puis acceptées par de courtes répliques (« ok », « ouais », « moi ça me parait bien »).
- Difficultés attendues :
  - 4 voix, beaucoup de chevauchements et de répliques très courtes (« mh », « ouais », « ok ») ;
  - registre familier (« foutre le bordel », « quinze piges », « je suis chaud ») ;
  - noms étrangers ou déformés (BTS, David Guetta, Nirvana, « spring off » puis « off spring », k-pop, grunge, « jazz lunch ») ;
  - aucun prénom prononcé : la diarisation ne peut nommer personne, et aucune tâche ne doit être attribuée à quelqu'un ;
  - pas de date de réunion.

## Choix d'annotation

Annotations écrites d'après `transcription_reference.txt` seulement, sans avoir vu de sortie du système.

- « Deux jours deux jours » est ambigu : dit juste après « trois jours de jazz trois jours de rock », il peut vouloir dire deux jours par genre ; mais « ça fait un petit week-end » et « ils ont cours en semaine » font penser à deux jours en tout. La décision reprend la formulation sans trancher. Plus tard dans la réunion, hors de l'extrait, la modératrice parle d'« un festival sur plutôt quatre jours » et une participante demande « pourquoi quatre jours » : le groupe lui-même ne l'avait pas compris de la même façon.
- « Mettre le rock à la fin » : proposé en passant (« tant qu'à faire »), mais accepté (« ok ça ça marche », « c'est vrai ») sans objection, donc compté comme décision. Hors de l'extrait, le programme final place le rock en premier ; l'annotation ne suit que l'extrait.
- Le roulement des groupes (« un festival plus court mais plus intense […] les groupes tournent ») est approuvé par les quatre participants : compté comme décision.
- « On doit inviter six artistes » rappelle une contrainte du scénario, mais c'est bien une action à faire après la réunion : comptée comme tâche, sans responsable ni échéance. « Donc trois de chaque » est repris dans sa description.
- « Faut voir aussi comment fait notre emploi du temps de la journée » n'est pas compté comme tâche : le sujet est discuté aussitôt pendant la réunion, sans que personne ne s'en charge. Il est dans `points_discutes`.
