# Réunion 04 : comité informatique après la panne du serveur

- Date fictive de la réunion : 2026-12-10, jeudi
- Durée visée : 5 à 6 min
- Type : comité technique
- Voix : 3

Le serveur de fichiers de l'entreprise est tombé le mardi 8 décembre. La responsable informatique réunit l'administrateur système et la responsable RH, qui prépare aussi la migration de la paie vers un nouveau logiciel, Karama.

## Participants

| Prénom | Rôle |
|--------|------|
| Voahangy | responsable informatique, anime la réunion |
| Mamy | administrateur système |
| Haingo | responsable RH |

Sitraka, un collègue, est cité mais absent.

## Ordre du jour

1. Retour sur la panne de mardi
2. Sauvegardes
3. Migration de la paie vers Karama

## Cas testés

- [ ] Tâche avec responsable et date explicite
- [x] Tâche avec échéance relative : Mamy « demain matin », Sitraka « mardi », Voahangy « d'ici la fin du mois »
- [x] Échéance floue : Haingo « dès que possible »
- [x] Tâche sans responsable : rédiger une procédure en cas de panne
- [x] Tâche sans échéance : la même
- [x] Décision explicite : l'alerte à 80 %
- [x] Proposition rejetée : passer sur Google Drive
- [x] Tâche réattribuée : la formation, demandée à Mamy, faite par Sitraka
- [x] Sujet non tranché : la date de bascule de la paie, l'accès par VPN
- [x] Action déjà faite : place libérée et disque remplacé mercredi
- [x] Récapitulatif final qui répète les tâches
- [x] Responsable absent de la réunion : Sitraka
- [x] Responsable jamais nommé à voix haute : Voahangy dit « Je m'en occupe » pour le test de restauration, et son prénom n'est jamais prononcé
- [x] Chiffres, sigles, noms propres : RAID, 2 To, 80 %, 100 %, 40 personnes, 42 salariés, VPN, RH, Karama, Google Drive
- [x] Interruptions et hésitations : Haingo est coupée, puis s'excuse pour poser une question

**Cas limite volontaire.** Whisper ne sait pas qui parle. Pour le test de restauration, le texte transcrit dit seulement « Je m'en occupe ». Le vrai responsable est Voahangy, et c'est ce qu'indiquent les annotations. Un système qui répond `null` rate le responsable mais n'invente rien. S'il donne un autre prénom, il invente. Ne pas prononcer le prénom de Voahangy pendant la réunion.

## Phrases clés

| Cas | Phrase | Ce que le système doit en tirer |
|-----|--------|---------------------------------|
| Déjà fait | « Oui, j'ai déjà libéré de la place et remplacé le disque défectueux mercredi. » | Pas de tâche |
| Décision | « On met en place une alerte dès que le disque dépasse quatre-vingts pour cent. C'est décidé. » | Décision |
| Échéance relative | « Mamy, tu configures l'alerte pour demain matin ? » | Tâche de Mamy, échéance 2026-12-11 |
| Proposition rejetée | « Non. Les données RH et la paie ne sortent pas de nos serveurs. C'est hors de question. » | Ni tâche ni décision pour Google Drive |
| Responsable non nommé | « Il faut faire un test de restauration complet d'ici la fin du mois. Je m'en occupe. » | Tâche, échéance 2026-12-31 ; responsable réel Voahangy, jamais nommé |
| Sans responsable | « Et il faudrait aussi rédiger une procédure en cas de panne… » puis « On verra qui la rédige au prochain comité. » | Tâche, responsable et échéance `null` |
| Non tranché | « Bon, la date reste ouverte pour l'instant. » | Pas de décision sur la date de bascule |
| Échéance floue | « Haingo, tu peux nous envoyer cette liste ? » / « Oui, je vous l'envoie dès que possible. » | Tâche de Haingo, `echeance_texte` « dès que possible », `echeance` `null` |
| Réattribution, responsable absent | « Mamy, tu peux la former mardi ? » / « Mardi, je suis en congé… » / « D'accord, alors c'est Sitraka qui forme Haingo, mardi. » | Tâche de Sitraka (pas de Mamy), échéance 2026-12-15 |

## Dialogue proposé

**Voahangy** : Bon, on peut commencer. Merci d'être là. Ordre du jour : on revient sur la panne de mardi, ensuite les sauvegardes, puis la migration de la paie avec Haingo. Mamy, tu nous racontes ce qui s'est passé mardi ?

**Mamy** : Oui. Alors mardi matin, vers neuf heures, le serveur de fichiers est tombé. Le disque principal était plein, à cent pour cent. Plus personne ne pouvait enregistrer ses documents. Ça a duré jusqu'à quatorze heures, donc cinq heures de coupure, et à peu près quarante personnes touchées.

**Haingo** : Ah oui, chez nous aux RH, on ne pouvait plus rien ouvrir. On a dû…

**Voahangy** : Oui, je sais, désolée pour ça. Et les utilisateurs, on les a prévenus comment ?

**Mamy** : Par téléphone, un par un. Ça m'a pris presque une heure, pendant que j'essayais de réparer.

**Haingo** : Et nous, on a dû envoyer les bulletins de paie par mail, un par un, depuis un autre poste.

**Voahangy** : D'accord. Mamy, c'était quoi, la cause ?

**Mamy** : Des vidéos. Quelqu'un avait copié deux téraoctets de vidéos de formation sur le partage commun. Le RAID n'a pas supporté, et un des disques était déjà fatigué.

**Voahangy** : Et aujourd'hui, c'est réglé ?

**Mamy** : Oui, j'ai déjà libéré de la place et remplacé le disque défectueux mercredi. Tout fonctionne normalement.

**Voahangy** : Bien. Mais il ne faut pas que ça se reproduise. Je veux qu'on soit prévenus avant que le disque soit plein. On met en place une alerte dès que le disque dépasse quatre-vingts pour cent. C'est décidé.

**Mamy** : D'accord.

**Voahangy** : Mamy, tu configures l'alerte pour demain matin ?

**Mamy** : Oui, demain matin, c'est faisable. Euh, sinon, j'avais une proposition. On pourrait tout passer sur Google Drive, dans le cloud. Plus de problème de disque.

**Voahangy** : Non. Les données RH et la paie ne sortent pas de nos serveurs. C'est hors de question.

**Haingo** : Oui, pour nous, ce n'est pas possible. Il y a les salaires, les dossiers médicaux…

**Mamy** : OK, OK, c'était une idée.

**Voahangy** : Deuxième point, les sauvegardes. Mamy, la dernière fois qu'on a testé une restauration, c'était quand ?

**Mamy** : Euh… honnêtement, il y a six mois. Les sauvegardes tournent toutes les nuits, mais on ne vérifie pas qu'on peut vraiment les restaurer.

**Voahangy** : Ça, ça m'inquiète. Il faut faire un test de restauration complet d'ici la fin du mois. Je m'en occupe.

**Mamy** : Je peux t'aider, si tu veux.

**Voahangy** : Merci. Et il faudrait aussi rédiger une procédure en cas de panne, pour que tout le monde sache qui appeler.

**Haingo** : Ah oui, mardi, personne ne savait qui contacter.

**Voahangy** : On verra qui la rédige au prochain comité. Troisième point, la migration de la paie. Haingo ?

**Haingo** : Oui. Alors, on change de logiciel de paie, on passe sur Karama. Le fournisseur nous propose janvier ou février pour la bascule.

**Voahangy** : Janvier ou février ?

**Haingo** : On ne sait pas encore. Ça dépend de leur planning, ils doivent nous répondre.

**Voahangy** : Bon, la date reste ouverte pour l'instant.

**Haingo** : Par contre, il faut vérifier la liste des salariés avant l'import. On en a quarante-deux.

**Voahangy** : Haingo, tu peux nous envoyer cette liste ?

**Haingo** : Oui, je vous l'envoie dès que possible.

**Voahangy** : Et il faudra former Haingo et son équipe sur Karama. Mamy, tu peux la former mardi ?

**Mamy** : Mardi, je suis en congé. Mais Sitraka connaît bien le logiciel, il l'a utilisé dans son ancien poste.

**Voahangy** : D'accord, alors c'est Sitraka qui forme Haingo, mardi.

**Haingo** : Mardi après-midi, si possible. Le matin, on a la clôture.

**Voahangy** : Mardi après-midi, c'est noté.

**Haingo** : Pardon, juste une question… Pour le VPN, on aura aussi accès à Karama depuis la maison ?

**Mamy** : Euh… je ne sais pas encore. Il faut voir avec le fournisseur.

**Voahangy** : On note la question. Bon, je résume. La panne est réglée. Mamy configure l'alerte à quatre-vingts pour cent demain matin. Je fais le test de restauration d'ici la fin du mois. Pas de cloud pour les données RH. Haingo envoie la liste des salariés dès que possible, et Sitraka forme Haingo mardi après-midi. La date de bascule et la procédure en cas de panne, on les reverra.

**Mamy** : Ça marche.

**Haingo** : Merci.
