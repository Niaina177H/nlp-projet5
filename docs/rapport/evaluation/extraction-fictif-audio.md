# Évaluation de l'extraction : corpus fictif-audio

Généré le 2026-12-19 par `compte-rendu evaluer`. LLM : `qwen2.5:3b` (Ollama, température 0). 5 réunions, 23 tâches et 11 décisions annotées. Transcription lue par les systèmes : Whisper small.

Appariement : même passage cité, passages à moins de 12 s avec des descriptions proches (Dice ≥ 0.25), ou descriptions très proches (Dice ≥ 0.5). Méthode dans `src/compte_rendu/evaluation/extraction.py` ; le détail des paires est en fin de fichier.

## Tâches

| Système | Annotées | Produites | Appariées | Précision | Rappel | F1 |
|---|---:|---:|---:|---:|---:|---:|
| Lexique seul (baseline, sans LLM) | 23 | 25 | 14 | 56 % | 61 % | 58 % |
| LLM + indices + complétion | 23 | 17 | 12 | 71 % | 52 % | 60 % |

## Responsables, sur les tâches appariées

Inventé : une valeur donnée alors que la réunion n'en dit rien (doit rester à 0). Juste vide : null des deux côtés. Voix juste / fausse : responsable désigné par l'étiquette de sa voix (« Locuteur 2 »), qui est ou n'est pas celle qui a pris la tâche.

| Système | Tâches | Exact | Juste vide | Manquant | Faux | Voix juste | Voix fausse | Inventé |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Lexique seul (baseline, sans LLM) | 14 | 3 | 4 | 7 | 0 | 0 | 0 | **0** |
| LLM + indices + complétion | 12 | 3 | 1 | 8 | 0 | 0 | 0 | **0** |

## Échéances (date), sur les tâches appariées

Inventé : une valeur donnée alors que la réunion n'en dit rien (doit rester à 0). Juste vide : null des deux côtés.

| Système | Tâches | Exact | Juste vide | Manquant | Faux | Inventé |
|---|---:|---:|---:|---:|---:|---:|
| Lexique seul (baseline, sans LLM) | 14 | 5 | 6 | 3 | 0 | **0** |
| LLM + indices + complétion | 12 | 5 | 3 | 3 | 1 | **0** |

## Décisions et fidélité

Fidélité : part des décisions et tâches produites dont l'extrait cité se retrouve dans la transcription.

| Système | Décisions P | Décisions R | Décisions F1 | Fidélité | Durée moyenne | Échecs |
|---|---:|---:|---:|---:|---:|---:|
| Lexique seul (baseline, sans LLM) | 36 % | 45 % | 40 % | 100 % | < 1 s | 0 |
| LLM + indices + complétion | 36 % | 73 % | 48 % | 64 % | 447 s | 0 |

## Appariement relu

Paires données par une relecture où chaque élément produit est présenté dans le désordre, sans le nom du système (`docs/rapport/evaluation/appariement-relu-fictif-audio.json`). Mêmes règles de comptage : chaque élément annoté n'est pris qu'une fois.

| Système | Tâches P | Tâches R | Tâches F1 | Décisions F1 | Responsables exacts / voix justes / voix fausses / faux | Échéances exactes / fausses | Inventés (resp. / éch.) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Lexique seul (baseline, sans LLM) | 56 % | 61 % | 58 % | 40 % | 3 / 0 / 0 / 0 | 5 / 0 | **0 / 0** |
| LLM + indices + complétion | 94 % | 70 % | 80 % | 36 % | 4 / 0 / 0 / 1 | 8 / 1 | **0 / 0** |

## F1 des tâches par réunion

| Réunion | Lexique seul (baseline, sans LLM) | LLM + indices + complétion |
|---|---:|---:|
| reunion_01 | 67 % | 29 % |
| reunion_02 | 31 % | 44 % |
| reunion_03 | 60 % | 75 % |
| reunion_04 | 67 % | 67 % |
| reunion_05 | 86 % | 86 % |

## Détail des appariements

### Lexique seul (baseline, sans LLM)

**reunion_01**

- Corriger le bug de connexion sur Android 12 ← « Ça, FANJA, tu peux corriger ce bug d'ici mercredi. » (même passage) ; responsable exact (Fanja), échéance exact (2026-12-02)
- Préparer les maquettes de l'écran d'accueil ← « Tu peux les préparer avant le 10 décembre. » (même passage) ; responsable manquant (None), échéance exact (2026-12-10)
- Envoyer au client l'invitation à la démo, avec l'ordre du jour ← **non trouvée**
- Mettre à jour la liste des arrêts ← **non trouvée**

**reunion_02**

- Ramener trois devis pour la sonorisation ← **non trouvée**
- Faire les affiches ← « Rado, tu peux reprendre les affiches. » (passages voisins) ; responsable exact (Rado), échéance manquant (None)
- Publier l'annonce sur la page Facebook du BDE ← **non trouvée**
- Contacter les anciens élèves pour qu'ils viennent témoigner ← **non trouvée**
- Demander à l'administration l'autorisation d'utiliser l'amphi B ← « Il faut demander l'autorisation à l'administration pour l'enfi et rapidement parce qu'ils sont lents à répondre. » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- en trop : « Sans le concert, il nous reste à peu près 1 million pour la sonneau, la découle et les flailleux. »
- en trop : « Par contre, pour la scène ouverte, il faut une sonneau. »
- en trop : « Je les fais pour lundi prochain. »
- en trop : « Mais il faut le faire rapidement. »
- en trop : « Si on vend, il faut une caisse, quelqu'un pour tenir le stand toute la journée. »
- en trop : « Il arreste l'autorisation pour l'enfi à faire rapidement et la buvette qu'on verra la semaine prochaine. »

**reunion_03**

- Envoyer les photos des produits et les textes ← « Julie, vous pouvez nous envoyer les photos des produits et les textes. » (passages voisins) ; responsable exact (Julie), échéance juste_vide (None)
- Envoyer le devis détaillé de l'option A pour signature ← **non trouvée**
- Acheter le nom de domaine vanillemazava.mg ← « Super, autre chose, il faudra acheter le nom de domaine vanimazava.mg. » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- Récupérer auprès de son neveu les codes d'accès de l'hébergement de l'ancien site ← **non trouvée**
- Préparer une maquette de la page d'accueil, en français et en anglais ← « Toi qui, tu peux préparer une maquette de la page d'accueil pour la prochaine réunion ? » (même passage) ; responsable manquant (None), échéance manquant (None)
- en trop : « Bonjour Julie, merci de nous recevoir. »
- en trop : « Aujourd'hui, on voudrait faire le point sur vos besoins, vous présentez le devis et fixez les prochaines étapes. »

**reunion_04**

- Configurer l'alerte de remplissage du disque à 80 % ← **non trouvée**
- Faire un test de restauration complet des sauvegardes ← « Il faut faire un test de restauration complète ici la fin du mois. » (même passage) ; responsable manquant (None), échéance exact (2026-12-31)
- Rédiger une procédure en cas de panne ← « Et il faudrait aussi rédiger une procédure en cas de panne » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- Envoyer la liste des 42 salariés à vérifier avant l'import ← « Par contre, il faut vérifier la liste des salariés avant l'import. » (passages voisins) ; responsable manquant (None), échéance juste_vide (None)
- Former Haingo et son équipe sur le logiciel Karama ← « Et il faudra former Ingo et son équipe sur Karama. » (passages voisins) ; responsable manquant (None), échéance manquant (None)
- en trop : « Ingo, tu peux nous envoyer, cette »
- en trop : « Mais tu peux la former mardi. »
- en trop : « Il faut voir avec le fournisseur. »

**reunion_05**

- Appeler les trois candidats pour fixer les heures d'entretien ← « Nomuna, tu peux appeler les trois candidats demain pour fixer les heures. » (même passage) ; responsable manquant (None), échéance exact (2026-12-04)
- Préparer les questions d'entretien ← **non trouvée**
- Réserver un ordinateur, un bureau et l'accès au logiciel de comptabilité pour le stagiaire ← « Nomuna, tu peux réserver un ordinateur, un bureau et l'accès au logiciel pour le stagiaire avant le 15 janvier. » (même passage) ; responsable manquant (None), échéance exact (2027-01-15)
- Préparer la convention de stage avec l'université ← « Il faudra aussi préparer la convention de stage avec l'université. » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)

### LLM + indices + complétion

**reunion_01**

- Corriger le bug de connexion sur Android 12 ← « Fanja corrige le bug Android d'ici mercredi » (description) ; responsable exact (Fanja), échéance faux (2026-12-03)
- Préparer les maquettes de l'écran d'accueil ← **non trouvée**
- Envoyer au client l'invitation à la démo, avec l'ordre du jour ← **non trouvée**
- Mettre à jour la liste des arrêts ← **non trouvée**
- en trop : « Fanja fait les maquettes avant le 10 décembre »
- en trop : « Andry envoie l'invitation au client »

**reunion_02**

- Ramener trois devis pour la sonorisation ← **non trouvée**
- Faire les affiches ← **non trouvée**
- Publier l'annonce sur la page Facebook du BDE ← « La Lena publit sur Facebook dans deux semaines » (même passage) ; responsable manquant (None), échéance exact (2026-12-16)
- Contacter les anciens élèves pour qu'ils viennent témoigner ← **non trouvée**
- Demander à l'administration l'autorisation d'utiliser l'amphi B ← « Il faut demander l'autorisation à l'administration pour l'enfi et rapidement parce qu'ils sont lents à répondre » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- en trop : « Rado fait les affiches pour lundi prochain »
- en trop : « Oui, je m'en occupe »

**reunion_03**

- Envoyer les photos des produits et les textes ← « Julie peut envoyer les photos et les textes pour le devis détaillé. » (description) ; responsable manquant (None), échéance juste_vide (None)
- Envoyer le devis détaillé de l'option A pour signature ← « Nirina peut envoyer le devis détaillé à Julie. » (même passage) ; responsable exact (Nirina), échéance exact (2026-12-09)
- Acheter le nom de domaine vanillemazava.mg ← **non trouvée**
- Récupérer auprès de son neveu les codes d'accès de l'hébergement de l'ancien site ← **non trouvée**
- Préparer une maquette de la page d'accueil, en français et en anglais ← « Tokyo peut préparer une maquette de la page d'accueil pour la prochaine réunion. » (description) ; responsable manquant (None), échéance manquant (None)

**reunion_04**

- Configurer l'alerte de remplissage du disque à 80 % ← « Mimi configure l'alerte à 80% demain matin. » (même passage) ; responsable manquant (None), échéance exact (2026-12-11)
- Faire un test de restauration complet des sauvegardes ← « Je fais le test de restauration d'ici la fin du mois. » (même passage) ; responsable exact (Voahangy), échéance manquant (None)
- Rédiger une procédure en cas de panne ← **non trouvée**
- Envoyer la liste des 42 salariés à vérifier avant l'import ← « Ingo envoie la liste des salariés dès que possible. » (passages voisins) ; responsable manquant (None), échéance juste_vide (None)
- Former Haingo et son équipe sur le logiciel Karama ← **non trouvée**
- en trop : « Citraka forme Ingo mardi après-midi. »

**reunion_05**

- Appeler les trois candidats pour fixer les heures d'entretien ← « Nomuna appelle les trois candidats pour fixer les heures. » (même passage) ; responsable manquant (None), échéance exact (2026-12-04)
- Préparer les questions d'entretien ← « Farli prépare les questions d'entretien pour lundi prochain. » (passages voisins) ; responsable manquant (None), échéance manquant (None)
- Réserver un ordinateur, un bureau et l'accès au logiciel de comptabilité pour le stagiaire ← « Nomuna réserve un ordinateur, un bureau et l'accès au logiciel pour le stagiaire avant le 15 janvier. » (même passage) ; responsable manquant (None), échéance exact (2027-01-15)
- Préparer la convention de stage avec l'université ← **non trouvée**
