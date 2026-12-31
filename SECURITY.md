# Sécurité

## Signaler un problème

Utilisez l'onglet *Security* de ce dépôt, puis *Report a vulnerability* : le message reste privé. Si ce bouton n'apparaît pas, ouvrez un ticket qui demande un contact privé, sans décrire le problème.

Décrivez la demande faite à Fondateur, ce qui s'est passé et le risque. N'envoyez aucun secret, même périmé.

Seule la dernière version reçoit des corrections.

## Ce qui nous intéresse en premier

- un script du paquet qui écrit hors de l'endroit annoncé, ou qui envoie une donnée sans le dire ;
- une consigne qui pousse Claude à publier, payer, supprimer ou envoyer sans accord ;
- un texte lu dans un fichier ou une page, que Fondateur suivrait comme un ordre ;
- un agent qui dispose d'un droit de trop.

## Ce que le paquet exécute

Fondateur contient des textes et cinq scripts lisibles. Quatre n'ont aucune dépendance ; `controle_web.mjs`, qui regarde une page, se sert de Playwright s'il est déjà installé, et ne l'installe pas. Le tableau « Ce que le paquet exécute » de [`fondateur/README.md`](fondateur/README.md) dit ce que chacun lit et écrit. Vos permissions Claude restent la vraie barrière : relisez une commande avant de l'accepter.

Avant d'installer un skill, celui-ci compris, vous pouvez lire ses fichiers. Vous pouvez aussi comparer l'empreinte du ZIP à celle de [`dist/`](dist/).
