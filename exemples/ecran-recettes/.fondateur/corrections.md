# Corrections

Tenu par `relais.py`. Trois essais au plus par défaut.

## D1, grave, C4, C6 : verificateur → PDG
- Constat : index.html:223, Partager (autre recette) après une suppression efface la mémoire d'annulation alors que le message et son bouton Annuler restent affichés (navigator.share réussi ou abandonné)
- Preuve : supprimer Gratin, puis Actions Soupe, Partager, puis Annuler : Gratin ne revient pas, message inchangé (.fondateur/preuves/verif/essai-parcours.cjs.txt, annuler-muet-ok.png, annuler-muet-abort.png). Sans navigator.share, le message de copie remplace Annuler : suppression non annulable.
- Correction proposée : retirer « supprimee = null » (l.223) ; quand le message de copie ou d'échec remplace celui de suppression, garder le bouton Annuler tant que supprimee existe et nommer la recette supprimée dans le texte
- Essai 1 (PDG, aed4c26537903920) : pile de suppressions annulées une à une ; Partager ne vide plus rien ; message qui passe à la ligne et défile s'il est trop haut
- Nouveau contrôle 1 (verificateur, aed4c26537903920) : réussi. aed4c26537903920 ; partage réussi, abandonné, refusé, absent et copie impossible après une suppression, puis Annuler : la recette revient (preuves/verif2/essai-e.cjs.txt)

## D2, mineur, C4 : verificateur → PDG
- Constat : index.html:180, une seule suppression est mémorisée ; une deuxième suppression rend la première définitive sans le dire (changer d'onglet puis revenir retire aussi Annuler)
- Preuve : supprimer Soupe, supprimer Gratin, Annuler : seul Gratin revient (.fondateur/preuves/verif/essai-parcours.cjs.txt)
- Correction proposée : empiler les suppressions (pile annulée une à une, message conservé tant qu'elle n'est pas vide), ou décision écrite qu'une seule annulation suffit
- Essai 1 (PDG, aed4c26537903920) : pile de suppressions annulées une à une ; Partager ne vide plus rien ; message qui passe à la ligne et défile s'il est trop haut
- Nouveau contrôle 1 (verificateur, aed4c26537903920) : réussi. aed4c26537903920 ; les 6 ordres de 3 suppressions s'annulent en ordre inverse à l'identique ; balayages et changement d'onglet aussi ; la fermeture par ✕ vaut acceptation (preuves/verif2/essai-e.cjs.txt)

## D3, mineur : verificateur → PDG
- Constat : index.html:64-67, texte agrandi à 200 % ou fenêtre de 195 px : le message de suppression s'étire en colonne (365 px de haut à 390 avec texte 200 %, 646 à 195, 722 à 320 avec texte 200 %), sort de l'écran par le haut et couvre les recettes
- Preuve : .fondateur/preuves/verif/390x844-200-light-message.png, 195x422-100-light-message.png, 320x568-200-light-message.png
- Correction proposée : .message{flex-wrap:wrap;max-height:calc(100dvh - var(--bas) - 24px);overflow:auto} et .message p{flex:1 1 12rem}
- Essai 1 (PDG, aed4c26537903920) : pile de suppressions annulées une à une ; Partager ne vide plus rien ; message qui passe à la ligne et défile s'il est trop haut
- Nouveau contrôle 1 (verificateur, aed4c26537903920) : réussi. aed4c26537903920 ; plus de colonne étroite, message dans l'écran de 160 à 390 px et texte 200 % (preuves/verif2/message-*.png) ; le recouvrement restant est suivi à part

## D4, mineur : verificateur → PDG
- Constat : index.html:64-66, en texte normal à 375 et 390 px, Annuler et ✕ se retrouvent sur deux lignes ; le message passe d'environ 56 à 108-111 px et, à 375x667, recouvre 11 px du dernier bouton en fin de défilement (effet de la correction de D3)
- Preuve : preuves/verif2/390x844-100-dark-message.png ; preuves/verif2/essai-f.cjs.txt
- Correction proposée : regrouper les deux boutons dans un même conteneur flex (ils passent à la ligne ensemble) et réduire la base du texte à 9rem
- Essai 1 (PDG, 54180a271a6a432c) : Annuler et fermer groupés, base du texte 9rem ; la page réserve la hauteur du message ouvert (ResizeObserver, variable --message)
- Nouveau contrôle 1 (verificateur, 54180a271a6a432c) : réussi. 54180a271a6a432c ; à 375 et 390 px le message fait 56 px, Annuler et ✕ sur la même ligne, aucun recouvrement (preuves/verif3/essai-f.cjs.txt, 390x844-100-dark-message.png)

## D5, mineur : verificateur → PDG
- Constat : index.html:26 et 64, avec texte agrandi à 200 % ou à 195 px, le message ouvert masque entièrement les actions de la dernière recette en fin de défilement et des éléments qui ont le focus clavier (WCAG 2.4.11), jusqu'à Annuler ou ✕
- Preuve : preuves/verif2/essai-e.cjs.txt (390x844 et 320x568 à 200 %, 195x422)
- Correction proposée : réserver en bas de main et dans scroll-padding-bottom la hauteur réelle du message ouvert (variable CSS mise à jour par ResizeObserver)
- Essai 1 (PDG, 54180a271a6a432c) : Annuler et fermer groupés, base du texte 9rem ; la page réserve la hauteur du message ouvert (ResizeObserver, variable --message)
- Nouveau contrôle 1 (verificateur, 54180a271a6a432c) : réussi. 54180a271a6a432c ; de 160 à 568 px, texte 100 et 200 %, aucun bouton au focus recouvert (Tab et Maj+Tab) et dernière carte dégagée en fin de défilement ; la réserve revient à 0 après ✕ (preuves/verif3/essai-g.cjs.txt)
