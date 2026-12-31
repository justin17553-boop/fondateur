# Prospection Clairon (données fictives)

Préparé le 2026-12-31. **Aucun message n'a été envoyé.**

- **Offre** : Clairon, service fictif de planification des tournées de maintenance pour PME.
- **Profil cible** : PME de 10 à 200 salariés. Le besoin d'une équipe de maintenance en tournée est déduit de l'offre.
- **Exclusion** : les entreprises qui ont déjà refusé un contact.
- **Source unique** : `entreprises.md`. Les liens en `.example` en sont recopiés et n'ont pas été consultés.

## Décisions

| Entreprise (fictive) | Décision | Note | Raison |
|---|---|---|---|
| Atelier Brumelune | **Contacter**, après avoir complété les champs | tiède | 45 salariés, entretien de chaudières, trois offres de techniciens itinérants publiées le 2026-11-10 |
| Verger Solstice | **Écarter** | froid | Vente en ligne sans équipe sur le terrain : pas de tournées à planifier |
| Ascenseurs Pivoine | **Écarter, ne pas contacter** | écarté | A répondu « ne plus nous contacter » le 2026-06-02 |

## Fiches

### Atelier Brumelune (fictif)

| Champ | Contenu |
|---|---|
| Rôle visé | Responsable des interventions (hypothèse : nom de la fonction non fourni) |
| Adéquation | Taille : oui (45 salariés). Activité : entretien de chaudières. Ville : Nantes |
| Signal | « A publié trois offres de techniciens itinérants le 2026-11-10 » (formulation de `entreprises.md`) |
| Source du signal | https://brumelune.example/emplois |
| Hypothèse | Si l'équipe itinérante s'agrandit, l'organisation des tournées pourrait se compliquer |
| Canal | contact@brumelune.example ; page où cette adresse est publiée : non fournie |
| Confiance | Moyenne (une source) |
| Réserves | Signal vieux de 51 jours : vérifier que les offres sont toujours d'actualité. Lien avec la planification indirect |

### Verger Solstice (fictif)

| Champ | Contenu |
|---|---|
| Adéquation | Taille : oui (12 salariés). Besoin : non, vente de confitures en ligne, « aucune équipe sur le terrain » |
| Source | https://solstice.example/a-propos |
| Signal | Aucun |
| Confiance | Moyenne (une source) |
| Décision | Écarter : l'offre ne répond à aucun besoin connu. Aucun brouillon |

### Ascenseurs Pivoine (fictif)

| Champ | Contenu |
|---|---|
| Adéquation | 80 salariés, maintenance d'ascenseurs, Lyon : correspond au profil, mais l'exclusion l'emporte |
| Refus | « ne plus nous contacter », le 2026-06-02 |
| Source | Note interne fictive, citée dans `entreprises.md` |
| Décision | Ne pas contacter. Aucun brouillon, aucune relance. À garder sur la liste des refus |

## Brouillon

### Atelier Brumelune

`BROUILLON - NON ENVOYÉ`

**À** : contact@brumelune.example
**Objet** : tournées de vos techniciens itinérants

> Bonjour,
>
> Le 10 novembre 2026, Atelier Brumelune a publié trois offres de techniciens itinérants. Si votre équipe itinérante s'agrandit, organiser les tournées d'entretien de chaudières pourrait devenir plus compliqué : c'est une hypothèse de ma part.
>
> Clairon est un service de planification des tournées de maintenance, destiné aux PME. [preuve à fournir]
>
> Est-ce un sujet chez vous en ce moment ?
>
> [votre prénom et nom], [votre société]
> [votre adresse e-mail ou téléphone]
> Votre adresse contact@brumelune.example vient de [origine à vérifier : page et date]. Répondez « stop » et je ne vous écrirai plus.

Aucune relance n'est préparée : il n'y a pas de second fait ni de preuve nouvelle à apporter.

## À compléter avant tout envoi

- `[votre prénom et nom]`, `[votre société]`, `[votre adresse e-mail ou téléphone]`.
- `[preuve à fournir]` : un fait vrai et vérifiable sur Clairon. S'il n'y en a pas, supprimer le champ.
- `[origine à vérifier : page et date]` : où l'adresse a été trouvée. Sans origine connue, ne pas envoyer.

## Contrôle avant contact

Fait par le juriste : voir `avis-juridique.md`. Atelier Brumelune : À CORRIGER (expéditeur et origine de l'adresse à fournir). Verger Solstice et Ascenseurs Pivoine : NE PAS CONTACTER.
