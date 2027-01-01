---
role: developpeur
execution: agent
entrees: 00-cadrage.md (C1 à C9), corrections.md (D1 à D15), PLAN.md, maquettes/a.html, modules mobile-native.md et styles-a-comparer.md §6
statut: pret
candidat: 658d28f0918fce95
---

## Périmètre
- Livré : `app/index.html` (maquette A continuée, un seul fichier, sans dépendance). Lancement : double-clic.
- `maquettes/` et `PLAN.md` non modifiés. Empreinte : 658d28f0918fce95.
- Choix faits sans demande :
  - « Remis aujourd'hui » : trois dernières remises avec « Annuler », puis toutes à la demande.
  - « Corriger » (nom, case ; pas le transporteur) et « Supprimer » confirmé, sur la fiche.
  - « Charger des exemples » seulement sur une liste entièrement vide ; « Retirer » tant qu'il y en a.
  - « Enregistrer une copie » : CSV des colis saisis, sans les exemples. Pas de réimport.
  - Recherche : début de mot puis milieu du nom ; ø, ł, đ, ß et apostrophes ignorés.
  - Numéro de suivi de la maquette retiré.
  - Toucher ignoré 350 ms sur les boutons qui viennent d'apparaître (double toucher).
  - « Retrouver » vide la recherche et place le curseur dans le champ.
  - Écran bas : fiche resserrée, bouton d'exemples masqué ; clavier ouvert pendant une recherche : en-tête, titre et navigation masqués jusqu'à effacement (×).

## Données
IndexedDB `gestion-colis`, magasin `lignes` : {id, nom, place, transporteur, arrive, remis, exemple?}. Fiches illisibles jamais affichées ni effacées. Colis remis et noms gardés sans limite de durée (décision ouverte du cadrage).
Exemples : 120, identifiants fixes `exemple-N`.

## Résultats
- `essai.js` (C1 à C9, Chrome, profil persistant) : 0 échec. Adapté à D14 et au nouvel emplacement du message de case ; les scripts des contrôleurs qui chargent des exemples après une saisie ne passeront plus tels quels.
- `corr.js` : 0 échec. D3 à D15, et à 320x568, 375x548, 844x390, 390x844, 1280x800 en texte normal puis 200 % (taille racine) : pas de débordement, « Remis » et « Enregistrer » libres. Case visible sans défiler en texte normal seulement.
- `double.js` : double toucher sur « Remis », un seul colis sorti.
- `controle_web.mjs` : 0 défaut (axe-core absent). `projet.py controle` : OK.
- C9 : joué par script, cela ne mesure pas le temps d'une personne.
## Preuves
`.fondateur/preuves/developpeur/` : captures, controle-web.json, essai.js.txt, double.js.txt.

## Dépendances
Aucune ajoutée, rien de téléchargé. Essais avec Playwright 1.63.0 et Chrome déjà présents.

## Corrections
D1 à D15 traités (D11 compris), réponses enregistrées dans `.fondateur/corrections.md`. À rejuger par les contrôleurs.

## Limites, non essayé
- Aucun vrai téléphone, ni Safari, ni Firefox. Sur un téléphone, ouvrir un fichier local est souvent impraticable (iPhone surtout).
- Clavier logiciel simulé par une fenêtre raccourcie, encoche non essayée.
- Texte à 200 % : il faut faire défiler pour lire la case et la grille ; le texte de la navigation grossit moins que le reste.
- Brouillon : le nom seul, perdu si l'onglet est fermé (avertissement avant).
- Navigation privée : les données disparaissent à la fermeture sans que la page puisse le savoir.
- Déplacer ou renommer le fichier peut, selon le navigateur, faire apparaître une liste vide (non essayé).
- Données illisibles dans leur ensemble (base d'une version plus récente) : message prévu, non essayé.
- La liste complète des colis en attente n'existe pas (comme la maquette) : accueil = compte et retards.
