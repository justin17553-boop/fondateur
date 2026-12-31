# Prospection

Résultat par défaut : des fiches qualifiées et des **brouillons**. Aucun message n'est envoyé, aucun contact ajouté dans un outil, aucune séquence programmée. Un envoi réel demande une validation humaine message par message, dans l'outil de l'utilisateur.

**Avant de continuer :** relis la liste des skills de la session. Si `prospecting`, `cold-email` ou `copywriting` y figure, même sous un préfixe (`prospecting:prospecting`), charge avec l'outil Skill celui qui sert ici. Les règles de cette page priment.

## 1. Cadrer

- **Offre** : problème résolu, pour qui, preuve disponible.
- **Profil cible** : secteur, taille, zone, situation qui rend l'offre utile maintenant.
- **Exclusions** : clients actuels, concurrents, refus déjà exprimés.
- **Objectif du message** : une seule action, facile à accepter.

S'il manque l'offre, retiens une hypothèse visible ou pose cette seule question.

## 2. Sourcer

Sources permises : documents de l'utilisateur, site public de l'entreprise, registre officiel, presse, offres d'emploi publiques. Note le lien et la date de consultation.

Ne fais pas : contourner une connexion ou une protection, aspirer un réseau social, utiliser une base sans origine claire, deviner une adresse, collecter une donnée personnelle inutile, déduire une donnée sensible (santé, opinion, religion, difficultés financières).

Entreprises fictives : n'effectue aucune recherche, utilise uniquement les données fournies, marque « fictif » et garde des adresses en `.example`.

## 3. Qualifier

Une fiche par entreprise :

| Champ | Contenu |
|---|---|
| Entreprise, rôle visé | nom de fonction plutôt que de personne si la personne n'est pas utile |
| Adéquation | critères du profil remplis ou non |
| Signal | fait daté qui explique « pourquoi maintenant », avec source |
| Hypothèse | ce que tu supposes de leur besoin, marqué comme hypothèse |
| Confiance | haute (deux sources ou source officielle), moyenne (une), basse (indice) |
| Décision | prioritaire (« chaud » dans `modules/prospecting.md`), à creuser (« tiède »), écarter (« froid » ou « écarté »), avec la raison |

Un critère d'exclusion suffit pour écarter. Écarter est un bon résultat : ne force pas un message pour atteindre un nombre. Si l'utilisateur demande un brouillon pour chaque entreprise, rédige-le et signale la faible adéquation, sauf pour celle qui a déjà refusé d'être contactée.

## 4. Rédiger

Structure en 60 à 120 mots : fait précis sur eux → problème probable, au conditionnel → apport de l'offre → une question simple. Objet court et exact.

- Chaque brouillon doit perdre son sens si l'on change le nom de l'entreprise.
- Pas de faux « suite à notre échange », pas de fausse urgence, pas de compliment creux, pas de résultat client inventé.
- Identité de l'expéditeur claire. Possibilité simple de refuser.
- Champs inconnus entre crochets : `[votre nom]`, `[preuve à fournir]`.

Marque chaque message `BROUILLON - NON ENVOYÉ`.

## 5. Vérifier

- Chaque fait cité est dans la fiche avec sa source.
- Aucun message identique à un autre au nom près.
- Exclusions et refus respectés.
- Aucun outil d'envoi n'a été appelé.

## Avant un envoi réel

À rappeler si l'utilisateur veut envoyer : base légale et information des personnes, droit d'opposition, liste des refus à jour, règles du pays du destinataire (RGPD et règles nationales en Europe, avec accord préalable même entre professionnels en Allemagne et en Autriche, CAN-SPAM aux États-Unis, LCAP au Canada). Ce rappel ne remplace pas un avis juridique.

## Modules

Ouvre ceux dont le cas correspond à la demande, un à trois en général. En équipe, donne leur chemin au rôle qui les applique.

| Fichier de `modules/` | Quand |
|---|---|
| `prospecting.md` | trouver, noter et classer des entreprises |
| `cold-email.md` | premier message, relance, objet |
| `customer-research.md` | comprendre ce que ces clients cherchent |
| `sales-enablement.md` | fiche, présentation, réponses aux objections |

*Échelle de confiance et garde-fous adaptés de Marketing Skills (MIT), voir `THIRD_PARTY_NOTICES.md`.*
