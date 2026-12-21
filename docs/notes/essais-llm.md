# Journal des essais du LLM

Essais faits pendant le développement, avant l'évaluation sur le corpus. Ils servent à choisir une méthode. Ils ne mesurent rien de façon fiable : un seul dialogue inventé de 4 répliques, une seule exécution par essai.

Réglages communs :
- modèle `qwen2.5:3b` (Ollama), sur l'i3-7020U, avec 3 threads, un contexte de 8 192 tokens et une température de 0 ;
- sortie imposée par `CompteRendu.model_json_schema()` ;
- même consigne système dans les deux essais (ne rien inventer, `null` si absent, citer la phrase source).

Dialogue : Sarah demande à Marc de finir la maquette « pour vendredi » (il accepte). Elle propose de mettre à jour la documentation « mais on verra qui s'en occupe ». Le passage à SQLite est décidé.

Résultat attendu :
- 2 tâches : la maquette, avec Marc pour vendredi, et la documentation, sans responsable ;
- 1 décision : SQLite.

## 18/11/2026 : transcription seule

- Durée : 144 s, dont 58 s de chargement. Lecture de 210 tokens en 17 s, écriture de 317 tokens à 4,8 tokens/s.
- RAM : 2,4 Go. L'utilisateur n'a senti aucun ralentissement du PC.
- Ce qui est juste : le JSON est valide, Marc est bien le responsable, la documentation n'a pas de responsable.
- Erreurs :
  - 3 décisions au lieu d'une : la documentation et la maquette y figurent alors qu'elles ne sont pas des décisions ;
  - SQLite apparaît aussi en tâche ;
  - l'échéance « pour vendredi » manque ;
  - `extrait_source` est vide pour toutes les tâches.

## 23/11/2026 : transcription et indices du lexique

Changement unique : la liste produite par `formater_indices(reperer(...))` est ajoutée après la transcription.

- Durée : 98 s, dont 35 s de chargement. Lecture de 572 tokens en 34 s, écriture de 135 tokens.
- Mieux :
  - une seule décision, la bonne (SQLite) ;
  - plus de confusion entre décision et tâche ;
  - `extrait_source` est rempli et cité mot pour mot ;
  - la documentation reste sans responsable.
- Moins bien :
  - **la tâche de Marc (la maquette) a disparu** ;
  - `points_discutes` est vide.
- Inchangé : l'échéance « pour vendredi » manque toujours.

Lecture : avec les indices, le modèle est plus précis (moins d'erreurs) mais il remonte moins de choses. On peut penser qu'il s'est concentré sur la liste et a fait court : 135 tokens écrits contre 317.

## 11/12/2026 : module `synthese`, dialogue de la réunion 01

Premier essai avec le module de l'application (`synthese.generer_compte_rendu`) au lieu d'un appel écrit à la main. Ce qui change par rapport au 23/11 :
- le dialogue est celui du scénario de la réunion 01 (point hebdomadaire, 3 participants, 34 répliques, 525 mots), pas le dialogue de 4 répliques ;
- la date de la réunion (« lundi 30 novembre 2026 ») et la liste des participants sont ajoutées au prompt, pour que le modèle puisse convertir « d'ici mercredi » en date ;
- les indices du lexique sont donnés comme le 23/11.

Sortie brute : [sorties-llm/reunion_01-qwen2.5-3b.json](sorties-llm/reunion_01-qwen2.5-3b.json). Attendu ([annotations](../../data/reunions/reunion_01/annotations.json)) : 1 décision, 4 tâches dont 3 avec responsable et échéance, 8 points discutés.

- Durée : 338 s au total.
- Ce qui est juste :
  - JSON valide du premier coup ;
  - la décision attendue (paiement mobile reporté en version 2) est présente ;
  - 3 tâches sur 4, avec la bonne phrase source ;
  - aucun responsable ni aucune échéance inventés.
- Erreurs :
  - **les responsables et les échéances sont écrits dans la description** (« Fanja corrige le bug Android d'ici mercredi ») **mais laissés à `null` dans les champs**, malgré la date de la réunion dans le prompt. Les 3 tâches sont donc signalées « non précisé » dans l'interface ;
  - 3 décisions au lieu d'une : les deux tâches acceptées (« oui, d'ici mercredi c'est faisable ») sont aussi rangées en décisions ;
  - la tâche sans responsable (mettre à jour la liste des arrêts) manque ;
  - 5 points discutés sur 8 ;
  - les citations recopient les étiquettes de locuteur, et une est fausse : « Fanja : Je l'envoie aujourd'hui » est une réplique d'Andry. Le responsable étant `null`, l'erreur n'a pas de conséquence ici, mais une étiquette recopiée n'est pas une preuve de qui parle. `extraction.passages` retire ces étiquettes avant de chercher le passage : 5 citations sur 6 sont alors retrouvées mot pour mot et 1 de façon approchée.

Lecture : le modèle repère bien les tâches mais ne remplit pas les champs structurés. La piste 3 ci-dessous (échéances calculées en Python à partir de `echeance_texte` et de la date) et un appel court par tâche pour le responsable (piste 2) restent à essayer.

## 17-18/12/2026 : campagne sur le corpus fictif (jeu de développement)

`compte-rendu evaluer --generer` sur les 5 réunions fictives : 23 tâches et 11 décisions annotées, 10 appels au LLM (avec et sans indices), de 294 à 582 s chacun. Sorties gardées dans [sorties-llm/evaluation/](sorties-llm/evaluation/), tableaux dans [../rapport/evaluation/extraction-fictif.md](../rapport/evaluation/extraction-fictif.md).

Résultats finaux (LLM + indices + complétion, la configuration de l'application) :
- tâches : précision 100 %, rappel 70 %, F1 82 %, contre 61 % pour la baseline sans LLM (lexique seul) et 71 % pour le LLM sans indices ;
- responsables des 16 tâches appariées : 10 exacts, 3 justement vides, 3 manquants, **0 faux, 0 inventé** ;
- échéances : 7 exactes, 7 justement vides, 2 manquantes, **0 fausse, 0 inventée** ;
- décisions : précision 31 %, rappel 73 % : le LLM range aussi en décisions les tâches acceptées (« oui, d'ici mercredi c'est faisable ») ;
- fidélité : 98 % des extraits cités retrouvés dans la transcription.

Ce que la campagne a montré, et ce qui a été corrigé (règles générales, mises au point sur ce corpus seulement, avant d'exécuter quoi que ce soit sur les réunions réelles) :
- **le LLM brut ne remplit jamais `responsable` ni `echeance`** (0 exact sur 16, avec ou sans indices), même quand sa propre description les contient. D'où la complétion d'après le passage cité ([extraction/completion.py](../../src/compte_rendu/extraction/completion.py), [extraction/dates.py](../../src/compte_rendu/extraction/dates.py)), branchée dans l'interface (`synthese.rediger_compte_rendu`) ;
- la complétion a d'abord donné 1 responsable faux : « Mamy, c'était quand ? … Je m'en occupe » (dit par Voahangy) donnait Mamy. Règle ajoutée : si la personne interpellée n'est pas celle qui s'engage, pas de responsable ;
- un prénom seulement cité (« il faudra former Haingo ») comptait comme une interpellation. Seul un prénom adressé compte désormais (« Haingo, tu peux… », « …, Haingo ? ») ;
- « Mamy, tu peux la former mardi ? » / « Je suis en congé » / « c'est Sitraka qui forme Haingo » donnait Mamy. Règle ajoutée : si un autre prénom est cité dans le passage, pas de responsable ;
- avec les indices, le LLM cite parfois le **numéro** de la phrase (« [44] ») au lieu de la phrase : 12 extraits sur 13 introuvables venaient de là (réunion 02). `reperage.resoudre_renvois` remet la phrase numérotée : fidélité de 69 % à 98 %, et 2 responsables de plus retrouvés.

Les indices du lexique améliorent nettement la précision (79 % → 100 %) et un peu le rappel (65 % → 70 %). Le LLM sans indices fait mieux sur la réunion 04 (80 % contre 75 %) : l'écart n'est pas uniforme, 5 réunions ne suffisent pas à conclure finement.

## 18/12/2026 : plafond de génération

Un appel a tourné plus d'une heure avant d'être arrêté à la main (le plus long du corpus fictif dure 582 s). À température 0, un petit modèle peut boucler ; Ollama décale alors le contexte quand il est plein et ne s'arrête jamais. Ajout de `CR_OLLAMA_NUM_PREDICT` (`num_predict` passé à chaque requête). D'abord 3 072 tokens, d'après la plus longue sortie du corpus fictif (4 339 caractères, environ 1 500 tokens). Mais la première sortie sur une réunion réelle fait 7 827 caractères (environ 2 500 tokens), parce que le modèle recopie de longs passages dans `extrait_source` : porté à 4 096 pour ne pas couper une réponse valide. Avec un prompt de 3 200 à 4 100 tokens, une sortie normale tient dans le contexte de 8 192. Un JSON coupé par le plafond est refusé par Pydantic et compté comme un échec du système dans l'évaluation. Ce n'est pas un réglage de l'extraction : il borne seulement le temps de calcul.

## 19/12/2026 : campagne sur les 5 réunions réelles (jeu de test)

`compte-rendu evaluer --corpus reelles --generer`, transcriptions de Whisper small (WER 36 %). 16 tâches et 18 décisions annotées. Aucun réglage du système n'a été changé d'après ces résultats.

- **L'appariement automatique ne convient pas ici** : il manque des paires évidentes (« Réserver la salle »), parce qu'une tâche est discutée puis récapitulée à plusieurs minutes d'écart et que les annotations sont longues. Seuils laissés tels quels ; relecture à l'aveugle ajoutée (114 éléments, 26 douteux). Les deux scores sont publiés.
- **Les indices du lexique n'aident pas sur les vraies réunions** : F1 relu de 42 % avec, 60 % sans. Même rappel (9 tâches sur 16), mais 27 tâches proposées au lieu de 14. Sur les 3 réunions où les deux variantes aboutissent : 6 tâches trouvées sur 10 avec, 9 sans. En écartant les paires douteuses (37 % et 53 %), l'ordre ne change pas.
- Réponses sans fin (coupées à 4 096 tokens) : 2 sur 5 sans les indices (reelle_04 et reelle_06), 0 sur 5 avec. Les indices ne les évitent pas toujours : reelle_04 échoue aussi avec eux sur la transcription manuelle (voir plus bas).
- **La complétion n'a rien trouvé** : les 3 responsables nommés (reelle_02) le sont une à quatre minutes après le passage cité.
- Sans prénom connu, le LLM écrit « Locuteur 3 » comme responsable : 2 fois la bonne voix, 1 fois pour une tâche confiée à des bénévoles (compté comme inventé).
- **Une personne inventée échappe aux compteurs** : Whisper écrit « Simon avant » pour « six mois avant », et le LLM en tire « Tâche à être prise en charge par Simon » (reelle_06).
- Fidélité de 78 % avec indices (98 % sur le corpus fictif).

Même campagne avec la transcription manuelle à la place de celle de Whisper (`--transcription manuelle`, configuration de l'application seulement), pour isoler les erreurs de transcription :

- **Peu de gain** : F1 relu de 48 % contre 42 %. Le LLM propose moins de tâches (13 contre 27) mais n'en retrouve pas plus (7 contre 9 ; 7 contre 8 sur les 4 réunions où les deux aboutissent). Sans les paires douteuses : 41 % contre 37 %.
- 1 échec sur 5 (reelle_04, 1 684 s). Durée moyenne de 795 s, ou 572 s sans cet échec, contre 355 s avec Whisper sur les mêmes 4 réunions.
- Les 3 responsables de reelle_02 sont encore manqués alors que leurs prénoms sont bien écrits : c'est la méthode qui est en cause, pas la transcription.
- Comparaison imparfaite : la transcription manuelle n'a ni ponctuation ni majuscules et garde les « euh ». Les 72 éléments ont été relus à l'aveugle à part (23 douteux), par un autre sous-agent.

À essayer, puis à mesurer sur **d'autres** réunions que celles-ci : fusionner les tâches de même description, signaler les prénoms absents de la liste des participants, chercher le responsable dans tous les passages qui parlent de la tâche, revoir la forme des indices.

## 19/12/2026 : les 5 réunions fictives passées dans l'application

Dialogues lus par des voix de synthèse (Piper, hors ligne), puis traités un par un dans l'interface : transcription (WER 13 %), prénoms validés, rédaction, relecture, envoi à n8n. Brouillons gardés dans [sorties-llm/application/](sorties-llm/application/), tableaux dans [extraction-fictif-audio.md](../rapport/evaluation/extraction-fictif-audio.md) (`evaluer --corpus fictif-audio`).

- **Réponse sans fin sur la première réunion** : 23 minutes de répétitions, puis échec. Le schéma envoyé à Ollama limite maintenant chaque liste à 20 éléments et chaque texte à une longueur maximale (`synthese.schema_sortie`), et les éléments recopiés à l'identique sont retirés (`sans_repetitions`). Ces limites dépassent toutes les réponses normales vues avec les indices : les scores publiés des réunions réelles ne changent pas. Aucun échec ensuite, 343 à 641 s par rédaction. La réunion 02 atteint la limite de 20 points discutés en recopiant la transcription.
- F1 des tâches : 60 % avec l'appariement automatique, contre 82 % sur le dialogue écrit ; 80 % après relecture des paires, qui n'est pas aveugle.
- **Les prénoms malgaches mal transcrits** (« Panja », « Nomuna », « Ingo », « Toi qui » pour Toky) expliquent 8 des 10 responsables manquants. La complétion les laisse vides au lieu de se tromper : 0 inventé. Un responsable et une date sont faux (réunion 01, tâches sans passage cité).
- « Je m'en occupe » est bien attribué à Voahangy (réunion 04), jamais nommée : c'est sa voix, validée à l'étape 2, qui l'identifie.
- Les prénoms suggérés étaient souvent faux (Julie et Toky inversés dans la réunion 03) : la mention « à vérifier » est justifiée. Un prénom suggéré et gardé par l'utilisateur passe désormais à « validé ».
- Le rappel de n8n partait à 16 h au lieu de 8 h : sans fuseau, n8n prend celui de New York. `scripts/start_n8n.ps1` fixe `GENERIC_TIMEZONE` à `Indian/Antananarivo`.

À essayer : rapprocher les prénoms mal transcrits de la liste des participants, par exemple en donnant cette liste à Whisper.

## Pistes à départager sur le corpus

1. **Un seul appel avec les indices** (essai du 23/11), en renforçant la consigne : « chaque phrase étiquetée tâche doit être examinée ».
2. **Un appel court par phrase étiquetée** : on donne la phrase avec la précédente et la suivante, et on pose une seule question (est-ce une tâche ? qui ? quand ?). Les questions courtes conviennent mieux aux petits modèles. Il y a plus d'appels, mais chacun écrit peu.
3. **Échéances calculées en Python** à partir des expressions trouvées par le lexique et de la date de la réunion, plutôt que par le LLM qui les rate. *Fait le 17/12 (complétion), voir ci-dessus.*

Comparer les méthodes avec et sans indices sur les 5 réunions, en mesurant la précision, le rappel, les responsables et échéances inventés, et le temps de calcul. C'est un axe pour le rapport.
