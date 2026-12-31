# Les Paniers de Lysande : première version

Origine : **[dit]** `activite.md` ; **[choix]** décision produit ou valeur supposée, à confirmer par la maraîchère, facile à changer.

## Pour qui, quel problème
Des clients commandent un panier à retirer le vendredi ; la maraîchère veut savoir quoi préparer, pour qui, sans dépasser 40 **[dit]**. Sans compte ni paiement en ligne.

## Parcours client (web, Android, iOS)
1. Accueil : « Retrait vendredi 8 janvier », date limite, paniers restants (chiffre réel).
2. Quantités : petit (14 €), grand (22 €). Total affiché.
3. Lieu : ferme (16 h–19 h) ou café Le Zinc Vert (17 h–20 h). Aucun choix précoché, un seul lieu par commande.
4. Prénom et téléphone, puis « Commander ».
5. Confirmation : date, paniers, total à payer sur place, lieu, horaires, limite d'annulation.
6. « Ma commande » (sur l'appareil qui a commandé) : état à jour, « Annuler ». L'appareil garde la référence et le secret d'annulation, ni prénom ni téléphone.

## Parcours de la maraîchère (`/gestion`)
1. Mot de passe.
2. « Vendredi 8 janvier », avec « commandes ouvertes » ou « liste arrêtée » ; total sur 40, petits et grands.
3. Commandes groupées par lieu, triées par prénom : prénom, téléphone (appel au toucher), quantités, somme à encaisser. Sous-totaux par lieu.
4. « Annuler cette commande » (confirmation demandée), à tout moment : faux nom, appel d'un client, demande d'effacement.
5. Une ligne : « Déjà N paniers pour le vendredi 15 janvier » (sans les noms), quand N > 0.

Une commande reçue par téléphone se saisit dans l'application publique, avant la limite : elle compte ainsi dans les 40.

## Règles (à traduire en tests)
Heure du serveur, Europe/Paris. **Limite** d'un vendredi V : le mercredi qui le précède, 20 h 00.

| # | Règle | Exemple |
|---|---|---|
| R1 | Une commande vise le premier vendredi dont la limite n'est pas atteinte **[dit]**. À 20 h 00 min 00 s, c'est trop tard | Mercredi 6 janvier 2027 à 19 h 59 min 59 s : vendredi 8. À 20 h : vendredi 15 |
| R2 | La limite reste à 20 h à Paris lors des changements d'heure ; on calcule en dates, pas en tranches de 168 h | Mercredi 24 mars 2027 : 19 h UTC ; 31 mars : 18 h UTC ; 27 octobre : 18 h UTC ; 3 novembre : 19 h UTC |
| R3 | L'envoi porte la date affichée. Si elle n'est plus la bonne, refus sans enregistrement, nouvelle date montrée, nouveau clic demandé | Formulaire ouvert à 19 h 58 pour le 8, envoyé à 20 h 01 : « C'est désormais pour le 15 » |
| R4 | 40 paniers au plus par vendredi **[dit]**. Une commande entre en entier ou pas du tout | 38 pris, demande de 3 : refus, « il en reste 2 ». Demande de 2 : acceptée |
| R5 | La règle tient sous envois simultanés | 39 pris, 20 envois de 1 en même temps : 1 accepté, 19 refusés, total 40 |
| R6 | 4 paniers au plus par commande, et par téléphone pour un même vendredi (commandes non annulées) **[choix]** | 06 00 00 00 00 a 3 paniers : 1 de plus passe, 2 sont refusés. `+33 6 00 00 00 00` est le même numéro |
| R7 | Un même envoi répété crée une seule commande (clé d'envoi) | 10 envois de la même clé : 1 commande, même réponse, même après 20 h |
| R8 | Le client annule toute la commande, avant la limite de son vendredi. Les places se libèrent aussitôt. Pas de modification : annuler puis recommander | Commande du 8 : annulable le 6 à 19 h 59, refusée à 20 h. Commande passée le 6 à 20 h 05 (pour le 15) : annulable jusqu'au 13 à 20 h |
| R9 | Annulée (par le client ou la maraîchère) : sort de la liste et des totaux, prénom et téléphone effacés aussitôt. Annuler deux fois ne change rien | 40 pris, annulation de 2 avant la limite : 2 places à vendre |
| R10 | La liste montre le premier vendredi égal ou postérieur à aujourd'hui. Elle change le samedi à 0 h | Du samedi 2 au vendredi 8 à 23 h 59 : le 8, y compris du mercredi 20 h au vendredi, pendant que les clients commandent pour le 15 |
| R11 | Prénom et téléphone effacés le samedi 0 h qui suit le retrait **[choix]**. Restent, sans identité : vendredi, quantités, lieu, état | Retrait le 8 : effacés le 9 à 0 h, ou au redémarrage si le serveur était arrêté |
| R12 | Aucune réponse publique ne contient prénom ni téléphone | La consultation de « Ma commande » rend date, quantités, lieu, état |

**Effacement** : avant la limite, le client annule. Ensuite, ou sans son appareil, il appelle la maraîchère [à compléter : numéro], qui annule la commande (R9). L'effacement doit aussi être réel dans la base ; des sauvegardes, s'il y en a, ne doivent pas prolonger la durée annoncée.

**Abus** : R6 ; 20 tentatives de commande par heure et par adresse réseau, comptées en mémoire seulement, jamais enregistrées (réglable pour les essais et selon l'hébergement) ; 5 mots de passe faux par quart d'heure ; annulation par la maraîchère. Saisie du numéro : 10 chiffres commençant par 0, ou format `+` international ; prénom de 1 à 40 caractères. Limite assumée : sans vérification par SMS (service tiers, coût), quelqu'un qui change de numéro et d'adresse peut remplir une semaine. R6 permet aussi, en essayant un numéro, de deviner qu'il a déjà commandé.

**Complet** : rien n'est enregistré, pas de liste d'attente, pas de commande en avance pour la semaine d'après. Une annulation peut rouvrir des places jusqu'à la limite.

## Ce que l'application mobile ajoute
- **Rappel le vendredi à 14 h** **[choix]** : notification programmée par le téléphone, sans serveur d'envoi ni identifiant collecté. Proposé après la confirmation (« Me le rappeler vendredi ») ; l'autorisation n'est demandée qu'à ce toucher ; un refus ne bloque rien. Retiré si l'on annule. Si la maraîchère annule, il n'est retiré qu'à la prochaine ouverture de l'application.
- **Ma commande lisible sans réseau**, marquée « dernière version connue ».

Cela vaut la peine : un besoin réel (ne pas oublier son panier) pour peu de travail, et aucune donnée de plus. **Cela ne garantit pas l'acceptation par Apple (règle 4.2)**. Aucune autorisation hors notification. Ni rappel ni notification sur le web.

## Textes clés
| Moment | Texte |
|---|---|
| En-tête | « Commandez avant mercredi 6 janvier à 20 h. Retrait vendredi 8 janvier. Paiement sur place. » |
| Sous le formulaire | « Votre prénom et votre téléphone servent à préparer votre commande et à vous prévenir en cas d'imprévu. Ils sont effacés le samedi qui suit le retrait. » + lien Confidentialité |
| Confirmation | « C'est noté. 1 grand panier, vendredi 8 janvier, à la ferme de 16 h à 19 h. 22 € à payer sur place. Annulation possible jusqu'au mercredi 6 à 20 h, depuis cet appareil. » |
| Complet | « Complet pour vendredi 8 janvier. Les commandes pour le 15 ouvrent mercredi 6 à 20 h. » |
| Pas assez | « Il reste 2 paniers. Réduisez la quantité : rien n'a été enregistré. » |
| Limite de 4 | « 4 paniers au plus par numéro et par vendredi. » |
| Date dépassée (R3) | « La limite de mercredi 20 h est passée. Votre commande serait pour le vendredi 15 janvier. Rien n'est encore enregistré. » Bouton « Commander pour le 15 » |
| Téléphone invalide | « Ce numéro semble incomplet. Exemple : 06 00 00 00 00. » |
| Réseau coupé à l'envoi | « Nous n'avons pas eu la réponse. Réessayez : la commande ne sera pas comptée deux fois. » |
| Annuler | « Annuler votre commande du 8 janvier ? » Boutons « Annuler la commande » / « La garder » |
| Trop tard | « La limite du mercredi 20 h est passée : l'annulation n'est plus possible ici. En cas d'empêchement, appelez [à compléter : numéro]. » |
| Annulée par la maraîchère | « Cette commande a été annulée par la maraîchère. Question ? [à compléter : numéro] » |
| Liste vide | « Aucune commande pour vendredi 8 janvier. » |

## Site
Une page : l'activité (Saint-Aubry-les-Prés, légumes de saison), les deux prix, les deux retraits, la date limite, le paiement sur place, « Commander » vers `/app/`, confidentialité et mentions. Aucun badge de magasin tant que rien n'est publié.

## Hors de la première version
Compte client, paiement en ligne, liste d'attente, abonnement, modification de commande, SMS ou e-mail, notification envoyée par le serveur, fermeture d'une semaine, réglage des prix ou du plafond à l'écran, historique, export, composition du panier, statistiques à l'écran.

## Ce qu'on mesurera
Sans traceur, à partir des lignes anonymes : paniers par vendredi (sur 40), semaines complètes, part petit/grand, part ferme/café, part d'annulations.
