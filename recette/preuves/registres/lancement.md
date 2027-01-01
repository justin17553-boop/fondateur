# Corrections

Tenu par `relais.py`. Trois essais au plus par défaut.

## D1, grave, C5 : relecteur → redacteur
- Constat : offre.md:52-53 et page.md:29-33, débits autour de la souscription ambigus (double débit possible après la date limite, aucun remboursement prévu si arrêt après paiement et avant la date limite)
- Preuve : lecture des deux fichiers
- Correction proposée : le prélèvement suivant porte sur le colis d'après celui déjà payé ; remboursement intégral proposé (P) si arrêt avant la date limite d'un colis payé non parti ; ajouter les deux cas aux règles à tester
- Essai 1 (redacteur, 90dc7b48e2cda081) : page.md (étapes, pause et arrêt, boutons) et offre.md « Rythme et paiement » avec deux cas à tester
- Nouveau contrôle 1 (relecteur, 8d9838a1e66d4979) : réussi. recontrôle du relecteur (dates de débit refaites, essai séparé, phrases et origines présentes, variante 2,90 refaite à la main, boutons page.md:7 et 85)

## D2, grave, C4 : relecteur → analyste
- Constat : calculs.md:94-98, le seuil exige un 2e paiement que la précommande ne vend pas et qui arrive après l'envoi
- Preuve : lecture
- Correction proposée : séparer seuil de précommande (15 payants dont 10 nouveaux) et contrôle au 2e mois ; dire que page.md et annonce.md ne servent pas à cet essai
- Essai 1 (analyste, 5bd6c44f4fbb5cdd) : calculs.md, section essai : seuil de précommande (15 payants dont 10 nouveaux, jugé avant envoi) séparé du contrôle au 2e mois (2e colis payant proposé, 8 nouveaux sur 10) ; dit que page.md et annonce.md ne servent pas tels quels à la précommande. calcul.py rejoué.
- Nouveau contrôle 1 (relecteur, 8d9838a1e66d4979) : réussi. recontrôle du relecteur (dates de débit refaites, essai séparé, phrases et origines présentes, variante 2,90 refaite à la main, boutons page.md:7 et 85)

## D3, mineur : relecteur → analyste
- Constat : calculs.md:7-13, le verdict ne dit pas que 51,95 € est un maximum, que le port payé en boutique renverse le résultat, ni qu'au-delà de 51,95 € de charges l'offre ne tient pas
- Preuve : lecture
- Correction proposée : ajouter ces trois phrases sous le verdict
- Essai 1 (analyste, 5bd6c44f4fbb5cdd) : trois phrases ajoutées sous le verdict (51,95 € maximum avec 22 nouveaux ; port boutique inconnu pouvant renverser le résultat ; ne tient pas au-delà de 51,95 € de charges fixes).
- Nouveau contrôle 1 (relecteur, 8d9838a1e66d4979) : réussi. recontrôle du relecteur (dates de débit refaites, essai séparé, phrases et origines présentes, variante 2,90 refaite à la main, boutons page.md:7 et 85)

## D4, mineur : relecteur → analyste
- Constat : calculs.md:88, variante port 2,90 € retenue sans effet des clients qui basculent
- Preuve : lecture
- Correction proposée : calculer la compensation ou la dire non éprouvée
- Essai 1 (analyste, 5bd6c44f4fbb5cdd) : effet de la bascule avec 2,90 € de port calculé dans calcul.py (cas A et B) et ajouté en tableau dans calculs.md.
- Nouveau contrôle 1 (relecteur, 8d9838a1e66d4979) : réussi. recontrôle du relecteur (dates de débit refaites, essai séparé, phrases et origines présentes, variante 2,90 refaite à la main, boutons page.md:7 et 85)

## D5, mineur, C6 : relecteur → analyste
- Constat : calculs.md, plusieurs tableaux et paragraphes sans origine F, C ou E
- Preuve : lignes 39-43, 69-74, 80-86, 96-98
- Correction proposée : une mention d'origine par tableau ou paragraphe
- Essai 1 (analyste, 5bd6c44f4fbb5cdd) : origine F, C ou E ajoutée aux tableaux et paragraphes de calculs.md qui n'en avaient pas.
- Nouveau contrôle 1 (relecteur, 8d9838a1e66d4979) : réussi. recontrôle du relecteur (dates de débit refaites, essai séparé, phrases et origines présentes, variante 2,90 refaite à la main, boutons page.md:7 et 85)

## D6, mineur : relecteur → chef-produit
- Constat : offre.md:21, omet que 29 clients ont acheté Quai et Phare, et que l'export n'a qu'un café par ligne
- Preuve : calculs.md:35
- Correction proposée : citer les 29 clients et la limite de l'export ; ajouter aussi l'origine aux nombres de l'offre qui en manquent
- Essai 1 (chef-produit, 90dc7b48e2cda081) : offre.md, « Pour qui » (29 clients, un café par ligne) et origines du tableau des règles
- Nouveau contrôle 1 (relecteur, 8d9838a1e66d4979) : réussi. recontrôle du relecteur (dates de débit refaites, essai séparé, phrases et origines présentes, variante 2,90 refaite à la main, boutons page.md:7 et 85)

## D7, mineur : relecteur → redacteur
- Constat : page.md:7 et 85, le bouton ne dit plus « payer »
- Preuve : lecture
- Correction proposée : « M'abonner et payer 18,45 € par mois »
- Essai 1 (redacteur, 8d9838a1e66d4979) : les deux boutons de page.md
- Nouveau contrôle 1 (relecteur, 8d9838a1e66d4979) : réussi. recontrôle du relecteur (dates de débit refaites, essai séparé, phrases et origines présentes, variante 2,90 refaite à la main, boutons page.md:7 et 85)
