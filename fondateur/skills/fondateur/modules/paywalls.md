# paywalls : l'écran qui propose de payer, limites claires et choix libre

**Ouvre ce module quand** la demande dit « limite la version gratuite », « fais l'écran pour passer à la version payante », « que se passe-t-il à la fin de l'essai ? », « ajoute un abonnement dans l'app » ou « personne ne passe au payant ».
**Entrées** : les offres et les prix décidés (`modules/pricing.md`), ce que fait chaque offre dans le code, la première action utile (`modules/onboarding.md`), les magasins visés. **Livrable** : le tableau des limites, les écrans avec leurs textes et leurs sorties, le code et son contrôle côté serveur.
**Équipe** : `designer` décide, `developpeur` construit, `client-mystere` essaie de comprendre, de refuser, puis de payer en mode test (paiements simulés).

Un écran d'offre (« paywall ») dit ce qui est gratuit, ce qui est payant, combien, et comment continuer sans payer. Si le `client-mystere` paie sans l'avoir compris, l'écran est raté, même s'il vend.

## 1. Écrire les limites d'abord

Une ligne par limite. Aucun écran avant ce tableau.

| Limite (exemple fictif) | Gratuit | Payant | Quand elle est atteinte | Ce qui existe déjà |
|---|---|---|---|---|
| Projets actifs | 3 | illimité | le 4e ne se crée pas | les 3 premiers restent modifiables |
| Export PDF | non | oui | le bouton explique l'offre | les données s'exportent en CSV |
| Essai complet | 14 jours | sans objet | retour à l'offre gratuite | rien n'est effacé, lecture conservée |

- Une limite touche ce qui grandit avec l'usage, pas la première action utile.
- Jamais derrière un paiement : récupérer ses données, supprimer son compte, corriger une erreur, se protéger, joindre l'aide.
- La limite est annoncée avant d'être atteinte : « 2 projets sur 3 ».
- Le serveur vérifie le droit à chaque action. Cacher un bouton ne protège rien.

## 2. Choisir le moment

| Moment | Montre |
|---|---|
| après une première réussite, sur une fonction payante touchée | cette fonction et son offre |
| limite atteinte | la limite, les choix sans payer, puis l'offre |
| fin d'essai, 7 jours, 3 jours et 1 jour avant | la date, le prix, ce qui change, ce qui reste |
| page « Offres » dans les réglages | la comparaison complète, à tout moment |

Pas d'écran d'offre pendant l'accueil, au milieu d'une saisie, ni au-dessus d'une erreur. Hors limite réelle, une fois par visite au plus ; après un refus, attends plusieurs jours. Un rappel par e-mail ou par notification reste un brouillon.

## 3. Composer l'écran

Dans cet ordre :

1. **Ce qui se passe**, sans reproche : « Vous utilisez vos 3 projets gratuits. »
2. **Ce que l'offre apporte**, en deux à quatre lignes concrètes.
3. **La comparaison**, avec l'offre actuelle signalée.
4. **Le prix** : montant complet, taxes comprises pour un particulier, période, renouvellement. « 72 € par an, soit 6 € par mois » : le total est au moins aussi visible que la division.
5. **Le bouton** dit l'engagement : « S'abonner pour 9 € par mois » (en France, formule à vérifier, §5).
6. **La sortie**, lisible, même niveau de lecture : « Rester sur l'offre gratuite », « Archiver un projet ».
7. **Les conditions** : comment résilier, conditions, confidentialité.

Un avis, un nombre de clients ou un logo seulement s'il figure dans les preuves de `contexte-produit.md`.

**Modèle de fin d'essai (fictif)** :

> Votre essai se termine le 14 mars.
> Sans rien faire, vous passez à l'offre gratuite : vos 5 projets restent lisibles, 3 restent modifiables. Rien n'est effacé.
> [Continuer pour 9 € par mois]   [Passer à l'offre gratuite]   Exporter mes données

Si l'essai devient payant tout seul, écris-le en premier : date, montant, façon d'arrêter.

## 4. Pressions à remplacer

| Interdit | À la place |
|---|---|
| croix absente, minuscule ou qui apparaît tard | fermeture visible tout de suite, touche Échap active |
| faux compte à rebours, « plus que 2 places » | une vraie date de fin, ou rien |
| « Non, je préfère perdre mon temps » | « Non merci » |
| offre la plus chère cochée d'avance | aucune sélection, ou l'actuelle |
| prix par jour en grand, total en petit | total et période en premier |
| « Essai gratuit » sans dire la suite | durée, date et montant du premier prélèvement |
| « Vous allez tout perdre » | ce qui reste, ce qui s'arrête, à quelle date |
| rabais qui surgit quand on ferme l'écran | le même prix affiché dès le début |

## 5. Selon l'endroit où l'on paie

**Sur le web, en France** : avant de payer, récapitulatif et prix total ; bouton « Commande avec obligation de paiement » ou formule aussi claire ; droit de rétractation expliqué. **Abonnement vendu à un particulier** : une fonction « renoncer au contrat ici » visible pendant les 14 jours, avec confirmation et accusé de réception, et une fonction gratuite « résilier votre contrat ». Accès ouvert avant la fin des 14 jours : recueille l'accord exprès du client, case vide au départ. Ces règles sont un repérage, pas un avis juridique. `juriste` les relit à la source officielle (Légifrance, Code de la consommation, L. 221-14, L. 221-18, L. 221-21, L. 221-25, L. 221-28, L. 215-1-1 et D. 221-5), puis un professionnel du droit valide le parcours et les textes avant la mise en vente. Dis-le dans la livraison.

**Dans une application mobile**, tout est à vérifier par `deployeur` à la source officielle avant de coder, car les règles changent par pays et par date :

| Point | Apple, App Review Guidelines | Google Play, règles « Paiements » et « Abonnements » |
|---|---|---|
| Fonction numérique vendue dans l'app | achat intégré, 3.1.1 | facturation Google Play |
| Lien vers un paiement extérieur | selon le pays, 3.1.1(a) | selon le pays et le programme |
| Avant l'abonnement | ce que l'on obtient pour le prix, 3.1.2 | coût, fréquence, renouvellement, fermeture visible |
| Achats déjà faits | moyen de les restaurer, 3.1.1 | retrouvés à chaque ouverture (documentation Play Billing) |
| Essai | durée et suite annoncées | durée, prix, bascule, façon d'annuler |
| Résiliation | chemin vers les réglages d'abonnement | lien facile dans les réglages du compte |

Un bien ou un service consommé hors de l'application (livraison, réservation) suit en général d'autres règles. La commission du magasin entre dans le calcul de `modules/pricing.md`. Le prix affiché vient du magasin, pas d'un texte écrit dans le code.

## 6. Après la décision

- **Payé** : accès immédiat, reçu, date du prochain prélèvement, façon de résilier.
- **Refusé** : retour exact à l'endroit quitté, saisie intacte.
- **Échec ou attente** : message clair, rien n'est ouvert à tort ni débité deux fois.
- **Fin ou résiliation** : `modules/churn-prevention.md`.

Mesure par écran : vus, refusés, commencés, payés, **remboursés et résiliés dans les 30 jours**. Une version qui vend plus et rembourse plus n'a pas gagné. Consentement : `modules/analytics.md`.

## Contrôle

- Le `client-mystere` redit, écran fermé, le prix, la période, le renouvellement et la façon de continuer sans payer.
- Chaque écran se ferme en un geste, au doigt et au clavier, et ramène à la saisie intacte.
- Chaque limite du tableau est atteinte pour de vrai : le message, le chiffre et la sortie correspondent.
- Appeler l'action payante directement avec un compte gratuit d'essai, sur la copie locale : le serveur refuse.
- Fin d'essai simulée : aucune donnée effacée, export possible.
- Paiement en mode test réussi, refusé, interrompu : l'accès correspond à chaque fois. Aucun paiement réel.
- Chaque règle de magasin citée a son lien et sa date de lecture, sinon « non vérifié ».

*Adapté de `paywalls` (Corey Haines, MIT), voir `THIRD_PARTY_NOTICES.md`.*
