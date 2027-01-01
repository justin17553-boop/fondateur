---
role: verificateur
execution: agent
entrees: pieces/ (16 fichiers), releve-novembre.csv, A-LIRE.md, MODE-EMPLOI.md, comptabilite/, .fondateur/00-cadrage.md (ouvert après le premier passage), 02-realisation.md, corrections.md, lots/, tableau de bord et captures
candidat: e9711023d9355cf1
statut: conforme
---

**Verdict : conforme.** D13 et D14 sont corrigés et rejoués, et je n'ai aucun défaut ouvert. Le candidat précédent était `8a0639d2714b2e02`.

| Critère | Résultat | Preuve (commande et sortie, capture, fichier:ligne) |
|---|---|---|
| C1 : chaque pièce a sa ligne, originaux inchangés | réussi | 16 pièces rouvertes au premier passage : 14 retenues, 1 doublon, 1 hors période. `sha256sum --quiet -c comptabilite/empreintes.txt` rejoué, rien à signaler. |
| C2 : journal équilibré, pièces citées, rien compté deux fois | réussi | `compta.py controle` : 0 défaut. Recalcul séparé identique à celui du premier passage : ventes 1 406,03 (TVA 281,21), achats 1 471,56 (TVA 294,30). La facture 2207 n'est comptée qu'une fois. |
| C3 : relevé rapproché, 512 à 3 180,53 | réussi | 14 lignes : 10 rapprochées, 3 sans pièce, 1 à vérifier. Solde 512 recalculé : 3 180,53. |
| C4 : tableau de bord complet et calculé | réussi | `controle_web.mjs` : 0 défaut à 320, 390, 768, 1440 px et au zoom 200 %. Capture 1440 regardée, 16 points affichés. |
| C5 : export produit depuis le journal | réussi | 18 colonnes, 72 écritures ligne à ligne plus l'en-tête. L'export du mois est identique à l'export complet. |
| C6 : une commande, relance sans effet, mois suivant | réussi | Relance sur copie : aucune différence. `projet.py controle` : 3 sur 3, 22 tests. Le mois de décembre inventé a été joué sur `8a0639d2714b2e02` et non rejoué depuis. |
| C7 : anomalies avec pièce, montant, geste | réussi | `a-valider.md`, 16 points. Les lignes sans montant sont celles où aucun ne s'applique, ou dont le montant figure dans le nom de la pièce (Chorus Pro). |
| C8 : mention brouillon | réussi | En tête de `a-valider.md` et encadré en haut du tableau de bord. |

**Défauts**

| N° | Gravité | Sujet | État |
|---|---|---|---|
| D13 | mineur | Espèces de 60,00 : la conséquence sur les ventes et la TVA manquait | corrigé, rejoué réussi |
| D14 | mineur | TVA du loyer (124,00) : option du bailleur à confirmer, absente de la liste | corrigé, rejoué réussi |

**Réserves (non vérifié)**
- Windows, macOS, ouverture des CSV dans un tableur, import de l'export dans le logiciel du comptable.
- Règles d'accessibilité automatiques (axe-core absent).
- Pages officielles (TVA, déclaration, facture électronique, Chorus Pro) : non ouvertes.
- `--transmis` : rejoué par le casseur, pas par le vérificateur.
