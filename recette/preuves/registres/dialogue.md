# Corrections

Tenu par `relais.py`. Trois essais au plus par défaut.

## D1, mineur, hors critère (parcours « venir », brief Structure 3) : verificateur → designer
- Constat : le lien « Voir l’itinéraire » ne montre aucun itinéraire ; il vise #adresse, déjà à l'écran. À 390x844 et 1440x900, cliquer ne change rien à l'écran.
- Preuve : .fondateur/preuves/verificateur/essai.cjs.txt : « lien 390 844 hash #adresse scrollY 0 ecran identique true », idem à 1440x900 ; index.html, footer a href="#adresse"
- Correction proposée : au designer de trancher (retirer le lien, le renommer, ou lui donner une vraie destination) et de mettre à jour le brief (C5 et C6 citent ce lien) ; le développeur applique.
- Essai 1 (developpeur, 3adb8035b2b49a43) : D1, décision du designer appliquée : pied, lien et leurs règles CSS retirés (footer, a, a:hover, a:focus-visible, scroll-margin-top).
- Nouveau contrôle 1 (verificateur, 3adb8035b2b49a43) : réussi. candidat 3adb8035b2b49a43 ; D1 : 0 lien ni pied (essai2.cjs.txt « liens 0 »). D2 : PDF avec et sans fonds, carte en #2B1D0E sur fond clair (preuves/verificateur/passage2/impression-sans.png, impression-avec.png).

## D2, mineur, hors critère (impression de la carte ; C4 tient à l'écran) : verificateur → designer
- Constat : à l'impression sans fonds (réglage par défaut), l'ardoise disparaît : noms des produits en gris pâle sur blanc (2,43:1), prix 3,83:1.
- Preuve : .fondateur/preuves/verificateur/impression-1.png et impression.pdf (Chromium, A4, sans fonds d'arrière-plan)
- Correction proposée : au designer de trancher (par exemple une règle @media print : fond clair et texte café, prix compris) ; le développeur applique.
- Essai 1 (developpeur, 3adb8035b2b49a43) : D2, décision du designer appliquée : @media print, fond transparent sous la carte, carte et prix en #2B1D0E (16,34:1 sur blanc, 15,44:1 sur crème, PDF avec et sans fonds regardés).
- Nouveau contrôle 1 (verificateur, 3adb8035b2b49a43) : réussi. candidat 3adb8035b2b49a43 ; D1 : 0 lien ni pied (essai2.cjs.txt « liens 0 »). D2 : PDF avec et sans fonds, carte en #2B1D0E sur fond clair (preuves/verificateur/passage2/impression-sans.png, impression-avec.png).
