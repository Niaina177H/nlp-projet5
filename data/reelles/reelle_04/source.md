# Réelle 04 : fin de la sélection des films d'un événement de projection (SUMM-RE, réunion 049b_EBDH)

- Adresse : https://huggingface.co/datasets/linagora/SUMM-RE, split `test`, réunion `049b_EBDH` (pistes 100, 110 et 122 ; une copie est sur `D:\nlp-arato\telechargements\summ-re\test\049b_EBDH\`)
- Organisateur : corpus SUMM-RE, enregistré et transcrit à la main par le Laboratoire Parole et Langage (LPL, Aix-Marseille Université), partagé par LINAGORA, projet ANR-20-CE23-0017. Référence : Hunter et al. (2024), « SUMM-RE: A corpus of French meeting-style conversations », https://hal.science/hal-04623038/
- Date de la réunion : inconnue (`null` dans `annotations.json`). L'extrait ne cite ni jour, ni date, ni mois, ni année, ni délai. Le reste de la réunion n'en dit pas plus : les seuls indices d'époque, hors de l'extrait, sont « pasteur en ce moment il est de saison » et « bientôt on mettra raoult […] c'est pas encore l'histoire », qui évoquent la période du COVID-19 (2020-2021) sans donner de date. La date réelle de l'enregistrement n'est pas publiée.
- Consulté le : 2026-12-18
- Conditions de réutilisation : licence CC BY-SA 4.0. Créditer LINAGORA et le LPL. La transcription de référence, les tours de parole et les annotations de ce dossier sont des œuvres dérivées : elles restent sous CC BY-SA 4.0.
- Extrait : de 00:12:52 à 00:19:52 (durée : 7 min), la fin d'une réunion de 19 min 53 s
- Nombre de locuteurs dans l'extrait : 3 (pistes 100, 110 et 122 du corpus, d'après `tours_reference.json` : 442, 377 et 435 mots). 122 mène la réunion et note les réponses sur une tablette.
- Prénoms ou noms prononcés :
  - aucun prénom ni nom de participant, dans l'extrait comme dans le reste de la réunion : `participants` est vide ;
  - personnes citées comme sujets de films, pas des participants : Rosa Parks (« rosa park », épelé « p a r k »), Frida Kahlo (« frida », puis « k h » épelé), Charlie Chaplin, Pasteur, Charlemagne ;
  - titres de films : Amadeus, Titanic, Le Dictateur, Les Temps modernes, « départ en syrie » (titre approximatif d'un film dont le nom a été oublié plus tôt dans la réunion) ;
  - un lieu : « les coulisses d'un théâtre […] aux jeux de paume ».

## Nature de l'enregistrement

- Parole spontanée, non écrite à l'avance. Les participants reçoivent un scénario (organiser des projections de films : genre, cinéma, liste des films) et en discutent librement, dans un studio du LPL. Ils remplissent au fur et à mesure un questionnaire sur une tablette (« il y avait d'autres questions à remplir », « c'est pas facile d'écrire sur leur tablette », « et donc je coche »). Ce n'est pas une réunion d'entreprise, mais c'est une vraie conversation de réunion, avec ses hésitations, ses plaisanteries et ses chevauchements.
- Chaque participant avait son propre micro. Les 3 pistes ont été additionnées puis normalisées dans `melange.wav` (48 kHz, sur D:) pour imiter un enregistreur unique posé sur la table, puis `compte-rendu extraire` a produit `audio.wav` (mono 16 kHz). Chaque micro capte aussi les voisins : le mélange a un léger écho.
- `transcription_reference.txt` et `tours_reference.json` viennent de la transcription manuelle du LPL (horodatage des mots), produits par `preparer_summre.py extrait` sans retouche : mots dont le début tombe dans l'extrait, segments de toutes les pistes dans l'ordre où ils commencent. Conventions du LPL ramenées à l'écriture courante :
  - `_` remplacé par une espace (`parce_que`, `il_y`) ;
  - espace après l'apostrophe retirée (`j' ai` devient `j'ai`, comme l'écrit Whisper) ;
  - marques `+` (pause), `@` (rire) et `*` retirées.

  Les hésitations (« euh », « mh ») et les mots coupés (« én- », « sur- », « p- ») sont gardés, comme ils sont dits, ainsi que les graphies du transcripteur : apostrophes souvent absentes (« l historique », « qu on »), « 10ème », « jesuis », « les temps moderne », « rosa park ».
- Limites pour le WER : quand deux personnes parlent en même temps, l'ordre des segments suit leur début, ce que Whisper ne restitue pas forcément ; les épellations (« p a r k », « k h ») et les apostrophes manquantes de la référence pèsent sur le score.

## Pourquoi cet extrait

- Choisi à la seule lecture de la transcription manuelle de la réunion entière. La réunion ne contient aucune date, aucun délai ni aucune répartition du travail : c'est une réunion de décision (choix d'un genre, d'un cinéma et des films). Cet extrait, la fin de la réunion, a été préféré au début (abandon des films de super-héros, rejet du drive-in, choix du cinéma art déco) parce qu'il réunit des décisions, la seule action laissée pour après la réunion (l'ordre de projection) et un récapitulatif final.
- Décisions : un seul genre, l'historique ; Titanic en neuvième et dernier film ajouté, sans dixième ; des pauses avec de petits événements entre les films ; Titanic projeté en dernier ; des films tout public ; un cinéma art déco (choisi avant l'extrait, rappelé dans l'explication rédigée et dans le récapitulatif).
- Une seule tâche, sans responsable ni échéance : fixer l'ordre de projection (« tu notes et après on va rediscuter le choix », puis « l ordre des films n est pas forcément fait »).
- Difficultés attendues :
  - aucun prénom et aucune date : le système ne doit inventer ni responsable, ni échéance, ni date de réunion ;
  - des idées qui ne sont pas des tâches : un intervenant sur l'histoire du bâtiment, de petits stands (« pourquoi pas »), « tu notes » (fait pendant la réunion), l'explication du choix du cinéma (déjà rédigée par 122 : action faite) ;
  - des décisions prises par petites touches (« oui », « voilà », « on part sur ceux-là »), souvent au conditionnel (« on partirait », « on finirait », « on pourrait ») ;
  - un récapitulatif final qui répète le genre, le cinéma et les films : pas de doublons ;
  - un comptage confus (« nos huit films », « là on a neuf ») et une proposition remplacée (« un dernier historique et puis un suspense », puis l'historique seul) ;
  - des noms propres et des épellations (Frida Kahlo, Rosa Parks, Charlemagne, Amadeus), des apartés sur la tablette et des « hop ».

## Choix d'annotation

- Pauses entre les films : comptées comme une décision (« on aura des pauses », « c'est important de faire des pauses », « petits événements entre chaque film » approuvé par les trois). Leur contenu (intervenant, stands, durée d'un quart d'heure à vingt minutes) n'est pas tranché : il reste dans `points_discutes`. « il faut y penser » n'est pas compté comme une tâche à part.
- Cinéma art déco : compté comme décision bien qu'il ait été choisi avant l'extrait, parce que l'extrait le rapporte comme un choix arrêté (explication rédigée, récapitulatif). Son `extrait_source` vient donc du récapitulatif, faute de mieux.
- Genre historique seul : décidé à la proposition de 122, approuvée par 100 (« oui », « on fait ce qu on veut on décide ») et confirmée au récapitulatif, même si 110 parle encore de films « plus ou moins avec du suspense ».
- Ordre de projection : « après » (« après on va rediscuter le choix ») n'est pas une échéance, `echeance_texte` reste `null`. Personne ne prend la tâche : pas de `responsable_piste`.
