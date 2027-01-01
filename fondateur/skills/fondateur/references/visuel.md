# Création visuelle

Précise l'usage avant le style : support, taille finale, distance de lecture, fond clair ou sombre, formats attendus.

| Besoin | Méthode intégrée | Peut aider, si la personne le demande ou l'accepte |
|---|---|---|
| Logo, icône, illustration simple | SVG écrit à la main | logo-design, canvas-design |
| Affiche, bannière, carte | HTML/CSS ou SVG aux dimensions exactes, export par navigateur | canvas-design |
| Schéma, flux, architecture | Mermaid en texte, ou SVG | moteur Mermaid |
| Graphique | `donnees.md`, puis SVG ou bibliothèque présente | skill de visualisation |
| Vidéo, animation à créer | storyboard, puis animation CSS/SVG courte | Remotion, licence du moteur à vérifier |
| Vidéo ou son existants à couper, recadrer, sous-titrer | commande `ffmpeg` si elle répond, toujours vers un nouveau fichier | ffmpeg-skill |

La méthode intégrée suffit. Un outil ou un skill de la dernière colonne sert quand la personne le demande ou l'accepte. Fondateur ne produit ni image, ni vidéo, ni son avec un modèle d'IA : il dessine en code (SVG, HTML, CSS).

En équipe, le designer écrit le brief et le développeur produit le fichier et son rendu, car lui seul dispose des commandes.

Méthode :

1. Une intention en une phrase, tirée du sujet. Deux pistes réellement différentes si le choix est ouvert.
2. Une forme principale, une palette courte, une hiérarchie lisible.
3. Produis, **regarde le rendu**, corrige. Un SVG valide peut être laid ou coupé.

Vérifie : rendu à la taille d'usage, contrastes, textes sans faute, marges, texte alternatif si le visuel va sur le web.

**Logo.** Regarde-le à 16 px et en grand, en une seule couleur, en blanc sur fond sombre, puis en miroir : un déséquilibre saute aux yeux. Zoome sur chaque jonction : ni fente ni encoche. L'idée se dit en une phrase, chaque lettre dessinée se lit du premier coup. Tourne-le et éloigne-le pour repérer une lecture involontaire. Il ne doit rappeler aucune marque connue.

Droits : pas de marque, de personnage ni de style d'artiste vivant à imiter de près. Note l'origine et la licence de chaque police, photo et son. N'annonce pas qu'un nom ou un logo est disponible juridiquement : cela demande une recherche d'antériorité.

## Modules

Ouvre ceux dont le cas correspond à la demande, un à trois en général. En équipe, donne leur chemin au rôle qui les applique.

| Fichier de `modules/` | Quand |
|---|---|
| `apple-visual-craft.md` | rendu épuré, finition |
| `conseil.md` | deux pistes à départager |

*Contrôles de logo adaptés en partie de logo-design-skill de kaankiziltug (MIT), voir `THIRD_PARTY_NOTICES.md`.*
