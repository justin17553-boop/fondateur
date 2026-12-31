---
role: pdg
execution: direction
entrees: .fondateur/lots/
statut: pret
candidat: 38429566e5dde544
---
## Périmètre
Serveur (server/), application Expo (app/), site (site/), gestion (gestion/), textes (textes/), dossiers de magasin, APK et AAB (distribution/). Rien n'est publié.
## Données
activite.md (activité déclarée fictive). Champs inconnus : [à compléter].
## Critères
C1 : depuis l'application web, une personne commande un panier (petit 14 €, grand 22 €), choisit le lieu de retrait, voit la confirmation et peut annuler
C2 : jamais plus de 40 paniers pour un même vendredi, même avec des commandes simultanées
C3 : jusqu'au mercredi 20 h (Europe/Paris) la commande vise le vendredi de la semaine, ensuite le suivant ; annulation refusée après la même heure ; changements d'heure compris
C4 : seuls le prénom et le téléphone sont demandés et enregistrés comme données de la personne
C5 : seule la maraîchère, avec son mot de passe, voit la liste ; aucun autre chemin ne donne prénoms ou téléphones
C6 : le site présente l'activité, les prix, les retraits, la date limite, sans compte, et mène à l'application
C7 : aucun défilement horizontal à 320 px, parcours au clavier, noms accessibles et contrastes AA sur le site, l'application web et la gestion
C8 : un APK et un AAB sont construits à partir du code, le projet iOS est généré ; distribution/etat.md dit pour chaque canal ce qui est construit, testé, prêt, publié, manquant
C9 : politique de confidentialité et mentions, champs inconnus marqués, accessibles depuis le site et l'application
C10 : les commandes documentées lancent le tout depuis un dossier propre et les tests passent
C11 : la plaque et le nombre de paniers libres écrit correspondent au serveur
## Résultats
Lancer : MOT_DE_PASSE_GESTION=… npm start ; web : npm run construire:web ; voir README.md et distribution/etat.md.
## Preuves
Notes de lot dans .fondateur/lots/, preuves dans .fondateur/preuves/. Non vérifié : Android et iOS à l'exécution, lecteurs d'écran, hébergement réel.
## Dépendances
Adresse du serveur, identifiant, comptes développeur, Mac ou service de construction, validation juridique.
## Corrections
D1 à D24, voir .fondateur/corrections.md ; D7 à D9 (appareils) et D24 (fiche Google Play) tranchés.
