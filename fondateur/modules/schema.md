# schema : un balisage qui dit la même chose que la page

**Ouvre ce module quand** l'utilisateur dit « je veux mon prix ou mes horaires dans Google », « ajoute des données structurées », « la Search Console signale un champ manquant », ou quand un site va être mis en ligne.
**Entrées** : les pages (fichiers ou adresse), les faits de l'entreprise, le message d'erreur s'il y en a un, le moyen de modifier le site. **Livrable** : le tableau « page, type, champ, valeur, origine », le bloc JSON-LD (le format que Google conseille) prêt à coller, le rapport de contrôle. Rien n'est mis en ligne.
**Équipe** : `redacteur` choisit les types et confirme les faits, `developpeur` écrit le balisage, `verificateur` contrôle.

Le balisage structuré est un bloc de données, invisible pour le visiteur, qui dit aux moteurs ce que la page décrit. Il rend un affichage enrichi (prix, horaires, étoiles dans les résultats) possible, jamais certain.

## 1. Constater l'existant

Cherche `application/ld+json`, puis `itemscope` (microdonnées, un format plus ancien), dans les fichiers. Une extension ou un script peut ajouter le bloc après coup : ne rien trouver dans un fichier ou une page téléchargée ne prouve rien. Ouvre la page dans un navigateur, enregistre le HTML affiché (`page.content()` avec Playwright, ou `document.documentElement.outerHTML` dans la console) et contrôle celui-là. Une extension produit déjà un bloc : corrige ses réglages, n'en ajoute pas un second qui la contredit.

## 2. Choisir le type

Relevé en décembre 2026, à vérifier dans la documentation « Données structurées » de developers.google.com. Ces rôles n'ont pas de web : le PDG (la session principale) ouvre la page pour eux.

| Page | Type | Exigé par Google | Utile |
|---|---|---|---|
| Commerce, artisan qui reçoit | `LocalBusiness` ou plus précis (`Bakery`, `Plumber`) | `name`, `address` | `telephone`, horaires, `image` |
| Entreprise sans accueil du public | `Organization` | rien | `name`, `url`, `logo`, `sameAs` |
| Produit vendu sur la page | `Product` | `name`, `image`, `offers` avec `price` et `priceCurrency` | `availability`, `aggregateRating` |
| Produit présenté sans vente | `Product` | `name`, et `offers`, `review` ou `aggregateRating` | `image` |
| Article | `Article` | rien | `headline`, `author`, `datePublished`, `image` |
| Événement dans un lieu | `Event` | `name`, `startDate`, `location` et son adresse | `endDate`, `offers` |
| Fil d'Ariane | `BreadcrumbList` | deux `ListItem` au moins : `position`, `name`, `item` (sauf le dernier) | |
| Logiciel | `SoftwareApplication` | `name`, `offers` avec `price` (0 si gratuit), et `review` ou `aggregateRating` | |
| Accueil du site | `WebSite` | `name`, `url` | |

**Affichages retirés par Google** : questions-réponses (`FAQPage`, mai 2026), tutoriels (`HowTo`, 2023), champ de recherche du site (2024). Ce balisage reste valable s'il décrit la page ; n'en promets aucun effet. `Service` existe dans schema.org, sans affichage enrichi.

## 3. Rester fidèle à la page

- Tout ce que dit le bloc se lit sur la même page : nom, prix, horaires, téléphone. Un écart trompeur peut faire perdre tous les affichages enrichis.
- **Avis et notes** : seulement de vrais avis, visibles sur la page. Google n'affiche pas d'étoiles pour les avis qu'une entreprise publie sur elle-même.
- **Domicile** : l'adresse n'est pas publiée, dans le bloc non plus. Prends `Organization`.
- Une chose réelle, un seul bloc, le même identifiant `@id` sur toutes les pages.
- Valeur inconnue : retire le champ et note-la à part. Ni champ vide, ni « à compléter » dans le bloc.

## 4. Écrire

Exemple fictif, dans `<script type="application/ld+json">`, en tête ou en fin de page, dans le HTML envoyé par le serveur :

```json
{"@context": "https://schema.org", "@graph": [
  {"@type": "LocalBusiness", "@id": "https://atelier-brume.example/#entreprise",
   "name": "Atelier Brume", "url": "https://atelier-brume.example/", "telephone": "+33 2 00 00 00 00",
   "address": {"@type": "PostalAddress", "streetAddress": "12 rue des Tilleuls", "postalCode": "44000", "addressLocality": "Nantes", "addressCountry": "FR"},
   "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Tuesday", "Friday"], "opens": "09:00", "closes": "18:30"}]},
  {"@type": "WebSite", "name": "Atelier Brume", "url": "https://atelier-brume.example/", "publisher": {"@id": "https://atelier-brume.example/#entreprise"}}]}
```

Prix en chiffres avec un point (`49.90`, jamais `49,90 €`), devise `EUR`, dates `2027-03-12` ou `2027-03-12T18:00+01:00`, jours en anglais, adresses complètes en `https://`, stock `https://schema.org/InStock`. Un texte saisi par quelqu'un passe par la fonction JSON du langage, puis `<` devient `\u003c` : sinon un `</script>` dans ce texte casserait la page.

## 5. Contrôler sans service en ligne

Enregistre ce script hors du site, puis `python3 jsonld.py page.html` :

```python
import html, json, re, sys
REQUIS = {"LocalBusiness": "name address", "Product": "name image offers", "Offer": "price priceCurrency", "WebSite": "name url",
          "Event": "name startDate location", "BreadcrumbList": "itemListElement", "SoftwareApplication": "name offers"}
page = open(sys.argv[1], encoding="utf-8", errors="replace").read()
blocs = re.findall(r"(?is)<script[^>]*ld\+json[^>]*>(.*?)</script>", page)
texte = html.unescape(re.sub(r"(?is)<(script|style|title)\b.*?</\1>|<[^>]*>", " ", page))
nombres = {float(n.replace(",", ".")) for n in re.findall(r"\d+(?:[.,]\d+)?", re.sub(r"(?<=\d)\s(?=\d{3})", "", texte))}
serre = lambda v: re.sub(r"[\W_]", "", str(v)).lower()
def objets(x):
    if isinstance(x, dict): yield x; x = list(x.values())
    for y in x if isinstance(x, list) else []: yield from objets(y)
print(len(blocs), "bloc(s) JSON-LD")
for i, b in enumerate(blocs, 1):
    try: tout = list(objets(json.loads(b)))
    except ValueError as e: print(i, "JSON INVALIDE :", e); continue
    for o in tout:
        for t in [o["@type"]] if isinstance(o.get("@type"), str) else o.get("@type", []):
            print(i, t, *["SANS " + c for c in REQUIS.get(t, "").split() if o.get(c) in (None, "", [])])
        for c in ("name", "headline", "price", "telephone", "streetAddress"):
            v = str(o.get(c, ""))
            if c == "price" and v: vu = re.fullmatch(r"\d+(\.\d+)?", v) and float(v) in nombres
            else: vu = serre(v)[-9 if c == "telephone" else 0:] in serre(texte)
            if not vu: print(i, c, "NON VISIBLE ou mal écrit :", v)
```

`SANS` : champ exigé absent. `NON VISIBLE` : à juger, un nom porté par un logo sort aussi. Un sous-type (`Bakery`) s'ajoute à `REQUIS` avec les champs de `LocalBusiness` ; pour un produit présenté sans vente, réduis `Product` à `name`. Le script ne lit ni les horaires ni les microdonnées : compare-les à l'œil.

## 6. Puis avec les outils officiels, si l'accès existe

1. `validator.schema.org` : le vocabulaire, pour tous les types.
2. « Test des résultats enrichis » de Google : seulement ce que Google affiche. Coller le code l'envoie au service : contenu public uniquement, avec l'accord de l'utilisateur.
3. Search Console, dans le compte du propriétaire, quelques jours après la mise en ligne.

Pas d'accès : écris « non vérifié chez Google ».

## Contrôle

- Sur une page de chaque modèle, le script n'affiche ni `JSON INVALIDE` ni `SANS`, et chaque `NON VISIBLE` est expliqué.
- Sur une copie où l'on change un prix, le script le signale : le contrôle fonctionne.
- Chaque valeur du bloc a son origine dans le tableau.
- L'entreprise a le même nom et le même `@id` sur toutes les pages.
- Le bloc est présent dans la page affichée, pas seulement dans les fichiers.
- Le rapport sépare contrôle local, outils officiels et Search Console, chacun daté ou « non vérifié ».

*Adapté de `schema` (Corey Haines, MIT), voir `THIRD_PARTY_NOTICES.md`.*
