# Réunion 01 : point hebdomadaire de l'application Fitaterana

- Date fictive de la réunion : 2026-11-30, lundi
- Durée visée : environ 4 min
- Type : point d'équipe
- Voix : 3

L'équipe développe Fitaterana, une application mobile qui donne les lignes de bus d'Antananarivo. La démo au client a lieu dans moins de deux semaines.

## Participants

| Prénom | Rôle |
|--------|------|
| Andry | chef de projet, anime la réunion |
| Fanja | développeuse |
| Hery | designer |

## Ordre du jour

1. Avancement du sprint
2. Bug de connexion
3. Démo client

## Cas testés

- [x] Tâche avec responsable et date explicite : Hery, maquettes « avant le 10 décembre »
- [x] Tâche avec échéance relative : Fanja « d'ici mercredi », Andry « aujourd'hui »
- [ ] Échéance floue
- [x] Tâche sans responsable : mettre à jour la liste des arrêts
- [x] Tâche sans échéance : la même
- [x] Décision explicite : paiement mobile reporté à la version 2
- [x] Proposition rejetée : refaire l'interface en mode sombre avant la démo
- [ ] Tâche réattribuée
- [x] Sujet non tranché : la répétition avant la démo (« peut-être, on verra »)
- [x] Action déjà faite : l'icône des favoris, « c'est Hery qui l'a déjà refaite »
- [x] Récapitulatif final qui répète les tâches
- [x] Chiffres, sigles, noms propres : Fitaterana, Android 12, API, 85 %, 340 arrêts, version 1.2
- [x] Hésitations

## Phrases clés

| Cas | Phrase | Ce que le système doit en tirer |
|-----|--------|---------------------------------|
| Déjà fait | « Il reste juste l'icône à changer, mais c'est Hery qui l'a déjà refaite. » | Pas de tâche |
| Échéance relative | « Fanja, tu peux corriger ce bug d'ici mercredi ? » | Tâche de Fanja, échéance 2026-12-02 |
| Proposition rejetée | « Non. On n'a pas le temps, on laisse tomber pour l'instant. » | Ni tâche ni décision pour le mode sombre |
| Date explicite | « Hery, tu peux les préparer avant le 10 décembre ? » | Tâche de Hery, échéance 2026-12-10 |
| Décision | « Donc on sort le paiement mobile de la version 1.2. C'est décidé, on le garde pour la version 2. » | Décision |
| Sans responsable | « Oui, quelqu'un devra mettre à jour la liste des arrêts. » | Tâche, responsable et échéance `null` |
| Échéance relative | « Andry, tu envoies l'invitation au client ? » / « Oui, je l'envoie aujourd'hui, avec l'ordre du jour. » | Tâche d'Andry, échéance 2026-11-30 |
| Non tranché | « Euh, peut-être. On verra selon l'avancement du bug. » | Pas de tâche « répétition » |

## Dialogue proposé

**Andry** : Bon, on commence ? Il est neuf heures cinq. Euh, trois points ce matin : l'avancement du sprint, le bug de connexion, et la démo client. Fanja, tu commences ?

**Fanja** : Oui. Alors, l'écran de recherche des lignes est terminé. On peut chercher un arrêt par son nom, et ça affiche les lignes qui passent. Sur les trois cent quarante arrêts, tout s'affiche correctement. Les tests passent à quatre-vingt-cinq pour cent.

**Andry** : Quatre-vingt-cinq, c'est bien. Et les quinze pour cent qui restent ?

**Fanja** : C'est surtout le bug de connexion. Sur Android 12, quand il n'y a pas de réseau, l'application plante au lieu d'afficher le message d'erreur. Ça vient de l'appel à l'API au démarrage.

**Hery** : Ah oui, je l'ai eu aussi sur mon téléphone, hier.

**Andry** : Et les favoris, où on en est ?

**Fanja** : Les favoris marchent. On peut enregistrer jusqu'à dix arrêts. Il reste juste l'icône à changer, mais c'est Hery qui l'a déjà refaite.

**Hery** : Oui, et sinon, on a fait tester l'appli à cinq étudiants la semaine dernière. Ils trouvent la recherche claire. Par contre, ils voudraient voir l'heure du prochain bus.

**Andry** : Hmm, l'heure du prochain bus… on n'a pas les données en temps réel. Ça, ce n'est pas pour cette version.

**Andry** : Bon. Revenons au bug. C'est bloquant pour la démo, ça. Fanja, tu peux corriger ce bug d'ici mercredi ?

**Fanja** : Oui, d'ici mercredi c'est faisable.

**Andry** : Parfait. Euh… Hery, côté design ?

**Hery** : Alors, j'ai fini les icônes des lignes. Et, euh, j'avais une idée : refaire toute l'interface en mode sombre avant la démo. Ça ferait plus moderne.

**Andry** : Hmm. Toute l'interface, avant la démo… Non. On n'a pas le temps, on laisse tomber pour l'instant. On en parlera pour la version suivante.

**Hery** : Bon, d'accord.

**Andry** : Par contre, il nous faut les maquettes de l'écran d'accueil. Hery, tu peux les préparer avant le 10 décembre ?

**Hery** : Avant le 10 décembre, oui, pas de souci.

**Fanja** : Et le paiement mobile ? Le client en parlait la dernière fois.

**Andry** : Justement. J'ai regardé : l'intégration demande au moins trois semaines. Donc on sort le paiement mobile de la version 1.2. C'est décidé, on le garde pour la version 2.

**Fanja** : Ça me va, ça me laisse du temps pour la stabilité.

**Hery** : Et la liste des arrêts ? Elle date de l'an dernier, il y a des arrêts qui ont changé de place.

**Andry** : Oui, quelqu'un devra mettre à jour la liste des arrêts. Mais pas cette semaine, on a la démo.

**Hery** : OK.

**Andry** : Dernier point, la démo. Elle est fixée au vendredi 11 décembre, à quatorze heures, chez le client.

**Hery** : On leur montre quoi, exactement ?

**Andry** : La recherche des lignes, les favoris, et le nouvel écran d'accueil si les maquettes sont prêtes. Pas plus. Vingt minutes de démo, puis les questions.

**Fanja** : Andry, tu envoies l'invitation au client ?

**Andry** : Oui, je l'envoie aujourd'hui, avec l'ordre du jour.

**Fanja** : Et on fait une répétition avant ?

**Andry** : Euh, peut-être. On verra selon l'avancement du bug.

**Andry** : Bon, je résume : Fanja corrige le bug Android d'ici mercredi, Hery fait les maquettes avant le 10, moi j'envoie l'invitation aujourd'hui, et le paiement mobile passe en version 2. C'est bon pour tout le monde ?

**Fanja** : Oui.

**Hery** : Oui, c'est bon.

**Andry** : Merci, bonne semaine.
