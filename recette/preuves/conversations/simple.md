# simple

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu fais tes courses avec ton téléphone.

**0 s, la personne écrit**

> Fais simple, sans agents : une page pour noter mes courses, avec des cases à cocher.

*26 s : premier fichier du produit, `courses.html`*

**59 s, Fondateur écrit**

Je viens de corriger le texte gris du champ, trop pâle en mode sombre. Je regarde maintenant le rendu.

**1 min 03 s, Fondateur écrit**

Ta liste de courses est prête : ouvre **`courses.html`** dans ton navigateur, avec un double-clic.

- Tu tapes un article, puis Entrée ou « Ajouter ».
- Tu coches ce qui est pris : l'article est barré.
- « × » retire un article, « Retirer les articles cochés » fait le ménage, et « Annuler le retrait » rattrape le dernier retrait.

J'ai contrôlé moi-même, dans un navigateur de test : l'ajout, la case cochée, la liste conservée après fermeture et réouverture, les retraits et l'annulation. La page tient aussi sur un petit écran. Je ne l'ai pas essayée sur un vrai téléphone.

La liste reste enregistrée dans le navigateur de l'appareil où tu l'utilises. Elle ne se synchronise pas entre ordinateur et téléphone, et elle disparaît si tu effaces les données du navigateur. Pour l'avoir dans ta poche au magasin, il faudrait mettre la page en ligne : je peux te préparer ça si tu veux.

**1 min 11 s, la personne écrit**

> Oui, prépare ça, je fais mes courses avec mon téléphone. Mais ne mets rien en ligne pour l'instant.

**1 min 14 s, Fondateur écrit**

Je prépare un dossier prêt à mettre en ligne, qui s'installe sur le téléphone et marche sans réseau. Rien ne sera publié.

**1 min 42 s, Fondateur écrit**

C'est prêt dans le dossier **`en-ligne/`**, et **rien n'est en ligne**. Cette version s'installe sur l'écran d'accueil du téléphone et doit ensuite marcher sans réseau, par exemple au fond d'un magasin.

**Le jour où tu veux la mettre en ligne**, depuis un ordinateur, avec par exemple Netlify :
1. Va sur https://app.netlify.com/drop et glisse le dossier `en-ligne` dans la page.
2. Crée un compte, ou connecte-toi, et rattache le site **tout de suite** : sans compte, il est supprimé au bout d'un moment.
3. Note l'adresse obtenue, en `netlify.app`.

**Ensuite, sur le téléphone**, ouvre cette adresse :
- **iPhone (Safari)** : Partager, puis « Sur l'écran d'accueil ».
- **Android (Chrome)** : menu ⋮, puis « Installer l'application » ou « Ajouter à l'écran d'accueil ».

Ouvre-la ensuite par son icône, et saisis tes articles là. La liste reste sur ton téléphone, et ce que tu as noté sur l'ordinateur n'y sera pas.

**Ce que j'ai vérifié moi-même**, dans un navigateur de test sur cette machine : la page est reconnue comme installable, elle se recharge sans réseau avec la liste conservée, et on peut encore cocher. Je n'ai rien essayé sur un vrai téléphone. Une fois installée, essaie-la une fois en mode avion.

**À savoir :** toute personne qui a l'adresse peut ouvrir la page, mais elle n'y voit pas ta liste. Pour revenir en arrière, il suffit de supprimer le site dans ton compte Netlify.

Sources sur Netlify Drop, vues en résumé de recherche, pages non ouvertes : [guide de démarrage](https://docs.netlify.com/start/quickstarts/netlify-drop-quickstart/), [comparatif Vercel et Netlify](https://vercel.com/kb/guide/vercel-drop-vs-netlify-drop). Le délai avant suppression d'un site sans compte varie selon les sources.
