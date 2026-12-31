# Données personnelles : réservation Le Rayon Têtu (atelier fictif)

Projet à faire valider par un professionnel du droit. Version du 31/12/2026.
Hypothèse : éditeur et clients en France, clients particuliers. Application locale, non mise en ligne.

## Ce que fait le code (lu le 31/12/2026, non rejoué)

| Donnée | But, base proposée | Durée et effacement | Qui la lit, où |
|---|---|---|---|
| Nom, téléphone (obligatoires) | gérer le rendez-vous, joindre le client ; art. 6.1.b | purge à partir du 31e jour après le rendez-vous (application arrêtée : au redémarrage), ou `supprimer` | commande `lister` ; base SQLite locale |
| Prestation, date, heure, référence, clé d'envoi | tenir le créneau, éviter un doublon ; art. 6.1.b | même ligne, même effacement | même base ; référence affichée au client |
| Adresse IP | limiter le débit ; intérêt légitime (art. 6.1.f) | mémoire seulement, jusqu'à l'arrêt du serveur | jamais écrite par l'application |
| Journal | heure, méthode, route, code de réponse | dépend de qui conserve la sortie d'erreur | ni nom, ni téléphone, ni IP |

- Ni cookie, ni stockage dans le navigateur, ni traceur, ni ressource d'un autre site, ni envoi de message.
- La purge tourne au démarrage, à chaque changement de jour tant que le serveur tourne, à la réception d'une réservation, avant `lister` et par `purger`. Application arrêtée, rien ne s'efface avant son redémarrage ou l'une de ces commandes. Les copies et sauvegardes ne sont pas purgées. (Mis à jour par le developpeur après correction, D1.)
- Base non chiffrée, créée lisible par son seul propriétaire. Aucune route web ne rend une réservation.
- Pas de commande de rectification (supprimer puis ressaisir), ni de recherche par nom ou téléphone.

## Texte d'information proposé

À n'afficher qu'une fois les crochets remplis. La purge est automatique tant que le serveur tourne ; la page actuelle dit la limite (application arrêtée).

Version courte, à côté du bouton :

> [Nom de l'atelier] utilise votre nom et votre téléphone pour gérer ce rendez-vous et vous joindre à son sujet. Les deux sont nécessaires pour réserver en ligne. Ils sont effacés environ 30 jours après le rendez-vous. Pour annuler, les corriger ou les faire supprimer : [contact]. [Lien : Vos données]

Page « Vos données », liée depuis la page de réservation :

> **Responsable** : [identité ou raison sociale], [adresse], [contact données personnelles].
> **Ce que nous enregistrons** : votre nom, votre téléphone, la prestation, la date et l'heure choisies, une référence de réservation et un identifiant technique qui évite d'enregistrer deux fois le même envoi.
> **Pourquoi** : préparer et tenir votre rendez-vous, à votre demande (article 6.1.b du RGPD). Sans nom ni téléphone, la réservation en ligne n'est pas possible.
> **Protection du service** : votre adresse IP sert à limiter le nombre de demandes (intérêt légitime, article 6.1.f). [Journaux de l'hébergeur : contenu et durée]
> **Qui y a accès** : [personnes de l'atelier habilitées] et notre hébergeur [nom]. [Transferts hors de l'Union européenne : aucun, ou pays et garanties]
> **Durée** : la réservation est effacée à partir du 31e jour après le rendez-vous. [Sauvegardes : durée]
> **Vos droits** : accès, rectification, effacement, limitation, portabilité, et opposition pour ce qui repose sur l'intérêt légitime. Écrivez à [contact] ; réponse sous un mois.
> **Réclamation** : vous pouvez saisir la CNIL (www.cnil.fr/fr/plaintes).

## Ce qui manque avant une mise en ligne réelle

Obligatoire :

- Identité, adresse, contact du responsable ; contact pour annuler ou supprimer (à fournir par l'exploitant).
- Mentions légales : identité, forme et capital ou « EI », adresse, e-mail, téléphone, numéro d'immatriculation, TVA s'il y en a une, directeur de la publication, hébergeur (nom, adresse, téléphone).
- Information ci-dessus complète et accessible depuis la page (art. 13).
- Ligne au registre des traitements (art. 30) : « Réservations d'atelier », avec le tableau ci-dessus et les mesures de sécurité.
- Sécurité adaptée (art. 32) : HTTPS, accès à la base et au serveur réservé, sauvegardes protégées et à durée fixée.
- Contrat de sous-traitance avec l'hébergeur (art. 28).
- Durée tenue même application arrêtée : serveur maintenu en marche et surveillé, ou purge planifiée en dehors de lui.

Recommandé : procédure écrite pour les demandes de droits (vérifier l'identité sans collecter davantage) et pour une fuite de données (notification à la CNIL sous 72 heures s'il y a un risque) ; limiter les fausses réservations au nom d'un tiers.

À trancher par un professionnel, du plus au moins risqué :

1. La réservation avec paiement à l'atelier forme-t-elle un contrat à distance (informations avant contrat, rétractation ou exception, fonction de rétractation en ligne) ?
2. Quelles obligations de vente aux particuliers s'ajoutent : médiateur de la consommation, affichage des prix de réparation, CGV ?
3. La base 6.1.b et les 30 jours conviennent-ils, y compris en cas de litige ou pour les obligations comptables (la facture est un traitement distinct) ?
4. L'accessibilité du commerce en ligne s'applique-t-elle, selon la taille de l'entreprise ?

## Sources officielles

Aucune page n'a été ouverte le 31/12/2026 (connexion refusée par le proxy). « Extrait » : seul un résumé de recherche web a été lu ce jour-là. Tout reste à vérifier sur la page.

| Sujet | Lien | État |
|---|---|---|
| Information des personnes (art. 13) | https://www.cnil.fr/fr/reglement-europeen-protection-donnees/chapitre3 | non ouvert, extrait |
| Bases légales (art. 6), sécurité (art. 32) | https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32016R0679 | non ouvert, extrait |
| Principes, sous-traitance, registre (art. 5, 28, 30), fuites (art. 33) | même règlement | non ouvert |
| Durées de conservation | https://www.cnil.fr/sites/cnil/files/atoms/files/referentiel_traitements-donnees-caractere-personnel_gestion-activites-commerciales.pdf | non ouvert, extrait |
| Mentions d'un site professionnel | https://entreprendre.service-public.gouv.fr/vosdroits/F37351 | non ouvert, extrait |
| Éditeur et hébergeur (loi 2004-575, art. 1-1) | https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000049568614 | non ouvert, extrait |
| Registre, petites entreprises | https://entreprendre.service-public.gouv.fr/vosdroits/F24270 | non ouvert |
| Vente aux particuliers | https://entreprendre.service-public.gouv.fr/vosdroits/F23455 | non ouvert |
| Traceurs (aucun aujourd'hui) | https://entreprendre.service-public.gouv.fr/vosdroits/F31228 | non ouvert |
| Réclamation | https://www.cnil.fr/fr/plaintes | non ouvert |
