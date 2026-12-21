# Évaluation de l'extraction : corpus reelles

Généré le 2026-12-19 par `compte-rendu evaluer`. LLM : `qwen2.5:3b` (Ollama, température 0). 5 réunions, 16 tâches et 18 décisions annotées. Transcription lue par les systèmes : transcription manuelle.

Appariement : même passage cité, passages à moins de 12 s avec des descriptions proches (Dice ≥ 0.25), ou descriptions très proches (Dice ≥ 0.5). Méthode dans `src/compte_rendu/evaluation/extraction.py` ; le détail des paires est en fin de fichier.

## Tâches

| Système | Annotées | Produites | Appariées | Précision | Rappel | F1 |
|---|---:|---:|---:|---:|---:|---:|
| Lexique seul (baseline, sans LLM) | 16 | 33 | 4 | 12 % | 25 % | 16 % |
| LLM + indices du lexique | 16 | 13 | 4 | 31 % | 25 % | 28 % |
| LLM + indices + complétion | 16 | 13 | 4 | 31 % | 25 % | 28 % |

## Responsables, sur les tâches appariées

Inventé : une valeur donnée alors que la réunion n'en dit rien (doit rester à 0). Juste vide : null des deux côtés. Voix juste / fausse : responsable désigné par l'étiquette de sa voix (« Locuteur 2 »), qui est ou n'est pas celle qui a pris la tâche.

| Système | Tâches | Exact | Juste vide | Manquant | Faux | Voix juste | Voix fausse | Inventé |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Lexique seul (baseline, sans LLM) | 4 | 0 | 4 | 0 | 0 | 0 | 0 | **0** |
| LLM + indices du lexique | 4 | 0 | 3 | 1 | 0 | 0 | 0 | **0** |
| LLM + indices + complétion | 4 | 0 | 3 | 1 | 0 | 0 | 0 | **0** |

## Échéances (date), sur les tâches appariées

Inventé : une valeur donnée alors que la réunion n'en dit rien (doit rester à 0). Juste vide : null des deux côtés.

| Système | Tâches | Exact | Juste vide | Manquant | Faux | Inventé |
|---|---:|---:|---:|---:|---:|---:|
| Lexique seul (baseline, sans LLM) | 4 | 0 | 4 | 0 | 0 | **0** |
| LLM + indices du lexique | 4 | 0 | 4 | 0 | 0 | **0** |
| LLM + indices + complétion | 4 | 0 | 4 | 0 | 0 | **0** |

## Décisions et fidélité

Fidélité : part des décisions et tâches produites dont l'extrait cité se retrouve dans la transcription.

| Système | Décisions P | Décisions R | Décisions F1 | Fidélité | Durée moyenne | Échecs |
|---|---:|---:|---:|---:|---:|---:|
| Lexique seul (baseline, sans LLM) | 29 % | 11 % | 16 % | 100 % | < 1 s | 0 |
| LLM + indices du lexique | 16 % | 17 % | 16 % | 91 % | 795 s | 1 |
| LLM + indices + complétion | 16 % | 17 % | 16 % | 91 % | 795 s | 1 |

## Appariement relu à l'aveugle

Paires données par une relecture qui ne savait pas quel système avait produit chaque élément (`docs/rapport/evaluation/appariement-relu-reelles.json`). Mêmes règles de comptage : chaque élément annoté n'est pris qu'une fois.

| Système | Tâches P | Tâches R | Tâches F1 | Décisions F1 | Responsables exacts / voix justes / voix fausses / faux | Échéances exactes / fausses | Inventés (resp. / éch.) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Lexique seul (baseline, sans LLM) | 21 % | 44 % | 29 % | 16 % | 0 / 0 / 0 / 0 | 0 / 0 | **0 / 0** |
| LLM + indices du lexique | 54 % | 44 % | 48 % | 16 % | 0 / 0 / 0 / 0 | 0 / 0 | **0 / 0** |
| LLM + indices + complétion | 54 % | 44 % | 48 % | 16 % | 0 / 0 / 0 / 0 | 0 / 0 | **0 / 0** |

## F1 des tâches par réunion

| Réunion | Lexique seul (baseline, sans LLM) | LLM + indices du lexique | LLM + indices + complétion |
|---|---:|---:|---:|
| reelle_02 | 0 % | 25 % | 25 % |
| reelle_03 | 33 % | 0 % | 0 % |
| reelle_04 | 0 % | – | – |
| reelle_05 | 40 % | 50 % | 50 % |
| reelle_06 | 12 % | 20 % | 20 % |

## Détail des appariements

### Lexique seul (baseline, sans LLM)

**reelle_02**

- Lancer un sondage, par exemple sur les réseaux sociaux, pour savoir si l'événement intéresse, et ouvrir des préréservations ← **non trouvée**
- Contacter les trois invités : Jeff Bezos d'abord par mail puis en le relançant jusqu'à ce qu'il réponde, la nièce directement ← **non trouvée**
- Réserver une salle au Palais des congrès pour les deux jours, en faisant jouer le réseau pour l'obtenir ← **non trouvée**
- en trop : « ben si il attend que j arrive non je vais faire ça par mail d'abord »
- en trop : « je vais trouver ça »
- en trop : « par mail dans un premier temps parce qu après peut-être il faudra passer au moins au téléphone »
- en trop : « est-ce que ça non il faut aussi dans quel sens il faut s y prendre parce que c'est ce que tu disais tout à l heure qu avant d avoir la salle il faut peut-être savoir si il y a du monde intéressé ou pas »
- en trop : « est-ce que ce serait pas carrément la première chose à faire en fait parce que si on contacte les invités »
- en trop : « si si si c'est la première chose à faire »
- en trop : « ouais mais en même temps c'est vrai que si on doit réserver la salle et tout peut-être faut peut-être le prévoir dès maintenant quoi »
- en trop : « c'est dès maintenant parce qu il faudra contacter les invités dès maintenant »

**reelle_03**

- Inviter six artistes, trois de jazz et trois de rock ← « euh parce qu on peut euh on peut on doit inviter six artistes » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- en trop : « et tant qu à faire mettre le rock à la fin parce que je pense que bon ils vont foutre le bordel et »
- en trop : « han il faudrait inviter »
- en trop : « off un truc comme ça je sais plus exactement le nom mais il faut les inviter ils sont super »
- en trop : « est-ce que est ce qu il faut qu on on fasse »

**reelle_04**

- Fixer l'ordre de projection des films (seul Titanic est placé, en dernier) ← **non trouvée**
- en trop : « comment l action d une personne simple a changé euh une vision du monde »
- en trop : « oui oui peut-être qu il faudrait un sujet plus actuel »
- en trop : « si c'est un cinéma art déco ou art nouveau tu aux pauses parce qu on aura des pauses il faut y penser on peut toujours avoir des intervenants qui nous fassent un cours euh d architecture sur euh sur le bâtiment »
- en trop : « après c'est sur c'est sur la durée qu il faut tenir hein mais comme tout le monde »

**reelle_05**

- Contacter le lycée pour savoir si la journée de l'écologie peut s'y tenir ← « du coup je pense que le première chose à faire c'est surtout contacter le lycée » (passages voisins) ; responsable juste_vide (None), échéance juste_vide (None)
- Contacter les intervenants qui feront les conférences ← **non trouvée**
- Faire les posters et les faire imprimer ← **non trouvée**
- Se renseigner sur le prix des posters sur tissu et dire aux autres s'il est trop élevé, auquel cas les posters seront en papier ← **non trouvée**
- Acheter le matériel des jeux de rôle et des fresques puis le fabriquer lors d'un petit atelier, travail confié à des bénévoles ← **non trouvée**
- Prévenir à l'avance la ferme voisine, voire lui commander les produits, pour qu'elle fournisse l'événement ← « après comme elle est petite faudrait peut-être la prévenir un peu en avance pour euh » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- en trop : « alors on doit commencer par choisir une date de l événement »
- en trop : « au mieux en fait je pense que ce serait bien d avoir les deux après il faut voir en fait si c'est possible avec le temps »

**reelle_06**

- Prendre rendez-vous avec la salle : dates disponibles et entreprises avec lesquelles elle travaille (bar, sécurité, ménage, son) ← **non trouvée**
- Contacter les deux têtes d'affiche pour connaître leurs plannings et leurs disponibilités de l'année prochaine ← « euh je me charge oui éventuellement de ça par contre après comme dit à mon avis il y en aura beaucoup beaucoup d'autres donc là on va déléguer euh aussi beaucoup aux stagiaires hein euh s'il faut contacter des entreprises euh euh pour euh la sécurité etcetera ça ça sera pour être quand même complètement aussi euh euh des stagiaires ou des gens de l association qui pourront s en charger » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- S'occuper de la location et du transport du matériel, dont les instruments spécifiques demandés par les artistes ← **non trouvée**
- Organiser le recrutement et la formation des stagiaires ou bénévoles qui assisteront pendant l'événement ← **non trouvée**
- Voir le comptable de l'association pour connaître le budget disponible et le budget prévisionnel ← **non trouvée**
- en trop : « euh je pense qu il faut euh »
- en trop : « euh il faut commencer euh ben là quasiment là maintenant quoi six mois avant moi je dirais »
- en trop : « d'accord bon je pense que l idée c'est pour avoir quelqu'un qui est responsable à ce niveau là voilà et après tu peux déléguer euh quand tu veux euh hein »
- en trop : « moi aussi je vais parler de »
- en trop : « moi j ai j ai je vais dire euh »
- en trop : « donc il faut voir aussi à ce niveau là »
- en trop : « alimentaire par exemple de l eau euh quelque chose comme ça boissons et tout ça voilà là aussi il faut voir à ce niveau là »
- en trop : « c'est ça ouais il y a des mains spécifiques voilà donc euh là je pense aussi il aussi il faut voir ça six mois avant »
- en trop : « il faut hum voilà il faut s organiser à ce niveau là comment on va faire le recrutement combien de personnes on a besoin et hum »
- en trop : « aussi euh comment on va les former en fait parce que s'il faut les former euh »
- en trop : « euh ça il faut faire ça peut-être euh »

### LLM + indices du lexique

**reelle_02**

- Lancer un sondage, par exemple sur les réseaux sociaux, pour savoir si l'événement intéresse, et ouvrir des préréservations ← **non trouvée**
- Contacter les trois invités : Jeff Bezos d'abord par mail puis en le relançant jusqu'à ce qu'il réponde, la nièce directement ← **non trouvée**
- Réserver une salle au Palais des congrès pour les deux jours, en faisant jouer le réseau pour l'obtenir ← « Réserver la salle : Palais des congrès » (passages voisins) ; responsable manquant (None), échéance juste_vide (None)
- en trop : « Lister les tâches »
- en trop : « Contact des invités : Maman »
- en trop : « Réserver la salle : Jeff Bezoz »
- en trop : « Mettre à disposition des pré réservations »

**reelle_03**

- Inviter six artistes, trois de jazz et trois de rock ← **non trouvée**
- en trop : « Inviter Spring Off »

**reelle_04** (échec : Le LLM a renvoyé un compte rendu invalide : 1 validation error for CompteRendu
  Invalid JSON: EOF while parsing a strin)

- Fixer l'ordre de projection des films (seul Titanic est placé, en dernier) ← **non trouvée**

**reelle_05**

- Contacter le lycée pour savoir si la journée de l'écologie peut s'y tenir ← **non trouvée**
- Contacter les intervenants qui feront les conférences ← **non trouvée**
- Faire les posters et les faire imprimer ← « Imprimer des posters » (passages voisins) ; responsable juste_vide (None), échéance juste_vide (None)
- Se renseigner sur le prix des posters sur tissu et dire aux autres s'il est trop élevé, auquel cas les posters seront en papier ← **non trouvée**
- Acheter le matériel des jeux de rôle et des fresques puis le fabriquer lors d'un petit atelier, travail confié à des bénévoles ← **non trouvée**
- Prévenir à l'avance la ferme voisine, voire lui commander les produits, pour qu'elle fournisse l'événement ← « Commander des fournitures pour la ferme » (passages voisins) ; responsable juste_vide (None), échéance juste_vide (None)

**reelle_06**

- Prendre rendez-vous avec la salle : dates disponibles et entreprises avec lesquelles elle travaille (bar, sécurité, ménage, son) ← « Réserver la salle et prendre rendez-vous avec la salle » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- Contacter les deux têtes d'affiche pour connaître leurs plannings et leurs disponibilités de l'année prochaine ← **non trouvée**
- S'occuper de la location et du transport du matériel, dont les instruments spécifiques demandés par les artistes ← **non trouvée**
- Organiser le recrutement et la formation des stagiaires ou bénévoles qui assisteront pendant l'événement ← **non trouvée**
- Voir le comptable de l'association pour connaître le budget disponible et le budget prévisionnel ← **non trouvée**
- en trop : « Commencer à réfléchir à la communication pour l'événement »
- en trop : « Voir comment la salle fonctionne et si elle partage les responsabilités avec d'autres entreprises »
- en trop : « Voir si la salle peut fournir des services comme l'alimentation et l'instrument »
- en trop : « Recruter et former les stagiaires/bénévoles »

### LLM + indices + complétion

**reelle_02**

- Lancer un sondage, par exemple sur les réseaux sociaux, pour savoir si l'événement intéresse, et ouvrir des préréservations ← **non trouvée**
- Contacter les trois invités : Jeff Bezos d'abord par mail puis en le relançant jusqu'à ce qu'il réponde, la nièce directement ← **non trouvée**
- Réserver une salle au Palais des congrès pour les deux jours, en faisant jouer le réseau pour l'obtenir ← « Réserver la salle : Palais des congrès » (passages voisins) ; responsable manquant (None), échéance juste_vide (None)
- en trop : « Lister les tâches »
- en trop : « Contact des invités : Maman »
- en trop : « Réserver la salle : Jeff Bezoz »
- en trop : « Mettre à disposition des pré réservations »

**reelle_03**

- Inviter six artistes, trois de jazz et trois de rock ← **non trouvée**
- en trop : « Inviter Spring Off »

**reelle_04** (échec : Le LLM a renvoyé un compte rendu invalide : 1 validation error for CompteRendu
  Invalid JSON: EOF while parsing a strin)

- Fixer l'ordre de projection des films (seul Titanic est placé, en dernier) ← **non trouvée**

**reelle_05**

- Contacter le lycée pour savoir si la journée de l'écologie peut s'y tenir ← **non trouvée**
- Contacter les intervenants qui feront les conférences ← **non trouvée**
- Faire les posters et les faire imprimer ← « Imprimer des posters » (passages voisins) ; responsable juste_vide (None), échéance juste_vide (None)
- Se renseigner sur le prix des posters sur tissu et dire aux autres s'il est trop élevé, auquel cas les posters seront en papier ← **non trouvée**
- Acheter le matériel des jeux de rôle et des fresques puis le fabriquer lors d'un petit atelier, travail confié à des bénévoles ← **non trouvée**
- Prévenir à l'avance la ferme voisine, voire lui commander les produits, pour qu'elle fournisse l'événement ← « Commander des fournitures pour la ferme » (passages voisins) ; responsable juste_vide (None), échéance juste_vide (None)

**reelle_06**

- Prendre rendez-vous avec la salle : dates disponibles et entreprises avec lesquelles elle travaille (bar, sécurité, ménage, son) ← « Réserver la salle et prendre rendez-vous avec la salle » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- Contacter les deux têtes d'affiche pour connaître leurs plannings et leurs disponibilités de l'année prochaine ← **non trouvée**
- S'occuper de la location et du transport du matériel, dont les instruments spécifiques demandés par les artistes ← **non trouvée**
- Organiser le recrutement et la formation des stagiaires ou bénévoles qui assisteront pendant l'événement ← **non trouvée**
- Voir le comptable de l'association pour connaître le budget disponible et le budget prévisionnel ← **non trouvée**
- en trop : « Commencer à réfléchir à la communication pour l'événement »
- en trop : « Voir comment la salle fonctionne et si elle partage les responsabilités avec d'autres entreprises »
- en trop : « Voir si la salle peut fournir des services comme l'alimentation et l'instrument »
- en trop : « Recruter et former les stagiaires/bénévoles »
