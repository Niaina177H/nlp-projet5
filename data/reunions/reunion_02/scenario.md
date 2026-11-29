# Réunion 02 : organisation de la journée portes ouvertes

- Date fictive de la réunion : 2026-12-02, mercredi
- Durée visée : 4 à 5 min
- Type : réunion d'association (bureau des étudiants)
- Voix : 4

Le bureau des étudiants (BDE) prépare la journée portes ouvertes de l'école, le samedi 19 décembre.

## Participants

| Prénom | Rôle |
|--------|------|
| Miora | présidente du BDE, anime la réunion |
| Tsiry | trésorier |
| Lalaina | chargée de communication |
| Rado | chargé de logistique |

## Ordre du jour

1. Budget
2. Programme
3. Communication
4. Logistique

## Cas testés

- [x] Tâche avec responsable et date explicite : Tsiry, devis « d'ici le 12 décembre »
- [x] Tâche avec échéance relative : Rado « pour lundi prochain » (dit un mercredi : le lundi 7), Lalaina « dans deux semaines »
- [x] Échéance floue : l'autorisation pour l'amphi, « rapidement »
- [x] Tâche sans responsable : demander l'autorisation pour l'amphi
- [x] Tâche sans échéance : Miora contacte les anciens élèves
- [x] Décision explicite : la date du 19 décembre, la scène ouverte
- [x] Proposition rejetée : le concert
- [x] Tâche réattribuée : les affiches passent de Lalaina à Rado
- [x] Sujet non tranché : la buvette
- [x] Action déjà faite : les tables, déjà réservées
- [x] Récapitulatif final qui répète les tâches
- [x] Chiffres, sigles, noms propres : 1 200 000 ariary, 900 000, 150 visiteurs, BDE, amphi B
- [x] Hésitations

## Phrases clés

| Cas | Phrase | Ce que le système doit en tirer |
|-----|--------|---------------------------------|
| Décision | « Oui, c'est confirmé pour le 19. » | Décision : la journée a lieu le samedi 19 décembre |
| Proposition rejetée | « Oui, c'est trop cher. On ne fait pas de concert. » | Ni tâche ni décision pour le concert |
| Décision | « Alors on part sur la scène ouverte. » | Décision |
| Date explicite | « Oui, Tsiry, tu nous ramènes trois devis pour la sono d'ici le 12 décembre ? » | Tâche de Tsiry, échéance 2026-12-12 |
| Réattribution | « Je n'aurai pas le temps, j'ai mes examens… » puis « Rado, tu peux reprendre les affiches ? » / « Oui, je reprends. Je les fais pour lundi prochain. » | Tâche de Rado (pas de Lalaina), échéance 2026-12-07 |
| Échéance relative | « Je la publie dans deux semaines… » | Tâche de Lalaina, échéance 2026-12-16 |
| Sans échéance | « Miora, tu contactes les anciens ? » / « Oui, je m'en occupe. » | Tâche de Miora, échéance `null` |
| Sans responsable, échéance floue | « Il faut demander l'autorisation à l'administration pour l'amphi, et rapidement… » puis « Bon… on verra qui a un contact. » | Tâche, responsable `null`, `echeance_texte` « rapidement », `echeance` `null` |
| Déjà fait | « J'ai déjà réservé les six tables auprès du club de théâtre, c'est fait. » | Pas de tâche |
| Non tranché | « On en reparle la semaine prochaine, on n'a pas assez d'infos. » | Pas de décision sur la buvette |

## Dialogue proposé

**Miora** : Bonjour à tous, merci d'être venus. On a quatre points pour la journée portes ouvertes : le budget, le programme, la communication et la logistique. D'abord, j'ai vu l'administration hier : la journée aura lieu le samedi 19 décembre, de neuf heures à seize heures.

**Tsiry** : Super. C'est sûr, alors ?

**Miora** : Oui, c'est confirmé pour le 19. Tsiry, le budget ?

**Tsiry** : Alors, on a un million deux cent mille ariary au total. Il y a la subvention de l'école et, euh, ce qui reste de la vente des tee-shirts. On attend à peu près cent cinquante visiteurs.

**Lalaina** : Est-ce qu'on pourrait faire venir un groupe de musique ? Un vrai concert, ça attirerait du monde.

**Tsiry** : J'ai demandé. Un groupe, c'est neuf cent mille ariary. À lui seul, ça prendrait les trois quarts du budget.

**Miora** : Oui, c'est trop cher. On ne fait pas de concert.

**Rado** : On pourrait faire une scène ouverte, à la place. Les étudiants qui jouent d'un instrument passent chacun leur tour. Ça ne coûte rien.

**Miora** : Ça me plaît. Tout le monde est d'accord ?

**Lalaina** : Oui.

**Tsiry** : Oui, oui.

**Miora** : Alors on part sur la scène ouverte.

**Lalaina** : Et le reste du programme, on garde ce qu'on avait dit ?

**Miora** : Oui. Le matin, des visites guidées des salles toutes les heures. L'après-midi, la scène ouverte. Et toute la journée, les stands des quatre filières : informatique, gestion, droit et tourisme.

**Tsiry** : Sans le concert, il nous reste à peu près un million pour la sono, la déco et les flyers. Ça passe.

**Tsiry** : Par contre, pour la scène ouverte, il faut une sono. Je peux demander des devis.

**Miora** : Oui, Tsiry, tu nous ramènes trois devis pour la sono d'ici le 12 décembre ?

**Tsiry** : D'accord, trois devis d'ici le 12.

**Miora** : Passons à la communication. Lalaina, tu devais faire les affiches.

**Lalaina** : Oui, euh… justement. Je n'aurai pas le temps, j'ai mes examens toute la semaine prochaine. Je suis désolée.

**Miora** : Pas de souci. Rado, tu peux reprendre les affiches ?

**Rado** : Oui, je reprends. Je les fais pour lundi prochain.

**Lalaina** : Par contre, la publication sur la page Facebook du BDE, ça, je peux la faire. Je la publie dans deux semaines, comme ça c'est frais dans la tête des gens.

**Miora** : Parfait. Et les anciens élèves ? Ce serait bien qu'il y en ait deux ou trois qui viennent témoigner.

**Tsiry** : Miora, tu contactes les anciens ? Tu les connais mieux que nous.

**Miora** : Oui, je m'en occupe. La logistique, maintenant. Rado ?

**Rado** : Alors, on a besoin de l'amphi B pour la scène ouverte, et de six tables pour les stands des filières. J'ai déjà réservé les six tables auprès du club de théâtre, c'est fait. Il faut demander l'autorisation à l'administration pour l'amphi, et rapidement, parce qu'ils sont lents à répondre.

**Miora** : Qui s'en occupe ?

**Rado** : Euh, pas moi, j'ai déjà les affiches.

**Tsiry** : Moi, je ne connais personne à l'administration.

**Miora** : Bon… on verra qui a un contact. Mais il faut le faire rapidement.

**Lalaina** : Et la buvette ? On vend des boissons ou pas ?

**Tsiry** : Si on vend, il faut une caisse, quelqu'un pour tenir le stand toute la journée…

**Miora** : On en reparle la semaine prochaine, on n'a pas assez d'infos.

**Miora** : Bon, je récapitule. La journée a lieu le samedi 19 décembre, on fait une scène ouverte et pas de concert. Tsiry ramène trois devis pour la sono d'ici le 12, Rado fait les affiches pour lundi prochain, Lalaina publie sur Facebook dans deux semaines, et moi je contacte les anciens. Il reste l'autorisation pour l'amphi, à faire rapidement, et la buvette, qu'on verra la semaine prochaine.

**Tsiry** : C'est clair.

**Miora** : Merci à tous !
