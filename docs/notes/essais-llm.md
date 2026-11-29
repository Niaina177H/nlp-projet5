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

## Pistes à départager sur le corpus

1. **Un seul appel avec les indices** (essai du 23/11), en renforçant la consigne : « chaque phrase étiquetée tâche doit être examinée ».
2. **Un appel court par phrase étiquetée** : on donne la phrase avec la précédente et la suivante, et on pose une seule question (est-ce une tâche ? qui ? quand ?). Les questions courtes conviennent mieux aux petits modèles. Il y a plus d'appels, mais chacun écrit peu.
3. **Échéances calculées en Python** à partir des expressions trouvées par le lexique et de la date de la réunion, plutôt que par le LLM qui les rate.

Comparer les méthodes avec et sans indices sur les 5 réunions, en mesurant la précision, le rappel, les responsables et échéances inventés, et le temps de calcul. C'est un axe pour le rapport.
