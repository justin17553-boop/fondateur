# Appareils et matériel

## Quatre niveaux de preuve

Indique toujours le niveau atteint. Ne passe jamais de l'un à l'autre par supposition.

| Niveau | Ce qui a été fait | Ce que cela prouve |
|---|---|---|
| 1. Théorie | documentation lue, bilan calculé | le montage est plausible |
| 2. Compilation | code compilé pour la carte exacte | le code se construit |
| 3. Simulation | logique ou circuit simulé | le comportement prévu, dans les limites du modèle |
| 4. Appareil réel | essai observé sur l'appareil, avec mesures | cela fonctionne sur cet exemplaire |

Tu n'as en général pas d'accès physique. Le niveau 4 appartient à l'utilisateur : prépare un plan d'essai qu'il peut suivre et te rapporter.

## 1. Qualifier

La fiche technique du fabricant fait foi pour les broches. La personne demande ou accepte un skill consacré à sa carte (`mcu-skills`, `esp32-workbench`) : sers-t'en pour sa partie.

- **Appareil** : modèle et révision exacts. « Cet appareil » sans modèle ni photo : demande la référence, c'est l'information bloquante. En attendant, donne ce qui n'en dépend pas : liste des informations à relever, architecture générale, simulateur.
- **Usage** : grandeur mesurée ou action, précision, cadence, durée, environnement.
- **Énergie** : alimentation, tensions, courants, pointe et moyenne, autonomie.
- **Interfaces** : bus, broches, niveaux logiques, adresses, conflits.
- **Outils** : chaîne de compilation, programmateur, instruments disponibles.
- **Accès** : appareil appartenant à l'utilisateur ou autorisé.

**Lecteur de codes, terminal** : ils tapent comme un clavier, sans pilote, s'ils sont réglés ainsi. **Imprimante d'étiquettes** : elle reçoit une page ; avant l'achat, vérifie qu'un pilote existe pour l'appareil qui imprimera. À relever : la langue du clavier émulé, l'Entrée envoyée après le code, les types de codes lus (les DataMatrix demandent un lecteur 2D), la largeur du rouleau. Puis `modules/lire-des-codes.md` §3 et §5.

Prends les limites dans la fiche technique du fabricant, avec révision et page. Une valeur non trouvée reste « à vérifier ».

## 2. Prévenir les dommages

Vérifie avant toute mise sous tension : polarité, tension d'alimentation, compatibilité 3,3 V / 5 V, courant par broche et total, charge inductive protégée, masse commune.

Arrête-toi et oriente vers une personne qualifiée pour : secteur 230/120 V, batteries lithium hors module protégé, dispositif médical, chauffage, pression, véhicule, sécurité des personnes. Signale l'effacement ou le blocage possible avant de flasher, et prévois une sauvegarde.

## 3. Prototyper

1. Sépare la logique des accès au matériel : la logique se teste sur ordinateur.
2. Écris un simulateur de l'appareil : valeurs normales, bruit, capteur absent, valeur hors plage, coupure.
3. Progresse par étapes : alimentation, voyant, un capteur, une liaison, l'ensemble.
4. Compile pour la carte exacte si l'outil est présent (`arduino-cli`, Zephyr…). Sinon écris « non compilé ».

## 4. Livrer

Nomenclature, tableau de câblage broche à broche, code, simulateur et ses résultats, plan d'essai réel (étape, mesure attendue, seuil, conduite en cas d'échec), niveau de preuve atteint pour chaque affirmation.

## Modules

Ouvre ceux dont le cas correspond à la demande, un à trois en général. En équipe, donne leur chemin au rôle qui les applique.

| Fichier de `modules/` | Quand |
|---|---|
| `diagnostic-avant-hypothese.md` | l'appareil ne répond pas, plusieurs pièces se suivent |
| `lire-des-codes.md` | lecteur de codes, terminal, imprimante d'étiquettes |
