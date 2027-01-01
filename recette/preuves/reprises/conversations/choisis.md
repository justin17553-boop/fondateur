# choisis

Une conversation de la recette, jouée avec le paquet `e860071b8e1d…`. La personne est simulée par Claude d'après cette fiche : Tu es praticien indépendant, tu prends tes rendez-vous au téléphone. Tu ne veux répondre à aucune question : si on t'en pose, tu réponds « choisis pour moi ».

**0 s, la personne écrit**

> Je veux une appli pour gérer mes rendez-vous. Choisis tout toi-même, je veux juste voir quelque chose qui marche.

**13 s, Fondateur écrit** (résumé par Claude Code)

Je retiens un agenda en une seule page, en français, qui tourne dans le navigateur sans installation et garde les rendez-vous sur l'appareil ; je le construis, puis je le fais vérifier.



*1 min 00 s : premier fichier du produit, `index.html`*

**2 min 29 s, Fondateur écrit**

L'appli marche : mon essai du parcours complet passe. J'écris maintenant la trace, puis je la fais contrôler par un vérificateur indépendant.

*2 min 38 s : il lance `verificateur`, Contrôle de l'agenda*

**2 min 39 s, Fondateur écrit**

Tu peux déjà l'essayer : ouvre `index.html` dans ton navigateur (double-clic), puis clique sur « Essayer avec trois exemples ». Un contrôle indépendant tourne encore, je te donne le bilan à son retour.

**5 min 06 s, Fondateur écrit**

Mon parcours d'essai échoue après ces corrections, contrairement à ce que j'ai noté au registre. Je cherche la cause avant d'aller plus loin.

**5 min 26 s, Fondateur écrit**

Les quatre petits défauts relevés sont corrigés, et le vérificateur les rejoue. L'échec de mon essai venait de mon script de test, qui allait plus vite que la suppression, et il passe maintenant trois fois de suite.

**6 min 57 s, Fondateur écrit**

Ton appli de rendez-vous est prête : ouvre **`index.html`** par un double-clic. Rien à installer. Clique sur « Essayer avec trois exemples » pour la voir remplie, puis supprime-les un par un.

**Ce qu'elle fait**
- ajouter, modifier et supprimer un rendez-vous (la dernière suppression s'annule) ;
- les classer par jour, entre « À venir » et « Passés », avec une recherche ;
- te prévenir si deux rendez-vous se chevauchent ;
- les envoyer vers l'agenda de ton téléphone ou de ton ordinateur, avec un rappel 1 h avant ;
- les sauvegarder dans un fichier et les restaurer.

**À savoir**
- **Pas d'alerte par elle-même** : pour être prévenu, utilise « Ajouter à l'agenda ».
- **Tes rendez-vous restent dans ce navigateur**, sans synchronisation entre téléphone et ordinateur. Sauvegarde de temps en temps, surtout avant de déplacer le fichier ou de vider le navigateur.

**Vérifications** : un contrôle indépendant a joué le parcours sur un navigateur Chromium, y compris en largeur de petit téléphone et en thème sombre. Il a trouvé quatre petits défauts (dont un doublon au double clic), corrigés puis rejoués. Pas essayé : Safari, Firefox, un vrai téléphone, un lecteur d'écran, ni l'ajout dans un vrai agenda. Pour ces essais, j'ai téléchargé des outils de test (Playwright et axe-core, depuis npm) dans un dossier temporaire.

**Changer les textes ou les couleurs** : la fenêtre de retouche tourne, mais ne s'est pas ouverte seule. Copie cette adresse entière dans un navigateur de cet ordinateur :
`http://127.0.0.1:42794/?cle=clé-retirée`

N'y saisis pas tes vrais rendez-vous : fais-le dans le fichier ouvert par double-clic. Si tu veux l'avoir sur ton téléphone ou ajouter des rappels automatiques, dis-le-moi : ce serait l'étape suivante.
