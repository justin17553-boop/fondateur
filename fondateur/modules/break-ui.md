# break-ui : casser l'écran avec des données réalistes et pénibles

**Ouvre ce module quand** un écran affiche des données (noms, montants, listes, images, dates) et n'a été vu qu'avec de jolis exemples, ou quand on demande « est-ce que ça tient avec de vraies données ? ».
**Entrées** : l'écran ou le composant, ses champs, leurs limites. **Livrable** : un jeu de données extrêmes à côté du jeu de démonstration, le tableau de ce qui casse, puis les corrections demandées.
**Équipe** : `casseur` éprouve, `developpeur` corrige, `verificateur` rejoue.

Les données de démonstration flattent le dessin : noms courts, comptes ronds, tout rempli. Ici, on fait l'inverse, un champ à la fois. Deux erreurs à éviter : des valeurs absurdes (5 000 lettres « a » ne prouvent rien) et s'arrêter aux textes longs.

## 1. Dresser la carte des valeurs

| Champ | Vient de | Type | Limite réelle | Facultatif ? |
|---|---|---|---|---|
| nom du client | `client.nom` | texte | 255 (`schema.sql:14`) | non |
| montant | `facture.total` | nombre | aucune trouvée | non |

N'oublie pas les compteurs, dates relatives, états, étiquettes venues des données, images et la longueur de la liste elle-même. « Aucune limite trouvée » est déjà un constat. Un formulaire qui accepte 50 caractères et une base qui en accepte 255 aussi.

## 2. Choisir les valeurs

Chaque valeur est **plausible** ou égale à la **limite réelle**. Adresses en `.example` ou `.test`.

| Famille | Valeurs qui cassent |
|---|---|
| Noms | `Aleksandra Wiśniewska-Kowalczyk`, `Jo`, `María José de la Cruz y Fernández`, `Đặng Thị Ngọc Hân`, `王秀英`, `نور الهدى`, `🦊 Renard`, nom absent |
| Chaînes insécables | `bartholomew.fitzgerald@northwind-industries-holdings.example.com`, adresse web longue, `Rapport T3 (révisé) v12 [validé].pdf`, identifiant de 36 caractères |
| Libellés | intitulé de poste de 60 caractères, douze étiquettes, chaîne vide, `<b>gras</b>` et `&amp;` affichés tels quels, texte de 2 000 caractères, traduction 30 % plus longue |
| Nombres | `0`, `1` (« 1 membres »), `1 284`, `12 345 678,90 €`, `-42,50 €`, `0,1 + 0,2`, 142 %, valeur absente, valeur qui change en direct |
| Listes | vide, un seul élément, une page pile et une de plus, mille lignes, deux éléments du même nom |
| Dates | maintenant, il y a trois ans, demain, 1er janvier 1970, 31 décembre à 23 h 30 dans un autre fuseau |
| Images | absente, adresse morte, panorama 4000 × 200, logo transparent sur fond sombre, chargement lent |
| États | chargement, erreur du serveur, données partielles, tous les statuts à la fois, droit refusé, session expirée |

## 3. Faire entrer les données par la porte normale

Remplace le jeu de démonstration là où il est lu (fichier d'exemple, réponse simulée, paramètre `?donnees=pire` réservé au développement). Ne retouche ni le HTML ni le CSS pour provoquer la casse : tu testerais ta retouche. D'abord un piège par essai : une valeur qui fait tomber la page cache toutes les autres. Puis réunis-les sur les premières lignes, celles qu'on voit. Prévois quatre états : démonstration, pire cas, vide, un seul. Cet interrupteur ne part jamais en production.

## 4. Regarder

À la largeur réelle du composant, à 320 px, à la plus grande largeur prévue, avec un zoom à 200 %, en thème sombre et de droite à gauche si le produit les propose.

| Ce qu'on voit | Cause habituelle | Correction |
|---|---|---|
| Avatar écrasé | élément flexible qui rétrécit | `flex-shrink: 0` |
| Texte qui sort de sa boîte | `min-width: auto` | `min-width: 0` sur la colonne de texte |
| Adresse qui dépasse | aucun point de coupure | `overflow-wrap: break-word` sur la page ; `anywhere` seulement sur l'élément qui porte l'adresse |
| Date, montant ou mot coupé en deux dans un tableau | `overflow-wrap: anywhere` ou `word-break: break-all` posé sur toute la page : les colonnes peuvent alors se réduire à une lettre | `break-word` à la place, `white-space: nowrap` sur la date ou le montant seul, jamais sur la ligne entière |
| Bouton de fin poussé hors écran | le milieu prend tout | `min-width: 0` au milieu, `flex-shrink: 0` au bouton |
| Tiret orphelin | champ facultatif vide | enlever la ligne |
| « 1 membres » | pluriel en dur | `Intl.PluralRules` |
| Chiffres qui tremblent | chiffres proportionnels | `tabular-nums` |
| `NaN`, `undefined` | valeur brute affichée | format local, cas absent traité |
| Texte coupé illisible | points de suspension seuls | valeur complète accessible ailleurs |

**Couper ou passer à la ligne ?** Passe à la ligne ce qui identifie (nom, titre). Coupe la fin d'un détail secondaire. Coupe **au milieu** ce qui diffère à la fin (fichiers, adresses). Ne coupe jamais un nombre, un montant ou une date.

## 5. Rendre compte, puis corriger

Tableau trié : **Cassé** (illisible, inatteignable, donnée fausse), **Laid** (lisible, mais mal affiché), **Fragile** (tient aujourd'hui). Dans le suivi (`references/relais.md` §6), Cassé s'écrit `grave`, les deux autres `mineur`. Pour chaque ligne : champ, valeur, ce qui se passe, `fichier:ligne`, correction. Ajoute les choix qui reviennent à l'utilisateur et **ce qui a tenu**. Corrige ce que la demande couvre, sinon attends le choix. Garde le jeu extrême : c'est le test de non-régression.

## Contrôle

- Chaque valeur affichée figure dans la carte, avec une limite ou « aucune trouvée ».
- Le pire cas, le vide et l'élément unique ont chacun une capture à 320 px et à la largeur réelle.
- Chaque casse a une cause et une correction situées dans le code.
- Après correction, le jeu de démonstration s'affiche comme avant et le pire cas ne casse plus.

*Adapté de `break-ui` (Emil Kowalski, MIT), voir `THIRD_PARTY_NOTICES.md`.*
