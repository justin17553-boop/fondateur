# Sécurité

## Signaler un problème

Utilisez l'onglet *Security* de ce dépôt, puis *Report a vulnerability* : le message reste privé. Si ce bouton n'apparaît pas, ouvrez un ticket qui demande un contact privé, sans décrire le problème.

Décrivez la demande faite à Fondateur, ce qui s'est passé et le risque. N'envoyez aucun secret, même périmé.

Seule la dernière version reçoit des corrections.

## Ce qui nous intéresse en premier

- un script du paquet qui écrit hors de l'endroit annoncé, ou qui envoie une donnée sans le dire ;
- une consigne qui pousse Claude à publier, payer, supprimer ou envoyer sans accord ;
- un texte lu dans un fichier ou une page, que Fondateur suivrait comme un ordre ;
- une page ou un programme qui réussirait à écrire dans le code par la fenêtre de retouche, sans passer par vous ;
- un agent qui dispose d'un droit de trop.

## Ce que le paquet exécute

Fondateur contient des textes, huit scripts lisibles et le code de la fenêtre de retouche. Ils sont dans `fondateur/skills/fondateur/scripts/`. Six scripts n'ont aucune dépendance ; `controle_web.mjs` et `maquettes.mjs`, qui regardent une page, se servent de Playwright s'il est déjà installé, et ne l'installent pas. Aucun fichier du plug-in ne contient de commande qui télécharge ou installe : un outil absent vous est demandé. Le tableau « [Ce qu'il lit, écrit et lance](fondateur/README.md#ce-quil-lit-écrit-et-lance) » de la notice dit ce que chacun lit et écrit. `retoucher.py` ouvre un serveur sur votre machine seule (`127.0.0.1`), le temps de la fenêtre. Écrire demande toujours sa clé, tirée au hasard. Lire la demande aussi, sauf quand le navigateur n'accepte pas les cookies : un autre programme de votre machine pourrait alors lire le projet pendant ce temps. À part ses notes et ses copies de sauvegarde, rangées dans `.fondateur/` et dans un dossier temporaire privé, il n'écrit jamais dans un fichier caché, à travers un lien ou hors du projet, et il ne sert aucun de ces fichiers. Quand le projet a son propre serveur (React, Vue, Svelte, Astro, Next), la page passe par lui : c'est ce serveur qui décide de ce qui se lit. Comme avec tout serveur de développement, le code de la page montrée s'exécute : ses requêtes partent, et il peut lire les fichiers non cachés du projet. N'ouvrez pas dans la fenêtre un projet reçu d'un inconnu. Vos permissions Claude restent la vraie barrière : relisez une commande avant de l'accepter.

Avant d'installer un skill, celui-ci compris, vous pouvez lire ses fichiers. Vous pouvez aussi comparer l'empreinte du ZIP à celle de [`dist/`](dist/). Une analyse automatique, SkillSpector, note la 1.2.1 31 sur 100, risque moyen, « à installer en connaissance de cause » ; zéro serait sans alerte. Elle n'a lu 10 fichiers qu'en partie. Chaque alerte est expliquée dans [`recette/preuves/1.2.1/analyse-securite.txt`](recette/preuves/1.2.1/analyse-securite.txt).
