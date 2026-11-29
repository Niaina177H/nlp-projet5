# Réunion 03 : refonte du site de Vanille Mazava

- Date fictive de la réunion : 2026-12-08, mardi
- Durée visée : 4 à 5 min
- Type : réunion client
- Voix : 3

Une petite agence web rencontre Julie, gérante de la boutique Vanille Mazava, qui veut un nouveau site avec vente en ligne. L'agence vouvoie la cliente ; Nirina et Toky se tutoient.

## Participants

| Prénom | Rôle |
|--------|------|
| Julie | cliente, gérante de la boutique Vanille Mazava |
| Nirina | cheffe de projet de l'agence, anime la réunion |
| Toky | développeur de l'agence |

## Ordre du jour

1. Besoins de la boutique
2. Devis et délais
3. Prochaines étapes

## Cas testés

- [ ] Tâche avec responsable et date explicite
- [x] Tâche avec échéance relative : Nirina « demain »
- [x] Échéance déduite d'une autre information : la maquette « pour la prochaine réunion », fixée au jeudi 17 décembre
- [x] Échéance ambiguë : « vendredi prochain » dit un mardi (le 11 ou le 18 ?) : `echeance` doit rester `null`
- [x] Tâche sans responsable : acheter le nom de domaine
- [x] Tâche sans échéance : Julie récupère les accès de l'ancien site
- [x] Décision explicite : option A (WordPress), site en français et en anglais
- [x] Proposition rejetée : option B, le développement sur mesure
- [ ] Tâche réattribuée
- [x] Sujet non tranché : la version en malgache, qui achète le nom de domaine
- [x] Action déjà faite : le compte Google Analytics, déjà créé
- [x] Récapitulatif final qui répète les tâches
- [x] Chiffres, sigles, noms propres : HTTPS, SEO, WordPress, WooCommerce, WhatsApp, 4 800 000 et 9 500 000 ariary, vanillemazava point mg
- [x] Hésitations

## Phrases clés

| Cas | Phrase | Ce que le système doit en tirer |
|-----|--------|---------------------------------|
| Proposition rejetée | « Le sur-mesure, c'est trop cher pour nous. On oublie l'option B. » | Ni tâche ni décision pour l'option B |
| Décision | « Oui, on part sur l'option A. » | Décision : WordPress et WooCommerce |
| Décision et non tranché | « D'accord, donc français et anglais pour le lancement. Le malgache, on le garde en question ouverte. » | Décision pour le français et l'anglais, pas pour le malgache |
| Échéance ambiguë | « Julie, vous pouvez nous envoyer les photos des produits et les textes ? » / « Oui, je vous les envoie vendredi prochain. » | Tâche de Julie, `echeance_texte` « vendredi prochain », `echeance` `null` |
| Échéance relative | « Nirina, tu lui envoies le devis détaillé ? » / « Oui, je vous l'envoie demain, pour signature. » | Tâche de Nirina, échéance 2026-12-09 |
| Déjà fait | « Oui, j'ai déjà créé un compte Google Analytics la semaine dernière. » | Pas de tâche |
| Sans responsable | « Autre chose : il faudra acheter le nom de domaine, vanillemazava point mg. » puis « Euh… ça dépend des contrats. On regardera. » | Tâche, responsable `null` |
| Échéance déduite | « Toky, tu peux préparer une maquette de la page d'accueil pour la prochaine réunion ? », la réunion étant fixée au « jeudi 17 » | Tâche de Toky, échéance 2026-12-17 |

## Dialogue proposé

**Nirina** : Bonjour Julie, merci de nous recevoir. Je vous présente Toky, qui va développer votre site. Aujourd'hui, on voudrait faire le point sur vos besoins, vous présenter le devis, et fixer les prochaines étapes.

**Julie** : Bonjour. Oui, alors, notre site actuel a presque dix ans. Il n'est pas en HTTPS, il s'affiche mal sur les téléphones, et surtout, on ne peut pas vendre en ligne. Aujourd'hui, la moitié de nos clients nous écrivent sur WhatsApp pour commander de la vanille.

**Toky** : D'accord. Et vous vendez à l'étranger aussi ?

**Julie** : Oui, de plus en plus. En France surtout, et un peu au Canada.

**Nirina** : Alors, on a préparé deux options. Option A : un site WordPress, avec WooCommerce pour la boutique. Quatre millions huit cent mille ariary, livré en six semaines. Option B : un développement sur mesure, neuf millions cinq cent mille ariary, et environ trois mois.

**Julie** : Neuf millions et demi… Le sur-mesure, c'est trop cher pour nous. On oublie l'option B.

**Toky** : L'option A suffit largement pour votre catalogue. Vous avez combien de produits ?

**Julie** : Une quarantaine. La vanille en gousses, en poudre, l'extrait, les coffrets…

**Nirina** : Alors c'est parfait pour WordPress. Donc, on part sur l'option A ?

**Julie** : Oui, on part sur l'option A.

**Nirina** : Avec six semaines, le site serait en ligne vers la fin janvier.

**Julie** : Fin janvier, c'est bien. C'est juste avant les commandes de la Saint-Valentin.

**Toky** : Pour le paiement en ligne, vous voulez la carte bancaire, le mobile money, ou les deux ?

**Julie** : Les deux. La carte surtout pour l'étranger, et le mobile money pour les clients d'ici.

**Toky** : WooCommerce gère les deux, pas de problème. On active les deux, alors.

**Toky** : Pour les langues, vous voulez le site en français seulement ?

**Julie** : Français et anglais, c'est indispensable pour l'export. Le malgache, j'aimerais bien aussi, mais… je ne sais pas encore si ça vaut le coût.

**Nirina** : D'accord, donc français et anglais pour le lancement. Le malgache, on le garde en question ouverte.

**Toky** : Pour le référencement, le SEO, il nous faudra de bons textes et de bonnes photos pour chaque produit.

**Nirina** : Julie, vous pouvez nous envoyer les photos des produits et les textes ?

**Julie** : Oui, je vous les envoie vendredi prochain.

**Toky** : Nirina, tu lui envoies le devis détaillé ?

**Nirina** : Oui, je vous l'envoie demain, pour signature.

**Julie** : Parfait.

**Toky** : Et pour les statistiques de visite, euh, vous avez déjà quelque chose ?

**Julie** : Oui, j'ai déjà créé un compte Google Analytics la semaine dernière.

**Toky** : Super. Autre chose : il faudra acheter le nom de domaine, vanillemazava point mg.

**Julie** : C'est vous qui le prenez, ou c'est nous ?

**Nirina** : Euh… ça dépend des contrats. On regardera.

**Toky** : Et l'ancien site, qui a les codes d'accès de l'hébergement ?

**Julie** : C'est mon neveu qui l'avait fait.

**Nirina** : Julie, vous pouvez récupérer les accès de l'ancien site auprès de lui ?

**Julie** : Oui, je lui demande.

**Nirina** : Merci. On se revoit quand ? Je propose le jeudi 17 décembre.

**Julie** : Jeudi 17, ça me va. Le matin, plutôt.

**Nirina** : Jeudi 17 au matin, c'est noté. Toky, tu peux préparer une maquette de la page d'accueil pour la prochaine réunion ?

**Toky** : Oui, je la prépare pour la prochaine réunion, en français et en anglais.

**Julie** : J'ai hâte de voir ça.

**Nirina** : Alors je récapitule : on part sur l'option A, WordPress, en français et en anglais. Je vous envoie le devis demain, vous nous envoyez les photos et les textes vendredi prochain, et vous récupérez les accès de l'ancien site. Toky présente la maquette jeudi 17. Le nom de domaine et le malgache, on les reverra.

**Julie** : C'est parfait. Merci à vous deux.
