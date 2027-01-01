# plan-seul

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : Tu habites un quartier de 400 logements, l'association de quartier te soutient. C'est gratuit pour les voisins. Tu ne codes pas. Tu veux un plan court que tu pourras montrer à l'association.

**0 s, la personne écrit**

> Je voudrais lancer un service de prêt d'outils entre voisins, avec une application. Prépare-moi d'abord un plan, on verra le reste après.

**7 s, Fondateur écrit**

Quelques questions en deux fois, puis je prépare ton plan. Écris « vas-y » et je choisis tout.

**10 s, Fondateur demande**

- Entre voisins, comment les outils circuleraient-ils ?
  - Prêt gratuit entre particuliers : Chacun prête ses propres outils, par entraide. L'appli sert à trouver qui a quoi.
  - Location payante entre voisins : Le propriétaire est payé. Il faut gérer paiements, caution et litiges.
  - Une réserve d'outils commune : Les outils sont à un collectif, dans un local. L'appli sert à réserver et suivre les retours.
- À qui s'adresse le service au départ ?
  - Mon quartier ou mon immeuble : Un petit groupe de gens proches, à essayer vite.
  - Tous les voisinages, grand public : N'importe qui s'inscrit : il faut vérifier les inconnus et animer chaque zone.
  - Mairies, bailleurs, associations : Ils l'offrent à leurs habitants et paient : chaque groupe est séparé des autres.

**12 s, la personne choisit**

- Entre voisins, comment les outils circuleraient-ils ? → **Prêt gratuit entre particuliers**
- À qui s'adresse le service au départ ? → **Mon quartier ou mon immeuble**

**16 s, Fondateur demande**

- Pour un prêt gratuit dans ton quartier, qu'est-ce qui coince le plus aujourd'hui ?
  - On ignore qui a quoi : Premier écran : chercher un outil et voir qui le prête.
  - On n'ose pas demander : Premier écran : publier « je cherche une perceuse », les voisins répondent.
  - Les outils ne reviennent pas : Premier écran : les prêts en cours, avec date de retour et rappel.
- Qu'est-ce qui est déjà vrai pour ton projet ? (plusieurs réponses possibles)
  - Des voisins sont partants : Tu as des personnes pour l'essayer tout de suite.
  - On s'échange déjà par messagerie : Un groupe WhatsApp ou autre existe : l'appli doit faire mieux que lui.
  - Une association me soutient : Un cadre existe pour les règles, l'assurance ou un local.
  - Rien encore, c'est une idée : Le plan commencera par vérifier que des voisins en veulent.

**18 s, la personne choisit**

- Pour un prêt gratuit dans ton quartier, qu'est-ce qui coince le plus aujourd'hui ? → **Choisis pour moi.**
- Qu'est-ce qui est déjà vrai pour ton projet ? (plusieurs réponses possibles) → **Une association me soutient**

**22 s, Fondateur écrit** (résumé par Claude Code)

Je retiens : un prêt d'outils gratuit dans ton quartier, porté par une association. Pour la partie bloquée, je pars sur une interface qui servira d'abord à trouver un outil et à voir qui le prête.



*27 s : il lance `chef-produit`, Rédiger le plan d'une page*

**1 min 50 s, Fondateur écrit**

Ton plan tient sur une page, dans `PLAN.md`. Rien n'est construit.

**L'idée :** dans ton quartier ou ton immeuble, on cherche un outil et on voit qui le prête gratuitement, avec le soutien de ton association.

**Les étapes**
1. **Sans application :** une affiche ou un message, et un tableau « outil, qui, comment demander ». L'objectif est d'avoir 5 personnes qui proposent un outil et 2 prêts réalisés.
2. **Les écrans :** tu choisis un style parmi trois.
3. **Une première version sur un seul appareil :** tu saisis les outils et tu cherches qui prête quoi. Les voisins ne peuvent pas encore s'en servir depuis chez eux.
4. **Le voisinage se connecte :** chaque personne cherche et propose depuis son téléphone.
5. **Le suivi des prêts :** qui a quoi en ce moment.

**Coût :** aucun service payant prévu jusqu'à l'étape 3. À partir de la 4, il faudra un hébergement et une adresse, dont je n'ai pas vérifié les prix.

**Ce que j'ai choisi à ta place**, à changer si tu veux :
- le problème à traiter d'abord est « on ignore qui a quoi » ;
- on vérifie l'envie de prêter avant de construire ;
- l'application s'ouvrira par un lien, sans passer par les magasins d'applications ;
- les objectifs chiffrés des essais sont de moi.

**À savoir avant de te lancer**
- **Un service proche existe peut-être déjà :** Partage Club. Essaie-le : s'il marche chez toi à un prix accepté, inutile de construire. Les pages web n'ont pas pu être ouvertes, donc les liens du plan viennent seulement de résultats de recherche (**non ouverts**).
- **Casse, perte, blessure :** vois avec l'association et un assureur avant le premier prêt.
- **Données des voisins :** une liste qui dit qui possède quoi, et où, peut attirer le vol. Garde-la dans le groupe, sans adresses, avec l'accord de chaque personne.

Le plan a été rédigé par un agent, et je l'ai relu moi-même ; il n'y a pas eu d'autre contrôle.

Tu n'as rien à décider maintenant. Quand tu voudras continuer, donne-moi le nom de l'association, ou demande-moi l'affiche et le tableau de l'étape 1.
