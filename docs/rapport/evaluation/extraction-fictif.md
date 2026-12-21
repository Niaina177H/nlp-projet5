# Évaluation de l'extraction : corpus fictif

Généré le 2026-12-18 par `compte-rendu evaluer`. LLM : `qwen2.5:3b` (Ollama, température 0). 5 réunions, 23 tâches et 11 décisions annotées.

Appariement : même passage cité, passages à moins de 12 s avec des descriptions proches (Dice ≥ 0.25), ou descriptions très proches (Dice ≥ 0.5). Méthode dans `src/compte_rendu/evaluation/extraction.py` ; le détail des paires est en fin de fichier.

## Tâches

| Système | Annotées | Produites | Appariées | Précision | Rappel | F1 |
|---|---:|---:|---:|---:|---:|---:|
| Lexique seul (baseline, sans LLM) | 23 | 26 | 15 | 58 % | 65 % | 61 % |
| LLM, transcription seule | 23 | 19 | 15 | 79 % | 65 % | 71 % |
| LLM, transcription seule + complétion | 23 | 19 | 15 | 79 % | 65 % | 71 % |
| LLM + indices du lexique | 23 | 16 | 16 | 100 % | 70 % | 82 % |
| LLM + indices + complétion | 23 | 16 | 16 | 100 % | 70 % | 82 % |

## Responsables, sur les tâches appariées

Inventé : une valeur donnée alors que la réunion n'en dit rien (doit rester à 0). Juste vide : null des deux côtés.

| Système | Tâches | Exact | Juste vide | Manquant | Faux | Inventé |
|---|---:|---:|---:|---:|---:|---:|
| Lexique seul (baseline, sans LLM) | 15 | 8 | 4 | 3 | 0 | **0** |
| LLM, transcription seule | 15 | 0 | 1 | 14 | 0 | **0** |
| LLM, transcription seule + complétion | 15 | 5 | 1 | 9 | 0 | **0** |
| LLM + indices du lexique | 16 | 0 | 3 | 13 | 0 | **0** |
| LLM + indices + complétion | 16 | 10 | 3 | 3 | 0 | **0** |

## Échéances (date), sur les tâches appariées

Inventé : une valeur donnée alors que la réunion n'en dit rien (doit rester à 0). Juste vide : null des deux côtés.

| Système | Tâches | Exact | Juste vide | Manquant | Faux | Inventé |
|---|---:|---:|---:|---:|---:|---:|
| Lexique seul (baseline, sans LLM) | 15 | 5 | 7 | 3 | 0 | **0** |
| LLM, transcription seule | 15 | 0 | 5 | 10 | 0 | **0** |
| LLM, transcription seule + complétion | 15 | 7 | 5 | 3 | 0 | **0** |
| LLM + indices du lexique | 16 | 0 | 7 | 9 | 0 | **0** |
| LLM + indices + complétion | 16 | 7 | 7 | 2 | 0 | **0** |

## Décisions et fidélité

Fidélité : part des décisions et tâches produites dont l'extrait cité se retrouve dans la transcription.

| Système | Décisions P | Décisions R | Décisions F1 | Fidélité | Durée moyenne | Échecs |
|---|---:|---:|---:|---:|---:|---:|
| Lexique seul (baseline, sans LLM) | 45 % | 45 % | 45 % | 100 % | < 1 s | 0 |
| LLM, transcription seule | 28 % | 73 % | 40 % | 81 % | 390 s | 0 |
| LLM, transcription seule + complétion | 28 % | 73 % | 40 % | 81 % | 390 s | 0 |
| LLM + indices du lexique | 31 % | 73 % | 43 % | 98 % | 400 s | 0 |
| LLM + indices + complétion | 31 % | 73 % | 43 % | 98 % | 400 s | 0 |

## F1 des tâches par réunion

| Réunion | Lexique seul (baseline, sans LLM) | LLM, transcription seule | LLM, transcription seule + complétion | LLM + indices du lexique | LLM + indices + complétion |
|---|---:|---:|---:|---:|---:|
| reunion_01 | 67 % | 29 % | 29 % | 67 % | 67 % |
| reunion_02 | 31 % | 67 % | 67 % | 89 % | 89 % |
| reunion_03 | 73 % | 89 % | 89 % | 89 % | 89 % |
| reunion_04 | 67 % | 80 % | 80 % | 75 % | 75 % |
| reunion_05 | 86 % | 86 % | 86 % | 86 % | 86 % |

## Détail des appariements

### Lexique seul (baseline, sans LLM)

**reunion_01**

- Corriger le bug de connexion sur Android 12 ← « Fanja, tu peux corriger ce bug d'ici mercredi ? » (même passage) ; responsable exact (Fanja), échéance exact (2026-12-02)
- Préparer les maquettes de l'écran d'accueil ← « Hery, tu peux les préparer avant le 10 décembre ? » (même passage) ; responsable exact (Hery), échéance exact (2026-12-10)
- Envoyer au client l'invitation à la démo, avec l'ordre du jour ← **non trouvée**
- Mettre à jour la liste des arrêts ← **non trouvée**

**reunion_02**

- Ramener trois devis pour la sonorisation ← **non trouvée**
- Faire les affiches ← « Rado, tu peux reprendre les affiches ? » (passages voisins) ; responsable exact (Rado), échéance manquant (None)
- Publier l'annonce sur la page Facebook du BDE ← **non trouvée**
- Contacter les anciens élèves pour qu'ils viennent témoigner ← **non trouvée**
- Demander à l'administration l'autorisation d'utiliser l'amphi B ← « Il faut demander l'autorisation à l'administration pour l'amphi, et rapidement, parce qu'ils sont lents à répondre. » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- en trop : « Sans le concert, il nous reste à peu près un million pour la sono, la déco et les flyers. »
- en trop : « Par contre, pour la scène ouverte, il faut une sono. »
- en trop : « Je les fais pour lundi prochain. »
- en trop : « Mais il faut le faire rapidement. »
- en trop : « Si on vend, il faut une caisse, quelqu'un pour tenir le stand toute la journée… »
- en trop : « Il reste l'autorisation pour l'amphi, à faire rapidement, et la buvette, qu'on verra la semaine prochaine. »

**reunion_03**

- Envoyer les photos des produits et les textes ← « Julie, vous pouvez nous envoyer les photos des produits et les textes ? » (passages voisins) ; responsable exact (Julie), échéance juste_vide (None)
- Envoyer le devis détaillé de l'option A pour signature ← **non trouvée**
- Acheter le nom de domaine vanillemazava.mg ← « Autre chose : il faudra acheter le nom de domaine, vanillemazava point mg. » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- Récupérer auprès de son neveu les codes d'accès de l'hébergement de l'ancien site ← « Julie, vous pouvez récupérer les accès de l'ancien site auprès de lui ? » (même passage) ; responsable exact (Julie), échéance juste_vide (None)
- Préparer une maquette de la page d'accueil, en français et en anglais ← « Toky, tu peux préparer une maquette de la page d'accueil pour la prochaine réunion ? » (même passage) ; responsable exact (Toky), échéance manquant (None)
- en trop : « Bonjour Julie, merci de nous recevoir. »
- en trop : « Aujourd'hui, on voudrait faire le point sur vos besoins, vous présenter le devis, et fixer les prochaines étapes. »

**reunion_04**

- Configurer l'alerte de remplissage du disque à 80 % ← **non trouvée**
- Faire un test de restauration complet des sauvegardes ← « Il faut faire un test de restauration complet d'ici la fin du mois. » (même passage) ; responsable manquant (None), échéance exact (2026-12-31)
- Rédiger une procédure en cas de panne ← « Et il faudrait aussi rédiger une procédure en cas de panne, pour que tout le monde sache qui appeler. » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- Envoyer la liste des 42 salariés à vérifier avant l'import ← « Par contre, il faut vérifier la liste des salariés avant l'import. » (passages voisins) ; responsable manquant (None), échéance juste_vide (None)
- Former Haingo et son équipe sur le logiciel Karama ← « Et il faudra former Haingo et son équipe sur Karama. » (passages voisins) ; responsable manquant (None), échéance manquant (None)
- en trop : « Haingo, tu peux nous envoyer cette liste ? »
- en trop : « Mamy, tu peux la former mardi ? »
- en trop : « Il faut voir avec le fournisseur. »

**reunion_05**

- Appeler les trois candidats pour fixer les heures d'entretien ← « Nomena, tu peux appeler les trois candidats demain pour fixer les heures ? » (même passage) ; responsable exact (Nomena), échéance exact (2026-12-04)
- Préparer les questions d'entretien ← **non trouvée**
- Réserver un ordinateur, un bureau et l'accès au logiciel de comptabilité pour le stagiaire ← « Nomena, tu peux réserver un ordinateur, un bureau et l'accès au logiciel pour le stagiaire avant le 15 janvier ? » (même passage) ; responsable exact (Nomena), échéance exact (2027-01-15)
- Préparer la convention de stage avec l'université ← « Il faudra aussi préparer la convention de stage avec l'université. » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)

### LLM, transcription seule

**reunion_01**

- Corriger le bug de connexion sur Android 12 ← « Fanja corrige le bug Android d'ici mercredi » (même passage) ; responsable manquant (None), échéance manquant (None)
- Préparer les maquettes de l'écran d'accueil ← **non trouvée**
- Envoyer au client l'invitation à la démo, avec l'ordre du jour ← **non trouvée**
- Mettre à jour la liste des arrêts ← **non trouvée**
- en trop : « Hery fait les maquettes avant le 10 décembre »
- en trop : « Andry envoie l'invitation au client »

**reunion_02**

- Ramener trois devis pour la sonorisation ← **non trouvée**
- Faire les affiches ← « Rado fait les affiches pour lundi prochain. » (même passage) ; responsable manquant (None), échéance manquant (None)
- Publier l'annonce sur la page Facebook du BDE ← « Lalaina publie sur Facebook dans deux semaines. » (même passage) ; responsable manquant (None), échéance manquant (None)
- Contacter les anciens élèves pour qu'ils viennent témoigner ← « Miora contacte les anciens élèves. » (même passage) ; responsable manquant (None), échéance juste_vide (None)
- Demander à l'administration l'autorisation d'utiliser l'amphi B ← **non trouvée**
- en trop : « Rado réservé les six tables pour les stands des filières auprès du club de théâtre. »

**reunion_03**

- Envoyer les photos des produits et les textes ← « Envoyer les photos et les textes pour le site. » (description) ; responsable manquant (None), échéance juste_vide (None)
- Envoyer le devis détaillé de l'option A pour signature ← « Présenter le devis détaillé à la signature. » (même passage) ; responsable manquant (None), échéance manquant (None)
- Acheter le nom de domaine vanillemazava.mg ← **non trouvée**
- Récupérer auprès de son neveu les codes d'accès de l'hébergement de l'ancien site ← « Récupérer les accès de l'ancien site. » (même passage) ; responsable manquant (None), échéance juste_vide (None)
- Préparer une maquette de la page d'accueil, en français et en anglais ← « Préparer une maquette de la page d'accueil pour la prochaine réunion. » (passages voisins) ; responsable manquant (None), échéance manquant (None)

**reunion_04**

- Configurer l'alerte de remplissage du disque à 80 % ← « Configurer une alerte pour le RAID dès que le disque dépasse 80% » (passages voisins) ; responsable manquant (None), échéance manquant (None)
- Faire un test de restauration complet des sauvegardes ← « Faire un test de restauration complet d'ici la fin du mois » (même passage) ; responsable manquant (None), échéance manquant (None)
- Rédiger une procédure en cas de panne ← **non trouvée**
- Envoyer la liste des 42 salariés à vérifier avant l'import ← « Haingo envoie la liste des salariés dès que possible » (même passage) ; responsable manquant (None), échéance juste_vide (None)
- Former Haingo et son équipe sur le logiciel Karama ← « Sitraka forme Haingo mardi après-midi » (même passage) ; responsable manquant (None), échéance manquant (None)
- en trop : « Noter la question sur le VPN »

**reunion_05**

- Appeler les trois candidats pour fixer les heures d'entretien ← « Appeler les trois candidats pour fixer les heures » (même passage) ; responsable manquant (None), échéance manquant (None)
- Préparer les questions d'entretien ← **non trouvée**
- Réserver un ordinateur, un bureau et l'accès au logiciel de comptabilité pour le stagiaire ← « Réserver un ordinateur, un bureau et l'accès au logiciel pour le stagiaire » (passages voisins) ; responsable manquant (None), échéance manquant (None)
- Préparer la convention de stage avec l'université ← « Préparer la convention de stage avec l'université » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)

### LLM, transcription seule + complétion

**reunion_01**

- Corriger le bug de connexion sur Android 12 ← « Fanja corrige le bug Android d'ici mercredi » (même passage) ; responsable exact (Fanja), échéance exact (2026-12-02)
- Préparer les maquettes de l'écran d'accueil ← **non trouvée**
- Envoyer au client l'invitation à la démo, avec l'ordre du jour ← **non trouvée**
- Mettre à jour la liste des arrêts ← **non trouvée**
- en trop : « Hery fait les maquettes avant le 10 décembre »
- en trop : « Andry envoie l'invitation au client »

**reunion_02**

- Ramener trois devis pour la sonorisation ← **non trouvée**
- Faire les affiches ← « Rado fait les affiches pour lundi prochain. » (même passage) ; responsable exact (Rado), échéance exact (2026-12-07)
- Publier l'annonce sur la page Facebook du BDE ← « Lalaina publie sur Facebook dans deux semaines. » (même passage) ; responsable manquant (None), échéance exact (2026-12-16)
- Contacter les anciens élèves pour qu'ils viennent témoigner ← « Miora contacte les anciens élèves. » (même passage) ; responsable exact (Miora), échéance juste_vide (None)
- Demander à l'administration l'autorisation d'utiliser l'amphi B ← **non trouvée**
- en trop : « Rado réservé les six tables pour les stands des filières auprès du club de théâtre. »

**reunion_03**

- Envoyer les photos des produits et les textes ← « Envoyer les photos et les textes pour le site. » (description) ; responsable manquant (None), échéance juste_vide (None)
- Envoyer le devis détaillé de l'option A pour signature ← « Présenter le devis détaillé à la signature. » (même passage) ; responsable manquant (None), échéance exact (2026-12-09)
- Acheter le nom de domaine vanillemazava.mg ← **non trouvée**
- Récupérer auprès de son neveu les codes d'accès de l'hébergement de l'ancien site ← « Récupérer les accès de l'ancien site. » (même passage) ; responsable exact (Julie), échéance juste_vide (None)
- Préparer une maquette de la page d'accueil, en français et en anglais ← « Préparer une maquette de la page d'accueil pour la prochaine réunion. » (passages voisins) ; responsable manquant (None), échéance manquant (None)

**reunion_04**

- Configurer l'alerte de remplissage du disque à 80 % ← « Configurer une alerte pour le RAID dès que le disque dépasse 80% » (passages voisins) ; responsable manquant (None), échéance manquant (None)
- Faire un test de restauration complet des sauvegardes ← « Faire un test de restauration complet d'ici la fin du mois » (même passage) ; responsable manquant (None), échéance exact (2026-12-31)
- Rédiger une procédure en cas de panne ← **non trouvée**
- Envoyer la liste des 42 salariés à vérifier avant l'import ← « Haingo envoie la liste des salariés dès que possible » (même passage) ; responsable exact (Haingo), échéance juste_vide (None)
- Former Haingo et son équipe sur le logiciel Karama ← « Sitraka forme Haingo mardi après-midi » (même passage) ; responsable manquant (None), échéance exact (2026-12-15)
- en trop : « Noter la question sur le VPN »

**reunion_05**

- Appeler les trois candidats pour fixer les heures d'entretien ← « Appeler les trois candidats pour fixer les heures » (même passage) ; responsable manquant (None), échéance exact (2026-12-04)
- Préparer les questions d'entretien ← **non trouvée**
- Réserver un ordinateur, un bureau et l'accès au logiciel de comptabilité pour le stagiaire ← « Réserver un ordinateur, un bureau et l'accès au logiciel pour le stagiaire » (passages voisins) ; responsable manquant (None), échéance manquant (None)
- Préparer la convention de stage avec l'université ← « Préparer la convention de stage avec l'université » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)

### LLM + indices du lexique

**reunion_01**

- Corriger le bug de connexion sur Android 12 ← « Fanja corrige le bug Android d'ici mercredi » (même passage) ; responsable manquant (None), échéance manquant (None)
- Préparer les maquettes de l'écran d'accueil ← « Hery fait les maquettes de l'écran d'accueil avant le 10 décembre » (même passage) ; responsable manquant (None), échéance manquant (None)
- Envoyer au client l'invitation à la démo, avec l'ordre du jour ← **non trouvée**
- Mettre à jour la liste des arrêts ← **non trouvée**

**reunion_02**

- Ramener trois devis pour la sonorisation ← **non trouvée**
- Faire les affiches ← « Rado fait les affiches » (passages voisins) ; responsable manquant (None), échéance manquant (None)
- Publier l'annonce sur la page Facebook du BDE ← « Lalaina publie sur Facebook » (même passage) ; responsable manquant (None), échéance manquant (None)
- Contacter les anciens élèves pour qu'ils viennent témoigner ← « Miora contacte les anciens élèves » (passages voisins) ; responsable manquant (None), échéance juste_vide (None)
- Demander à l'administration l'autorisation d'utiliser l'amphi B ← « Il faut demander l'autorisation à l'administration pour l'amphi » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)

**reunion_03**

- Envoyer les photos des produits et les textes ← « Julie envoie les photos et les textes pour son site vendredi prochain. » (même passage) ; responsable manquant (None), échéance juste_vide (None)
- Envoyer le devis détaillé de l'option A pour signature ← « Nirina envoie le devis détaillé à Toky demain. » (même passage) ; responsable manquant (None), échéance manquant (None)
- Acheter le nom de domaine vanillemazava.mg ← **non trouvée**
- Récupérer auprès de son neveu les codes d'accès de l'hébergement de l'ancien site ← « Julie récupère les accès de l'ancien site auprès de son neveu. » (même passage) ; responsable manquant (None), échéance juste_vide (None)
- Préparer une maquette de la page d'accueil, en français et en anglais ← « Toky prépare une maquette de la page d'accueil pour la prochaine réunion. » (même passage) ; responsable manquant (None), échéance manquant (None)

**reunion_04**

- Configurer l'alerte de remplissage du disque à 80 % ← « Mamy configurer l'alerte à quatre-vingts pour cent. » (même passage) ; responsable manquant (None), échéance manquant (None)
- Faire un test de restauration complet des sauvegardes ← **non trouvée**
- Rédiger une procédure en cas de panne ← « Mamy rédiger une procédure en cas de panne. » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- Envoyer la liste des 42 salariés à vérifier avant l'import ← « Haingo vérifier la liste des salariés. » (passages voisins) ; responsable manquant (None), échéance juste_vide (None)
- Former Haingo et son équipe sur le logiciel Karama ← **non trouvée**

**reunion_05**

- Appeler les trois candidats pour fixer les heures d'entretien ← « Nomena appelle les trois candidats pour fixer les heures. » (même passage) ; responsable manquant (None), échéance manquant (None)
- Préparer les questions d'entretien ← **non trouvée**
- Réserver un ordinateur, un bureau et l'accès au logiciel de comptabilité pour le stagiaire ← « Nomena réserve un ordinateur, un bureau et l'accès au logiciel pour le stagiaire avant le 15 janvier. » (même passage) ; responsable manquant (None), échéance manquant (None)
- Préparer la convention de stage avec l'université ← « Nomena prépare la convention de stage avec l'université. » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)

### LLM + indices + complétion

**reunion_01**

- Corriger le bug de connexion sur Android 12 ← « Fanja corrige le bug Android d'ici mercredi » (même passage) ; responsable exact (Fanja), échéance exact (2026-12-02)
- Préparer les maquettes de l'écran d'accueil ← « Hery fait les maquettes de l'écran d'accueil avant le 10 décembre » (même passage) ; responsable exact (Hery), échéance exact (2026-12-10)
- Envoyer au client l'invitation à la démo, avec l'ordre du jour ← **non trouvée**
- Mettre à jour la liste des arrêts ← **non trouvée**

**reunion_02**

- Ramener trois devis pour la sonorisation ← **non trouvée**
- Faire les affiches ← « Rado fait les affiches » (passages voisins) ; responsable exact (Rado), échéance manquant (None)
- Publier l'annonce sur la page Facebook du BDE ← « Lalaina publie sur Facebook » (même passage) ; responsable manquant (None), échéance exact (2026-12-16)
- Contacter les anciens élèves pour qu'ils viennent témoigner ← « Miora contacte les anciens élèves » (passages voisins) ; responsable exact (Miora), échéance juste_vide (None)
- Demander à l'administration l'autorisation d'utiliser l'amphi B ← « Il faut demander l'autorisation à l'administration pour l'amphi » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)

**reunion_03**

- Envoyer les photos des produits et les textes ← « Julie envoie les photos et les textes pour son site vendredi prochain. » (même passage) ; responsable exact (Julie), échéance juste_vide (None)
- Envoyer le devis détaillé de l'option A pour signature ← « Nirina envoie le devis détaillé à Toky demain. » (même passage) ; responsable manquant (None), échéance exact (2026-12-09)
- Acheter le nom de domaine vanillemazava.mg ← **non trouvée**
- Récupérer auprès de son neveu les codes d'accès de l'hébergement de l'ancien site ← « Julie récupère les accès de l'ancien site auprès de son neveu. » (même passage) ; responsable exact (Julie), échéance juste_vide (None)
- Préparer une maquette de la page d'accueil, en français et en anglais ← « Toky prépare une maquette de la page d'accueil pour la prochaine réunion. » (même passage) ; responsable exact (Toky), échéance manquant (None)

**reunion_04**

- Configurer l'alerte de remplissage du disque à 80 % ← « Mamy configurer l'alerte à quatre-vingts pour cent. » (même passage) ; responsable exact (Mamy), échéance exact (2026-12-11)
- Faire un test de restauration complet des sauvegardes ← **non trouvée**
- Rédiger une procédure en cas de panne ← « Mamy rédiger une procédure en cas de panne. » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
- Envoyer la liste des 42 salariés à vérifier avant l'import ← « Haingo vérifier la liste des salariés. » (passages voisins) ; responsable manquant (None), échéance juste_vide (None)
- Former Haingo et son équipe sur le logiciel Karama ← **non trouvée**

**reunion_05**

- Appeler les trois candidats pour fixer les heures d'entretien ← « Nomena appelle les trois candidats pour fixer les heures. » (même passage) ; responsable exact (Nomena), échéance exact (2026-12-04)
- Préparer les questions d'entretien ← **non trouvée**
- Réserver un ordinateur, un bureau et l'accès au logiciel de comptabilité pour le stagiaire ← « Nomena réserve un ordinateur, un bureau et l'accès au logiciel pour le stagiaire avant le 15 janvier. » (même passage) ; responsable exact (Nomena), échéance exact (2027-01-15)
- Préparer la convention de stage avec l'université ← « Nomena prépare la convention de stage avec l'université. » (même passage) ; responsable juste_vide (None), échéance juste_vide (None)
