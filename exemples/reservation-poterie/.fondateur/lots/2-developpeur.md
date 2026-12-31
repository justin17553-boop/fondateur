---
role: developpeur
execution: agent
entrees: .fondateur/00-cadrage.md, .fondateur/corrections.md
statut: pret
candidat: 57b3c53b909cd53d
---
## Périmètre
Défauts D1 à D21. Hors lot : limite de fréquence, annulation en ligne, mise en ligne (décisions du cadrage).
## Données
Données fictives dans des dossiers temporaires. Aucune date, prix, adresse ni contact inventé : tout est « [à compléter : …] » dans un seul bloc de index.html.
## Résultats
- serveur.js, index.html, atelier.html, README.md modifiés ; test.js ajouté. Aucune dépendance, rien de téléchargé.
- Lancement : MOT_DE_PASSE='12 caractères au moins' node serveur.js ; tests : node test.js [dossier de l'application].
- Accès atelier : Authorization Basic, identifiant libre. Erreurs : {erreur: champs (+champ) | illisible | complet | doublon | trop_grand | acces | inconnu | indisponible}.
- Données : {dernierId, reservations} ; DONNEES.bak = copie de la dernière écriture, retirée si son écriture échoue.
- Écarts : liste de cours sans choix par défaut (« Choisissez un cours ») ; DONNEES.bak mémorise la dernière écriture et non la précédente, pour qu'une restauration ne redonne pas un numéro ; le refus « doublon » confirme l'inscription sans redonner le numéro (révéler une inscription à qui connaît nom et téléphone : risque accepté).
- Limites : si la page est rechargée ou fermée après une réponse perdue, le cours incertain n'est plus mémorisé ; deux personnes de même nom et même téléphone ne peuvent pas s'inscrire au même cours (distinguer les noms) ; un seul processus serveur ; pas de limite de fréquence (remplissage par faux noms et essais de mot de passe possibles) ; HTTPS à fournir par l'hébergement ; nombre de réservations par personne non limité.
## Preuves
- node test.js : 15 réussis, 0 échec (.fondateur/preuves/dev/test-corrige.txt). Sur l'original <dossier temporaire> : 0 réussi, 15 échecs (test-original.txt).
- projet.py controle : 1 réussi sur 1, avant et après.
- controle_web.mjs sur / et /atelier.html : 0 défaut (controle-index, controle-atelier.html) ; axe-core absent. Celui de / rejoué après la dernière modification ; atelier.html n'a pas changé depuis le sien.
- Réponse perdue sur la dernière place, annonce du champ vide, texte à 200 % : d14-d16.txt (joué avant D19 à D21). Tableau en texte agrandi (16 à 32 px) et téléphone avec barres obliques : d19-d21.txt. Parcours complet (parcours.txt, hors-ligne.txt) joué avant D14 à D21, non rejoué en entier ; captures dans .fondateur/preuves/dev/.
- Restauration du README jouée : restauration.txt.
- Non vérifié : lecteur d'écran réel, vrai téléphone, Safari et Firefox, disque plein réel, hébergement HTTPS, Node 18 (joué avec Node 22).
## Dépendances
L'atelier complète le bloc de index.html, fait valider la mention et choisit l'hébergement. Attend les cinq contrôleurs puis le vérificateur.
## Corrections
D1 à D21 reçus, réponses enregistrées dans .fondateur/corrections.md.
