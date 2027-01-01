# programmatic-seo : une série de pages, chacune utile

**Ouvre ce module quand** l'utilisateur dit « une page par ville », « une page par métier », « des centaines de pages à partir de mon tableau », « un comparatif par produit », ou quand une série déjà en ligne stagne.
**Entrées** : l'idée de série, le fichier de données, le site, l'action attendue du visiteur. **Livrable** : une page unique si les faits manquent ; sinon les données contrôlées, le modèle, 5 à 10 pages d'essai en local et leur rapport. Rien n'est publié.
**Équipe** : `redacteur` décide et écrit le modèle, `developpeur` génère les pages, `verificateur` les éprouve.

**La demande dit « une page par ville » et tu n'as que la liste des villes ?** C'est le cas courant. Douze pages où seul le nom change sont presque identiques : Google peut les ignorer, ou pénaliser le site. Livre aujourd'hui **une seule page** complète, « zone d'intervention », qui nomme toutes les villes, et la courte liste des faits qui vaudraient une page à une ville. Pas de générateur ni de tableau vide : ils s'écrivent quand ces faits existent.

**Ta réponse commence par ce risque, en une phrase, quoi que tu livres.** Il tient à ses douze pages : elles restent masquées aux moteurs (`noindex`) tant que ces faits manquent, et tu le dis.

Une série vaut par ce que chaque page contient et que ses voisines n'ont pas. Google traite comme un abus les pages presque identiques faites pour le classement, quel que soit l'outil qui les écrit (« pages satellites » et « contenu produit à grande échelle », à vérifier dans ses règles contre le spam).

## 1. Décider s'il faut une série

Cinq questions. Au premier « non », c'est la page unique décrite plus haut, et tu t'arrêtes là.

1. Des gens cherchent-ils vraiment cela ? Preuve : questions de clients, suggestions du moteur, requêtes de la Search Console (l'outil de Google pour le propriétaire du site). `redacteur` n'a pas de web : `analyste` les relève ou l'utilisateur les fournit. N'invente aucun volume.
2. A-t-on des faits différents pour chaque page ?
3. A-t-on le droit de les publier (source, licence, données personnelles) ?
4. Quelqu'un qui arrive directement sur cette page y trouve-t-il sa réponse ?
5. Quelqu'un la tiendra-t-il à jour, à un rythme fixé ?

> Exemple fictif. Un plombier de Nantes sert douze communes au même prix et dans les mêmes délais : une page « zone d'intervention » suffit. Une page par commune se justifie s'il y a une adresse, un délai, un tarif ou un chantier raconté propres à la commune.

| Famille | Ce qui doit changer d'une page à l'autre |
|---|---|
| Lieux | tournée ou adresse, délai, prix, réalisations, contact |
| Modèles, exemples | un fichier différent, utilisable tout de suite |
| Comparatifs | critères datés et sourcés, pour qui chacun convient |
| Publics, métiers | contrainte du métier et réponse propre |
| Compatibilités entre outils | étapes, limites, ce qui a été essayé |
| Glossaire | définition, exemple chiffré, erreur courante |
| Annuaire, fiches | données vérifiées et datées |
| Conversions, calculs | résultat exact, formule, date du taux |
| Sélections | méthode de choix, essais réels |
| Traductions | relecture et adaptation au pays |

**Force des données**, de la meilleure à la plus faible : celles que l'entreprise produit, celles que l'usage de son produit révèle, celles de ses utilisateurs, celles sous licence, les données publiques. Ces dernières ne suffisent pas seules : ajoute un calcul, un tri ou un essai.

## 2. Préparer les données

Une ligne par page : `adresse;titre;variable;fait_1;fait_2;fait_3;source;verifie_le;publier`.

- Un fait obligatoire manque ou date trop : `publier = non`. Ne bouche jamais le trou avec une phrase passe-partout.
- Deux lignes répondent à la même recherche (« réparation vélo », « réparateur de vélo ») : une seule page.

## 3. Écrire le modèle

1. Titre avec la variable **et** la différence : « Réparation de vélos à Rezé, le jeudi place du marché ».
2. Réponse en deux ou trois phrases, tirée des données.
3. Blocs de données : tableau, prix, liste, carte. Un bloc sans donnée disparaît, il ne s'affiche pas vide.
4. Limites et date de vérification.
5. Trois à cinq pages voisines, le lien vers la page qui liste toute la série, puis l'action.

Adresses simples dans le site : `/zones/reze/`, pas un sous-domaine. HTML complet envoyé par le serveur. Titre, description, titre principal (`h1`) et adresse canonique (la version à retenir) propres à la page. Plan du site à part pour la série, 50 000 adresses ou 50 Mo au plus par fichier. Balisage : `modules/schema.md`. Textes : `modules/copywriting.md`.

## 4. Éprouver avant d'en faire cent

Génère 5 à 10 pages choisies pour casser le modèle : la plus riche, la plus pauvre, le nom le plus long, un nom accentué, une donnée facultative absente, une valeur nulle, une très grande. Puis, avec ce script enregistré hors du site, `python3 ressemblance.py pages/*.html` :

```python
import html, itertools, re, sys
def suites(f, n=3):
    t = open(f, encoding="utf-8").read(); m = re.search(r"(?is)<main\b.*?</main>", t)
    t = html.unescape(re.sub(r"(?is)<(script|style)\b.*?</\1>|<[^>]*>", " ", m[0] if m else t))
    mots = re.findall(r"\w+", t.lower())
    if len(mots) < 100: print("PEU DE TEXTE", len(mots), "mots", f)
    return {tuple(mots[i:i + n]) for i in range(len(mots) - n + 1)}
pages = {f: suites(f) for f in sys.argv[1:]}
paires = sorted(((len(pages[a] & pages[b]) / max(1, min(len(pages[a]), len(pages[b]))), a, b)
                 for a, b in itertools.combinations(pages, 2)), reverse=True)
print(len(paires), "paires comparées, les dix plus proches :")
for taux, a, b in paires[:10]: print(f"{taux:.0%}", "TROP PROCHE" if taux > .5 else "ok", a, b)
```

**Seuils d'arrêt**. Ce sont des valeurs de départ de Fondateur, pas des règles de Google : ajuste-les avec l'utilisateur et écris-les.

| Mesure | Continue | Arrête, enrichis ou regroupe |
|---|---|---|
| Faits propres à la page, sourcés | 3 ou plus | moins de 3 |
| Texte commun entre deux pages | 50 % au plus | `TROP PROCHE` |
| Variable masquée, trois pages mélangées | le contrôleur les distingue | pages interchangeables |
| « Cette page répond-elle ? », cinq pages lues | cinq oui | un seul non : reprends le modèle |

## 5. Avancer par paliers

Chaque mise en ligne demande un accord.

1. Premier lot : les 20 à 50 meilleures pages, ou toute la série si elle est plus petite.
2. Attends quatre à huit semaines (repère de départ, Google ne garantit aucun délai), puis relève les pages indexées et les visites dans la Search Console, et les contacts reçus.
3. **Moins de la moitié des pages indexées** : arrête d'en ajouter. Enrichis, regroupe, ou passe les plus faibles en `noindex` (visibles, mais hors du moteur).
4. Tout va bien : le lot suivant, au plus deux fois plus grand.

**Série déjà en ligne** : les mêmes essais sur dix pages tirées au hasard, puis un tri : garder, enrichir, regrouper avec redirection, `noindex`. Retirer une page est une suppression : liste, sauvegarde et accord d'abord.

## Contrôle

- Chaque page d'essai montre au moins trois faits propres, reliés à une ligne de données avec source et date.
- `ressemblance.py` n'affiche aucun `TROP PROCHE`, et chaque `PEU DE TEXTE` est justifié.
- Il y a autant de titres, de descriptions et d'adresses différents que de pages.
- Une valeur obligatoire effacée dans une copie des données : la page n'est plus générée.
- Depuis l'accueil, chaque page s'atteint en trois clics au plus et figure dans le plan du site.
- Aucune page en ligne sans accord noté pour son lot.

*Adapté de `programmatic-seo` (Corey Haines, MIT), voir `THIRD_PARTY_NOTICES.md`.*
