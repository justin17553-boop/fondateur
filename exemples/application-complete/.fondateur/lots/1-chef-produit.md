---
role: chef-produit
execution: agent
entrees: activite.md, .fondateur/00-cadrage.md
statut: pret
---
## Périmètre
Première version tranchée : parcours client et maraîchère, règles R1 à R12, abus, effacement, apport du mobile, textes clés, site, exclusions. Laisse au designer la forme, au développeur le contrat d'API et la base, au juriste les textes légaux.

## Données
Fourni : `activite.md` (activité fictive), `00-cadrage.md`. Règles de magasin : `references/distribution.md` §4, non rouvertes à la source. Supposé (marqué [choix] dans produit.md) : 4 paniers par commande et par numéro, effacement le samedi 0 h, rappel le vendredi 14 h. Autres valeurs choisies sans source : 20 tentatives par heure, 5 mots de passe faux par quart d'heure, prénom de 40 caractères au plus. Aucun retour client.

## Résultats
Livré : `produit.md`. À respecter en aval :
- Développeur : l'envoi porte la date du vendredi affichée et une clé d'envoi ; une clé connue rend la commande existante avant tout autre contrôle. R4, R6 et R7 tiennent sous concurrence. Secret d'annulation par commande. Annulation par la maraîchère. Limite de tentatives réglable (sinon la rafale de R5 reçoit 429 ; derrière un relais, toutes les demandes ont la même adresse). Effacement au démarrage et au moins à chaque passage de samedi 0 h, réel dans la base.
- Application : rappel local seulement (pas de push), autorisations inutiles bloquées et lues dans le fichier construit.
- Juriste : effacement R11, compteur d'adresses réseau en mémoire, stockage local du secret d'annulation, sauvegardes.

## Preuves
Jours calculés à la main à partir du jeudi 31/12/2026 : 08/01/2027 est un vendredi ; changements d'heure les 28/03 et 31/10/2027.
Non vérifié : ces dates par une commande (rôle sans commandes, les tests du lot 3 le feront) ; l'acceptation par Apple au titre de la règle 4.2, qu'aucun essai local ne prouve.

## Dépendances
Attend : rien. Attendent ce lot : 2, 3, 4. Le numéro de la maraîchère reste `[à compléter]`.

## Corrections
aucune

## Questions
Toutes non bloquantes, la valeur écrite dans produit.md s'applique en attendant.
- Q1 (utilisateur) : 4 paniers au plus par commande et par numéro, cela convient-il ? Réponse : soumise à l'utilisateur
- Q2 (utilisateur) : effacer dès le samedi empêche de rappeler ensuite un client qui n'est pas venu. Faut-il garder plus longtemps ? Réponse : soumise à l'utilisateur
- Q3 (utilisateur) : y a-t-il des vendredis sans paniers (congés, jour férié) ? La première version ne sait pas fermer une semaine, et le vendredi 1er janvier 2027 est férié. Réponse : soumise à l'utilisateur
- Q4 (utilisateur) : quel numéro afficher aux clients pour un empêchement ou un effacement ? Réponse : soumise à l'utilisateur
