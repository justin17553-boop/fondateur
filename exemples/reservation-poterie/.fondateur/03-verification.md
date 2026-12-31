---
role: verificateur
execution: agent
entrees: .fondateur/02-realisation.md, .fondateur/corrections.md
candidat: 57b3c53b909cd53d
statut: conforme
---
| Critère | Résultat | Preuve |
|---|---|---|
| C1 | réussi | 5 rafales de 20 POST sur 4 places : 4 réponses 201, 16 réponses 409, 4 en base ; original : 20 réponses 201. Un seul processus essayé. |
| C2 | réussi | GET et DELETE : 401 sans, faux ou Bearer, 200 avec le bon ; fichiers non servis ; démarrage refusé à 0 et 11 caractères et avec la phrase d'exemple. |
| C3 | réussi | Requêtes brutes, JSON piégés, 50 Mo (413) : serveur vivant ; saisies invalides refusées. |
| C4 | réussi | Balise img onerror affichée en clair côté client et atelier (Chrome). |
| C5 | réussi | Envoi, confirmation, complet, doublon, champ, 503, 502, coupure joués ; double appui : 1 POST ; réponse perdue sur la dernière place confirmée au renvoi. |
| C6 | réussi | 320 à 1440 px sans débordement, cibles 44 px, champs 16 px, contraste minimal 6,38 ; aucun lecteur d'écran réel. Réserve N5 (D22). |
| C7 | réussi | kill -9 puis numéro 3 ; 6 fichiers abîmés : 503, intacts ; mode 600 ; ancien format converti. |
| C8 | réussi | Infos pratiques et mention avec [à compléter] ; sans validation juridique. |

## Défauts
D1 à D21 corrigés et rejoués. D22 (N5, mineur) : à 320 px avec un texte à 17 px, « Places » et « Restantes » coupés d'une lettre.
Non vérifié : vrai téléphone, lecteur d'écran, Safari, Firefox, règles axe, disque plein réel, HTTPS, Node 18, deux serveurs sur le même fichier.
Incident : au premier passage, un POST fictif est parti vers un autre service qui occupait le port 3000.
## Verdict
conforme
