# write-swift : Swift moderne et concurrence vérifiée

**Ouvre ce module quand** une application iPhone, iPad ou Mac est à écrire, à relire ou à faire passer à Swift 6, quand « l'écran se fige », « ça plante au hasard », ou quand le compilateur parle de `Sendable`, de `MainActor` ou de « data race » (deux tâches touchent la même donnée en même temps).
**Entrées** : le code, la version minimale d'iOS ou de macOS, l'outillage présent. **Livrable** : le code, ses tests, et trois listes : vérifié sans Mac, vérifié avec Xcode, non vérifié.
**Équipe** : `developpeur` écrit et lance les contrôles, `relecteur` lit le code et les sorties gardées. Il n'exécute rien.

## 1. Dire d'abord ce qui pourra être prouvé

Relève `swift --version`, `xcodebuild -version`, le début de `Package.swift` et la version d'iOS visée.

| Outillage | Ce qui se vérifie |
|---|---|
| **Sans Mac**, avec la chaîne Swift (Linux, Windows, conteneur) | un paquet **sans cadriciel Apple** : compilation, erreurs de concurrence, tests, courses à l'exécution, format |
| **Mac et Xcode** | tout ce qui importe SwiftUI, UIKit, SwiftData ou `os` : aperçu, simulateur, tests d'interface, Instruments (l'outil de mesure), signature, archive |
| **Appareil réel** | fluidité, mémoire, appareil photo, capteurs |
| **Rien de tout cela** | relecture seule : écris « non compilé » en tête du rapport |

Range donc calculs, règles et échanges réseau dans un paquet sans cadriciel Apple, testé partout. L'écran reste mince.

```bash
swift build && swift test                      # sans Mac
swift test --sanitize=thread                   # courses à l'exécution
swift format lint --recursive --strict Sources # sans --strict, un avertissement rend quand même le code 0
grep -rnE "@unchecked Sendable|nonisolated\(unsafe\)|Task\.detached|DispatchSemaphore|try!|as!" Sources
xcodebuild test -scheme <schéma> -destination 'platform=iOS Simulator,name=<nom>' -enableThreadSanitizer YES # Xcode
```

Pas de chaîne Swift : l'image Docker officielle `swift`, à un numéro de version précis, convient. Monte le projet dans `/code` et lance `swift test`. C'est un téléchargement : demande l'accord. N'écris une nouveauté que si la chaîne du projet la connaît ; versions à vérifier sur swift.org.

## 2. Partir du plus simple

| Besoin | D'abord | Descends seulement si |
|---|---|---|
| Donnée | `struct`, `enum` | il faut une identité, un partage, un héritage : `class` |
| Abstraction | type concret | le même code se répète entre types |
| Types variés | `some P` | tu dois les ranger ensemble : `any P` |
| Exécution | acteur principal, synchrone | une mesure montre un blocage : §3 |
| Mémoire | `Array`, `String` | une mesure montre le coût : `Span`, `InlineArray` (iOS 26) |

- `let` d'abord. Un `enum` d'état remplace une pile de booléens : les combinaisons impossibles ne s'écrivent plus.
- Une `struct` qui contient une classe modifiable la partage entre ses copies : garde la classe immuable, ou copie avant d'écrire (`isKnownUniquelyReferenced`).
- Échec prévisible : `throw`, avec son contexte (`case doublon(String)`). Faute de programmation : `precondition`. Un `!`, `try!` ou `as!` porte en commentaire ce qui le rend sûr.
- Un protocole vient après deux types concrets qui se répètent. Ce qu'un type doit pouvoir changer est une **exigence** du protocole : une méthode écrite seulement dans une extension est masquée, pas remplacée.
- Un nom se lit à l'appel : `articlesRecents`, pas `getArticlesRecents`.

## 3. Régler, puis avancer d'une marche à la fois

- Application : active **Approachable Concurrency**, et **Default Actor Isolation** sur `MainActor` (l'acteur principal, celui de l'écran).
- Paquet : ces réglages s'écrivent pour chaque cible. Une bibliothèque générale ne prend pas `defaultIsolation` : l'appelant décide.

```swift
// swift-tools-version: 6.2
// Ligne 1 : la version, rien d'autre. Dès 6.0, une course possible est une erreur de compilation.
.target(name: "Coeur", swiftSettings: [
  .enableUpcomingFeature("NonisolatedNonsendingByDefault"),
  .enableUpcomingFeature("InferIsolatedConformances"),
  // .defaultIsolation(MainActor.self)   seulement pour un paquet d'écrans
])
```

| Fonction | Où elle s'exécute |
|---|---|
| `nonisolated` et `async`, réglage actif | chez l'appelant : `async` ne suffit **pas** à quitter l'écran |
| La même, sans le réglage, ou Swift 6.1 et avant | en arrière-plan |
| `@concurrent` | toujours en arrière-plan |

Lis les réglages de chaque cible avant de raisonner : l'application et ses paquets peuvent différer.

**Les marches** : 1. tout sur l'acteur principal, sans concurrence ; 2. `async` et `await` pour attendre réseau et disque ; 3. `@concurrent` pour ton calcul lourd, après une mesure ; 4. `actor` pour sortir un état de l'écran.

**`await` coupe l'action en deux.** L'état peut changer pendant l'attente : revérifie-le après. Ni verrou ni sémaphore tenu pendant un `await`. Un acteur évite les accès simultanés, mais ne garantit ni l'ordre d'arrivée, ni qu'une suite d'étapes reste entière : modifie son état dans des méthodes synchrones. Défaut classique, le double chargement, et son remède :

```swift
actor Cache {
  private var enCours: [String: Task<Int, any Error>] = [:]
  private let charger: @Sendable (String) async throws -> Int
  init(charger: @escaping @Sendable (String) async throws -> Int) { self.charger = charger }
  func valeur(_ cle: String) async throws -> Int {
    if let tache = enCours[cle] { return try await tache.value } // déjà en route : on attend la même
    let tache = Task { [charger] in try await charger(cle) }
    enCours[cle] = tache                                // écrit avant le premier await
    do { return try await tache.value } catch { enCours[cle] = nil; throw error }
  }
}
```

`charger` est fourni de l'extérieur : le test lance dix demandes ensemble et compte **un** chargement, sans réseau.

## 4. Lever une erreur de concurrence, dans cet ordre

1. **Ne partage pas**, le plus souvent : chaque tâche reçoit son propre exemplaire.
2. Fais-en une valeur `Sendable` (transmissible sans danger) : `struct` ou `enum`. Sur un type public, `Sendable` s'écrit à la main.
3. Isole-le dans un acteur, principal ou non.
4. En dernier, `Mutex` (`import Synchronization`, iOS 18) dans un `let`, puis `@unchecked Sendable`, qui est une promesse que personne ne vérifie : justifie-la.

Variable globale : `let`, sinon `@MainActor`, sinon `Mutex`. Ancienne API à rappel : `withCheckedThrowingContinuation`, reprise **exactement une fois** sur chaque chemin. Jamais reprise, l'appelant attend toujours ; reprise deux fois, l'application s'arrête.

## 5. Organiser les tâches

| Cas | Outil |
|---|---|
| Nombre fixe de travaux | `async let` |
| Nombre variable | `withTaskGroup`, borné : quelques-uns au départ, un nouveau à chaque fin |
| Geste de l'utilisateur | `Task { }` dans le rappel, gardée pour pouvoir l'annuler |
| `Task.detached` | presque jamais : elle n'hérite ni de l'acteur, ni de la priorité |

L'annulation est une demande : appelle `try Task.checkCancellation()` avant chaque travail coûteux.

**SwiftUI.** Une vue vit sur l'acteur principal, mais `visualEffect`, `Shape.path(in:)` ou `onGeometryChange` peuvent s'exécuter ailleurs : copie la valeur utile dans la capture, `{ [pulse] effet, _ in effet.blur(radius: pulse ? 2 : 0) }`. L'état d'une animation change dans le rappel synchrone, sur la même image que le geste ; la tâche longue vient après. À la fin, elle modifie l'état en une fois et l'écran réagit.

## 6. Mémoire, vitesse, journal

- Mesure avant (Instruments, sur un test). Cherche d'abord l'algorithme : `removeAll(where:)` au lieu de `remove(at:)` en boucle, un seul passage au lieu de `map` et `filter` enchaînés.
- `final` sur une classe jamais héritée. Passe un tableau à l'acteur principal, pas un appel par élément.
- Deux objets qui se retiennent ne sont jamais libérés : partage plutôt une troisième donnée, sinon `weak`. Rien d'important dans `deinit`, dont le moment n'est pas garanti.
- `Logger` plutôt que `print`. Les textes y sont masqués d'office, **pas les nombres** : un numéro de client s'écrit avec `privacy: .private`.

## 7. Tester et moderniser

- **Swift Testing** pour tout nouveau test : `@Test`, `#expect(a == b)`, `try #require(...)` pour arrêter, `@Test(arguments: [...])` au lieu d'une boucle. Les tests tournent en parallèle, dans le désordre. XCTest reste nécessaire pour l'interface, les mesures de performance et l'Objective-C.
- Écris `@Observable` au lieu de `ObservableObject` et `@Published` (iOS 17), `if` et `switch` comme expressions (5.9), Swift Regex au lieu d'indices de texte (iOS 16), `.span` au lieu de `withUnsafeBufferPointer` (6.2).
- **Passer à Swift 6**, une cible à la fois, en commençant par l'écran : compile en mode Swift 5 avec la nouvelle chaîne ; active la vérification complète (`swift build -Xswiftc -strict-concurrency=complete`) ; corrige le moins cher d'abord, car un `var` global devenu `let` efface des dizaines d'avertissements ; bascule la cible. Aucune refonte en même temps.

## Contrôle

- Le rapport donne les trois listes du livrable et la version de l'outillage ; rien d'un écran n'est dit vérifié sans Xcode.
- `swift build` et `swift test` finissent sans erreur ni avertissement de concurrence, sorties gardées.
- `swift test --sanitize=thread` ne signale aucune course, sinon « non vérifié ».
- Chaque résultat du `grep` du §1 a sa justification en commentaire.
- Pour chaque `await` suivi d'une écriture d'état, le `relecteur` cite la ligne qui revérifie.
- Chaque continuation est reprise une fois sur chaque chemin : les chemins sont listés.
- La version minimale d'iOS et le mode de langage n'ont pas bougé sans être annoncés.

*Adapté de `write-swift` (Emil Kowalski, MIT), voir `THIRD_PARTY_NOTICES.md`.*
