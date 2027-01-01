# precis

Une conversation de la recette, jouée avec le paquet `e860071b8e1d…`. La personne est simulée par Claude d'après cette fiche : Tu entraînes des enfants à la course. Ta demande est complète, tu n'as rien à ajouter.

**0 s, la personne écrit**

> Fais-moi un compteur de tours de piste : une seule page HTML, un gros bouton « + », un bouton « annuler le dernier », une remise à zéro qui demande confirmation, le nombre lisible de loin. Fond clair, en français, sans rien à installer.

*28 s : premier fichier du produit, `compteur-tours.html`*

**52 s, Fondateur écrit**

Le compteur est écrit et le parcours répond comme prévu ; j'ajuste les petits écrans, où il faut encore un peu défiler, avant de le faire contrôler.

*1 min 22 s : il lance `verificateur`, Vérifier le compteur de tours*

**1 min 23 s, Fondateur écrit**

Tu peux déjà l'essayer : ouvre `compteur-tours.html` d'un double-clic. Un contrôle indépendant tourne encore.

**7 min 27 s, Fondateur écrit**

Je rends la sauvegarde du compte plus fiable (un rechargement rapide pouvait perdre un tour), puis je rejoue les essais, que je dois adapter à ce changement.

**7 min 46 s, Fondateur écrit**

Le défaut relevé au contrôle (nombre à trois chiffres un peu petit sur téléphone) est corrigé, et la sauvegarde est plus fiable. Le contrôle rejoue la nouvelle version : recharge la page pour l'avoir.

**9 min 31 s, Fondateur écrit**

Ton compteur est prêt : ouvre **`compteur-tours.html`** d'un double-clic, il n'y a rien à installer.

- **« + »** : ajoute un tour. Garder la touche Entrée enfoncée n'en compte qu'un.
- **Annuler le dernier** : retire un tour à chaque appui, sans descendre sous zéro.
- **Remise à zéro** : demande « Non, garder » ou « Oui, effacer ». Une fois effacé, le compte ne se récupère pas.
- **Le nombre** : très grand, sur fond clair. Il reste en mémoire si tu fermes la page, et va jusqu'à 9999.

Un contrôle indépendant dans Chrome l'a jugé conforme, après correction du nombre à trois chiffres, un peu trop petit sur téléphone. Si tu as essayé la toute première version, ton compte repart de 0.

À savoir :
- Si la page est rechargée dans la fraction de seconde qui suit un appui, ce dernier tour peut être perdu. Après un dixième de seconde, aucune perte constatée aux essais.
- Je ne l'ai pas essayé sur un vrai téléphone, ni dans Safari ou Firefox, ni en plein soleil. Avant de t'y fier sur la piste, compte quelques tours sur ton appareil, ferme la page et rouvre-la.

Pour changer toi-même les textes ou les couleurs, la fenêtre de retouche est ouverte, sur cet ordinateur seulement : http://127.0.0.1:42794/?cle=clé-retirée. Les changements sont enregistrés aussitôt.
