# diagnostic-avant-hypothese : trouver où ça diverge avant de chercher pourquoi

**Ouvre ce module quand** quelque chose ne marche plus et que plusieurs pièces se suivent (page, service, base, fichier, automatisation), ou quand on s'apprête à corriger « au feeling ».
**Entrées** : le symptôme, un cas qui échoue, si possible un cas qui marche. **Livrable** : la première divergence mesurée, avec sa preuve, prête pour `modules/diagnosing-bugs.md`.
**Équipe** : `developpeur` mesure, `developpeur` corrige ensuite, `testeur` rejoue.

Une hypothèse posée trop tôt fait regarder au mauvais endroit. Mesure d'abord ; tu devineras après, avec moins de choix.

## 1. Fixer le cas

- Lis l'erreur en entier, avertissements compris. Note l'heure, l'entrée exacte, la version, l'environnement.
- Écris l'attendu et l'obtenu **avec leurs valeurs** : « attendu 4 310,00, obtenu 4 550,00 », pas « le total est faux ».
- Rejoue trois fois. Si le résultat varie, note la fréquence et ce qui change (ordre, données, heure, cache).

## 2. Dessiner la chaîne

Une ligne par étape, du geste de l'utilisateur à l'effet final :

| Étape | Ce qui doit entrer | Ce qui doit sortir | Mesuré : entrée | Mesuré : sortie | Écart ? |
|---|---|---|---|---|---|
| lecture du CSV | 128 lignes | 128 lignes | 128 | 127 | **oui** |
| calcul du total | 128 montants | un total | 127 | 4 550,00 | (suite) |

## 3. Mesurer aux frontières

- Observe ce qui entre et sort **entre** deux pièces : requête et réponse, fichier écrit et fichier relu, paramètre reçu, réglage réellement chargé.
- Coupe en deux : mesure au milieu de la chaîne. Correct, la faute est après ; faux, elle est avant. Cinq mesures suffisent pour trente étapes.
- Compare au cas qui marche, valeur par valeur. Note chaque différence, même « sans importance ».
- Regarde ce qui a changé : version, donnée, réglage, dépendance, droit, date.
- Une trace ajoutée est temporaire, sans secret ni donnée personnelle, et retirée à la fin.

## 4. S'arrêter à la première divergence

La **première** étape où le mesuré s'écarte de l'attendu est le point de départ. Tout ce qui suit n'est qu'une conséquence. Écris :

```
Première divergence : étape <n>, <fichier:ligne ou réglage>
Entrée mesurée : …   Attendu : …   Obtenu : …
Mesure rejouable : <commande>
Étapes avant : correctes, mesurées par <commande>
```

Aucune divergence trouvée : ta chaîne oublie une étape (cache, tâche planifiée, second appelant, fuseau horaire, encodage). Ajoute-la et recommence. N'invente pas une cause pour remplir le trou.

## 5. Passer la main

Donne ce relevé à `modules/diagnosing-bugs.md`, qui formule les hypothèses et les départage. Si la mesure désigne la pièce d'un autre rôle, transmets-lui le relevé et la correction proposée (`references/relais.md`).

## Contrôle

- L'attendu et l'obtenu sont des valeurs, pas des impressions.
- Chaque étape avant la divergence a une mesure, pas une supposition.
- La commande de mesure, relancée par un autre, montre le même écart.
- Aucune correction n'a été faite avant ce relevé.
- Les traces temporaires sont retirées.

*Méthode écrite pour Fondateur : aucun original public de ce nom n'a été trouvé. Démarche adaptée en partie de `systematic-debugging` (Superpowers, Jesse Vincent, MIT), voir `THIRD_PARTY_NOTICES.md`.*
