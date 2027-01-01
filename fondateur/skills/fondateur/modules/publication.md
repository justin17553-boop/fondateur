# publication : préparer la mise en ligne et attendre le feu vert

**Ouvre ce module quand** on dit « on peut publier ? », « mets-le en ligne », « prépare la sortie », ou qu'un livrable va devenir visible par d'autres.
**Entrées** : la version exacte contrôlée, la destination, les accès disponibles, le rapport de vérification. **Livrable** : le dossier de publication, avec la liste de contrôle remplie, la marche à suivre, le retour arrière et la demande d'accord. **Rien n'est publié.**
**Équipe** : `deployeur` prépare, `gardien` et `juriste` contrôlent leur part, l'utilisateur décide. Il publie lui-même, ou te confie ce geste par un accord explicite.

`references/distribution.md` donne les exigences propres au web, à Google Play et à l'App Store.

## 1. Trois états, trois mots

| État | Ce qu'il faut avoir constaté |
|---|---|
| **Testé** | cette version, avec cette empreinte, a tourné ici et ses contrôles sont passés |
| **Prêt à soumettre** | testé, **plus** : version signée ou définitive, fiches et déclarations remplies, accès présents, aucun point bloquant |
| **Publié** | l'adresse publique, ouverte de l'extérieur, montre cette version |

N'emploie jamais le mot du dessous pour l'état du dessus. Un manque (compte, signature, appareil) laisse l'état à « testé » et se dit.

## 2. Remplir la liste

| Zone | À constater avant de demander l'accord |
|---|---|
| Version | empreinte ou numéro, égal à celui du rapport de vérification `conforme`. Le dossier de publication change l'empreinte : crée-le **avant** ce dernier contrôle |
| Construction | commande rejouée depuis un dossier propre, sans avertissement inexpliqué |
| Contenu | aucun texte d'exemple, lien mort, donnée fictive ni fichier de travail (`.fondateur/`, `maquettes/`, `PLAN.md`, `.env`, `contexte-produit.md`, sources de test) |
| Secrets | aucun dans les fichiers livrés, y compris le code envoyé au navigateur |
| Autorisations | pour une application : celles lues **dans le fichier construit** sont toutes expliquées dans la fiche, ou retirées ; les bibliothèques en ajoutent |
| Réglages | chaque variable attendue est nommée, avec son rôle ; aucune valeur réelle recopiée |
| Données | sauvegarde faite et **relue**, migration essayée sur une copie |
| Obligations | mentions, confidentialité, consentement, déclarations : `references/juridique.md` |
| Surveillance | comment saura-t-on, dans l'heure, que ça ne va pas ? qui regarde ? |

## 3. Prévoir le retour avant l'aller

Écris la commande ou le geste qui remet la version précédente, le temps que ça prend, et ce qui ne se rattrape pas (message envoyé, donnée effacée, version de magasin déjà installée). Fixe des seuils **avant** : par exemple retour arrière si les erreurs doublent, si le parcours principal échoue, si une donnée se perd. Pas de retour possible : dis-le en tête de la demande.

## 4. Avancer par paliers si on peut

Copie de préproduction, puis petit groupe, puis tout le monde. À chaque palier : quoi regarder, combien de temps, qui décide de continuer.

## 5. Demander l'accord

```
Publication proposée : <quoi>, version <empreinte>, vers <destination>
État : prêt à soumettre / testé seulement, il manque : …
Effet visible : …            Coût : …
Retour arrière : <geste>, <durée>, sauf …
Réserves : …
Ce que tu fais, dans l'ordre : 1. … 2. …
```

Puis arrête-toi. Un « ok » sur le design ou les tests n'est pas un accord de publication. L'accord vaut pour **cette** version et **cette** destination. Une fois publié : ouvre l'adresse publique, rejoue le parcours principal, note l'heure et la version vue.

## Contrôle

- L'empreinte du dossier est celle du dernier rapport `conforme`.
- Chaque ligne de la liste a un constat ou un « manque » nommé.
- Le retour arrière a été essayé sur une copie, ou marqué « non essayé ».
- Le dossier ne contient ni secret ni fichier de travail.
- Aucune commande de publication, de déploiement ou d'envoi n'a été lancée.

*Méthode écrite pour Fondateur : aucun original public de ce nom n'a été trouvé. Liste de contrôle et paliers adaptés en partie de `shipping-and-launch` (Addy Osmani, MIT), voir `THIRD_PARTY_NOTICES.md`.*
