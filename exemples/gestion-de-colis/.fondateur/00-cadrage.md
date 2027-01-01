# Cadrage (tiré de PLAN.md, 2027-01-01)

Première version : un seul appareil, sans compte ni serveur. Les emplacements et le seuil de 14 jours sont des hypothèses, non confirmées par la personne.

## Règles et exemples (futurs tests)
1. Arrivée : nom et emplacement obligatoires, transporteur facultatif. "Julie Martin" en B3 sans transporteur est enregistré ; sans emplacement, refusé.
2. Recherche par une partie du nom, sans tenir compte des majuscules ni des accents. "emile" trouve Émile Roux ; "martin" donne 2 résultats (Julie B3, Paul D1).
3. Remise : seul le colis touché sort de l'attente. 120 en attente, Julie Martin remise : 119, Paul Martin reste.
4. Retard : plus de 14 jours. 14 jours : non signalé ; 15 jours : signalé.
5. Exemples : le retrait ne touche pas la saisie réelle. 120 exemples + 3 colis saisis, retrait : 3 restent.
6. Les données restent après fermeture et réouverture. 3 colis saisis : 3 retrouvés.
7. Recherche sans résultat ("Zoé") : le dire et proposer de noter une arrivée à ce nom.

## Critère d'acceptation
Exemples chargés : 10 colis retrouvés et remis en 2 minutes.

## Ouvert
- Le style C (numéro écrit sur le carton) remplace l'emplacement : si choisi, revoir la règle 1 et PLAN.md.
- Durée de conservation des colis remis et des noms : à décider avant usage réel partagé.
- Sources (PitneyTrack Inbound, Parcel Tracker, Supabase) : extraits de recherche seulement, pages non ouvertes (connexion refusée par le proxy).

## Demande (mot pour mot)
« Je voudrais faire une application pour la gestion de colis. » Réponses : « Des colis qu'on garde » ; « Mon entreprise » ; « Retrouver le bon colis » ; « Plus de 50 colis par jour », « On est plusieurs à s'en servir » ; « Les designs » ; style : « A, Quel nom ? ».
Style retenu : maquettes/a.html. Livrable : app/index.html (ouvrable par double-clic, sans réseau).

## Critères
C1 : une arrivée avec nom et emplacement s'enregistre, sans transporteur ; sans nom ou sans emplacement elle est refusée avec un message visible ; on enchaîne la suivante sans changer d'écran
C2 : la recherche par une partie du nom ignore majuscules et accents ("emile" trouve Émile Roux, "martin" en trouve 2) et montre l'emplacement
C3 : « Remis » ne retire que le colis touché de l'attente (120 exemples : 119 ensuite) et s'annule
C4 : un colis de plus de 14 jours est signalé ; à 14 jours il ne l'est pas
C5 : les exemples se chargent puis se retirent sans toucher aux colis saisis
C6 : les colis saisis sont toujours là après fermeture et réouverture ; une saisie n'est jamais perdue sans qu'on soit prévenu
C7 : une recherche sans résultat le dit et propose de noter une arrivée à ce nom
C8 : aucun défilement horizontal à 320, 390 et 1280 px ; le champ de recherche se voit sans défiler
C9 : avec les exemples, dix colis se retrouvent et se remettent en moins de 2 minutes
