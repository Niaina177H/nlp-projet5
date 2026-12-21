# Réunions réelles (test en conditions réelles)

Le corpus de `data/reunions/` est fictif et a été écrit par la même personne que le lexique : il avantage le système. Ce dossier contient des extraits de vraies réunions en français trouvées en ligne. C'est le jeu de test honnête du rapport.

## Règles

- **Contenu public seulement.** Par exemple : un conseil municipal retransmis, une séance publique, un webinaire, une réunion d'association publiée par ses membres. Pas d'enregistrement privé ou divulgué. Vérifier et noter les conditions de réutilisation de la source.
- **L'audio n'est jamais versionné** (`audio.*` et `enregistrement_complet.*` sont dans `.gitignore`). Seuls `source.md`, la transcription de référence et les annotations le sont.
- **Ne jamais modifier le lexique** (`extraction/lexique.toml`) d'après ces réunions : ce serait apprendre sur le jeu de test.
- **Annoter avant de lancer le système**, ou faire annoter par quelqu'un qui n'a pas vu ses sorties, pour ne pas être influencé.
- Le traitement reste en local, comme pour le reste du projet : l'audio et les transcriptions ne sont envoyés à aucun service.

## Choisir un extrait

- 3 à 8 minutes, 2 à 5 voix bien distinctes, peu de paroles qui se chevauchent.
- Un passage où il se passe quelque chose : décisions, répartition du travail, dates. Une réunion de travail convient mieux qu'un débat ou une présentation.
- Noter le nombre de locuteurs et les prénoms ou noms prononcés : ils servent d'options à la diarisation.

## Créer un dossier

Copier `_modele/` en `data/reelles/reelle_NN/`, puis :

1. Télécharger l'enregistrement par un moyen que la source autorise (bouton de téléchargement, fichier du podcast…) et le nommer `enregistrement_complet.<ext>`.
2. Découper l'extrait :
   ```
   compte-rendu extraire data/reelles/reelle_01/enregistrement_complet.mp4 data/reelles/reelle_01/audio.wav --debut 12:30 --fin 18:30
   ```
3. Remplir `source.md` (adresse, date, extrait, conditions de réutilisation).
4. Écrire `transcription_reference.txt` à l'écoute. Un compte rendu officiel de la séance peut aider, mais il est réécrit (hésitations retirées, phrases corrigées) : il ne remplace pas la transcription mot pour mot.
5. Écrire `annotations.json` avec les mêmes règles que pour le corpus fictif ([data/README.md](../README.md)) : `null` pour tout responsable ou échéance non dits. Quand une personne prend une tâche sans que son prénom soit dit, `responsable` reste `null` et `responsable_piste` donne sa piste dans `tours_reference.json` : si le système désigne le responsable par l'étiquette de sa voix (« Locuteur 2 »), l'évaluation vérifie que la diarisation associe bien cette étiquette à cette piste.
6. Lancer le système, avec les options de diarisation (pas d'échantillons de voix pour ces réunions) :
   ```
   compte-rendu transcrire data/reelles/reelle_01/audio.wav --diariser --locuteurs 3 --participants "Prénom1,Prénom2,Prénom3"
   ```
