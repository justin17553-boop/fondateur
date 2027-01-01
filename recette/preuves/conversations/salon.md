# salon

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu as un salon de coiffure, Atelier Mirabelle, à Nantes, 12 rue des Exemples, ouvert du mardi au samedi de 9 h à 19 h, trois coiffeuses. Tu veux que les gens t'appellent pour prendre rendez-vous, ton téléphone est le 02 00 00 00 00. Coupe femme 38 €, coupe homme 24 €, couleur à partir de 55 €. Tu n'as pas de photos. Tu aimes les couleurs chaudes. Tu veux voir vite un résultat.

**0 s, la personne écrit**

> Fais-moi un site pour mon salon de coiffure

**6 s, Fondateur écrit**

Quelques questions, et l'équipe s'y met. Réponds « vas-y » et je choisis tout.

**11 s, Fondateur demande**

- C'est quel genre de salon ?
  - Mixte : Femmes, hommes et enfants : des prestations et des prix rangés par public.
  - Plutôt femmes : Coupe, couleur, soins : les photos de réalisations passent devant.
  - Barbier / hommes : Coupe et barbe : un site court, prix et horaires tout de suite.
  - Coiffure à domicile : La zone où tu te déplaces remplace l'adresse et le plan.
- Que doit faire d'abord la personne qui visite ton site ?
  - T'appeler pour un rendez-vous : Un gros bouton d'appel, toujours à portée de doigt.
  - Réserver en ligne : Dis-moi en réponse libre si tu utilises déjà un service (Planity, Treatwell…).
  - Passer au salon sans rendez-vous : Horaires, adresse et itinéraire en premier.
  - Découvrir ton travail : Les photos d'abord, le contact ensuite.
- Qu'as-tu déjà sous la main ? Le nom, l'adresse et les autres détails peuvent s'écrire en réponse libre.
  - La liste des prix : Sinon je laisse des prix « à compléter ».
  - Des photos : Du salon ou de coiffures. Sinon je prévois leur place.
  - Un logo : Sinon j'écris le nom du salon avec soin.
  - Rien pour l'instant : Je construis avec des repères à remplir plus tard.
- Par quoi on commence ?
  - Les styles (conseillé) : Trois allures à comparer, tu en choisis une avant que je construise.
  - Le site directement : Une version simple qui marche, les styles ensuite.
  - Juste le plan : Une page qui dit ce que le site contiendra.

**15 s, la personne choisit**

- C'est quel genre de salon ? → **Mixte**
- Que doit faire d'abord la personne qui visite ton site ? → **T'appeler pour un rendez-vous**
- Qu'as-tu déjà sous la main ? Le nom, l'adresse et les autres détails peuvent s'écrire en réponse libre. → **La liste des prix**
- Par quoi on commence ? → **Le site directement**

**19 s, Fondateur écrit**

Compris : un salon mixte, un site qui donne envie d'appeler, et je le construis directement, avec tes prix à ajouter.

*58 s : premier fichier du produit, `style.css`*

*1 min 34 s : il lance `verificateur`, Vérifier le site du salon*

**1 min 36 s, Fondateur écrit**

Le site est écrit : tu peux déjà ouvrir `index.html` dans `le projet` ; un contrôle indépendant tourne encore, et tu peux m'envoyer dès maintenant tes prix, le nom, le téléphone, l'adresse et les horaires.

**3 min 40 s, Fondateur écrit**

J'ai corrigé deux petits défauts trouvés au contrôle (bouton d'appel sur un téléphone tenu en largeur, affichage très agrandi) ; le contrôleur les rejoue.

**5 min 48 s, Fondateur écrit**

Ton site est prêt en première version : ouvre `index.html`, dans `le projet`. C'est une seule page, avec les prestations (femmes, hommes, enfants), les horaires, le contact et un bouton « Appeler le salon ».

**Pour changer toi-même les textes et les couleurs**, ouvre cette adresse entière ; elle ne marche que sur l'ordinateur où tourne cette session :
http://127.0.0.1:42794/?cle=clé-retirée

Si elle ne s'ouvre pas chez toi, dis-le-moi et je te prépare une autre version de cette fenêtre.

**Envoie-moi, en un seul message :**
- ta liste de prix, avec les noms exacts de tes prestations et l'âge limite pour le tarif enfant ;
- le nom du salon ;
- le téléphone (tant qu'il manque, le bouton mène au contact et n'appelle pas) ;
- l'adresse et les horaires ;
- pour les mentions légales : raison sociale et forme de l'entreprise, adresse, SIRET, courriel, responsable de la publication et hébergeur.

**Ce que j'ai choisi à ta place**
- Les couleurs bleu pétrole et corail, et le dessin de mèches et de ciseaux.
- Les noms des prestations, qui sont des exemples.
- Les textes, dont « On prend le temps d'en parler avant de sortir les ciseaux ». Cette phrase parle en ton nom : garde-la seulement si elle est vraie.

**Contrôle**
Un contrôleur indépendant a validé la page dans Chrome, aux tailles téléphone, tablette et ordinateur, et au clavier. Il a trouvé deux défauts mineurs :
- le bouton d'appel disparaissait sur un téléphone tenu en largeur : c'est corrigé ;
- dans une fenêtre extrêmement étroite, la page peut encore glisser un peu de côté : je l'ai laissé.

Rien n'a été essayé sur un vrai téléphone, sur Safari ou Firefox, ni avec un lecteur d'écran.

**La page n'est pas encore en ligne.** Les mentions légales seront à compléter et à faire vérifier avant. Si l'allure ne te plaît pas, je peux te dessiner trois autres styles.

**5 min 56 s, la personne écrit**

> Atelier Mirabelle, 12 rue des Exemples à Nantes. Tél : 02 00 00 00 00. Ouvert du mardi au samedi, 9 h à 19 h. Coupe femme 38 €, coupe homme 24 €, couleur à partir de 55 €. Et mets des couleurs chaudes à la place du bleu.

**6 min 04 s, Fondateur écrit**

Je mets tes informations et je passe les couleurs en bordeaux et orange.

**6 min 34 s, Fondateur écrit**

C'est fait : `index.html` porte les informations d'Atelier Mirabelle, et le bordeaux et l'orange remplacent le bleu. Recharge la page pour le voir.

- **Coordonnées :** 12 rue des Exemples à Nantes, et le 02 00 00 00 00, que les boutons « Appeler le salon » composent.
- **Horaires :** du mardi au samedi, de 9 h à 19 h ; lundi et dimanche affichés « Fermé ».
- **Tarifs :** coupe femme 38 €, couleur à partir de 55 €, coupe homme 24 €.

**À vérifier avant la mise en ligne**
- **Numéro et adresse :** « 02 00 00 00 00 » et « rue des Exemples » ressemblent à des valeurs d'essai. Si c'est le cas, envoie-moi les vraies.
- **Prestations retirées :** je n'avais pas de prix pour le brushing, les mèches, le shampooing-coupe, la barbe et la coupe enfant. J'ai aussi enlevé « enfants » du texte d'accueil. Si tu les proposes, donne-moi leurs prix et je les remets.
- **Mentions légales :** il manque la raison sociale et la forme de l'entreprise, le SIRET, le courriel, le responsable de la publication et l'hébergeur.

J'ai contrôlé moi-même cette mise à jour, aux largeurs téléphone, tablette et ordinateur, sans défaut détecté. Le contrôleur indépendant avait vu la version précédente. L'appel n'a pas été essayé sur un vrai téléphone.
