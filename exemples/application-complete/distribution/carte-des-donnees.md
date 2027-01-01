# Carte des données et exigences : Les Paniers de Lysande

Préparé le 01/01/2027, à faire valider par un professionnel du droit. Rien n'est déclaré ni déposé.
Juridiction (hypothèse, activité fictive) : éditrice en France, clients particuliers en France.

## 1. Carte (lue dans le code, rien essayé en marche par le juriste)

| Donnée | Où elle entre | Pourquoi | Base légale (proposée) | Obligatoire ? | Durée | Qui la reçoit | Où elle est stockée | Comment elle s'efface |
|---|---|---|---|---|---|---|---|---|
| Prénom | formulaire, `POST /api/commandes` | remise du panier | contrat, RGPD 6.1.b | oui | annulation : aussitôt ; sinon vendredi + 30 j | maraîchère ; hébergeur [à compléter] | SQLite `commandes.prenom` | `server/app.js` (annuler, annulerEnGestion), `server/base.js` (effacerAnciennes : démarrage, chaque heure, lecture de la liste) |
| Téléphone | idem | prévenir ; limite de 5 paniers par numéro et par vendredi | 6.1.b ; intérêt légitime 6.1.f pour la limite | oui | idem | idem | `commandes.telephone` | idem |
| Commande (paniers, lieu, vendredi, total, statut, date d'envoi) | formulaire et serveur | préparer, encaisser, plafonner à 40 | 6.1.b | oui | **aucune suppression prévue** | idem | `commandes` | ne s'efface pas |
| Clé d'envoi (UUID), empreinte du jeton | application, serveur | pas de doublon, revoir et annuler | 6.1.b | automatique | **aucune suppression prévue** | hébergeur | `commandes.cle`, `jeton_hash` | ne s'efface pas |
| Jeton de commande | réponse du serveur | revoir et annuler | nécessaire au service demandé (pas d'accord à recueillir, à valider) | automatique | jusqu'à annulation, ou ouverture de « Ma commande » après J+30 | l'appareil seul | `localStorage` (web), SecureStore (mobile) | `app/src/ecrans/MaCommande.tsx` ; effacement du navigateur ; iPhone : peut survivre à la désinstallation (à vérifier sur appareil) |
| Adresse IP (IPv6 : préfixe /64) | `POST /api/commandes`, connexion de gestion | limiter le débit (10 min ; 15 min pour les échecs de connexion) | 6.1.f | automatique | en mémoire, fenêtre + 1 min au plus (11 min ; 16 min pour la connexion) | hébergeur | mémoire vive, `server/securite.js` | purge chaque minute (`server/app.js`), redémarrage |
| Journal du serveur (date, méthode, route, statut, durée) | chaque demande | diagnostic | 6.1.f | automatique | [à compléter : durée chez l'hébergeur] | hébergeur | sortie standard | selon l'hébergeur |
| Journaux propres à l'hébergeur | chaque demande | [à compléter] | [à compléter] | automatique | [à compléter] | hébergeur | [à compléter : pays] | [à compléter] |
| Mot de passe et session de gestion (maraîchère) | page `/gestion` | accès à la liste | 6.1.f | oui pour elle | session 8 h | elle | variable d'environnement ; mémoire ; `sessionStorage` | déconnexion, expiration |

Non trouvé dans le code : mesure d'audience, publicité, SDK de suivi, service d'IA, police ou script chargé d'un autre site. Autorisation Android conservée : `INTERNET` (note du lot 4, à relire dans l'APK).

## 2. Google Play, « Sécurité des données » (réponses proposées)

| Question | Réponse proposée |
|---|---|
| Collecte de données | Oui |
| Partage avec des tiers | Non (hébergeur = prestataire ; à confirmer une fois choisi) |
| Chiffrement en transit | Oui **seulement si** le serveur est en HTTPS ; à cocher après essai |
| Création de compte | Aucune ; pas d'URL de suppression de compte à fournir |
| Moyen de demander la suppression des données | Oui, par le contact de la politique (la maraîchère efface depuis la gestion) |
| Infos personnelles > Nom | Collecté, non partagé, obligatoire, non éphémère, « Fonctionnement de l'application » |
| Infos personnelles > Numéro de téléphone | Idem, plus « Prévention des fraudes, sécurité et conformité » (limite par numéro) |
| Infos financières > Historique des achats | Collecté, non partagé, obligatoire, « Fonctionnement de l'application » (commandes enregistrées) |
| Position, contacts, photos, activité, diagnostics, identifiants d'appareil | Non |
| URL de la politique | [à compléter : adresse publique]/confidentialite.html |

Adresse IP : non déclarée comme type de donnée dans cette proposition (sécurité seulement, pas de localisation ni d'identification d'appareil). À confirmer. Aide Google non ouverte (connexion refusée) : libellés et cases **à vérifier** dans la console, https://support.google.com/googleplay/android-developer/answer/10787469

## 3. App Store, « Confidentialité de l'app »

Définitions lues le 01/01/2027 : https://developer.apple.com/app-store/app-privacy-details/

| Question | Réponse proposée |
|---|---|
| Collectez-vous des données ? | Oui |
| Coordonnées > Nom | « Fonctionnement de l'app » ; liée à l'identité : oui ; suivi : non |
| Coordonnées > Numéro de téléphone | idem |
| Achats > Historique des achats | idem |
| Identifiants, position, diagnostics, données d'utilisation | Non |
| Suivi (ATT) | Non |
| URL de la politique | [à compléter : adresse publique]/confidentialite.html |
| URL d'assistance | [à compléter : adresse publique]/assistance.html |

Adresse IP : Apple n'exige pas de déclarer une IP non conservée ; ici elle reste en mémoire au-delà de la demande (16 min au plus). La garder hors déclaration est la proposition, à valider.

Règles Apple lues le 01/01/2027 (https://developer.apple.com/app-store/review/guidelines/, début de page) : 5.1.1(i) politique liée dans la fiche et dans l'app, avec durées, suppression et tiers ; 1.5 contact réel dans l'app et à l'URL d'assistance ; 3.1.3(e) biens physiques : pas d'achat intégré. Les « à compléter » bloquent l'envoi.

## 4. Exigences applicables

Seules les pages Apple ci-dessus ont été ouvertes. `service-public`, `legifrance`, `cnil.fr` et l'aide Google ont été refusées par le proxy : tout ce qui suit est **à vérifier**. `*` = extrait de recherche du 01/01/2027 ; `R` = relevé Fondateur du 28/12/2026, fiche non rouverte.

| Niveau | Exigence | État | Source |
|---|---|---|---|
| Obligatoire | Mentions légales et hébergeur (R, *) | brouillon, à compléter | https://entreprendre.service-public.gouv.fr/vosdroits/F37351 |
| Obligatoire | Information RGPD, art. 13 (*) | brouillon | https://www.cnil.fr/fr/informer-les-personnes |
| Obligatoire | Registre des traitements (R) | à ouvrir par l'éditrice, la section 1 sert de base | https://entreprendre.service-public.gouv.fr/vosdroits/F24270 |
| Obligatoire | Contrat avec l'hébergeur (sous-traitant, RGPD art. 28) | à faire | https://www.cnil.fr/fr/reglement-europeen-protection-donnees/chapitre4 |
| Obligatoire | Informations avant commande (L221-5) et conditions de vente (R) | brouillon dans les mentions | https://entreprendre.service-public.gouv.fr/vosdroits/F23455 |
| Obligatoire si contrat à distance | Bouton « commande avec obligation de paiement » ou formule sans ambiguïté, L221-14 (*) | libellés corrigés (E1, lu dans le code) | https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032226842 |
| Obligatoire si contrat à distance | Confirmation sur support durable, L221-13 (*) | **manque**, E5 | https://www.legifrance.gouv.fr/codes/id/LEGISCTA000032227360 |
| Obligatoire | Médiateur de la consommation choisi et affiché, L612-1 (R, *) | à choisir | https://entreprendre.service-public.gouv.fr/vosdroits/F33338 |
| Information | Pas de rétractation pour les biens vite périssables, L221-28 4° (*) ; donc pas de fonction de rétractation en ligne | écrit dans les mentions | https://www.legifrance.gouv.fr/codes/texte_lc/LEGITEXT000006069565/ |
| Sans objet à ce jour | Bandeau de cookies : seul un code nécessaire au service (R) | rien à faire | https://entreprendre.service-public.gouv.fr/vosdroits/F31228 |
| À trancher | Accessibilité : exemption des très petites entreprises (R) | à confirmer | https://accessibilite.numerique.gouv.fr |
| Recommandé | Lien « Mentions légales » dans l'application | présent (E6, lu dans le code) | sans source, choix de prudence |

## 5. Écarts où le code doit changer

Rejeu du 01/01/2027 par lecture du code seulement (rien exécuté). Corrigés : E1, E2, E6 (D9), E3 (D6), E4 (D5 : annuler et effacer depuis la gestion), E7 (D11 : effacer après le retrait sans changer le statut).

| N° | Responsable | Lieu | Reste à faire |
|---|---|---|---|
| E5 | developpeur application (après avis) | écran de confirmation | récapitulatif à garder (fichier ou impression) avec les conditions ; le seul écran ne suffit sans doute pas |

## 6. À compléter, par l'éditrice

Nom, statut (EI, statut agricole ou société), adresse, courriel, téléphone, immatriculation, TVA, directeur de la publication ; hébergeur (nom, adresse, téléphone, pays, journaux, sauvegardes) ; adresses de la ferme et du café (aussi sur `site/index.html`) ; médiateur ; contenu des paniers ; moyens de paiement ; panier non retiré ; adresse publique du site.

## 7. Questions au professionnel, de la plus risquée à la moins risquée

1. Une commande en ligne payée au retrait, annulable jusqu'au mercredi, est-elle un contrat à distance (L221-14, L221-13) ou une simple réservation ?
2. Quelles informations sur les denrées (origine, quantité, allergènes) avant la commande d'un panier à contenu variable ?
3. La dispense de rétractation et la garantie légale : formulation à retenir ; faut-il des CGV sur une page séparée ?
4. Combien de temps garder les commandes sans nom ni téléphone (comptabilité), et les supprimer ensuite ? Avec la clé et le jeton, sont-elles encore des données personnelles ?
5. Adresse IP et déclarations des magasins ; exemption d'accessibilité.
