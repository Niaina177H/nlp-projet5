# Réelle 01 : planification d'une journée scientifique (SUMM-RE, réunion 004c_PAPH)

- Adresse : https://huggingface.co/datasets/linagora/SUMM-RE, sous-ensemble `example` (fichier `data/example/example-00000-of-00001.parquet`, 97 Mo, une copie est sur `D:\nlp-arato\telechargements\summ-re\`)
- Organisateur : corpus SUMM-RE, enregistré et transcrit à la main par le Laboratoire Parole et Langage (LPL, Aix-Marseille Université), partagé par LINAGORA, projet ANR-20-CE23-0017. Référence : Hunter et al. (2024), « SUMM-RE: A corpus of French meeting-style conversations », https://hal.science/hal-04623038/
- Date de la réunion : 2021-04-09, déduite de ce qui est dit (« on est le combien là, le neuf », « lundi douze avril », lundi de Pentecôte le 24 mai, juin qui « commence un mardi » : calendrier de 2021). La date réelle de l'enregistrement n'est pas publiée.
- Consulté le : 2026-12-14
- Conditions de réutilisation : licence CC BY-SA 4.0. Créditer LINAGORA et le LPL. La transcription de référence et les annotations de ce dossier sont des œuvres dérivées : elles restent sous CC BY-SA 4.0.
- Extrait : la réunion entière, de 00:00:00 à 00:05:02 (durée : 5 min)
- Nombre de locuteurs dans l'extrait : 4 (pistes 013, 014, 015 et 016 du corpus)
- Prénoms ou noms prononcés : Alexandre (participant) ; « Laure » probablement (« moi je laure toi tu voudrais », à vérifier à l'écoute) ; Didier Raoult (intervenant que l'on veut inviter, pas un participant).

## Nature de l'enregistrement

- Parole spontanée, non écrite à l'avance. Les participants reçoivent un scénario (organiser une journée scientifique à Marseille) et en discutent librement. Ce n'est pas une réunion d'entreprise, mais c'est une vraie conversation de réunion, avec ses hésitations et ses chevauchements.
- Chaque participant avait son propre micro. Les 4 pistes ont été additionnées puis normalisées dans `enregistrement_complet.wav` (48 kHz) pour imiter un enregistreur unique posé sur la table, puis `compte-rendu extraire` a produit `audio.wav` (mono 16 kHz). Chaque micro capte aussi les voisins : le mélange a un léger écho.
- `transcription_reference.txt` vient de la transcription manuelle du LPL : segments de toutes les pistes, dans l'ordre où ils commencent. Conventions du LPL ramenées à l'écriture courante :
  - `_` remplacé par une espace (`du_coup`, `il_y`) ;
  - espace après l'apostrophe retirée (`j' ai` devient `j'ai`, comme l'écrit Whisper) ;
  - marques `+` (pause), `@` (rire) et `*` retirées.

  Les hésitations (« euh », « mh ») et les mots coupés (« pre », « in- ») sont gardés, comme ils sont dits.
- Limites pour le WER : quand deux personnes parlent en même temps, l'ordre des segments suit leur début, ce que Whisper ne restitue pas forcément ; les nombres sont écrits en lettres (« vingt quatre ») alors que Whisper écrit souvent des chiffres.

## Pourquoi cet extrait

- Une décision nette : la date de l'événement, le premier jeudi de juin (le 3), avec le 10 gardé en réserve.
- Une répartition explicite du travail : « il va falloir qu'on liste les tâches […] la personne en charge de chaque tâche ».
- Des échéances relatives à convertir avec la date de la réunion : « à partir de lundi », « lundi douze avril », « la deadline au vingt-six avril », « une réponse sous trois jours ».
- Difficultés attendues :
  - 4 voix, beaucoup de chevauchements et de répliques très courtes (« mh », « ouais ») ;
  - un responsable désigné par son prénom une seule fois, d'autres seulement par « moi je te le fais » ;
  - un nom propre extérieur (Didier Raoult) qui n'est pas un participant : il ne doit pas devenir responsable d'une tâche.
