# Réelle 02 : planification d'un événement avec trois invités (SUMM-RE, réunion 013c_EAPD)

- Adresse : https://huggingface.co/datasets/linagora/SUMM-RE, split `test`, réunion `013c_EAPD` (pistes 042, 043, 044 et 045 ; une copie est sur `D:\nlp-arato\telechargements\summ-re\test\013c_EAPD\`)
- Organisateur : corpus SUMM-RE, enregistré et transcrit à la main par le Laboratoire Parole et Langage (LPL, Aix-Marseille Université), partagé par LINAGORA, projet ANR-20-CE23-0017. Référence : Hunter et al. (2024), « SUMM-RE: A corpus of French meeting-style conversations », https://hal.science/hal-04623038/
- Date de la réunion : inconnue (`null` dans `annotations.json`). Rien de ce qui est dit ne donne le jour : l'événement est prévu pour juin 2022 et un participant dit « on fait bien de s'y prendre un an à l'avance », ce qui place la réunion vers le milieu de 2021, sans plus de précision. Le reste de la réunion n'en dit pas plus (« à partir du mois de janvier » pour une tâche, « j'espère en deux mille vingt deux »). « Choisir une date dans trois semaines au minimum » est une consigne du scénario, pas un indice de date. La date réelle de l'enregistrement n'est pas publiée.
- Consulté le : 2026-12-17
- Conditions de réutilisation : licence CC BY-SA 4.0. Créditer LINAGORA et le LPL. La transcription de référence, les tours de parole et les annotations de ce dossier sont des œuvres dérivées : elles restent sous CC BY-SA 4.0.
- Extrait : de 00:00:00 à 00:06:51 (durée : 6 min 51 s), le début d'une réunion de 20 min
- Nombre de locuteurs dans l'extrait : 4 (pistes 042, 043, 044 et 045 du corpus, d'après `tours_reference.json`)
- Prénoms ou noms prononcés :
  - Marie (piste 043, participante) : 044 l'appelle aussi « maman ». Les deux désignent la même personne : 044 dit « maman a été partie pour négocier avec jeff bezos », 043 répond « je vais faire ça par mail d'abord », puis 044 note « contact fait par marie » et récapitule plus tard « le contact des invités qui sera fait par maman ». Plus loin dans la réunion, hors de l'extrait, une même tâche est notée « par marie » puis « par maman ». L'enregistrement a été fait à domicile : 043 est sans doute la mère de 044.
  - Anne (piste 042, participante) : « moi je veux bien hein », puis 044 note « par anne ».
  - Christophe (piste 045, participant) : « je m en occupe », puis « aller c'est pour christophe ».
  - Le prénom de 044, qui mène la réunion et note les tâches, n'est pas prononcé dans l'extrait.
  - Jeff Bezos : un des trois invités, pas un participant. Une « nièce » est aussi invitée, sans être nommée.

## Nature de l'enregistrement

- Parole spontanée, non écrite à l'avance. Les participants reçoivent un scénario (planifier un événement) et en discutent librement, enregistrés à domicile. Ce n'est pas une réunion d'entreprise, mais c'est une vraie conversation de réunion, avec ses hésitations, ses plaisanteries et ses chevauchements.
- Chaque participant avait son propre micro. Les 4 pistes ont été additionnées puis normalisées dans `melange.wav` (48 kHz, sur D:) pour imiter un enregistreur unique posé sur la table, puis `compte-rendu extraire` a produit `audio.wav` (mono 16 kHz). Chaque micro capte aussi les voisins : le mélange a un léger écho.
- `transcription_reference.txt` et `tours_reference.json` viennent de la transcription manuelle du LPL (horodatage des mots), produits par `preparer_summre.py extrait` sans retouche : mots dont le début tombe dans l'extrait, segments de toutes les pistes dans l'ordre où ils commencent. Conventions du LPL ramenées à l'écriture courante :
  - `_` remplacé par une espace (`du_coup`, `à_partir_de`) ;
  - espace après l'apostrophe retirée (`j' ai` devient `j'ai`, comme l'écrit Whisper) ;
  - marques `+` (pause), `@` (rire) et `*` retirées.

  Les hésitations (« euh », « mh ») sont gardées, comme elles sont dites, ainsi que les graphies du transcripteur (« préservations » pour « préréservations », « 1er »).
- Limites pour le WER : quand deux personnes parlent en même temps, l'ordre des segments suit leur début, ce que Whisper ne restitue pas forcément ; les nombres sont le plus souvent écrits en lettres (« deux mille vingt deux ») alors que Whisper écrit souvent des chiffres.

## Pourquoi cet extrait

- Une décision nette : la date de l'événement, le premier samedi de juin 2022, soit le 4 (« alors ce sera le quatre parfait »). D'autres décisions : un seul interlocuteur pour les trois invités, le sondage en premier, le Palais des congrès comme salle.
- Une répartition explicite du travail, tâche par tâche, avec une personne nommée pour chacune : sondage et préréservations (Anne), contact des invités (Marie), réservation de la salle (Christophe).
- Des délais, mais pas d'échéance datable : chaque tâche commence « dès maintenant ». Le système ne doit pas inventer de date. Sans date de réunion connue, aucune échéance ne peut être calculée.
- Difficultés attendues :
  - 4 voix, une qui domine (044 dit plus de la moitié des mots, il dicte en tapant), beaucoup de répliques très courtes (« mh », « ouais ») et quelques chevauchements ;
  - les prénoms sont dits au moment où 044 note la tâche (« par anne », « fait par marie »), après que la personne s'est proposée (« moi je veux bien », « je m en occupe ») : il faut relier les deux ;
  - Marie est aussi appelée « maman », qui n'est pas un prénom : un système peut en faire un responsable « maman » ou ne pas reconnaître Marie ;
  - un nom propre extérieur (Jeff Bezos) qui n'est pas un participant ;
  - l'ordre des tâches change deux fois (la salle, puis les invités, puis le sondage en premier) : seul le dernier ordre est une décision ;
  - aucune échéance précise : `echeance` doit rester `null` partout, `echeance_texte` garde « dès maintenant ».
