# Évaluation de l'extraction : corpus reelles

Généré le 2026-12-19 par `compte-rendu evaluer`. LLM : `qwen2.5:3b` (Ollama, température 0). 5 réunions, 16 tâches et 18 décisions annotées. Transcription lue par les systèmes : Whisper small.

Appariement : même passage cité, passages à moins de 12 s avec des descriptions proches (Dice ≥ 0.25), ou descriptions très proches (Dice ≥ 0.5). Méthode dans `src/compte_rendu/evaluation/extraction.py` ; le détail des paires est en fin de fichier.

## Tâches

| Système | Annotées | Produites | Appariées | Précision | Rappel | F1 |
|---|---:|---:|---:|---:|---:|---:|
| Lexique seul (baseline, sans LLM) | 16 | 33 | 4 | 12 % | 25 % | 16 % |
| LLM, transcription seule | 16 | 14 | 4 | 29 % | 25 % | 27 % |
| LLM, transcription seule + complétion | 16 | 14 | 4 | 29 % | 25 % | 27 % |
| LLM + indices du lexique | 16 | 27 | 4 | 15 % | 25 % | 19 % |
| LLM + indices + complétion | 16 | 27 | 4 | 15 % | 25 % | 19 % |

## Responsables, sur les tâches appariées

Inventé : une valeur donnée alors que la réunion n'en dit rien (doit rester à 0). Juste vide : null des deux côtés. Voix juste / fausse : responsable désigné par l'étiquette de sa voix (« Locuteur 2 »), qui est ou n'est pas celle qui a pris la tâche.

| Système | Tâches | Exact | Juste vide | Manquant | Faux | Voix juste | Voix fausse | Inventé |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Lexique seul (baseline, sans LLM) | 4 | 0 | 4 | 0 | 0 | 0 | 0 | **0** |
| LLM, transcription seule | 4 | 0 | 4 | 0 | 0 | 0 | 0 | **0** |
| LLM, transcription seule + complétion | 4 | 0 | 4 | 0 | 0 | 0 | 0 | **0** |
| LLM + indices du lexique | 4 | 0 | 1 | 0 | 0 | 2 | 0 | **1** |
| LLM + indices + complétion | 4 | 0 | 1 | 0 | 0 | 2 | 0 | **1** |

## Échéances (date), sur les tâches appariées

Inventé : une valeur donnée alors que la réunion n'en dit rien (doit rester à 0). Juste vide : null des deux côtés.

| Système | Tâches | Exact | Juste vide | Manquant | Faux | Inventé |
|---|---:|---:|---:|---:|---:|---:|
| Lexique seul (baseline, sans LLM) | 4 | 0 | 4 | 0 | 0 | **0** |
| LLM, transcription seule | 4 | 0 | 4 | 0 | 0 | **0** |
| LLM, transcription seule + complétion | 4 | 0 | 4 | 0 | 0 | **0** |
| LLM + indices du lexique | 4 | 0 | 4 | 0 | 0 | **0** |
| LLM + indices + complétion | 4 | 0 | 4 | 0 | 0 | **0** |

## Décisions et fidélité

Fidélité : part des décisions et tâches produites dont l'extrait cité se retrouve dans la transcription.

| Système | Décisions P | Décisions R | Décisions F1 | Fidélité | Durée moyenne | Échecs |
|---|---:|---:|---:|---:|---:|---:|
| Lexique seul (baseline, sans LLM) | 100 % | 6 % | 11 % | 100 % | < 1 s | 0 |
| LLM, transcription seule | 25 % | 22 % | 24 % | 97 % | 819 s | 2 |
| LLM, transcription seule + complétion | 25 % | 22 % | 24 % | 97 % | 819 s | 2 |
| LLM + indices du lexique | 26 % | 39 % | 31 % | 78 % | 340 s | 0 |
| LLM + indices + complétion | 26 % | 39 % | 31 % | 78 % | 340 s | 0 |

## Appariement relu

Paires données par une relecture où chaque élément produit est présenté dans le désordre, sans le nom du système (`docs/rapport/evaluation/appariement-relu-reelles.json`). Mêmes règles de comptage : chaque élément annoté n'est pris qu'une fois.

| Système | Tâches P | Tâches R | Tâches F1 | Décisions F1 | Responsables exacts / voix justes / voix fausses / faux | Échéances exactes / fausses | Inventés (resp. / éch.) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Lexique seul (baseline, sans LLM) | 18 % | 38 % | 24 % | 11 % | 0 / 0 / 0 / 0 | 0 / 0 | **0 / 0** |
| LLM, transcription seule | 64 % | 56 % | 60 % | 6 % | 0 / 0 / 0 / 0 | 0 / 0 | **0 / 0** |
| LLM, transcription seule + complétion | 64 % | 56 % | 60 % | 6 % | 0 / 0 / 0 / 0 | 0 / 0 | **0 / 0** |
| LLM + indices du lexique | 33 % | 56 % | 42 % | 18 % | 0 / 2 / 0 / 0 | 0 / 0 | **1 / 0** |
| LLM + indices + complétion | 33 % | 56 % | 42 % | 18 % | 0 / 2 / 0 / 0 | 0 / 0 | **1 / 0** |

## F1 des tâches par réunion

| Réunion | Lexique seul (baseline, sans LLM) | LLM, transcription seule | LLM, transcription seule + complétion | LLM + indices du lexique | LLM + indices + complétion |
|---|---:|---:|---:|---:|---:|
| reelle_02 | 0 % | 0 % | 0 % | 0 % | 0 % |
| reelle_03 | 33 % | 0 % | 0 % | 29 % | 29 % |
| reelle_04 | 0 % | – | – | 0 % | 0 % |
| reelle_05 | 46 % | 73 % | 73 % | 60 % | 60 % |
| reelle_06 | 0 % | – | – | 0 % | 0 % |

## Détail des appariements

### Lexique seul (baseline, sans LLM)

**reelle_02**

- Lancer un sondage, par exemple sur les réseaux sociaux, pour savoir si l'événement intéresse, et ouvrir des préréservations ← **non trouvée**
- Contacter les trois invités : Jeff Bezos d'abord par mail puis en le relançant jusqu'à ce qu'il réponde, la nièce directement ← **non trouvée**
- Réserver une salle au Palais des congrès pour les deux jours, en faisant jouer le réseau pour l'obtenir ← **non trouvée**
- en trop : « Il faut »
- en trop : « ce serait carrément la première chose à faire, en fait ? »
- en trop : « si on doit réserver la salle et tout, »
- en trop : « peut-être, il faut peut-être le prévoir. »
- en trop : « Ben, c'est dès maintenant, parce qu'il faudra contacter les invités »
- en trop : « Parce qu'en fait, il faut faire les choses. »

**reelle_03**

- Inviter six artistes, trois de jazz et trois de rock ← « Parce qu'on peut on doit inviter six artistes. » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- en trop : « Et il est temps qu'à faire mettre le rock à la fin parce que je pense qu'ils vont foutre le bordel. »
- en trop : « Je ne sais plus exactement le nom mais il faut les inviter, ils sont super. »
- en trop : « Donc il faut voir aussi comment fait notre emploi du temps de la journée. »
- en trop : « puis il faut compter une pause. »

**reelle_04**

- Fixer l'ordre de projection des films (seul Titanic est placé, en dernier) ← **non trouvée**
- en trop : « Comment l'action d'une personne simple a changé une vision du monde ? »
- en trop : « Peut-être qu'il faudrait un sujet plus actuel. »
- en trop : « il faut y penser. »
- en trop : « qu'il faut tenir, mais comme tout le monde. »

**reelle_05**

- Contacter le lycée pour savoir si la journée de l'écologie peut s'y tenir ← « premier chose à faire c'est surtout contacter le lycée pour savoir si c'est déjà possible » (passages voisins) ; responsable juste_vide (None), échéance juste_vide (None)
- Contacter les intervenants qui feront les conférences ← **non trouvée**
- Faire les posters et les faire imprimer ← **non trouvée**
- Se renseigner sur le prix des posters sur tissu et dire aux autres s'il est trop élevé, auquel cas les posters seront en papier ← **non trouvée**
- Acheter le matériel des jeux de rôle et des fresques puis le fabriquer lors d'un petit atelier, travail confié à des bénévoles ← « il faut juste que quelqu'un aille acheter on peut envoyer des bénévoles à les acheter » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- Prévenir à l'avance la ferme voisine, voire lui commander les produits, pour qu'elle fournisse l'événement ← « il faudrait peut-être l'après-venir un peu en avance pour. » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- en trop : « Alors on doit commencer par »
- en trop : « parlé de conférences, il faut voir un peu qui veut prendre en change. »
- en trop : « Après il faut voir en fait si c'est possible avec le temps. »
- en trop : « Après il faut voir combien est-ce qu'on en fait sur quel thème »

**reelle_06**

- Prendre rendez-vous avec la salle : dates disponibles et entreprises avec lesquelles elle travaille (bar, sécurité, ménage, son) ← **non trouvée**
- Contacter les deux têtes d'affiche pour connaître leurs plannings et leurs disponibilités de l'année prochaine ← **non trouvée**
- S'occuper de la location et du transport du matériel, dont les instruments spécifiques demandés par les artistes ← **non trouvée**
- Organiser le recrutement et la formation des stagiaires ou bénévoles qui assisteront pendant l'événement ← **non trouvée**
- Voir le comptable de l'association pour connaître le budget disponible et le budget prévisionnel ← **non trouvée**
- en trop : « Je pense qu'il faut voir si cette salle travaille par exemple avec d'autres associations, »
- en trop : « Il faut commencer là, quasiment là maintenant. »
- en trop : « après tu peux déléguer... »
- en trop : « Parce que moi aussi je vais parler de... »
- en trop : « Moi je vais dire l'occasion de matériel. »
- en trop : « il faut voir aussi à ce niveau-là. »
- en trop : « Là aussi il faut voir à »
- en trop : « Là je pense que ça aussi, il faut voir ça six mois avant. »
- en trop : « Il faut se caniser à ce niveau-là, comment on va recoutement, »
- en trop : « Parce que s'il faut les fromer... »
- en trop : « Ça, il faut faire ça peut-être. »

### LLM, transcription seule

**reelle_02**

- Lancer un sondage, par exemple sur les réseaux sociaux, pour savoir si l'événement intéresse, et ouvrir des préréservations ← **non trouvée**
- Contacter les trois invités : Jeff Bezos d'abord par mail puis en le relançant jusqu'à ce qu'il réponde, la nièce directement ← **non trouvée**
- Réserver une salle au Palais des congrès pour les deux jours, en faisant jouer le réseau pour l'obtenir ← **non trouvée**
- en trop : « Contact des invités »
- en trop : « Réservation d'une salle »
- en trop : « Pré-réservation »
- en trop : « Sondage »

**reelle_03**

- Inviter six artistes, trois de jazz et trois de rock ← **non trouvée**
- en trop : « Inviter les artistes (Spring Off) »
- en trop : « Programmer les concerts (matin, après-midi, soir) »
- en trop : « Programmer les artistes (groupe connus, moins connus) »
- en trop : « Programmer les horaires (14h-1h du matin) »
- en trop : « Programmer les jours (2 jours, 4 jours) »

**reelle_04** (échec : Le LLM a renvoyé un compte rendu invalide : 1 validation error for CompteRendu
  Invalid JSON: EOF while parsing a strin)

- Fixer l'ordre de projection des films (seul Titanic est placé, en dernier) ← **non trouvée**

**reelle_05**

- Contacter le lycée pour savoir si la journée de l'écologie peut s'y tenir ← « Contacter le lycée pour savoir si c'est possible de faire l'événement là-bas » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- Contacter les intervenants qui feront les conférences ← « Contacter les intervenants pour les conférences » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- Faire les posters et les faire imprimer ← « Imprimer et imprimer des posters » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- Se renseigner sur le prix des posters sur tissu et dire aux autres s'il est trop élevé, auquel cas les posters seront en papier ← **non trouvée**
- Acheter le matériel des jeux de rôle et des fresques puis le fabriquer lors d'un petit atelier, travail confié à des bénévoles ← **non trouvée**
- Prévenir à l'avance la ferme voisine, voire lui commander les produits, pour qu'elle fournisse l'événement ← « Commander des produits de la ferme » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- en trop : « Acheter et fabriquer le matériel pour les jeux de roule »

**reelle_06** (échec : Le LLM a renvoyé un compte rendu invalide : 1 validation error for CompteRendu
  Invalid JSON: EOF while parsing a strin)

- Prendre rendez-vous avec la salle : dates disponibles et entreprises avec lesquelles elle travaille (bar, sécurité, ménage, son) ← **non trouvée**
- Contacter les deux têtes d'affiche pour connaître leurs plannings et leurs disponibilités de l'année prochaine ← **non trouvée**
- S'occuper de la location et du transport du matériel, dont les instruments spécifiques demandés par les artistes ← **non trouvée**
- Organiser le recrutement et la formation des stagiaires ou bénévoles qui assisteront pendant l'événement ← **non trouvée**
- Voir le comptable de l'association pour connaître le budget disponible et le budget prévisionnel ← **non trouvée**

### LLM, transcription seule + complétion

**reelle_02**

- Lancer un sondage, par exemple sur les réseaux sociaux, pour savoir si l'événement intéresse, et ouvrir des préréservations ← **non trouvée**
- Contacter les trois invités : Jeff Bezos d'abord par mail puis en le relançant jusqu'à ce qu'il réponde, la nièce directement ← **non trouvée**
- Réserver une salle au Palais des congrès pour les deux jours, en faisant jouer le réseau pour l'obtenir ← **non trouvée**
- en trop : « Contact des invités »
- en trop : « Réservation d'une salle »
- en trop : « Pré-réservation »
- en trop : « Sondage »

**reelle_03**

- Inviter six artistes, trois de jazz et trois de rock ← **non trouvée**
- en trop : « Inviter les artistes (Spring Off) »
- en trop : « Programmer les concerts (matin, après-midi, soir) »
- en trop : « Programmer les artistes (groupe connus, moins connus) »
- en trop : « Programmer les horaires (14h-1h du matin) »
- en trop : « Programmer les jours (2 jours, 4 jours) »

**reelle_04** (échec : Le LLM a renvoyé un compte rendu invalide : 1 validation error for CompteRendu
  Invalid JSON: EOF while parsing a strin)

- Fixer l'ordre de projection des films (seul Titanic est placé, en dernier) ← **non trouvée**

**reelle_05**

- Contacter le lycée pour savoir si la journée de l'écologie peut s'y tenir ← « Contacter le lycée pour savoir si c'est possible de faire l'événement là-bas » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- Contacter les intervenants qui feront les conférences ← « Contacter les intervenants pour les conférences » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- Faire les posters et les faire imprimer ← « Imprimer et imprimer des posters » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- Se renseigner sur le prix des posters sur tissu et dire aux autres s'il est trop élevé, auquel cas les posters seront en papier ← **non trouvée**
- Acheter le matériel des jeux de rôle et des fresques puis le fabriquer lors d'un petit atelier, travail confié à des bénévoles ← **non trouvée**
- Prévenir à l'avance la ferme voisine, voire lui commander les produits, pour qu'elle fournisse l'événement ← « Commander des produits de la ferme » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- en trop : « Acheter et fabriquer le matériel pour les jeux de roule »

**reelle_06** (échec : Le LLM a renvoyé un compte rendu invalide : 1 validation error for CompteRendu
  Invalid JSON: EOF while parsing a strin)

- Prendre rendez-vous avec la salle : dates disponibles et entreprises avec lesquelles elle travaille (bar, sécurité, ménage, son) ← **non trouvée**
- Contacter les deux têtes d'affiche pour connaître leurs plannings et leurs disponibilités de l'année prochaine ← **non trouvée**
- S'occuper de la location et du transport du matériel, dont les instruments spécifiques demandés par les artistes ← **non trouvée**
- Organiser le recrutement et la formation des stagiaires ou bénévoles qui assisteront pendant l'événement ← **non trouvée**
- Voir le comptable de l'association pour connaître le budget disponible et le budget prévisionnel ← **non trouvée**

### LLM + indices du lexique

**reelle_02**

- Lancer un sondage, par exemple sur les réseaux sociaux, pour savoir si l'événement intéresse, et ouvrir des préréservations ← **non trouvée**
- Contacter les trois invités : Jeff Bezos d'abord par mail puis en le relançant jusqu'à ce qu'il réponde, la nièce directement ← **non trouvée**
- Réserver une salle au Palais des congrès pour les deux jours, en faisant jouer le réseau pour l'obtenir ← **non trouvée**
- en trop : « Lister les tâches »
- en trop : « Réserver la salle »
- en trop : « Contacter les invités »
- en trop : « Faire des sondages pour pré-réservations »

**reelle_03**

- Inviter six artistes, trois de jazz et trois de rock ← « Inviter un groupe de jazz » (passages voisins) ; responsable juste_vide (None), échéance juste_vide (None)
- en trop : « Inviter un groupe de jazz »
- en trop : « Inviter un groupe de jazz »
- en trop : « Inviter un groupe de jazz »
- en trop : « Inviter un groupe de jazz »
- en trop : « Inviter un groupe de jazz »

**reelle_04**

- Fixer l'ordre de projection des films (seul Titanic est placé, en dernier) ← **non trouvée**
- en trop : « Écrire comment Park »
- en trop : « Écrire les films »
- en trop : « Écrire l'ordre des films »

**reelle_05**

- Contacter le lycée pour savoir si la journée de l'écologie peut s'y tenir ← « Contacter le lycée pour l'événement » (même passage) ; responsable voix juste (Locuteur 3), échéance juste_vide (None)
- Contacter les intervenants qui feront les conférences ← **non trouvée**
- Faire les posters et les faire imprimer ← « Imprimer des posters » (même passage) ; responsable voix juste (Locuteur 1), échéance juste_vide (None)
- Se renseigner sur le prix des posters sur tissu et dire aux autres s'il est trop élevé, auquel cas les posters seront en papier ← **non trouvée**
- Acheter le matériel des jeux de rôle et des fresques puis le fabriquer lors d'un petit atelier, travail confié à des bénévoles ← « Organiser un atelier pour les bénévoles » (même passage) ; responsable invente (Locuteur 1), échéance juste_vide (None)
- Prévenir à l'avance la ferme voisine, voire lui commander les produits, pour qu'elle fournisse l'événement ← **non trouvée**
- en trop : « Fournir des jeux de roule »

**reelle_06**

- Prendre rendez-vous avec la salle : dates disponibles et entreprises avec lesquelles elle travaille (bar, sécurité, ménage, son) ← **non trouvée**
- Contacter les deux têtes d'affiche pour connaître leurs plannings et leurs disponibilités de l'année prochaine ← **non trouvée**
- S'occuper de la location et du transport du matériel, dont les instruments spécifiques demandés par les artistes ← **non trouvée**
- Organiser le recrutement et la formation des stagiaires ou bénévoles qui assisteront pendant l'événement ← **non trouvée**
- Voir le comptable de l'association pour connaître le budget disponible et le budget prévisionnel ← **non trouvée**
- en trop : « Réservé la salle et vérifier si elle travaille avec d'autres entreprises »
- en trop : « Commencer à réfléchir à la communication pour l'événement »
- en trop : « Contacter des entreprises pour la sécurité, le bar, le ménage et les ingénieurs du son »
- en trop : « Chercher d'autres entreprises pour certaines tâches »
- en trop : « Commencer à réfléchir à la communication pour l'événement »
- en trop : « Tâche à être prise en charge par Simon »
- en trop : « Déléguer certaines tâches à des stagiaires ou des bénévoles »
- en trop : « Déterminer le niveau de responsabilité de chaque personne »
- en trop : « Déterminer combien de personnes seront nécessaires pour le recrutement »
- en trop : « Déterminer le niveau de responsabilité de la sous-traitance »

### LLM + indices + complétion

**reelle_02**

- Lancer un sondage, par exemple sur les réseaux sociaux, pour savoir si l'événement intéresse, et ouvrir des préréservations ← **non trouvée**
- Contacter les trois invités : Jeff Bezos d'abord par mail puis en le relançant jusqu'à ce qu'il réponde, la nièce directement ← **non trouvée**
- Réserver une salle au Palais des congrès pour les deux jours, en faisant jouer le réseau pour l'obtenir ← **non trouvée**
- en trop : « Lister les tâches »
- en trop : « Réserver la salle »
- en trop : « Contacter les invités »
- en trop : « Faire des sondages pour pré-réservations »

**reelle_03**

- Inviter six artistes, trois de jazz et trois de rock ← « Inviter un groupe de jazz » (passages voisins) ; responsable juste_vide (None), échéance juste_vide (None)
- en trop : « Inviter un groupe de jazz »
- en trop : « Inviter un groupe de jazz »
- en trop : « Inviter un groupe de jazz »
- en trop : « Inviter un groupe de jazz »
- en trop : « Inviter un groupe de jazz »

**reelle_04**

- Fixer l'ordre de projection des films (seul Titanic est placé, en dernier) ← **non trouvée**
- en trop : « Écrire comment Park »
- en trop : « Écrire les films »
- en trop : « Écrire l'ordre des films »

**reelle_05**

- Contacter le lycée pour savoir si la journée de l'écologie peut s'y tenir ← « Contacter le lycée pour l'événement » (même passage) ; responsable voix juste (Locuteur 3), échéance juste_vide (None)
- Contacter les intervenants qui feront les conférences ← **non trouvée**
- Faire les posters et les faire imprimer ← « Imprimer des posters » (même passage) ; responsable voix juste (Locuteur 1), échéance juste_vide (None)
- Se renseigner sur le prix des posters sur tissu et dire aux autres s'il est trop élevé, auquel cas les posters seront en papier ← **non trouvée**
- Acheter le matériel des jeux de rôle et des fresques puis le fabriquer lors d'un petit atelier, travail confié à des bénévoles ← « Organiser un atelier pour les bénévoles » (même passage) ; responsable invente (Locuteur 1), échéance juste_vide (None)
- Prévenir à l'avance la ferme voisine, voire lui commander les produits, pour qu'elle fournisse l'événement ← **non trouvée**
- en trop : « Fournir des jeux de roule »

**reelle_06**

- Prendre rendez-vous avec la salle : dates disponibles et entreprises avec lesquelles elle travaille (bar, sécurité, ménage, son) ← **non trouvée**
- Contacter les deux têtes d'affiche pour connaître leurs plannings et leurs disponibilités de l'année prochaine ← **non trouvée**
- S'occuper de la location et du transport du matériel, dont les instruments spécifiques demandés par les artistes ← **non trouvée**
- Organiser le recrutement et la formation des stagiaires ou bénévoles qui assisteront pendant l'événement ← **non trouvée**
- Voir le comptable de l'association pour connaître le budget disponible et le budget prévisionnel ← **non trouvée**
- en trop : « Réservé la salle et vérifier si elle travaille avec d'autres entreprises »
- en trop : « Commencer à réfléchir à la communication pour l'événement »
- en trop : « Contacter des entreprises pour la sécurité, le bar, le ménage et les ingénieurs du son »
- en trop : « Chercher d'autres entreprises pour certaines tâches »
- en trop : « Commencer à réfléchir à la communication pour l'événement »
- en trop : « Tâche à être prise en charge par Simon »
- en trop : « Déléguer certaines tâches à des stagiaires ou des bénévoles »
- en trop : « Déterminer le niveau de responsabilité de chaque personne »
- en trop : « Déterminer combien de personnes seront nécessaires pour le recrutement »
- en trop : « Déterminer le niveau de responsabilité de la sous-traitance »
