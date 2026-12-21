# Réelle 06 : organisation d'un concert, répartition des premières tâches (SUMM-RE, réunion 093c_EBPZ)

- Adresse : https://huggingface.co/datasets/linagora/SUMM-RE, split `test`, réunion `093c_EBPZ` (pistes 204, 205 et 206 ; une copie est sur `D:\nlp-arato\telechargements\summ-re\test\093c_EBPZ\`)
- Organisateur : corpus SUMM-RE, enregistré et transcrit à la main par le Laboratoire Parole et Langage (LPL, Aix-Marseille Université), partagé par LINAGORA, projet ANR-20-CE23-0017. Référence : Hunter et al. (2024), « SUMM-RE: A corpus of French meeting-style conversations », https://hal.science/hal-04623038/
- Date de la réunion : inconnue (`null`). Rien de ce qui est dit ne permet de la déduire : « leurs plannings pour l'année prochaine » dit seulement que le concert aura lieu l'année suivant la réunion ; hors de l'extrait, « on est à sept mois mais bon puisque c'est le début juin donc on dit six mois » place la réunion vers novembre, d'une année jamais dite ; « le neuf et le dix » (un vendredi et un samedi de juin, avant l'extrait) est la date du concert et n'est donnée qu'en exemple (« par exemple ou bon peu importe ») ; aucun jour de la semaine ni aucune date du jour n'est prononcé. La date réelle de l'enregistrement n'est pas publiée. Toutes les échéances valent donc `null`.
- Consulté le : 2026-12-18
- Conditions de réutilisation : licence CC BY-SA 4.0. Créditer LINAGORA et le LPL. La transcription de référence, les tours de parole et les annotations de ce dossier sont des œuvres dérivées : elles restent sous CC BY-SA 4.0.
- Extrait : de 00:02:24 à 00:10:13 (durée : 7 min 49 s) d'une réunion de 18,8 min. Coupé entre deux prises de parole : le « hum » qui précède finit à 02:23.63 et le premier mot gardé (« donc au niveau des tâches… ») commence à 02:25.07 ; le dernier mot gardé finit à 10:08.61, la prise de parole suivante (« et le recrutement ça ça peut-être j'ai dit un mois avant ») commence à 10:17.01.
- Nombre de locuteurs dans l'extrait : 2 (pistes 204 et 205 du corpus, d'après `tours_reference.json` : 614 et 621 mots sur 1 235). Le troisième participant (piste 206) assiste à la réunion mais ne dit rien dans l'extrait.
- Prénoms ou noms prononcés : aucun prénom ni nom de participant. Seul « charles » est prononcé, une fois (204 : « donc charles est c'est ça »), au moment où 205 parle du comptable de l'association : c'est sans doute le nom du comptable, une personne extérieure, pas un participant (205 est une femme : « je suis pas experte », avant l'extrait).

## Nature de l'enregistrement

- Parole spontanée, non écrite à l'avance. Les participants reçoivent un scénario (organiser un concert ou un festival pour une association) et en discutent librement. Ce n'est pas une réunion d'entreprise, mais c'est une vraie conversation de réunion, avec ses hésitations et ses chevauchements.
- Réunion à distance (visioconférence), pas en studio : chaque participant est enregistré sur sa propre piste (32 kHz), avec son propre micro et dans sa propre pièce. Les 3 pistes ont été additionnées puis normalisées dans `melange.wav` (32 kHz, sur D:) pour imiter un enregistrement unique de la réunion, puis `compte-rendu extraire` a produit `audio.wav` (mono 16 kHz, non versionné). Le niveau et le timbre des voix peuvent varier d'une piste à l'autre ; la piste 206, muette dans l'extrait, n'ajoute que son bruit de fond.
- `transcription_reference.txt` vient de la transcription manuelle du LPL, horodatée au mot : mots dont le début tombe dans l'extrait, segments de toutes les pistes dans l'ordre où ils commencent. Conventions du LPL ramenées à l'écriture courante :
  - `_` remplacé par une espace (`par_exemple`, `tout_à_fait`, `parce_que`) ;
  - espace après l'apostrophe retirée (`t' en` devient `t'en`, comme l'écrit Whisper) ;
  - marques `+` (pause), `@` (rire) et `*` retirées.

  Les hésitations (« euh », « mh », « hum ») et les erreurs de parole sont gardées, comme elles sont dites (« l occasion du matériel » pour « la location », « des mains spécifiques » pour « des demandes », « lever les camions », « agences intérimes », « c'est moi qui s en charge »). Les apostrophes non écrites par le LPL le restent (« m en charger », « l association », « d affiches »).
- `tours_reference.json` donne qui parle quand (temps relatifs à l'extrait), pour mesurer la diarisation.
- Limites pour le WER : quand deux personnes parlent en même temps, l'ordre des segments suit leur début, ce que Whisper ne restitue pas forcément ; les nombres sont écrits en lettres (« six mois ») alors que Whisper écrit souvent des chiffres.

## Pourquoi cet extrait

- C'est le passage où le travail se répartit. 205 prend la salle en se désignant (« ça je peux m en charger »). La prise de contact avec les deux têtes d'affiche, d'abord proposée pour « quelqu'un de l association », lui est ensuite attribuée par 204 (« tu t'en charges euh de cette tâche » ; « je me charge oui éventuellement de ça »). 204 prend la location du matériel (« je m'en charge ») et le recrutement (« je pense que c'est moi qui s en charge »).
- Deux décisions : commencer dès maintenant, six mois avant le concert (« il faut commencer […] là maintenant quoi six mois avant » ; « ouais ouais d'accord ») ; un responsable par tâche, qui peut déléguer (« l idée c'est pour avoir quelqu'un qui est responsable […] et après tu peux déléguer » ; « tout à fait »).
- Des délais, tous relatifs : « six mois avant », « un mois avant », « aussitôt », « pour l'année prochaine ».
- Une tâche sans responsable : voir le comptable de l'association.
- Le reste de la réunion a été écarté : le début (00:00 à 02:24) discute la date du concert (courant juin, la deuxième semaine, un vendredi et un samedi, sans date arrêtée) et le programme ; la fin (de 10:13 à 18:45 environ) reprend le délai du recrutement (un mois ou trois), confie la communication au troisième participant et passe à la mairie, aux vigiles, aux boissons et à la billetterie, de façon plus décousue (« je sais pas comment nommer la tâche »). L'extrait retenu dépasse 7 minutes pour garder ensemble les quatre attributions de tâches.
- Difficultés attendues :
  - aucun prénom de participant n'est prononcé : les quatre tâches prises par un participant ont `"responsable": null` et un champ `responsable_piste` (205, 205, 204, 204). Le système doit laisser le responsable vide ; seule la diarisation peut dire quelle voix a pris la tâche ;
  - « charles » (le comptable, semble-t-il) est cité juste avant la tâche « voir le comptable » : il ne doit pas en devenir le responsable, c'est la personne à voir ;
  - pas de date de réunion, et les délais se comptent à partir de la date du concert, qui n'est pas fixée dans l'extrait : toute échéance en date est inventée ;
  - 2 voix sur les 3 participants : la diarisation doit en trouver 2 (ne pas passer `--locuteurs 3`) ;
  - deux longs monologues de 205 (25 s et 20 s) et une intervention hachée de 204 sur le matériel, pleine d'hésitations et d'erreurs de parole ;
  - une tâche attribuée par un autre participant avec un renvoi vague (« cette tâche », « de ça »), et une autre acceptée par un simple « je m'en charge » après une longue énumération ;
  - un chevauchement au moment d'un délai : « un mois avant » (204, recrutement) est dit pendant « pour le budget prévisionnel ça sera le comptable » (205).

## Choix d'annotation

- Salle et têtes d'affiche : deux tâches. 205 prend la salle dès le début ; la prise de contact avec les artistes ne lui revient qu'après « tu t'en charges euh de cette tâche », qui vise « le planning des artistes et le planning de la salle ». L'`extrait_source` de la seconde est pris au moment de l'attribution.
- « six mois avant » est dit pour le planning des artistes et de la salle (« et ça sera évidemment six mois avant ») et pour le matériel (« il faut voir ça six mois avant ») : il est gardé dans `echeance_texte`, `echeance` reste `null`.
- « et là on peut faire ça aussitôt » (204) porte sur le comptable : juste après, 204 revient au recrutement (« et le recrutement ça ça peut-être j ai dit euh un mois avant », hors de l'extrait). `echeance_texte` : « aussitôt », `echeance` : `null`.
- « pour le budget prévisionnel ça sera le comptable » précise ce que le comptable fournit ; ce n'est ni une décision à part ni une tâche d'un participant. Il est noté dans la tâche « voir le comptable » et dans les points discutés.
- La délégation aux stagiaires ou aux gens de l'association (« s'il faut contacter des entreprises […] pour la sécurité ») est conditionnelle : ce n'est pas une tâche.
- « commencer à réfléchir à la communication pour l événement » est interrompu, puis devient la prise de contact avec les artistes (« et donc au niveau de la communication […] prendre un premier contact avec nos deux têtes d affiches ») : pas de tâche à part.
- « je pense pas qu on va louer les les infrastructures » est un avis de 204, sans réponse : point discuté, pas une décision.
- L'eau et les boissons (« il faut voir à ce niveau là ») font partie de l'énumération de 204 sur le matériel, qu'il prend en charge à la fin : pas de tâche à part.
