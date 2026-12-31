# À valider, à compléter, à vérifier

Fondateur prépare, un professionnel du droit valide ce qui engage. Version du 31 décembre 2026. Document interne, à ne pas publier.

Hypothèses : vendeuse et clients en France ; clients particuliers ; entreprise individuelle agricole ; elle produit elle-même les légumes vendus. L'activité est déclarée **fictive** : ne pas publier ces textes ni ouvrir les commandes comme pour une entreprise réelle tant que les champs ne désignent pas une personne réelle.

## 1. Carte des données (confrontée à la lecture de server/ et app/src/ le 31/12/2026)

| Donnée | Entrée | But | Base légale | Obligatoire | Durée | Reçue par | Stockée | Effacement |
|---|---|---|---|---|---|---|---|---|
| Prénom | formulaire, ou saisie pour un appel | préparer, remettre | contrat | oui | samedi 0 h après le retrait ; immédiat si annulation | maraîchère, hébergeur | base du serveur | R9, R11 |
| Téléphone | idem | prévenir ; limite de 4 | contrat ; intérêt légitime | oui | idem | idem | idem | R9, R11 |
| Commande (vendredi, quantités, lieu, état, annulée par qui) | formulaire | vente, plafond de 40 | contrat | oui | aucune purge dans le code | maraîchère, hébergeur | base | rien (point 5) |
| Référence, empreintes de la clé d'envoi et du secret | créés à la commande | annuler, éviter les doublons | contrat | oui | aucune purge | serveur | base | rien (point 5) |
| Référence, secret, détail de la commande, lieu et horaires, date de lecture, identifiant du rappel | à la réponse du serveur | « Ma commande » | contrat | oui | retirés à la première ouverture après le samedi qui suit le retrait | personne | stockage local (web), trousseau (mobile) | effacement des données ; sur iPhone, la désinstallation ne suffit pas |
| Clé d'envoi | à l'envoi | éviter les doublons | contrat | oui | remplacée après chaque commande, sans expiration | appareil, serveur (empreinte) | idem | idem |
| Adresse IP (IPv6 : bloc /64), envois de commande | chaque envoi | 20 par heure | intérêt légitime | technique | 1 h | serveur | mémoire | expiration, redémarrage |
| Adresse IP + vendredi, paniers acceptés | commande acceptée, sauf maraîchère connectée | 12 par adresse et vendredi, annulées comprises | intérêt légitime | technique | 8 jours au plus | serveur | mémoire | expiration, redémarrage |
| Adresse IP, mots de passe faux | /gestion | 5 par quart d'heure | intérêt légitime | technique | 15 min | serveur | mémoire | expiration, redémarrage |
| Journal des refus (heure, statut, code, commande ou gestion) | refus | déceler les abus | intérêt légitime | technique | [à compléter : hébergeur] | hébergeur | sortie du serveur | à fixer |
| Journaux de l'hébergeur | chaque requête | sécurité | intérêt légitime | technique | [à compléter : hébergeur] | hébergeur | hébergeur | à fixer |
| Rappel du vendredi | bouton | rappel | demande de la personne | non | jusqu'au rappel | personne | téléphone | annulation de la commande |
| Session de la maraîchère (cookie `gestion`) | /gestion | accès | intérêt légitime | oui | 12 h au plus | serveur | navigateur ; empreinte en mémoire | déconnexion, expiration |

Les plafonds et durées sont réglables pour partie (`LIMITE_*`) : tout changement se reporte dans la politique et les conditions.

Registre des traitements (RGPD, article 30, à tenir par la maraîchère, **à vérifier**) : traitement « commandes de paniers » ; responsable : la maraîchère ; personnes : clients ; données, buts, destinataires et durées : ce tableau ; sécurité : HTTPS, mot de passe.

## 2. Accord avec le code

**Lu dans le code** : aucun prénom, téléphone, corps de requête ni adresse IP écrits par l'application dans ses journaux ; compteurs en mémoire ; effacement avec `secure_delete`, sans WAL, puis `VACUUM` ; sur l'appareil, ni prénom ni téléphone ; `allowBackup: false` ; aucun appel à un autre domaine dans les sources ; aucune sauvegarde de la base ; bouton « Commander avec obligation de paiement » et mentions avant l'envoi.

**Non vérifié** : appels réseau de l'application construite (APK, AAB) ; application iOS, non compilée ; HTTPS et journaux chez l'hébergeur ou le relais.

**Bibliothèques Google présentes dans l'APK et l'AAB** (relevé du déployeur, `.fondateur/lots/7-deployeur.md` et `distribution/google-play.md`) : `firebase-messaging` 25.0.1, `firebase-installations` 18.0.0, `datatransport` et `installreferrer` 2.2, avec leurs composants dans le manifeste. La bibliothèque de notifications les amène. Le projet n'a pas de fichier de configuration Firebase (`google-services.json`), n'envoie aucune notification par serveur, et l'autorisation de lecture du référent d'installation est bloquée. On s'attend à ce que rien ne parte, mais **personne ne l'a observé**.

À faire avant de répondre aux déclarations (développeur ou déployeur), sur le fichier à soumettre :

1. Sur un téléphone ou un émulateur, relever tout le trafic, y compris celui qui ne passe pas par un proxy HTTP : première ouverture, commande, rappel accepté, fermeture, redémarrage du téléphone, puis réouverture et attente prolongée.
2. Attendu : des connexions de l'application vers le seul serveur des paniers. Noter à part le trafic du système et des services Google du téléphone.
3. Tout autre appel : retirer la bibliothèque, ou déclarer les données parties et les ajouter à la carte et à la politique.
4. Refaire ce relevé à chaque changement de bibliothèque ou ajout d'une configuration Firebase.

**À décider, hors texte**

- Purge des lignes anciennes (développeur) : la politique dit « sans limite de durée » parce que rien ne les efface. Proposition : supprimer les lignes après 25 mois, puis l'écrire.
- Sauvegardes de l'hébergeur : aucune ne doit garder prénoms et téléphones au-delà du samedi qui suit le retrait.
- Demande d'effacement reçue entre le mercredi 20 h et le samedi : la maraîchère la note, annule le samedi, puis détruit sa note.

## 3. Obligations propres

« Extrait » : seul un extrait renvoyé par la recherche a été lu le 31/12/2026, la page n'a pas pu être ouverte (connexion refusée). « Ouvert » : page lue le 31/12/2026. « À vérifier » : aucune source ouverte.

### Obligatoire

| Exigence | Source | Lecture |
|---|---|---|
| Vente commandée à distance : informations avant commande (L221-5), dont l'absence de rétractation | [chapitre L221](https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000006069565/LEGISCTA000032221319/) | à vérifier. Que la commande payée sur place soit un contrat à distance est mon analyse, à confirmer |
| Bouton mentionnant l'obligation de paiement | [L221-14](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032226854) | extrait |
| Exception de rétractation pour les biens périssables | [L221-28](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000044563170) | extrait |
| Confirmation sur support durable, au plus tard à la remise (L221-13). L'écran ne suffit sans doute pas et il n'y a pas d'e-mail : prévoir un papier remis avec le panier (commande, prix, vendeur, conditions) | [section L221-11 à L221-15](https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000006069565/LEGISCTA000032221347/2016-10-01/) | à vérifier |
| Médiateur de la consommation : adhérer avant de l'afficher, vente à la ferme comprise | [F33338](https://entreprendre.service-public.gouv.fr/vosdroits/F33338) | extrait |
| Mentions légales : identité, « EI », contact, immatriculation RNE, hébergeur, directeur de la publication | [F37351](https://entreprendre.service-public.gouv.fr/vosdroits/F37351), [LCEN art. 1-1](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000049568614) | extrait |
| Indiquer le pays d'origine des légumes aux deux retraits (affichette ou étiquette), même quand la vente directe dispense des normes de calibre (art. 5) | [règlement (UE) 2023/2429](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32023R2429) | extrait. Le cas du café est à confirmer |
| Information RGPD, droits, réponse sous un mois, registre | [RGPD](https://eur-lex.europa.eu/eli/reg/2016/679/oj), articles 12, 13, 30 | à vérifier |
| Stockage sur l'appareil strictement nécessaire : pas de consentement | [CNIL, FAQ traceurs](https://www.cnil.fr/fr/cookies-et-autres-traceurs/regles/cookies/FAQ) | extrait |

Paiement sur place (**à vérifier**, aucune source ouverte) : accepter les espèces ; remettre un ticket ou une note si le client le demande. L'application ne doit pas enregistrer les encaissements (pas de case « payé ») sans examen : elle pourrait alors relever des règles des logiciels de caisse ([BOFiP](https://bofip.impots.gouv.fr/bofip/10691-PGP.html), extrait ; rien lu sur les exploitants agricoles).

Autour de l'activité (**à vérifier**) : immatriculation agricole et MSA ; régime et taux de TVA ; règles d'hygiène de la production primaire ([règlement 852/2004](https://eur-lex.europa.eu/eli/reg/2004/852/oj)) ; balance vérifiée si un poids est annoncé ; aucune mention « bio » sans certification ; revente de légumes achetés à d'autres : à signaler, les règles changent.

### Recommandé

- Accord écrit avec le café (horaires, garde des paniers, responsabilité, encaissement : qui reçoit l'argent ?). S'il reçoit une liste de noms, l'ajouter à la carte et à la politique.
- Assurance responsabilité civile couvrant les produits vendus et les deux lieux.
- Aux clients qui commandent par téléphone : dire à l'oral que prénom et numéro sont effacés le samedi, et que les conditions sont sur le site.
- Liste de commandes imprimée ou recopiée : la détruire après le retrait.

### Magasins d'applications

- Lien vers la politique dans la fiche et dans l'application ; elle nomme l'application et l'éditeur, décrit durées et effacement. [Apple 5.1.1(i)](https://developer.apple.com/app-store/review/guidelines/), ouvert ; [Google, User Data](https://support.google.com/googleplay/android-developer/answer/10144311?hl=en), extrait.
- Légumes retirés et payés sur place : **pas d'achat intégré** ([Apple 3.1.3(e)](https://developer.apple.com/app-store/review/guidelines/), ouvert ; règle de Google Play à vérifier).
- Pas de compte client : pas de suppression de compte à fournir, ni de compte de démonstration.
- Assistance avec de vraies coordonnées (Apple 1.5, ouvert). Utilité au-delà d'un site (4.2) et soumission par l'entreprise elle-même si l'application vient d'un générateur (4.2.6) : risque d'examen, ouvert.
- Statut de professionnel : adresse (ou boîte postale pour une personne), téléphone et e-mail **publics** dans l'Union ([Apple](https://developer.apple.com/help/app-store-connect/manage-compliance-information/manage-european-union-digital-services-act-trader-requirements/), extrait). Google : à déclarer aussi (`distribution.md` §5, à vérifier).
- Compte personnel Google récent : test fermé avec 12 testeurs pendant 14 jours avant la production (`distribution.md` §5, à vérifier). Comptes : 25 US$ (Google), 99 US$ par an (Apple), mêmes réserves.
- Notes d'examen : pas de compte ; un essai de l'examinateur occupe des places parmi les 40, l'annuler ensuite.
- Accessibilité légale : les très petites entreprises de services seraient exemptées (**à vérifier**) ; le critère C7 s'applique de toute façon.

## 4. Réponses proposées aux déclarations

À valider par l'éditeur, qui en répond, après contrôle du code et de l'application construite.

**Google Play, sécurité des données** ([aide](https://support.google.com/googleplay/android-developer/answer/10787469?hl=en), extrait)

| Question | Réponse proposée | Pourquoi |
|---|---|---|
| Collecte de données | Oui | prénom, téléphone, commande envoyés au serveur |
| Partage avec des tiers | Non, **sous réserve** du relevé réseau du §2 | l'hébergeur agit pour le compte de l'éditeur (à vérifier dans l'aide) |
| Chiffrement en transit | Oui | seulement si HTTPS |
| Demande d'effacement possible | Oui | annulation, ou appel |
| Infos personnelles : Nom, Numéro de téléphone | collectés, non éphémères, obligatoires ; fonctionnement de l'application ; pour le téléphone aussi prévention des abus | |
| Infos financières : historique des achats | collecté, obligatoire ; fonctionnement | la commande est liée au nom ; choix prudent |
| Identifiants de l'appareil ou autres | **En attente** : « Non » seulement après le relevé réseau du §2 | `firebase-installations` crée en principe un identifiant d'installation, et les bibliothèques Firebase peuvent envoyer des informations sur l'appareil et l'application ([documentation Firebase](https://firebase.google.com/docs/android/play-data-disclosure), extrait) |
| Activité, diagnostics | **En attente**, même condition | `datatransport` sert à transmettre des données techniques à Google ; aucun envoi observé ni exclu |
| Localisation | Non | aucune autorisation de position |
| Adresse IP (notre serveur) | **À trancher** | gardée jusqu'à 8 jours en mémoire : elle ne peut pas être présentée comme un traitement éphémère ; aucun type ne la désigne dans la liste de `distribution.md` §4 ; journaux de l'hébergeur inconnus |
| Publicité, identifiant publicitaire | Non | |
| Public cible | 18 ans et plus | choix proposé |
| Santé, fonctions financières | Aucune | |

La politique de confidentialité dit qu'il n'y a ni traceur ni mesure d'audience : le relevé réseau doit aussi le confirmer avant toute mise en ligne de l'application.

**Apple, confidentialité de l'application** ([définitions](https://developer.apple.com/app-store/app-privacy-details/), ouvert)

Le relevé ci-dessus porte sur Android. Sur iOS, lister les bibliothèques réellement liées après compilation et faire le même relevé réseau avant de répondre.

| Question | Réponse proposée |
|---|---|
| Suivi (tracking) | Non |
| Données liées à la personne | Coordonnées : Nom, Numéro de téléphone ; Achats : Historique des achats |
| Finalité | Fonctionnement de l'application (la prévention des abus en fait partie) |
| Autres types | Aucun proposé, **à trancher** pour l'adresse IP gardée 8 jours (Apple demande de déclarer le type correspondant à l'usage) et selon les journaux de l'hébergeur |
| Fichier de confidentialité, raisons d'API | à lire dans le projet iOS généré |
| Chiffrement | HTTPS du système seulement, exemption probable (à vérifier) |
| Âge | questionnaire : aucun contenu sensible |

## 5. À faire trancher par un professionnel (du plus risqué au moins risqué)

1. La commande en ligne payée au retrait est-elle un contrat à distance avec toutes les obligations L221 ? Quel support durable sans e-mail ?
2. L'encadré des garanties légales (D211-2) vaut-il pour des légumes frais ? Source : [annexe](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000045981314), extrait.
3. Panier non retiré : peut-on le facturer, et comment le prouver une fois les noms effacés le samedi ?
4. Retrait et paiement au café : dépôt, responsabilité, origine, dispense des normes hors de la ferme.
5. Durée des lignes sans identité, des références et des secrets : proposer une borne (par exemple 25 mois). Sont-elles encore des données personnelles tant que l'appareil garde la référence ?
6. Mineurs : faut-il réserver la commande aux majeurs ?
7. Adresse IP gardée 8 jours en mémoire : quel type déclarer aux magasins, et la durée est-elle proportionnée ?

## 6. À compléter

| Champ | Qui le sait |
|---|---|
| Nom, statut, adresse, téléphone, e-mail, SIREN/RNE, TVA, directeur de la publication | maraîchère |
| Adresses de la ferme et du café, contenu des paniers, moyens de paiement, panier non retiré | maraîchère |
| Médiateur (adhésion à faire) | maraîchère |
| Hébergeur : nom, adresse, téléphone, pays, contrat de sous-traitance (RGPD art. 28), journaux | après le choix de l'hébergeur |
| Sauvegardes de l'hébergeur (l'application n'en fait aucune) | hébergeur |
| Encadré des garanties | professionnel |

Non traité : la disponibilité du nom « Les Paniers de Lysande » (marques) n'a pas été vérifiée.
