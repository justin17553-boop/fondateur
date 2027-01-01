# API, automatisations et intégrations

## Contrat d'abord

Avant le code, écris pour chaque opération : méthode et chemin, entrée avec types et limites, réponse, erreurs. Le client et le serveur lisent le même contrat.

- Une seule forme d'erreur partout : un code stable pour la machine, un message utile pour la personne, aucun détail interne.
- Statuts courants : 400 requête illisible, 401 non identifié, 403 interdit, 404 introuvable, 409 conflit, 422 valeur refusée, 500 erreur interne.
- Valide à l'entrée du système. Limite la taille des corps et des listes.
- Prévois la pagination si une liste peut grossir.

## Tester la liaison

Démarre le vrai serveur et appelle-le par le réseau. Une fonction appelée en direct ne prouve pas que l'interface fonctionne.

Prends un port libre, donné par le système, pas un numéro habituel (3000, 8000, 8080). S'il est déjà pris, ton serveur s'arrête au démarrage et tes requêtes, écritures comprises, partent vers le programme qui l'occupe. Avant la première requête, vérifie donc que ton processus tourne et que la réponse vient de lui. Un port que tu **conseilles** à l'utilisateur se vérifie aussi : tant que rien ne prouve qu'il est libre, donne la commande avec le port 0 ou un port que tu viens d'essayer.

Couvre au moins : succès, entrée invalide, ressource absente, corps illisible, **et** le client réel qui affiche une réponse puis une erreur. Vérifie aussi que le client et le serveur s'accordent sur les noms de champs, les types et les dates. Arrête le serveur à la fin.

## Automatisations

Décris : déclencheur, source, transformation, destination, fréquence, échec. Puis :

- **Mode à blanc par défaut** : montre ce qui serait fait. L'exécution réelle est une option explicite.
- **Rejouable** : relancer ne crée pas de doublon.
- **Bornée** : délai maximal, reprises limitées et espacées.
- **Traçable** : un journal sans secret ni donnée personnelle.

## Services externes

- La documentation officielle et cette page suffisent. La personne demande ou accepte le skill d'un fournisseur (Supabase, Cloudflare, AWS…) : sers-t'en pour ce service.
- Lis la documentation de la version utilisée. Ne devine ni un point d'accès ni un paramètre.
- Les clés viennent de l'environnement ou d'un coffre. Fournis un `.env.example` avec des valeurs factices. N'écris jamais une vraie clé et ne demande pas de la coller dans la conversation.
- Sans accès, construis contre un faux service local fidèle au contrat et écris « testé avec un service simulé ».
- Webhook entrant : vérifie la signature et tolère les livraisons répétées, dans le désordre compris (`modules/ecritures-simultanees.md` §3).
- Connecteur déjà présent dans la session : utilise-le si la demande porte sur ce service, et dans les limites de ses permissions. Absent : dis-le, prépare ce qui peut l'être.

## Serveur MCP

Seulement si le besoin est de donner un outil à un assistant. La documentation officielle du protocole et les règles qui suivent suffisent. La personne demande ou accepte un skill consacré aux serveurs MCP : sers-t'en. Peu d'outils, noms explicites, entrées strictes, lecture seule séparée des actions. Teste chaque outil avec des données fictives.

## Modules

Ouvre ceux dont le cas correspond à la demande, un à trois en général. En équipe, donne leur chemin au rôle qui les applique.

| Fichier de `modules/` | Quand |
|---|---|
| `api-and-interface-design.md` | dessiner ou changer une API |
| `api-contract-validator.md` | serveur, client et documentation disent-ils la même chose ? |
| `observability-and-instrumentation.md` | savoir ce qui se passe une fois en service |
| `base-de-donnees.md` | tables, migrations et requêtes du service |
| `ecritures-simultanees.md` | stock, places, paiement ; événement reçu deux fois |
| `application-ia.md` | le service s'appuie sur un modèle d'IA |
| `stripe-best-practices.md` | paiement avec Stripe, **seulement si l'utilisateur le demande** |
| `upgrade-stripe.md` | changer de version Stripe, **seulement si l'utilisateur le demande** |
| `change-impact.md` | modifier un service déjà utilisé |
| `deprecation-and-migration.md` | retirer une ancienne version d'API |

*Section « Contrat d'abord » adaptée en partie d'Agent Skills d'Addy Osmani (MIT), voir `THIRD_PARTY_NOTICES.md`.*
