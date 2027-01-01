# expliquer-le-code : comprendre ce qui a été écrit, et apprendre en le faisant

**Ouvre ce module quand** la personne veut comprendre du code ou progresser : « explique-moi ce que tu as fait », « c'est quoi cette fonction ? », « je débute », « apprends-moi », « pourquoi c'est écrit comme ça ? », ou quand elle devra entretenir seule ce que tu livres.
**Entrées** : le code désigné, ce que la personne sait déjà, ce qu'elle veut en faire. **Livrable** : une explication courte, exacte et à son niveau, avec un essai à faire elle-même ; ou une séance où c'est elle qui écrit.
**Équipe** : `redacteur` explique, `relecteur` ouvre chaque ligne citée. Ils n'ont pas de commandes : `developpeur` exécute les exemples et répond sur un point technique incertain.

## 1. Quoi, et pour qui

- **Le code désigné** ; sinon les dernières modifications ; sinon demande lequel. Cinq fichiers au plus : au-delà, c'est `modules/carte-du-projet.md`.
- **Le niveau se lit dans la demande**, ne le demande que s'il change tout.

| Niveau | Indices | Conduite |
|---|---|---|
| débute | « je n'y connais rien », mots du quotidien | ce que ça permet, une image, peu de code, chaque mot technique défini à sa première apparition |
| se débrouille | nomme les choses, demande « pourquoi » | le chemin des données, les choix, les pièges |
| confirmé | parle de types, de coût, de concurrence | les décisions, les limites, ce qui casserait, sans définition |

## 2. L'explication

1. **Une phrase** : ce que ce code permet, du point de vue de quelqu'un qui s'en sert.
2. **Le trajet** d'un exemple réel : « Léa réserve 2 places → … → elle voit “réservé” ». Des valeurs, pas des noms de variables.
3. **Pièce par pièce**, trois à six : ce qu'elle fait, **pourquoi elle est là**, quand on s'en sert, ce qu'on aurait pu choisir d'autre et pourquoi pas. Montre cinq lignes, pas cinquante, avec `fichier:ligne`.
4. **Ce qui surprend** : l'endroit où l'on se trompe, la valeur étrange, le cas oublié.
5. **À toi** : une modification minuscule et sans risque, ce qu'elle doit voir, comment revenir en arrière. « Ligne 12, remplace 5 par 6 : le sixième client passe. »

**Vrai avant simple.** Exécute l'exemple avant de donner son résultat. Une image aide puis trompe : dis où elle s'arrête. Le code fait autre chose que son nom ou que son commentaire : c'est ce que tu expliques en premier. Tu ne sais pas pourquoi un choix a été fait : `git log -S`, sinon écris « raison non trouvée ».

Range l'explication où elle servira : dans la réponse par défaut, dans `docs/` si la personne le demande. N'ajoute pas de commentaires partout dans le code : un commentaire dit pourquoi, jamais ce que la ligne suivante dit déjà.

## 3. « Je veux apprendre »

Ici, livrer la solution, c'est échouer. La personne tape, tu regardes.

- **Un pas à la fois** : un but qui se voit à l'écran, dix minutes au plus.
- **Elle décide d'abord** : « tu mettrais quoi si le stock est vide ? » Laisse-la répondre, même mal, puis montre le résultat.
- **Aide par degrés**, seulement si elle bloque : une question → l'endroit à regarder → la forme de la solution → la ligne. Demande avant de passer au dernier.
- **Son erreur est la leçon** : fais-lui lire le message, dire ce qu'il annonce, puis ce qu'elle essaierait.
- Retour en deux phrases : ce qui marche, la seule chose à changer.
- **À la fin**, trois questions sur ce qui vient d'être fait, dont une « et si… ? ». Ce qu'elle ne sait pas dire est le début de la prochaine séance.

Elle change d'avis et veut juste que ça marche : fais-le, et dis-le sans reproche.

## Contrôle

- Chaque `fichier:ligne` cité existe et dit ce que l'explication affirme ; chaque résultat annoncé a été obtenu en exécutant.
- Aucun mot technique non défini au niveau « débute » ; aucune définition inutile au niveau « confirmé ».
- La modification « À toi » a été essayée, retour en arrière compris, sur une copie.
- Le `relecteur` répond aux trois questions de fin avec l'explication seule, sans ouvrir le code.
- Longueur : moins d'une page pour une fonction, deux pour une partie d'application.

*Adapté de `antivibe` (mohi-devhub, MIT) et de `vibe-wise` (nykooi1, MIT), voir `THIRD_PARTY_NOTICES.md`.*
