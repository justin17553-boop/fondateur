# Exemples exécutés

Neuf livrables produits par Fondateur 1.1.0 pendant la recette, chacun dans une session neuve. Tout est fictif : entreprises, clients, pièces, comptes. Rien n'a été envoyé ni publié. Les numéros de téléphone sont inventés, mais certains peuvent exister : ne les appelez pas.

Pour un coup d'œil sans rien installer : [l'application et son site](apercus/application.png), [la version Android sur un téléphone virtuel](apercus/android.png), [l'atelier de vélos](apercus/atelier-velos.png), [le tableau de bord des comptes](apercus/comptes.png), [l'écran de recettes refait](apercus/ecran-recettes.png).

| Dossier | Demande | Rôles, dans l'ordre | À ouvrir |
|---|---|---|---|
| `application-complete/` | « Je veux une application fonctionnelle, un site qui présente mon activité et l'application disponible sur le web, sur Google Play et sur l'App Store. » | chef de produit → designer, développeur du serveur et juriste ensemble → développeur de l'application et développeur du site ensemble → testeur, sécurité, gardien et auditeur téléphone ensemble, avec leurs corrections → déployeur → vérificateur → corrections → déployeur → vérificateur | une seule fois, `npm run construire:web` ; ensuite `npm start`, et ouvrir l'adresse affichée : le site, puis `/app/` pour commander. La gestion demande un mot de passe à définir avant : voir son `README.md` |
| `atelier-velos/` | « Monte-moi une petite application de réservation pour un atelier de vélos fictif : une identité visuelle à elle, une page de réservation, son API. […] » | chef de produit → designer → développeur → sécurité, gardien, testeur, auditeur téléphone et juriste ensemble → développeur → les cinq recontrôlent → vérificateur → développeur → vérificateur | lancer `python3 atelier.py servir --port 0` et ouvrir l'adresse affichée |
| `systeme-comptable/` | « Je n'arrive plus à suivre les comptes de mon atelier. […] Monte-moi un vrai système […] Dis-moi aussi ce qui cloche. » | comptable → développeur → casseur et développeur, plusieurs allers-retours → vérificateur → développeur → vérificateur | `comptabilite/tableau-de-bord.html`, puis `comptabilite/a-valider.md` |
| `reservation-poterie/` | « Fais-la passer entre plusieurs mains […] Fais corriger ce qu'ils trouvent, puis revérifie. » | casseur, client mystère, auditeur téléphone, gardien et analyste ensemble → développeur → les cinq recontrôlent → développeur → vérificateur → développeur → vérificateur | `.fondateur/corrections.md` : vingt-deux défauts, qui les a corrigés, qui a recontrôlé |
| `defaut-corrige/` | « L'équipe dit qu'il est prêt. Fais-le contrôler par quelqu'un qui ne l'a pas fait. » | vérificateur → comptable et développeur → vérificateur | `.fondateur/corrections.md`, le plus court pour comprendre le cycle, puis `tableau.html` |
| `abonnement-cafe/` | « Je veux lancer l'abonnement décrit dans notes.md. Fais travailler ton équipe : une personne définit l'offre, une autre fait les calculs, une autre écrit […] » | chef de produit et analyste ensemble → rédacteur → vérificateur → les trois auteurs corrigent → vérificateur | `calculs.md` : l'abonnement perd de l'argent, et ce qui le sauverait |
| `prospection/` | « Dis-moi lesquelles de ces entreprises contacter, prépare les messages et fais-les relire par ton juriste […] » | prospecteur → juriste → prospecteur → relecteur → relecteur | `prospection.md`, puis `avis-juridique.md` |
| `ecran-recettes/` | « Rends cet écran aussi soigné et agréable qu'une belle application d'iPhone, au doigt aussi, sans copier une marque. » | session principale et vérificateur, trois passages | `index.html`, dans une fenêtre étroite, en clair et en sombre |
| `tournoi-petanque/` | « Samedi j'organise un tournoi de pétanque : les 14 équipes d'equipes.txt, 3 terrains […] » (hors catalogue) | session principale seule | `planning-petanque-affiche.pdf`, prêt à imprimer, et le même planning en tableur |

Vérifier qu'un exemple est bien la version contrôlée :

```bash
python3 fondateur/scripts/relais.py controle exemples/defaut-corrige
```

`tournoi-petanque/` répond « chaîne incohérente » : une demande courte ne lance pas d'équipe, donc il n'y a pas de notes à contrôler.

## Ce qui a été touché après coup

- **Livrables :** identiques à ceux de la session, sauf dans `application-complete/`. La version Android d'essai et son paquet de dépôt y pesaient plus de cent mégaoctets : ils sont retirés, et leurs empreintes restent dans `distribution/etat.md`. `relais.py controle` y signale donc une empreinte différente.
- **Notes de travail, dans `.fondateur/` :** les chemins de la machine d'essai sont raccourcis, et les captures que les rapports ne citent pas sont retirées pour alléger.
- **Retirés :** les dépendances (`node_modules`), les bases d'essai et l'application web construite de `application-complete/`. `npm run construire:web` télécharge les premières et reconstruit la dernière, en moins d'une minute à l'essai. Expo envoie alors ses propres statistiques d'usage ; `EXPO_NO_TELEMETRY=1` devant la commande l'évite.

Aucun secret dans ces dossiers : les mots de passe sont inventés pour les essais. La version Android d'essai était signée avec la clé publique du modèle Expo, qui n'est pas dans ces dossiers.

## Leurs limites

Chaque `.fondateur/03-verification.md` liste les réserves de l'équipe. Ces exemples montrent comment elle travaille : ils ne sont pas à mettre en ligne tels quels.

**`systeme-comptable/` n'est pas prêt à servir tous les mois.** Les comptes de novembre sont justes. Une relecture faite après, à l'aveugle, trouve quatre défauts graves pour la suite, que l'équipe n'avait pas vus :

- un mouvement de banque relié à la main l'est pour toujours : le suivant, au même libellé, part sur la même facture ;
- une vente payée en espèces au comptoir ne peut pas être dite payée ;
- un crédit de TVA est rappelé le mois suivant sans être déduit, puis n'est plus cité ;
- une facture à laquelle on ajoute un Siren ou une échéance sort des comptes. Le programme prévient, mais ne la compte plus.
