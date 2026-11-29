# colibri : étude pour le projet

Étude du 18/11/2026, faite sur la version du dépôt de ce jour (commit `0a5504a`). Question posée : colibri peut-il faire tourner le LLM du projet sans figer le PC ?

**Réponse : pas pour l'instant.** On garde Ollama. colibri pourra servir de second moteur à comparer dans le rapport.

## Ce qu'est colibri

[JustVugg/colibri](https://github.com/JustVugg/colibri) (licence Apache-2.0) est un moteur d'inférence écrit en C. Il fait tourner de très gros modèles « mixture of experts » (MoE), de 35 à 2 800 milliards de paramètres, sur des machines ordinaires. Il garde en RAM la partie du modèle utilisée à chaque token et lit les « experts » sur le disque quand le modèle en a besoin. Un GPU est facultatif.

Son objectif est de faire tourner des modèles trop gros pour la machine. Il ne cherche pas à alléger la machine.

## Pourquoi il ne convient pas à notre PC

Machine du projet : Intel i3-7020U (2 cœurs, 4 threads, 2,3 GHz), 7,9 Go de RAM, Intel HD 620 intégrée, un seul SSD SATA de 238 Go (C: et D: sont deux partitions de ce disque).

| Point | Ce que dit la doc de colibri | Pour nous |
|---|---|---|
| RAM | 8 Go au minimum, 16 Go conseillés. Le plus petit modèle recommandé (Qwen3.6-35B-A3B) demande 10 Go pour démarrer et 20 Go pour tourner comme mesuré. | Ne tient pas en 7,9 Go. |
| Disque | Pour les gros modèles, « le disque fixe la vitesse » ; un SSD NVMe rapide aide le plus. GLM-5.2 : 0,05 à 0,1 token/s sur un portable de 25 Go de RAM. | Notre SSD SATA est plusieurs fois plus lent qu'un NVMe. Lire le disque en continu ralentit aussi tout le reste du PC. |
| Espace disque | 22 Go libres au minimum pour le plus petit modèle de l'installateur. | 28 Go libres sur D:, au plus juste. |
| CPU | Par défaut, les threads OpenMP attendent en tournant à 100 % (`OMP_WAIT_POLICY=active`). Définir `OMP_NUM_THREADS` désactive ce réglage. | À désactiver : sinon le PC perd en réactivité. |
| Mémoire | `RAM_GB` vaut par défaut environ 88 % de la RAM libre (moteurs de GLM-5.2, Kimi K3, GLM-5.3-Flash et OLMoE). Le moteur Qwen3.6 ignore `RAM_GB`. | Trop gourmand avec Whisper, Streamlit et n8n ouverts. |
| Petits modèles | Ceux qui tiennent en 8 Go : LFM3-VL-2B (2,1 Go de RAM sur une capture de la doc), Qwen3 dense (architecture `qwen3` prise en charge, par exemple 1,7B ou 4B, sans mesure dans la doc), OLMoE 7B (orienté anglais). | Ollama fait déjà tourner des modèles de cette taille. |

## Ce qui pourrait servir plus tard

- **API compatible OpenAI** (`coli serve`, sur `127.0.0.1:8000` par défaut) avec `response_format` de type `json_schema`, appliqué par une grammaire. On pourrait lui passer `CompteRendu.model_json_schema()` comme on le fait avec Ollama.
- **System One** (`POST /v1/systemone`) : pour une question à choix fermés, il renvoie la probabilité de chaque réponse sans rien générer. Exemple d'usage pour l'évaluation de la fidélité : « le responsable de cette tâche est-il nommé dans l'extrait ? oui ou non », avec un seuil sur la probabilité. Les modèles de décision dédiés (Laya, GLiNER2.5-Decide) sont en anglais. Le mode fonctionne aussi avec un modèle de chat, donc en français.
- **Outils de mesure** : `coli plan` (où le modèle sera placé : RAM ou disque), `coli doctor`, `coli tune`.

## Points de vigilance « tout en local »

- Le serveur écoute sur `127.0.0.1` par défaut. Il sort sur Internet pour télécharger les modèles (Hugging Face) et le moteur (GitHub, API des releases).
- Le chat `coli ui` peut faire des recherches web via DuckDuckGo, ou via une instance SearXNG si on lui en donne une. Il ne faut pas l'utiliser avec les données du projet : la recherche enverrait le contenu des réunions dehors.
- Le fichier `.coli_usage`, que la doc appelle « routing telemetry », reste en local dans le dossier du modèle. C'est l'historique des experts utilisés.

## Si on veut le tester plus tard

À faire seulement une fois la synthèse écrite et évaluée avec Ollama, pour comparer les deux moteurs dans le rapport.

1. Prendre la release Windows (`coli.cmd`) plutôt que de compiler. Elle tourne sur le CPU, avec Vulkan si le pilote Intel en fournit un. Rester sur le CPU : sur des cartes intégrées, la doc a mesuré des cas plus lents qu'avec le CPU seul (Qwen3.6 sur une Intel Iris Xe : 2,1 tokens/s sur le CPU, 1,7 à 1,9 avec Vulkan).
2. Prendre un petit modèle en GGUF, de préférence multilingue (Qwen3 1,7B ou 4B, ou LFM3-VL-2B), puis le convertir avec `coli import <fichier>.gguf`. Mettre les fichiers sur D:.
3. Lancer `coli serve --model <dossier>` avec `OMP_NUM_THREADS=3`.
4. Dans le code, la synthèse passe par une fonction du type `generer_json(prompt, schema)`. Ajouter une implémentation qui appelle `http://127.0.0.1:8000/v1`. La règle de `config.py` (adresses locales seulement) doit s'appliquer à cette URL aussi.
5. Comparer sur les cinq réunions, avec la même transcription et le même schéma : temps de calcul, RAM maximale, précision et rappel des tâches, responsables et échéances inventés.

## Sources

Fichiers du dépôt lus le 18/11/2026 : `README.md`, `docs/windows.md`, `docs/ENVIRONMENT.md`, `docs/gguf.md` (architectures prises en charge), `docs/qwen36.md` (Flint, LFM3-VL, `--ram`), `docs/routing-telemetry.md`, `ui/README.md`, `c/openai_server.py` (`response_format`, adresse d'écoute).
