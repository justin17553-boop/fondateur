# Corrections

Tenu par `relais.py`. Trois essais au plus par défaut.

## D1, grave : auditeur-telephone → developpeur
- Constat : A1 fiche du colis, « Remis » caché sous la barre du bas (320x568, 375x548, 844x390)
- Preuve : preuves/auditeur/fiche-ecran-320.png, fiche-375x548.png
- Correction proposée : coller « Remis » au-dessus de la barre ou resserrer la fiche sur écran bas
- Essai 1 (developpeur, 658d28f0918fce95) : D1 à D15 corrigés dans app/index.html (empreinte 658d28f0918fce95), D11 compris. D14 : « Charger des exemples » seulement sur liste vide. D12 : nom seul, gardé pour la session de l’onglet. Rejoué : essai.js (C1 à C9) 0 échec, corr.js (défauts et tailles, texte 200 % simulé) 0 échec, controle_web 0 défaut.
- Nouveau contrôle 1 (auditeur-telephone, 658d28f0918fce95) : réussi. 658d28f0918fce95, émulé : Remis entier et touchable à 320x568, 375x548, 844x390, 360x640, 390x844, 768x1024 (nom court et long) ; preuves/auditeur/rejeu-fiche-320x568.png, rejeu-fiche-844x390.png

## D2, grave : auditeur-telephone → developpeur
- Constat : A2 texte à 200 %, « Enregistrer » et « Remis » passent sous la barre du bas
- Preuve : preuves/auditeur/texte200-enregistrer-320.png
- Correction proposée : suivre la hauteur réelle de la barre, tailles en rem
- Essai 1 (developpeur, 658d28f0918fce95) : D1 à D15 corrigés dans app/index.html (empreinte 658d28f0918fce95), D11 compris. D14 : « Charger des exemples » seulement sur liste vide. D12 : nom seul, gardé pour la session de l’onglet. Rejoué : essai.js (C1 à C9) 0 échec, corr.js (défauts et tailles, texte 200 % simulé) 0 échec, controle_web 0 défaut.
- Nouveau contrôle 1 (auditeur-telephone, 658d28f0918fce95) : réussi. émulé, texte 200 % à 320 et 390 : Enregistrer et Remis touchables 9/9 ; rejeu-200-arrivee-320.png, rejeu-200-fiche-320.png

## D3, grave : auditeur-telephone → developpeur
- Constat : A3 clavier ouvert, la recherche montre au plus un nom (390x460), aucun à 320x300
- Preuve : preuves/auditeur/recherche-clavier-390.png
- Correction proposée : sur écran bas, masquer bouton d'exemples, titre visible et barre
- Essai 1 (developpeur, 658d28f0918fce95) : D1 à D15 corrigés dans app/index.html (empreinte 658d28f0918fce95), D11 compris. D14 : « Charger des exemples » seulement sur liste vide. D12 : nom seul, gardé pour la session de l’onglet. Rejoué : essai.js (C1 à C9) 0 échec, corr.js (défauts et tailles, texte 200 % simulé) 0 échec, controle_web 0 défaut.
- Nouveau contrôle 1 (auditeur-telephone, 658d28f0918fce95) : réussi. clavier simulé, « mar » : 4 noms entiers à 390x460 (avant 1), 2 à 320x300 (avant 0) ; rejeu-recherche-clavier-320.png

## D4, mineur, C6 : verificateur → developpeur
- Constat : D1 « Noter une arrivée pour X » remplace sans prévenir un nom tapé non enregistré (index.html:537)
- Preuve : preuves/verificateur/essai.js.txt
- Correction proposée : demander avant de remplacer ou proposer de reprendre
- Essai 1 (developpeur, 658d28f0918fce95) : D1 à D15 corrigés dans app/index.html (empreinte 658d28f0918fce95), D11 compris. D14 : « Charger des exemples » seulement sur liste vide. D12 : nom seul, gardé pour la session de l’onglet. Rejoué : essai.js (C1 à C9) 0 échec, corr.js (défauts et tailles, texte 200 % simulé) 0 échec, controle_web 0 défaut.
- Nouveau contrôle 1 (verificateur, 658d28f0918fce95) : réussi. preuves/verificateur/rejeu.js.txt et rejeu/*.png sur 658d28f0918fce95 : nom tapé conservé et remplacement proposé ; correction et suppression jouées ; 10 remises listées et la plus ancienne annulée ; soren, lukasz, oneil trouvés

## D5, mineur : verificateur → developpeur
- Constat : D2 un colis mal noté ne peut être ni corrigé ni supprimé
- Preuve : essai.js.txt, la fiche n'a que « Remis »
- Correction proposée : « Corriger » (nom, case) et « Supprimer » avec confirmation sur la fiche
- Essai 1 (developpeur, 658d28f0918fce95) : D1 à D15 corrigés dans app/index.html (empreinte 658d28f0918fce95), D11 compris. D14 : « Charger des exemples » seulement sur liste vide. D12 : nom seul, gardé pour la session de l’onglet. Rejoué : essai.js (C1 à C9) 0 échec, corr.js (défauts et tailles, texte 200 % simulé) 0 échec, controle_web 0 défaut.
- Nouveau contrôle 1 (verificateur, 658d28f0918fce95) : réussi. preuves/verificateur/rejeu.js.txt et rejeu/*.png sur 658d28f0918fce95 : nom tapé conservé et remplacement proposé ; correction et suppression jouées ; 10 remises listées et la plus ancienne annulée ; soren, lukasz, oneil trouvés

## D6, mineur, C3 : verificateur → developpeur
- Constat : D3 seule la dernière remise du jour est annulable
- Preuve : essai.js.txt, index.html:330
- Correction proposée : lister les dernières remises du jour avec « Annuler »
- Essai 1 (developpeur, 658d28f0918fce95) : D1 à D15 corrigés dans app/index.html (empreinte 658d28f0918fce95), D11 compris. D14 : « Charger des exemples » seulement sur liste vide. D12 : nom seul, gardé pour la session de l’onglet. Rejoué : essai.js (C1 à C9) 0 échec, corr.js (défauts et tailles, texte 200 % simulé) 0 échec, controle_web 0 défaut.
- Nouveau contrôle 1 (verificateur, 658d28f0918fce95) : réussi. preuves/verificateur/rejeu.js.txt et rejeu/*.png sur 658d28f0918fce95 : nom tapé conservé et remplacement proposé ; correction et suppression jouées ; 10 remises listées et la plus ancienne annulée ; soren, lukasz, oneil trouvés

## D7, mineur, C2 : verificateur → developpeur
- Constat : D4 « soren », « lukasz », « oneil » ne trouvent pas Søren Łukasz ni O’Neil
- Preuve : essai.js.txt
- Correction proposée : plier ø, ł et ignorer l'apostrophe en gardant le surlignage juste
- Essai 1 (developpeur, 658d28f0918fce95) : D1 à D15 corrigés dans app/index.html (empreinte 658d28f0918fce95), D11 compris. D14 : « Charger des exemples » seulement sur liste vide. D12 : nom seul, gardé pour la session de l’onglet. Rejoué : essai.js (C1 à C9) 0 échec, corr.js (défauts et tailles, texte 200 % simulé) 0 échec, controle_web 0 défaut.
- Nouveau contrôle 1 (verificateur, 658d28f0918fce95) : réussi. preuves/verificateur/rejeu.js.txt et rejeu/*.png sur 658d28f0918fce95 : nom tapé conservé et remplacement proposé ; correction et suppression jouées ; 10 remises listées et la plus ancienne annulée ; soren, lukasz, oneil trouvés

## D8, mineur : auditeur-telephone → developpeur
- Constat : M1 « Retrouver » après une arrivée rouvre l'ancienne recherche sans curseur
- Preuve : retrouver-ancienne-recherche-390.png
- Correction proposée : vider la recherche et donner le focus au champ
- Essai 1 (developpeur, 658d28f0918fce95) : D1 à D15 corrigés dans app/index.html (empreinte 658d28f0918fce95), D11 compris. D14 : « Charger des exemples » seulement sur liste vide. D12 : nom seul, gardé pour la session de l’onglet. Rejoué : essai.js (C1 à C9) 0 échec, corr.js (défauts et tailles, texte 200 % simulé) 0 échec, controle_web 0 défaut.
- Nouveau contrôle 1 (auditeur-telephone, 658d28f0918fce95) : réussi. « Retrouver » après une arrivée ou retouché : champ vide, focus sur q ; essai rejeu.js.txt

## D9, mineur : auditeur-telephone → developpeur
- Constat : M2 après « Remis », l'annonce dit « Aucun colis pour julie martin »
- Preuve : arbre d'accessibilité
- Correction proposée : vider #annonce
- Essai 1 (developpeur, 658d28f0918fce95) : D1 à D15 corrigés dans app/index.html (empreinte 658d28f0918fce95), D11 compris. D14 : « Charger des exemples » seulement sur liste vide. D12 : nom seul, gardé pour la session de l’onglet. Rejoué : essai.js (C1 à C9) 0 échec, corr.js (défauts et tailles, texte 200 % simulé) 0 échec, controle_web 0 défaut.
- Nouveau contrôle 1 (auditeur-telephone, 658d28f0918fce95) : réussi. après Remis, #annonce vide ; essai rejeu.js.txt

## D10, mineur : auditeur-telephone → developpeur
- Constat : M3 erreurs d'arrivée non reliées aux champs, focus non porté
- Preuve : erreur-case-390.png
- Correction proposée : aria-describedby, aria-invalid, focus
- Essai 1 (developpeur, 658d28f0918fce95) : D1 à D15 corrigés dans app/index.html (empreinte 658d28f0918fce95), D11 compris. D14 : « Charger des exemples » seulement sur liste vide. D12 : nom seul, gardé pour la session de l’onglet. Rejoué : essai.js (C1 à C9) 0 échec, corr.js (défauts et tailles, texte 200 % simulé) 0 échec, controle_web 0 défaut.
- Nouveau contrôle 1 (auditeur-telephone, 658d28f0918fce95) : réussi. sans nom, aria-invalid, aria-describedby, focus sur le champ ; sans case, zone reliée, focus sur A1 visible ; rejeu-erreur-case-320.png

## D11, mineur : auditeur-telephone → developpeur
- Constat : M4 au clavier, éléments focalisés masqués par les barres
- Preuve : focus-cache.png
- Correction proposée : scroll-padding-bottom
- Essai 1 (developpeur, 658d28f0918fce95) : D1 à D15 corrigés dans app/index.html (empreinte 658d28f0918fce95), D11 compris. D14 : « Charger des exemples » seulement sur liste vide. D12 : nom seul, gardé pour la session de l’onglet. Rejoué : essai.js (C1 à C9) 0 échec, corr.js (défauts et tailles, texte 200 % simulé) 0 échec, controle_web 0 défaut.
- Nouveau contrôle 1 (auditeur-telephone, 658d28f0918fce95) : réussi. Tab et Maj+Tab à 390x664 et 320x568, arrivée, liste, fiche : aucun élément focalisé masqué ; essai rejeu.js.txt

## D12, mineur : auditeur-telephone → developpeur
- Constat : M5 nom tapé perdu au rechargement
- Preuve : essai de l'auditeur
- Correction proposée : brouillon gardé et restauré
- Essai 1 (developpeur, 658d28f0918fce95) : D1 à D15 corrigés dans app/index.html (empreinte 658d28f0918fce95), D11 compris. D14 : « Charger des exemples » seulement sur liste vide. D12 : nom seul, gardé pour la session de l’onglet. Rejoué : essai.js (C1 à C9) 0 échec, corr.js (défauts et tailles, texte 200 % simulé) 0 échec, controle_web 0 défaut.
- Nouveau contrôle 1 (auditeur-telephone, 658d28f0918fce95) : réussi. nom tapé retrouvé après rechargement, brouillon vidé après enregistrement ; essai rejeu.js.txt

## D13, mineur : auditeur-telephone → developpeur
- Constat : M6 « Annuler » de l'arrivée disparaît à la première lettre suivante, les champs bougent
- Preuve : note-390.png
- Correction proposée : garder « Annuler » jusqu'à l'enregistrement suivant, hauteur stable
- Essai 1 (developpeur, 658d28f0918fce95) : D1 à D15 corrigés dans app/index.html (empreinte 658d28f0918fce95), D11 compris. D14 : « Charger des exemples » seulement sur liste vide. D12 : nom seul, gardé pour la session de l’onglet. Rejoué : essai.js (C1 à C9) 0 échec, corr.js (défauts et tailles, texte 200 % simulé) 0 échec, controle_web 0 défaut.
- Nouveau contrôle 1 (auditeur-telephone, 658d28f0918fce95) : réussi. après saisie, « Annuler » reste, champ immobile (y=228) ; annuler ne remplace pas la saisie en cours ; essai rejeu.js.txt

## D14, mineur : auditeur-telephone → developpeur
- Constat : M7 « Charger des exemples » reste proposé en usage réel
- Preuve : lu dans le code
- Correction proposée : seulement sur liste vide, garder « Retirer »
- Essai 1 (developpeur, 658d28f0918fce95) : D1 à D15 corrigés dans app/index.html (empreinte 658d28f0918fce95), D11 compris. D14 : « Charger des exemples » seulement sur liste vide. D12 : nom seul, gardé pour la session de l’onglet. Rejoué : essai.js (C1 à C9) 0 échec, corr.js (défauts et tailles, texte 200 % simulé) 0 échec, controle_web 0 défaut.
- Nouveau contrôle 1 (auditeur-telephone, 658d28f0918fce95) : réussi. bouton présent sur liste vide, absent avec un vrai colis, « Retirer les exemples » avec les exemples ; essai rejeu.js.txt

## D15, mineur : auditeur-telephone → developpeur
- Constat : M8 champ de recherche sans enterkeyhint="search"
- Preuve : lu dans le code
- Correction proposée : l'ajouter
- Essai 1 (developpeur, 658d28f0918fce95) : D1 à D15 corrigés dans app/index.html (empreinte 658d28f0918fce95), D11 compris. D14 : « Charger des exemples » seulement sur liste vide. D12 : nom seul, gardé pour la session de l’onglet. Rejoué : essai.js (C1 à C9) 0 échec, corr.js (défauts et tailles, texte 200 % simulé) 0 échec, controle_web 0 défaut.
- Nouveau contrôle 1 (auditeur-telephone, 658d28f0918fce95) : réussi. #q porte enterkeyhint="search" ; essai rejeu.js.txt
