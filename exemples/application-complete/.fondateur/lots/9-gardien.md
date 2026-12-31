---
role: gardien
execution: agent
entrees: docs/api.md, produit.md, README.md, server/, .fondateur/00-cadrage.md
statut: conforme
candidat: fdb8c2484b8cb7ae
# D6 rejoué sur 978c83c3262b5bdd (textes modifiés, server/ inchangé)
---
## Périmètre
C4 et C5 sur une copie locale (127.0.0.1, ports libres, bases temporaires, données fictives) : accès à la liste, mot de passe et sessions, commande d'autrui, chemins, fichiers servis, en-têtes, tailles, limites de tentatives, par adresse et par téléphone, effacement, journaux. Laisse de côté : hébergement réel et https réel, Android et iOS, paquets (aucun accord pour interroger un registre), charge.
## Données
Fictives, créées par les scripts. Mot de passe aléatoire par essai, non conservé. Playwright et Chrome déjà installés, rien de téléchargé.
## Résultats
C4 et C5 tenus sur fdb8c2484b8cb7ae. Aucun défaut grave. D5 (journal), mineur, corrigé et rejoué avec succès. D6 (texte sur l'adresse IP), mineur, corrigé par le juriste, rejoué avec succès et inscrit au registre (essai-d6.txt).
Le code a changé pendant le contrôle (8a63eb59298b3010, 65c9871dc5e30890, 65f0690189565ab8, ee53dda237012658, 0fd5605c5007db6d avec la correction de D5, puis fdb8c2484b8cb7ae, où le serveur est inchangé) : le tableau a été rejoué avec la correction de D5.

| Protection | Demande permise, résultat | Demande à refuser, résultat |
|---|---|---|
| Liste réservée | session valide : 200 avec noms | sans session, jeton inventé ou altéré, secret client : 401 ; 13 autres chemins : aucun prénom ni téléphone |
| Mot de passe | bon : 200, cookie HttpOnly, SameSite=Strict, Path=/api | faux : 401 ; 6e en un quart d'heure, même juste : 429 ; 9 simultanés : 5 x 401, 4 x 429 |
| Adresse derrière relais | autre adresse : 200, Secure et HSTS | X-Forwarded-For inventé : 429 |
| Session | 11 h 59 min 59 s : 200 | 12 h, après déconnexion, après redémarrage : 401 |
| Autre origine | même origine : 200 | origine étrangère ou null : 403 |
| Commande d'autrui | A lit et annule la sienne : 200 | celle de B, sans secret : 404 ; route gestion avec secret client : 401 |
| Mercredi 20 h | avant : 200 | après : 409 |
| Champs et saisies | prénom de 40 : 201 | etat, id, reference, email, adresse : ignorés, absents de la base ; quantités, lieu, prénom, téléphone faux : 422 |
| Taille et format | 4096 octets : 201 | 4097 : 413 ; text/plain : 415 ; illisible : 400 ; en-têtes de 20 ko : 431 |
| Tentatives (20 par heure) | renvoi d'une clé connue : 201 | 21e : 429 ; 22 envois illisibles : 429 à partir du 21e |
| Paniers (12 par adresse et vendredi) | autre adresse, maraîchère connectée, vendredi suivant : 201 | 13e, à +25 h, cookie inventé ou déconnecté : 429, rien enregistré |
| Téléphone (4 par vendredi) | autre numéro, après annulation : 201 | 5e sous 10 écritures : 409 ou 422 ; 10 simultanées : 4 acceptées |
| Chemins et fichiers | pages et fichiers publics : 200 | 23 chemins hors racine : refusés (ou page d'accueil de /app/) ; fichier caché et lien sortant (sur copie) : 404 |
| En-têtes et CORS | 7 en-têtes sur pages et API ; CORS réglé : routes publiques | CORS par défaut : aucun ; gestion jamais ouverte |
| Erreur interne | sans objet | 500 sans détail ; journal : nom de table seulement |
| Réglages par défaut | démarrage sur 127.0.0.1, base en 600 | sans mot de passe : 503 ; mot de passe court, base dans le projet : refus de démarrer |
| Effacement | vendredi 23 h 59 : présents | samedi 0 h et annulation : absents des octets de la base |
| Affichage | prénom piégé montré comme texte | après déconnexion, rechargement, retour : ni prénom ni numéro |
| Données sur l'appareil et au réseau | référence et secret gardés ; 2 champs de saisie (prénom, téléphone) | ni prénom ni téléphone gardés ; aucune requête hors du serveur local |
| Journaux | démarrage | mot de passe, jeton, secret, prénom, téléphone : absents ; mot de passe faux : une ligne ; blocage 429 : une ligne (sans adresse) ; 403 d'origine et 401 sans session : non journalisés, choix du serveur |

Limites observées, sans défaut enregistré :
- Un numéro étranger écrit avec puis sans zéro après l'indicatif (+32 0470 / +32 470) compte pour deux (le +33 est bien réuni).
- LIMITE_PAR_NUMERO permet de deviner qu'un numéro a déjà commandé (assumé dans produit.md).
- Plafond de 12 : une adresse partagée (opérateur mobile, relais non déclaré : PROXY_DE_CONFIANCE) le partage ; à régler à la mise en ligne.
- Sessions et compteurs en mémoire : un redémarrage les remet à zéro.
## Preuves
.fondateur/preuves/gardien/ : essai-serveur.txt (121 ok), essai-navigateur.txt (21 ok), essai-d5.txt, aucun ECHEC ; scripts en .txt.
Non vérifié : vrai relais https, appareils Android et iOS, hébergeur et ses journaux, sauvegardes, dépendances de app/.
## Dépendances
Attend : rien.
## Corrections
D5 envoyé au serveur, corrigé, rejoué : réussi. D6 corrigé par le juriste, rejoué : réussi.
