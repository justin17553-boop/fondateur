# comme-codex : chercher les frères du défaut qu'on vient de corriger

**Ouvre ce module quand** une correction vient d'être faite, avant de la déclarer finie, ou quand on demande « et ailleurs, on a le même problème ? ».
**Entrées** : la correction, sa cause, le projet entier. **Livrable** : la liste des variantes et des autres appelants essayés, avec le résultat de chacun.
**Équipe** : `casseur` cherche et rejoue, `developpeur` corrige ce qui tombe, `verificateur` clôt.

Une correction répare souvent l'exemple qu'on a vu, pas la cause. Un relecteur exigeant pose toujours les deux mêmes questions : quelle entrée voisine casse encore, et qui d'autre passe par ici ?

## 1. Nommer la cause, pas l'exemple

« Le montant d'un avoir est compté positif » est l'exemple. « Le signe dépend du type de pièce et personne ne l'applique avant la somme » est la cause. Les variantes se tirent de la cause.

## 2. Essayer les variantes proches

| Axe | Variantes |
|---|---|
| Valeur | zéro, négatif, très grand, décimale, vide, absent, espace, autre format |
| Quantité | aucun, un, deux, limite, limite + 1, beaucoup |
| Ordre | inverse, simultané, deux fois de suite, interrompu puis repris |
| Texte | accents, apostrophe, casse, autre alphabet, très long |
| Temps | minuit, fin de mois, 29 février, autre fuseau, changement d'heure |
| Droits | autre utilisateur, sans session, session expirée |
| Chemin | autre écran, import, API directe, tâche planifiée, export |

Prends celles que la cause rend plausibles : six à douze, pas toutes.

## 3. Trouver les autres appelants

- Qui appelle la fonction corrigée ? Attendaient-ils l'ancien comportement ?
- Où le **même motif** a-t-il été recopié ? Cherche la forme fautive, pas le nom.
- Quelle autre porte mène aux mêmes données (import, export, écran d'administration, script) ?

```bash
grep -rn "<fonction corrigée>" --include='*.<ext>' --exclude-dir=node_modules .
grep -rnE "<motif fautif>" --exclude-dir=.git --exclude-dir=node_modules .
```

Hors du code : la même formule dans une autre feuille, la même clause dans un autre contrat, la même affirmation dans une autre page.

## 4. Rejouer et rendre

| Variante ou appelant | Attendu | Obtenu | Preuve | Suite |
|---|---|---|---|---|
| avoir de 0,00 € | ignoré | ignoré | `test_avoirs.py::zero` | rien |
| export CSV | signe négatif | **positif** | `export.py:88` | à corriger : même fonction que le total |

Chaque ligne en échec devient un constat transmis au responsable, avec la correction proposée (`references/relais.md`). Un défaut ancien et hors de la demande se signale, il ne se corrige pas en douce.

Arrête-toi quand une passe complète ne trouve plus rien, ou après deux passes. Annonce ce qui n'a pas été essayé.

## Contrôle

- La cause est écrite en une phrase qui ne cite pas l'exemple.
- Tous les appelants trouvés par la recherche sont dans le tableau.
- Chaque variante a un résultat observé, pas supposé.
- Les variantes utiles sont devenues des tests qui restent.

*Méthode écrite pour Fondateur : aucun original public de ce nom n'a été trouvé. Le nom vient de l'inventaire d'origine ; elle n'appelle aucun service extérieur.*
