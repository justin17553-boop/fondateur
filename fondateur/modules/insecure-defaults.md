# insecure-defaults : ce qui se passe quand un réglage manque

**Ouvre ce module quand** on demande « et si j'oublie un réglage ? », « le mot de passe par défaut est encore là ? », « on peut le mettre en service comme ça ? », ou avant de livrer un projet qui a des clés, des comptes, des options ou un fichier de configuration.
**Entrées** : le code et les fichiers de déploiement que l'utilisateur possède, la liste des réglages attendus. **Livrable** : les valeurs de repli dangereuses prouvées ligne par ligne, leurs corrections, et le tableau des refus vérifiés sur une copie locale.
**Équipe** : `securite` lit et juge, `developpeur` corrige et écrit les essais, `contre-verificateur` rejuge chaque constat. Les deux juges ne lancent rien : `gardien`, à défaut le PDG, joue les essais sur la copie et leur donne les sorties.

Une **valeur de repli** est celle que le programme prend quand le réglage est absent. La question n'est pas « y a-t-il une valeur écrite ? » mais « le programme **tourne**-t-il avec ? ». Un programme qui s'arrête faute de clé est bien fait.

## 1. Reconnaître les deux formes

- **Configurable** : un réglage est lu, avec un repli.
- **Inconditionnelle** : la valeur dangereuse est écrite dans le code, sans réglage. C'est environ la moitié des cas. « Aucune variable manquante » n'est pas une raison de l'écarter.

```
continue avec une valeur connue      s'arrête : c'est ce qu'on veut
os.environ.get("CLE", "x")           os.environ["CLE"]
process.env.CLE || "x"               if (!process.env.CLE) throw new Error("CLE manquante")
ENV.fetch("CLE", "x")                ENV.fetch("CLE")
${CLE:-x}   default = "x"            ${CLE:?CLE manquante}
```

## 2. Chercher dans six familles

| Famille | Signale | Laisse |
|---|---|---|
| Secret de repli | une valeur connue sert à signer, chiffrer, ouvrir une session ou fabriquer un jeton | valeur tirée au hasard à chaque démarrage, clé de cache |
| Compte par défaut | un mot de passe écrit permet d'entrer, y compris le compte administrateur créé au premier lancement | compte désactivé ou à mot de passe à changer, exemple de documentation, jeu de test |
| Protection éteinte par défaut | sans réglage, le contrôle est coupé : `REQUIRE_AUTH` à `'false'`, `DEBUG` à `'true'` | l'absence de réglage ferme l'accès |
| Chiffrement faible | MD5 ou SHA-1 pour un mot de passe, DES, mode ECB, `Math.random()` pour un jeton | somme de contrôle, clé de cache, tirage sans enjeu |
| Accès trop large | fichier sensible modifiable par tous (`0o666`), stockage public, toute origine acceptée avec les cookies | ressource publique voulue et expliquée |
| Détails internes montrés | trace d'erreur ou message de la base dans la réponse au visiteur | détails dans le journal seul |

Lis la **valeur**, pas le nom : `REQUIRE_AUTH` à `'false'` n'exige rien. Commence par la fonction maison qui lit les réglages (`lireReglage("X", "repli")`) : c'est là que sont les vrais cas. Regarde aussi Dockerfile, `docker-compose`, fichiers d'intégration continue. Essaie chaque motif de recherche sur une ligne connue : un motif qui ne trouve jamais rien ressemble à un résultat propre.

## 3. Chercher à écarter chaque candidat

Par défaut, un candidat est **écarté**. Il devient un constat s'il passe ces étapes, dans l'ordre :

1. **Ce fichier tourne-t-il en service ?** Test, exemple, code mort : écarté.
2. **La valeur dangereuse est-elle celle qui s'applique ?** Forme configurable : suis le code sans le réglage. Il s'arrête : écarté. Forme inconditionnelle : cette étape n'écarte rien.
3. **Est-elle vraiment dangereuse ici ?** Relis la colonne « Laisse ».
4. **Atteint-elle une décision de sécurité ?** Cite `fichier:ligne` de l'endroit où elle sert. Lue mais jamais utilisée : écarté.
5. **Le déploiement fournit-il toujours le réglage ?** Cette étape n'écarte jamais, elle fixe la gravité : toujours, on l'abaisse ; jamais, critique ; parfois, gravité entière avec les environnements qui l'oublient ; inconnu, traite comme exposé et dis quel fichier manquait.

Piste interrompue : écris « non établi » et ce qui a bloqué.

## 4. Corriger par cause, pas par ligne

| Cause | Correction |
|---|---|
| Secret ou compte écrit | arrêt au démarrage s'il manque ; une valeur déjà publiée ou versionnée est à **changer**, l'effacer du fichier ne suffit pas |
| Protection éteinte | valeur sûre par défaut. Une valeur mal écrite doit fermer aussi : n'ouvre que sur le mot exact |
| Chiffrement | bcrypt ou Argon2 pour les mots de passe, AES-GCM pour chiffrer, `secrets.token_urlsafe()` ou `crypto.randomUUID()` pour un jeton |
| Accès | `0o600`, stockage privé, liste d'origines nommées |
| Détails montrés | message neutre et numéro de suivi, trace dans le journal |

```python
manquants = [n for n in ("CLE_SESSION", "URL_BASE") if not os.environ.get(n)]
if manquants:
    raise SystemExit("Réglages manquants : " + ", ".join(manquants))   # les noms, jamais les valeurs
```

## 5. Vérifier les refus attendus

Sur une copie locale, avec des comptes et des clés fictifs. `developpeur` écrit ces essais, `gardien` les joue avant et après la correction. Joue aussi le **cas permis** : un refus partout ne prouve rien.

| Essai | Refus attendu | Cas permis |
|---|---|---|
| démarrer sans un secret obligatoire | arrêt, code différent de zéro, nom du réglage affiché | démarre avec un secret fictif |
| démarrer sans les réglages facultatifs | l'accès reste fermé | un compte valide entre |
| réglage mal écrit (`REQUIRE_AUTH=oui`) | accès fermé, ou arrêt | la valeur exacte fonctionne |
| page protégée sans session | 401 ou renvoi vers la connexion | 200 avec une session |
| compte A demande la fiche du compte B | 403 ou 404, aucune donnée de B | A lit la sienne |
| ancien compte d'installation | connexion refusée | un compte créé ensuite entre |
| appel depuis une origine non prévue (`http://autre.test`) | aucun en-tête ne l'autorise | l'origine prévue passe |
| erreur provoquée par un champ vide | message neutre, trace dans le journal seul | la saisie correcte aboutit |

## 6. Rendre compte

Nombre par gravité, avec les deux formes séparées : elles n'ont ni le même remède ni la même urgence. Puis les constats (valeur masquée si c'est un secret), les corrections groupées par cause, la couverture par famille, et la liste des candidats écartés avec l'étape et la raison. « Rien trouvé » veut dire « ces recherches n'ont rien trouvé ». Une recherche interrompue, ou qui n'a lu aucun fichier, n'est pas un résultat. Les secrets restés dans l'historique du dépôt demandent un outil dédié, à installer avec accord.

## Contrôle

- Chaque constat cite deux lignes : celle de la valeur et celle où elle sert.
- Chaque constat porte le jugement de `contre-verificateur`, et chaque candidat écarté l'étape qui l'a écarté.
- Sans le réglage obligatoire, la copie ne démarre pas : code de retour et message sont montrés.
- Chaque essai du tableau 5 a ses deux résultats observés, ou « non essayé » avec la raison.
- Les six familles figurent dans la couverture, avec le nombre de fichiers lus ou « non cherchée ».
- Aucune valeur de secret n'apparaît dans le rapport ni dans les sorties d'essai.

*Adapté de `insecure-defaults` (Trail of Bits), traduit et condensé. Ce fichier reste sous licence CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/deed.fr), voir `THIRD_PARTY_NOTICES.md`.*
