# prospecting : trouver et qualifier les bonnes entreprises

**Ouvre ce module quand** l'utilisateur dit « trouve-moi des clients », « qui démarcher en premier ? », « qualifie cette liste » ou cherche un signal d'achat.
**Entrées** : l'offre, le profil cible, la zone, les exclusions, une liste ou des sources publiques. **Livrable** : une feuille de prospects notés, sourcés et classés, avec les meilleures cibles en tête.
**Équipe** : `prospecteur` qualifie, `juriste` contrôle les données et les règles de contact, `verificateur` rejoue la notation.

`references/prospection.md` fixe les règles (sources permises, fiche, brouillons, aucun envoi). Ce module ajoute la grille de choix et de notation.

## 1. Choisir la démarche

| À qui on vend | Ce que « qualifié » veut dire | Sources publiques |
|---|---|---|
| Entreprises (services, industrie) | secteur + taille + zone + événement récent | registre officiel, site, presse, offres d'emploi, annuaires professionnels |
| Éditeurs et activités en ligne | adéquation + outils utilisés + croissance visible | site, page des sous-traitants, offres d'emploi, annonces de lancement |
| Commerces et artisans locaux | activité ouverte + proximité + besoin visible + décideur joignable | registre, site, plan de la ville, annuaires locaux, consultés un par un |
| Tout premiers clients | quelqu'un exprime publiquement le problème | forums, avis, questions, tickets publics, annonces |

Demande mixte : prends la démarche dominante et emprunte un signal à l'autre.

## 2. Écrire le profil avant de chercher

Un paragraphe et une liste réussite/échec : secteur, taille, zone, situation qui rend l'offre utile maintenant, fonction qui décide, **ce qui élimine**. Sans cette liste, on qualifie au hasard. Écris aussi, en une ligne, la douleur du segment : une liste par segment, jamais un mélange.

## 3. Chercher large, garder peu

- Rassemble deux à trois fois plus de candidats que nécessaire : la qualification en élimine beaucoup.
- Vingt-cinq fiches vérifiées valent mieux que deux cent cinquante douteuses.
- **Avant de qualifier**, retire les doublons (domaine ou adresse), les clients, les refus et désinscriptions, les entreprises fermées, celles contactées il y a moins de 90 jours.
- Pas d'aspiration en masse, pas de contournement de connexion, pas de base sans origine claire, pas d'adresse devinée. Coordonnées professionnelles publiées seulement, et rien de plus que ce qui sert au contact. Écris la date à laquelle effacer la feuille (durée à vérifier sur cnil.fr) au-dessus du tableau, ou dans le nom du fichier CSV, dont la première ligne porte les noms des colonnes. Une personne qui refuse sort tout de suite de la feuille : ne garde que de quoi ne plus la contacter, dans la liste des refus.

## 4. Noter avec des preuves

| Note | Définition |
|---|---|
| **Chaud** | adéquation forte + signal daté lié au problème + décideur joignable par un canal publié |
| **Tiède** | adéquation + signal ancien ou indirect |
| **Froid** | adéquation partielle, ou aucun signal |
| **Écarté** | un critère d'élimination, un doublon, un refus, une confiance basse |

- Un signal ne monte la note que s'il touche **le problème que l'offre résout**. Sinon ce n'est qu'une jolie phrase d'ouverture.
- **Citation exacte** : pour chaque signal public, recopie au moins trois mots tels quels, avec le lien et la date. Pas de signal réel : champ vide, jamais une paraphrase inventée.
- **Confiance** : haute avec deux sources indépendantes ou une source officielle, moyenne avec une, basse sinon.
- Repère d'équilibre : environ 20 % de chauds et 30 % de tièdes. Tout « chaud » signale une grille trop molle.
- Jamais de tri ni de message fondé sur la santé, l'argent personnel, les opinions, la religion ou l'orientation, même si c'est public.

## 5. Rendre la feuille

Colonnes : note, entreprise, secteur, taille, zone, signal, citation, date et lien du signal, fonction visée, canal publié, raison en une phrase, confiance, vérifié le, réserve. Tableau dans la réponse jusqu'à 25 lignes, fichier CSV au-delà (`verificateur` le relit avec `scripts/tableau.py profil` : `prospecteur` n'a pas de commandes).

Puis trois rubriques : **les trois à cinq premières cibles**, avec la raison ; **les paramètres** (démarche, profil, zone, date) ; **ce qui n'a pas pu être vérifié**. La liste est plus courte que demandé : dis pourquoi au lieu de la gonfler.

Suite : `modules/cold-email.md` pour les brouillons, `modules/sales-enablement.md` pour les réponses aux objections.

## Contrôle

- Aucun doublon, aucun client ni refus dans les lignes gardées ; le compte des écartés est donné par motif.
- Chaque « chaud » a un signal daté, une citation exacte, un lien et un canal publié.
- Un second lecteur qui applique la grille retombe sur la même note pour cinq fiches prises au hasard, tous les « chauds » compris s'il y en a moins de cinq.
- Aucune donnée sensible, aucune adresse devinée.
- Aucun contact ajouté à un outil, aucun message envoyé.

*Adapté de `prospecting` (Corey Haines, MIT), voir `THIRD_PARTY_NOTICES.md`.*
