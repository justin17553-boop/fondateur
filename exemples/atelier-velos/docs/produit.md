# Le Rayon Têtu : réservation d'un passage à l'atelier (v1)

Atelier, nom, prix et horaires **entièrement fictifs** (inventés, nom non vérifié auprès des registres). Adresse et téléphone : « [à compléter] ».

## Pour qui, quel problème
Hypothèse, sans donnée client : des cyclistes du quotidien qui veulent réserver un passage, depuis leur téléphone, sans appeler ni créer de compte.
Promesse : « Choisissez, réservez, déposez votre vélo. »

## Prestations (prix fictifs, à afficher comme tels)
| id | Nom | Durée indicative | Prix fictif TTC |
|---|---|---|---|
| `crevaison` | Réparation de crevaison | 30 min | 14 € |
| `reglage` | Réglage freins et vitesses | 45 min | 25 € |
| `diagnostic` | Diagnostic avant réparation | 30 min | 15 € |
| `revision` | Révision complète | 90 min | 69 € |

Pièces non comprises (à écrire sur la page). Paiement à l'atelier.

## Règles métier (chacune devient un test)
- R1 Ouvert du mardi au samedi. Créneaux de 90 min : 09:00, 10:30, 14:00, 15:30, 17:00. Heure locale de la machine. Jours fériés non gérés.
- R2 Capacité : 2 réservations par créneau, toutes prestations confondues ; une réservation occupe un seul créneau, même courte. Ex. : 05/01/2027 à 10:30, deux acceptées, la 3e reçoit 409 ; 20 simultanées en donnent exactement 2.
- R3 Horizon : d'aujourd'hui à J+30 inclus. Ex. : le 31/12/2026, le 30/01/2027 est accepté, le 02/02/2027 refusé.
- R4 Délai : le créneau commence au moins 60 min après maintenant. Ex. : à 13:15, 14:00 est refusé, 15:30 accepté.
- R5 Double envoi : la page crée une clé `cle_envoi` (UUID aléatoire), la garde tant que la saisie ne change pas, la remplace après un changement ou un succès. Même clé et même contenu : même référence, une seule ligne, même si le créneau est devenu complet. Même clé, contenu différent : 409.
- R6 Pas de dédoublonnage par téléphone : il permettrait de savoir si un numéro a réservé. Deux clés différentes font deux réservations.
- R7 Référence : `RT-` et 6 caractères aléatoires parmi `23456789ABCDEFGHJKMNPQRSTUVWXYZ`, unique.
- R8 Conservation : effacée 30 jours après la date du rendez-vous. Ex. : rendez-vous du 05/01/2027, présent le 04/02, effacé à partir du 05/02. Purge au démarrage, à chaque changement de jour tant que le serveur tourne, à chaque réservation reçue, avant `lister` et par `purger` (application arrêtée, rien ne s'efface : à dire sur la page et dans le mode d'emploi).

## Champs (et rien d'autre : ni e-mail, ni commentaire, ni case)
| Champ | Règle après retrait des espaces aux bords | Message |
|---|---|---|
| `prestation` | un id du tableau | « Choisissez une prestation. » |
| `date` | `AAAA-MM-JJ`, date réelle, R1, R3 | « Choisissez une date d'ouverture, du mardi au samedi, dans les 30 jours. » |
| `heure` | un créneau de R1, R4 | « Choisissez un créneau encore disponible. » |
| `nom` | 2 à 60 caractères, au moins une lettre, aucun caractère de contrôle | « Indiquez votre nom (2 à 60 caractères). » |
| `telephone` | 20 caractères au plus ; espaces, points, tirets ôtés ; `+33` devient `0` ; puis 10 chiffres, `0` puis 1 à 9 | « Indiquez un numéro français, par exemple 06 39 98 00 00. » |

## Parcours principal (une seule page)
1. Lire l'atelier, les prestations, les prix fictifs.
2. Choisir une prestation, une date, puis un créneau ; les complets sont visibles, marqués « Complet », non sélectionnables.
3. Saisir nom et téléphone. À côté, avant le bouton : « Sont enregistrés : votre nom, votre téléphone, la prestation, la date, l’heure, une référence et un identifiant technique contre les doubles envois. Votre nom et votre téléphone servent uniquement à gérer ce rendez-vous et à vous joindre à son sujet. La réservation est effacée à partir du 31e jour après le rendez-vous ; si l’application de l’atelier est arrêtée à cette date, à son redémarrage. Pour annuler ou la faire supprimer : [à compléter]. »
4. « Réserver ce créneau » ; pendant l'envoi le bouton l'indique et ignore un second clic.
5. Confirmation : référence, prestation, date, heure, « Notez cette référence : aucun message ne vous sera envoyé. »

Erreurs : message près du champ, saisie conservée, focus sur le premier champ fautif. Jour fermé : « L'atelier est fermé ce jour-là. » Aucun créneau libre : « Plus de place ce jour-là, essayez une autre date. » Créneau pris entre-temps : liste rechargée et message 409. Réseau ou 500 : « La réservation n'a pas abouti. Réessayez. » (même clé).

## Contrat d'API (JSON UTF-8, même origine, sans CORS)
| Route | Réponse réussie |
|---|---|
| `GET /api/prestations` | 200 `{"prestations":[{"id","nom","duree_min","prix_eur"}]}` |
| `GET /api/creneaux?date=AAAA-MM-JJ` | 200 `{"date","ouvert":true,"creneaux":[{"heure":"10:30","places":2,"disponible":true}]}` ; jour fermé : `ouvert:false`, liste vide ; heure hors R4 ou complet : `disponible:false` |
| `POST /api/reservations` avec `{"prestation","date","heure","nom","telephone","cle_envoi"}` | 201 (rejeu R5 : 200) `{"reference","prestation","date","heure"}`, jamais le nom ni le téléphone |

Erreur, toujours : `{"erreur":{"code","message","champs":{"nom":"…"}}}` (`champs` vide si sans objet). Aucune trace interne. Aucune route ne lit, modifie ou supprime une réservation.

| HTTP | `code` | Quand | `message` |
|---|---|---|---|
| 400 | `requete_invalide` | JSON cassé ou non-objet | « La demande est illisible. » |
| 404 | `introuvable` | route ou fichier absent | « Page introuvable. » |
| 405 | `methode_refusee` | mauvaise méthode | « Action non autorisée. » |
| 409 | `creneau_complet` | R2 | « Ce créneau vient d'être complété. Choisissez-en un autre. » |
| 409 | `cle_reutilisee` | R5 | « Rechargez la page et recommencez. » |
| 411 / 413 | `taille_invalide` | taille non annoncée / corps de plus de 4 096 octets | « La demande est trop volumineuse ou incomplète. » |
| 415 | `format_refuse` | pas `application/json` | « Format non accepté. » |
| 422 | `saisie_invalide` | champ manquant, mauvais type, inconnu, hors règle, `cle_envoi` non UUID, date de `creneaux` passée ou hors R3 | « Vérifiez les champs signalés. » |
| 429 | `trop_de_demandes` | plus de 60 demandes de réservation en une minute (réglable : `servir --debit`), en-tête `Retry-After: 60` | « Trop de demandes. Patientez une minute, puis réessayez. » |
| 500 | `erreur_interne` | imprévu | « Une erreur est survenue. Réessayez. » |

## Commandes de l'atelier (depuis le dossier du projet)
- `python3 atelier.py servir [--port 8000]` : page et API sur 127.0.0.1.
- `python3 atelier.py lister [--date AAAA-MM-JJ]` : référence, date, heure, prestation, nom, téléphone.
- `python3 atelier.py supprimer RT-XXXXXX` : efface définitivement et libère la place ; référence inconnue : message et code de sortie non nul.
- `python3 atelier.py purger` : applique R8 et dit combien de réservations sont effacées.

Base : `~/.rayon-tetu/reservations.sqlite3`, réglable par la variable `ATELIER_BASE`. Journaux : ni nom, ni téléphone, ni corps de requête.

## Mesure
Aucun traceur. Via `lister` : réservations par semaine et par prestation, sur les seules données encore conservées.

## Hors première version
Compte, annulation ou modification en ligne, e-mail et SMS, paiement, interface d'administration, jours fériés et congés, plusieurs ateliers, mise en ligne. Avant toute mise en ligne : limiter les abus (rien n'empêche ici de remplir tous les créneaux), HTTPS, sauvegarde, purge planifiée.
