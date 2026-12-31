# controle : visiter le site comme un client, sur une copie locale

**Ouvre ce module quand** un site ou une application est prêt et qu'il faut le parcourir en entier « comme un vrai client », avant de le montrer ou de le publier.
**Entrées** : le projet, l'objectif d'un client, des données fictives. **Livrable** : un récit de visite minuté, les défauts rencontrés, et la réponse à « a-t-il pu faire ce qu'il voulait ? ».
**Équipe** : `client-mystere` visite, puis rejoue ce qui a été corrigé ; `developpeur` corrige ; `verificateur` contrôle l'ensemble à la fin.

Le client mystère ne lit pas le code et ne connaît pas l'intention. Il arrive, il veut quelque chose, il juge.

## 1. Monter le jumeau

Lance une **copie locale** du site avec des données fictives, sur un port libre. Aucune visite sur le site en ligne, aucun compte réel, aucun paiement réel : les services extérieurs sont remplacés par des faux locaux, et ce remplacement est noté. Vérifie que c'est bien ta copie qui répond.

## 2. Choisir trois visiteurs

| Visiteur | Veut | Particularité |
|---|---|---|
| Le pressé | l'action principale, tout de suite | téléphone, ne lit que les titres |
| Le méfiant | savoir qui est derrière, combien ça coûte, comment annuler | lit les petites lignes |
| Le maladroit | la même chose que le pressé | se trompe à chaque champ, revient en arrière, recharge |

Adapte-les au sujet. Écris leur but **avant** d'ouvrir la page.

## 3. Visiter

Depuis la page d'arrivée, sans adresse tapée à la main ni raccourci. À chaque écran, note en une ligne : ce que je comprends, ce que j'attends en cliquant, ce qui arrive. Va jusqu'au bout **et au-delà** : confirmation, message reçu, retour le lendemain, annulation.

Passe partout : chaque lien du menu et du pied de page, chaque bouton, chaque formulaire (rempli, vide, faux), recherche sans résultat, page introuvable, retour du navigateur, rechargement au milieu, deux onglets.

## 4. Vérifier les promesses

- Ce qui est écrit est-il vrai dans la copie (prix, délais, « envoyé », « enregistré ») ? Regarde l'effet réel : la donnée est-elle dans la base, le fichier est-il créé ?
- Trouve-t-on en deux clics qui vend, comment joindre, combien, comment partir ?
- Reste-t-il un texte de modèle, un lien mort, une page vide, une donnée d'exemple ?

## 5. Raconter

```
Visiteur : le pressé. But : réserver une révision pour samedi.
0:00 accueil → « Réserver » trouvé tout de suite
0:12 calendrier → samedi grisé sans explication  ← DÉFAUT 1
0:40 abandon.  Réussi ? NON
```

Puis le tableau : défaut, écran, ce que j'attendais, ce qui s'est passé, gravité (abandon, hésitation, détail), correction proposée. Dans le suivi (`references/relais.md` §6), un abandon ou une promesse fausse s'écrit `grave`, une hésitation ou un détail `mineur`. Cite aussi ce qui a plu : il ne faut pas le casser.

## Contrôle

- Chaque visiteur a un but écrit avant la visite et un « réussi » ou « non » à la fin.
- Tous les liens et boutons visibles ont été essayés ; la liste des non essayés est donnée.
- Chaque action annoncée comme faite a son effet constaté dans la copie.
- Aucune requête n'est partie vers un service réel.

*Méthode écrite pour Fondateur : aucun original public de ce nom n'a été trouvé.*
