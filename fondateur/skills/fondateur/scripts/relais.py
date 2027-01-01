#!/usr/bin/env python3
"""Empreinte d'un livrable, suivi des défauts entre rôles et des demandes ajoutées en route, contrôle de la chaîne de relais. Aucune dépendance.

  relais.py empreinte <projet>        affiche l'empreinte des fichiers du projet
  relais.py etat      <projet>        lots, demandes et défauts ouverts, questions sans réponse, prochain geste
  relais.py controle  <projet>        vérifie .fondateur/ avant la livraison

Suivi d'un défaut dans .fondateur/corrections.md. Les champs « nom : valeur » sont lus sur l'entrée standard.
  relais.py constat   <projet>        de, a, gravite (grave ou mineur), constat, preuve, correction ; critere facultatif. Affiche D1, D2…
  relais.py reponse   <projet> D1…    par, correction : ce que le rôle responsable a changé
  relais.py rejeu     <projet> D1…    par, resultat (réussi, échec ou bloqué), preuve : nouveau contrôle, par un autre que le correcteur
  relais.py decision  <projet> D1…    par, decision, raison : le PDG tranche un défaut qui ne sera pas corrigé

Suivi d'une demande ajoutée ou changée en cours de travail, dans .fondateur/demandes.md.
  relais.py demande   <projet>        pour (un ou plusieurs rôles), demande (mot pour mot, en dernier : tout ce qui suit en fait partie) ;
                                      genre (ajout, changement ou correction), lot et critere facultatifs. Affiche M1, M2…
  relais.py suite     <projet> M1…    par, etat (faite, reportée, refusée ou « remplacée par M5 »), preuve : où cela se voit, ou la raison
Un rôle qui ne lance pas de commande écrit « M1 : faite, <où cela se voit> » dans sa note de lot : elle est lue.

Plusieurs à la fois : des blocs séparés par une ligne « --- » (de, a et pour valent pour les suivants),
ou plusieurs numéros, D1 D2 D3, avec un bloc pour tous ou un bloc par numéro. Tout est enregistré, ou rien.

Trois essais au plus par défaut : ensuite, seule une décision le ferme. Un contrôle « bloqué » n'a pas pu tourner :
il ne compte ni comme une réussite ni comme un essai manqué, et le défaut reste ouvert.
Codes de retour : 0 correct, 1 chaîne incohérente ou verdict non conforme, 2 mauvais usage, champ manquant ou fichier illisible.
"""
import difflib
import hashlib
import os
import re
import shlex
import sys
import time
import unicodedata
from pathlib import Path

# Dépendances installées et caches d'outils : ils changent à chaque lancement sans changer le livrable.
IGNORES = {".fondateur", ".git", ".DS_Store", "node_modules", "__pycache__", ".venv", "venv", ".pytest_cache",
           ".mypy_cache", ".ruff_cache", ".next", ".nuxt", ".svelte-kit", ".turbo", ".expo", ".dart_tool", ".gradle"}
STATUTS = {"02-realisation.md": {"pret", "bloque"}, "03-verification.md": {"conforme", "non-conforme"}}
FONDATEUR = Path(__file__).resolve().parent.parent
ROLES = {p.stem for p in (FONDATEUR / "agents").glob("*.md")}


def arreter(erreur):
    if not isinstance(erreur, PermissionError):
        raise erreur  # un dossier illisible ne doit pas être ignoré en silence
    print(f"ATTENTION dossier illisible, hors de l'empreinte : {erreur.filename}", file=sys.stderr)  # accès refusé : la base d'un conteneur, par exemple


def lister(racine):
    """Fichiers et liens du projet. Un lien vers un dossier n'est pas suivi, mais il compte comme une entrée."""
    trouves = []
    for dossier, sous, noms in os.walk(racine, onerror=arreter):
        for s in list(sous):
            if s in IGNORES:
                sous.remove(s)
            elif os.path.islink(os.path.join(dossier, s)):
                sous.remove(s)
                noms.append(s)
        trouves += [Path(dossier, n) for n in noms if n not in IGNORES and not n.endswith(".pyc")]
    return sorted(trouves, key=lambda p: p.relative_to(racine).as_posix())


def condensat(chemin):
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.digest()


def empreinte(racine):
    total = hashlib.sha256()
    nombre = 0
    fichiers = lister(racine)
    if len(fichiers) > 1:  # le plan et la note de reprise changent à chaque étape sans changer le produit ; seuls, ce sont eux le livrable
        fichiers = [f for f in fichiers if f not in (racine / "PLAN.md", racine / "REPRISE.md") and racine / "maquettes" not in f.parents] or fichiers
    for f in fichiers:
        if f.is_symlink():
            # La cible compte aussi : elle peut changer sans que le lien bouge.
            cible = condensat(f) if f.is_file() else b""
            contenu = hashlib.sha256(b"lien:" + os.fsencode(os.readlink(f)) + b"\0" + cible).digest()
        elif f.is_file():
            contenu = condensat(f)
        else:
            continue
        total.update(os.fsencode(f.relative_to(racine).as_posix()) + b"\0" + contenu)
        nombre += 1
    return total.hexdigest()[:16], nombre


def liens_sortants(racine):
    return [f"{f.relative_to(racine).as_posix()} -> {os.readlink(f)}, à livrer avec lui"
            + (" ; l'empreinte ne couvre pas le contenu de ce dossier" if f.is_dir() else "")
            for f in lister(racine) if f.is_symlink() and not f.resolve().is_relative_to(racine)]


def entete(texte):
    """Champs de l'en-tête, ou None s'il est absent ou non fermé. La première valeur d'un champ fait foi."""
    lignes = texte.lstrip("\ufeff").splitlines()
    if not lignes or lignes[0].strip() != "---":
        return None
    champs = {}
    for l in lignes[1:]:
        if l.strip() == "---":
            return champs
        if not l.strip() or l[0] in " \t-#":
            continue  # ligne vide, commentaire ou suite d'une valeur
        m = re.match(r"([\w-]+)\s*:(.*)", l)
        if not m:
            return None  # le corps du texte a commencé
        champs.setdefault(m[1], m[2].split(" #")[0].strip(" \t\"'`"))
    return None


def simple(texte):
    t = "".join(c for c in unicodedata.normalize("NFD", texte) if not unicodedata.combining(c))
    return t.lower().strip(" \t\u00a0*_`~\"'«»[](){}:.-")


# Vocabulaire demandé au vérificateur : « réussi », « échec », « non vérifié », « non rejoué, réussi sur <empreinte> ».
# Un « réussi » accompagné d'autre chose est cité, à relire : le script ne cherche pas à en deviner le sens.
BON = r"(?:reussi(?:e?s?|t|ssent)|ok|conformes?|pass(?:ed)?)\b"
ISSUES = {
    "échec": r"[❌✗✘✖✕🔴]|(?:en )?(?:echec|echoue\w*)\b|(?:rate[es]*|nok|ko|non[ -]conforme|fail\w*)\b"
             r"|non[ -]rejoue\w*\W+(?:en )?(?:echec|echoue|ko)\b|" + BON + r"\s*(?:❌|(?:→|->|puis)\s*(?:en )?echec\b)",
    "partiel": r"(?:" + BON + r"\s*\(?)?(?:partiel\w*|en partie)\b",
    "réussi": r"(?:[✅✔✓]\ufe0f?\s*(?:" + BON + r")?|" + BON + r")(?:[^\w?]|\d)*$",
    "réserve": r"[✅✔✓]|" + BON,
    "non rejoué": r"non[ -]rejoue\w*",
    "non vérifié": r"⚠|(?:non|pas|not)[ -](?:verif|controle|teste|joue|execute|essaye|applicable|run)\w*|sans objet\b|n/a\b",
}
DOUTE = r"(?<!\w).{0,40}\b(?:non|pas|jamais)[ -](?:pu|été|rejoué|vérifié|contrôlé|testé|joué|lancé|exécuté|essayé)(?:.{0,45}(?!\w))?"
CITE = r"«[^»]*»|non[ -]rejoué\w*,? réussi\w* sur `?[0-9a-f]{8,}`?"  # texte affiché par l'écran, et formule demandée au contrôleur : ni l'un ni l'autre n'est une réserve


def issue(cellule):
    """Résultat écrit au début d'une cellule, None s'il n'est pas dans le vocabulaire. « Échec évité » est un échec, à reformuler."""
    debut = simple(cellule[:2000])  # bornes ici et plus bas : un fichier de relais ne doit pas pouvoir bloquer le contrôle
    return next((nom for nom, motif in ISSUES.items() if re.match(motif, debut)), None)


def resultats(texte):
    """[(critère, issue, cellule)] des tableaux « Critère | Résultat ». La dernière colonne de résultat fait foi, « Après » d'abord.
    Ni les phrases ni les autres tableaux (défauts, essais ajoutés) ne sont des résultats."""
    trouves, tableau, code = [], [], False
    for l in texte.splitlines() + [""]:
        code ^= l.lstrip().startswith("```")
        if l.strip().startswith("|") and not code:
            tableau.append([c.strip() for c in re.split(r"(?<!\\)\|", l.strip().strip("|"))])
            continue
        lignes = tableau[2:] if len(tableau) > 1 and all(re.fullmatch(r":?-+:?", c) for c in tableau[1]) else []
        tetes = [simple(c) for c in tableau[0]] if lignes else [""]
        tableau = []
        if not (any(x.startswith("criter") for x in tetes[:2 if tetes[0] in ("n°", "no", "#", "id") else 1])
                or lignes and all(re.match(r"\W*C\d", c[0]) for c in lignes)):
            continue
        rangs = [i for i, x in enumerate(tetes) if re.match("apres|after", x)] or [
            i for i, x in enumerate(tetes) if re.match("resultat|result|verdict|statut|status", x)
            and not re.search("attendu|annonce|initial|precedent|developp", x)]
        # « Verdict | Résultat observé » : une colonne de mesures n'est pas celle du résultat.
        lus = [i for i in rangs if any(i < len(c) and issue(c[i]) for c in lignes)]
        for c in lignes if rangs else []:
            rang = (lus or rangs)[-1]
            cellule = c[rang] if rang < len(c) else ""
            vu = issue(cellule)
            if vu == "réussi" and any(issue(x) == "non rejoué" for x in c[1:]):
                vu = "non rejoué"  # la formule est dans la colonne Preuve : même sens
            doute = next((m[0] for x in c[1:] if vu == "réussi" and (m := re.search(DOUTE, re.sub(CITE, "«…»", x[:2000], flags=re.I), re.I))), None)
            trouves += [(n, "réserve" if doute else vu, doute or cellule) for n in nommer(c[0])]
    return trouves


# « C1 à 3 » n'est une plage que si rien ne suit : « C1 — 4 largeurs » et « C3 — 7:1 » parlent d'un seul critère.
PLAGE = r"(?<![\w-])([A-Z]{1,2})(\d{1,2})\s*(?:-|–|—|à|to|\.{2,3}|…)\s*(?:\1(\d{1,2})(?!\w)|(\d{1,2})(?=[\s*_`]*(?:$|:\s|\))))"


def nommer(cellule):
    """Un nom par critère : « C1 à C3 » en donne trois, « C1, C2 et C4 » aussi."""
    cellule = re.sub(r"^\W*crit[èe]res?\s+(?=[A-Z]?\d)", "", cellule, flags=re.I)
    m = re.match(r"\W*" + PLAGE, cellule)
    if m:
        return [f"{m[1]}{n}" for n in range(int(m[2]), int(m[3] or m[4]) + 1)]
    m = re.match(r"\W*([A-Z]{1,2}\d{1,2}(?:\s*(?:[,;/+&]|et|and)\s*[A-Z]{1,2}\d{1,2})+)(?!\w)", cellule)
    if m:
        return re.findall(r"[A-Z]{1,2}\d{1,2}", m[1])
    m = re.match(r"\W*(?:([A-Z]{1,2}\d{1,2})[a-z]?\b|(\d{1,2})(?=\W*$|[.):]\s))", cellule) or re.search(r"\((C\d{1,2})\)()", cellule)
    return [(m[1] or m[2]) if m else cellule.strip(" *_`")[:30]]


REPERE = r"[ \t>*_`#+-]{0,40}(?:\[[ xX]\][ \t]{0,8}|\d{1,3}[.)][ \t]{0,8})?[*_`]{0,4}C(\d{1,2})\b"


def definis(texte):
    """Numéros C1, C2… d'une note : posés dans sa partie « Critères » ; posés ailleurs, hors tableaux d'autre chose ; tous ceux qui
    pourraient en être un. Un critère est posé en début de ligne, de puce ou de tableau. C4 peut aussi être un condensateur."""
    dedans, dehors, niveau, code, tete = [], [], 0, False, None
    for l in texte.splitlines():
        code ^= l.lstrip().startswith("```")
        titre = None if code else re.match(r"(#{1,6})\s+(.*)", l)
        if titre and (not niveau or len(titre[1]) <= niveau):
            niveau = len(titre[1]) if re.search(r"\bcritere", simple(titre[2])) else 0
        tete = (tete or l) if l.strip().startswith("|") else None
        if niveau:
            dedans.append(l)
        elif not tete or re.match(r"\W*(?:n°|no|#|id)?\W*(?:critere|c\d)", simple(tete)):
            dehors.append(l)
    dedans, dehors = "\n".join(dedans), "\n".join(dehors)
    return tuple({int(c) for c in x} for x in (
        re.findall(r"^\|?" + REPERE, dedans, re.M), re.findall(r"^\|?" + REPERE, dehors, re.M),
        re.findall(r"(?:^|\|)" + REPERE, texte, re.M) + re.findall(r"(?<![\w-])C(\d{1,2})(?![\w-])", dedans)))


QUESTION = r"(?:>\s*)?(?:#{2,6}\s+|[-*+]\s+|\d+[.)]\s+|\|\s*)?[*_`]*Q\s?-?\d|(?:[-*+]|\d+[.)])\s+\S"


def questions_ouvertes(texte):
    """Questions des sections « Questions… » dont la mention « Réponse : » manque ou reste vide.
    « Décisions sur les questions », « Réponses aux questions » ou « Questions tranchées » n'en posent pas."""
    blocs, niveau, code, colonne = [], 0, False, None
    for l in unicodedata.normalize("NFC", texte).splitlines():
        if l.lstrip().startswith("```"):
            code = not code
        titre = None if code else re.match(r"(#{1,6})\s+(.*)", l)
        if titre and (not niveau or len(titre[1]) <= niveau):
            t = simple(titre[2])
            pose = re.search(r"\bquestions?\b", t) and not re.match(r"(?:\d+\W+)?(?:decision|reponse|retour)", t)
            close = re.search(r"(?<!non )\b(?:tranchee|resolue|close|traitee|repondue|reglee)s?$", t)
            niveau = len(titre[1]) if pose and not close else 0
            continue
        # Un trait, ou un intertitre en gras qui n'est ni une question ni une réponse, ferme aussi la section.
        gras = re.fullmatch(r"\*\*([^*]+)\*\*(?:\s*:)?", l.strip())
        if not code and (re.fullmatch(r"\s*([-*_])(?:\s*\1){2,}\s*", l) or gras and not re.match(r"q\s?-?\d|.*(?:reponse|attendant)", simple(gras[1]))):
            niveau = 0
        cases = [c.strip() for c in l.strip().strip("|").split("|")] if l.strip().startswith("|") else []
        colonne = next((i for i, c in enumerate(cases) if simple(c).startswith("reponse")), colonne) if cases else None
        if niveau and not code and re.match(QUESTION, l, re.I):
            # Dans un tableau, la réponse est dans la colonne « Réponse ».
            blocs.append(f"{cases[0]} Réponse : {cases[colonne]}" if colonne is not None and colonne < len(cases) else l)
        elif niveau and blocs:
            blocs[-1] += "\n" + l
    ouvertes = []
    for b in blocs:
        if re.match(r"\W*(?:\d+\W+)?(?:aucune?|rien|néant|pas de|sans objet)\b", b, re.I):
            continue
        # « Réponse : » est une étiquette, à distinguer de « la réponse du serveur : … » dans la question.
        suite = re.split(r"\b(?:R[ée]ponse|RÉPONSE|Answer)\b[^:\n—]{0,40}(?::|—)|\n[ \t>*_+-]{0,40}réponse[^:\n—]{0,40}(?::|—)", b)
        reste = simple(re.sub(r"\s+", " ", suite[-1])).strip(" |.…?—–->[]") if len(suite) > 1 else ""
        if not reste or re.match(r"(?:en attente|a (?:venir|definir|completer|confirmer|trancher)|pas encore)\b", reste):
            n = re.search(r"Q\s?-?\d+", b, re.I)
            ouvertes.append(n[0] if n else f"« {b.strip(' -*+>|')[:40].strip()} »")
    return ouvertes


def hors_projet(texte, racines):
    """Chemins cités qui sortent du projet : ces preuves ne suivront pas la livraison. Les dossiers du système n'en sont pas."""
    for r in racines:  # une espace, une parenthèse ou une apostrophe dans le nom du projet couperait le chemin lu dessous
        texte = re.sub(re.escape(str(r)) + r"(?!\.?[\w-]| [\w(])", ".", texte)
    vus = re.findall(r"(?:(?<![\w./])|(?<=file://))(?:\.\./|~/|/(?:tmp|home|root|Users|Volumes|var/folders|var/tmp|private|mnt|srv|media|workspaces?)/)[\w./-]{0,400}\w"
                     r"|\b[A-Za-z]:\\[\w.\\-]{1,400}", texte)
    def dedans(c):
        if c.startswith("../"):
            p = (racines[0] / ".fondateur" / c).resolve()
            return p.exists() and p.is_relative_to(racines[0])
        return any(Path(c) == r or r in Path(c).parents for r in racines)
    def programme(c):
        """Base, réglage ou journal d'un programme : ce n'est pas une preuve. Ailleurs dans son dossier de données, une image ou un texte peut en être une."""
        perso = r"(?:~|/root|/home/[^/]+|/Users/[^/]+)/"
        temporaire = re.match(r"/(?:private/)?(?:tmp|var/tmp|var/folders)/|\w:\\Users\\[^\\]+\\AppData\\Local\\Temp\\", c)
        if re.search(r"(?i)\.(?:db|sqlite3?)$", c) and not temporaire or re.match(perso + r"(?:\.local/state|Library/Logs)/", c):
            return True
        donnees = perso + r"(?:\.(?!fondateur/)\w|Library/)|\w:\\(?:ProgramData|Users\\[^\\]+\\AppData\\(?!Local\\Temp))"
        return bool(re.match(donnees, c)) and not re.search(r"(?i)\.(?:png|jpe?g|webp|gif|pdf|html?|txt|log|webm|mp4)$", c)
    def essai(c):
        """Dossier de travail neuf (mktemp -d) : le lieu d'un essai. Un fichier ou un dossier de captures rangé dedans, lui, est une preuve qui se perdra."""
        m = re.fullmatch(r"(?:/private)?/(?:tmp|var/tmp|var/folders/\S+/T)/tmp\.\w{6,}((?:/[\w-]+)*)/?", c)
        return bool(m) and not re.search(r"preuve|captur|sortie|screenshot|resultat|rapport|/logs?\b", m[1], re.I)
    return sorted({c for c in vus if not dedans(c) and not programme(c) and not essai(c)})


# --- Suivi des défauts : constat → correction → nouveau contrôle, sans boucle sans fin.
ESSAIS = 3
GRAVE, MINEUR = ("grave", "bloquant", "critique", "majeur", "haut", "elev"), ("mineur", "bas", "faible", "detail", "leger", "cosmetique")
CHAMPS = {"constat": ("de", "a", "gravite", "constat", "preuve", "correction"), "reponse": ("par", "correction"),
          "rejeu": ("par", "resultat", "preuve"), "decision": ("par", "decision", "raison"),
          "demande": ("demande", "pour"), "suite": ("par", "etat", "preuve")}
NUMEROTES = ("reponse", "rejeu", "decision", "suite")
ALIAS = {"vers": "a", "pour": "a", "severite": "gravite", "correction proposee": "correction", "resultats": "resultat", "criteres": "critere"}
TETE = r"## (D\d+), (grave|mineur)(?:, ([^:\n]+?))? : ([^\n→]+?) → ([^\n]+)"


def role(nom):
    n = simple(nom).split(":")[-1].strip()
    return "PDG" if n in ("pdg", "direction", "session principale") else n


def roles(texte):
    """Rôles nommés dans « pour ». Un nom inconnu est refusé avec le plus proche : une demande sans vrai destinataire se perdrait."""
    noms = []
    for x in re.split(r"[,;/+&]|\bet\b", texte):
        n = role(x).replace(" ", "-")
        if ROLES and n and n not in ROLES | {"PDG"}:
            proches = [c for c in sorted(ROLES) if c.startswith(n[:3])] or difflib.get_close_matches(n, sorted(ROLES), 3, 0.7)
            raise ValueError(f"« {x.strip()} » n'est pas un rôle ; " + (f"le plus proche : {', '.join(proches)}" if proches else f"rôles : {', '.join(sorted(ROLES))}")
                             + ". Si cette ligne vient du message de la personne, écrire « pour: <rôle> » avant « demande: »")
        noms += [n] if n else []
    return list(dict.fromkeys(noms))


def du_message(nom, ligne, valeur):
    """Dans les mots de la personne, « Pour : les livreurs » ou « Lot : 12 colis » n'est pas un champ. Un champ s'écrit « pour: », ou a exactement la forme attendue."""
    if re.match(r"\s*pour:", ligne):
        return False
    if nom == "pour":
        try:
            return not roles(valeur)
        except ValueError:
            return True
    return not re.fullmatch({"genre": r"ajout|changement|correction", "lot": r"\d{1,2}|nouveau", "critere": r"C\d{1,2}\b.*"}.get(nom, "x^"), valeur.strip())


def lire_champs(texte, action, commun=None):
    """Champs « nom : valeur ». Une ligne sans nom connu prolonge la valeur précédente. « commun » donne les champs absents."""
    champs, courant = {}, None
    demandes = action in ("demande", "suite")  # « Demande : … » ou « Pour : … » dans un constat ne sont pas des champs
    connus = {c for a, x in CHAMPS.items() if (a in ("demande", "suite")) == demandes for c in x} | {"critere", "lot"} | ({"genre", "raison"} if demandes else set())
    for l in unicodedata.normalize("NFC", texte).splitlines():
        m = re.match(r"\s*[-*]?\s*\**([^\W\d_][\w ]{0,24}?)\**\s*:\s*(.*)", l)
        nom = ({} if demandes else ALIAS).get(simple(m[1]), simple(m[1])) if m else None
        if nom in connus and nom not in champs and not (courant == "demande" and du_message(nom, l, m[2])) and (
                nom in (*CHAMPS[action], "critere") or courant not in ("constat", "preuve", "correction", "decision", "raison")):  # « Résultat : 4 550 » dans une preuve reste du texte
            courant, champs[nom] = nom, m[2].strip()
        elif courant and l.strip():
            champs[courant] += " " + l.strip()
    champs = {**(commun or {}), **champs}
    if demandes and (raison := champs.get("raison") or (re.search(r"par M\d+", champs.get("etat", ""), re.I) or [""])[0]):
        champs.setdefault("preuve", raison)  # une demande reportée, refusée ou remplacée a une raison plutôt qu'une preuve
    manque = [c for c in CHAMPS[action] if not champs.get(c)]
    if manque:
        raise ValueError(f"champ manquant : {', '.join(manque)}")
    return {c: re.sub(r"\s+", " ", v) for c, v in champs.items()}


def lire_defauts(texte):
    """[{n, gravite, critere, de, a, titre, essais, rejeux, decision}] de corrections.md, écrit par ce script ou à la main."""
    trouves = []
    for bloc in re.split(r"(?m)^(?=## D\d)", texte)[1:]:
        m = re.match(TETE, bloc)
        n = m[1] if m else re.match(r"## (D\d+)", bloc)[1]
        constat = re.search(r"(?m)^- Constat : (.*)", bloc)
        trouves.append({
            "n": n, "gravite": m[2] if m else ("mineur" if re.search(r"\bmineur", bloc.split("\n")[0], re.I) else "grave"),
            "critere": m[3] if m else None, "de": role(m[4]) if m else "", "a": role(m[5]) if m else "", "constat": constat[1] if constat else "",
            "essais": [role(x) for x in re.findall(r"(?m)^- Essai \d+ \(([^,)]+)", bloc)],
            "rejeux": [(role(r), "réussi" if simple(v).startswith("reussi") else "échec")
                       for r, v in re.findall(r"(?m)^- Nouveau contrôle \d+ \(([^,)]+)[^)]*\) : (\w+)", bloc)],
            "bloque": (re.findall(r"(?m)^- Contrôle bloqué \([^)]*\) : (.*)", re.split(r"(?m)^- (?:Essai|Nouveau contrôle) \d", bloc)[-1]) or [""])[-1],
            "decision": bool(re.search(r"(?m)^- Décision", bloc))})
    return trouves


def etape(d):
    """Où en est un défaut : (clos ?, phrase)."""
    if d["decision"]:
        return True, "tranché par le PDG"
    if d["rejeux"] and len(d["rejeux"]) >= len(d["essais"]) and d["rejeux"][-1][1] == "réussi":
        return True, f"corrigé et recontrôlé par {d['rejeux'][-1][0]}"
    if len(d["essais"]) > len(d["rejeux"]) and d["bloque"]:
        return False, f"corrigé par {d['essais'][-1]}, contrôle bloqué : {d['bloque'][:160]} ; lever le blocage, ou au PDG de décider et de l'annoncer"
    if len(d["essais"]) > len(d["rejeux"]):
        return False, f"corrigé par {d['essais'][-1]}, à recontrôler par {d['de'] or 'un autre rôle'}"
    if len(d["essais"]) >= ESSAIS:
        return False, f"{ESSAIS} essais manqués, au PDG de trancher : revoir la conception, ou exposer le blocage"
    return False, f"à corriger par {d['a'] or 'le rôle responsable'}" + (f", essai {len(d['essais']) + 1} sur {ESSAIS}" if d["essais"] else "")


def appliquer(texte, action, numero, champs, version):
    """(corrections.md complété d'une étape, numéro du défaut). ValueError si l'état du défaut ne la permet pas."""
    defauts = lire_defauts(texte)
    if action == "constat":
        g = simple(champs["gravite"])
        gravite = "mineur" if g.startswith(MINEUR) else "grave" if g.startswith(GRAVE) else None
        if gravite is None:
            raise ValueError(f"gravité « {champs['gravite']} » inconnue : écrire grave (critère non tenu, donnée fausse ou perdue, faille, parcours bloqué) ou mineur")
        numero = f"D{max([int(d['n'][1:]) for d in defauts], default=0) + 1}"
        critere = f", {champs['critere']}" if champs.get("critere") else ""
        return texte.rstrip() + (f"\n\n## {numero}, {gravite}{critere} : {role(champs['de'])} → {role(champs['a'])}\n- Constat : {champs['constat']}\n"
                                 f"- Preuve : {champs['preuve']}\n- Correction proposée : {champs['correction']}\n"), numero
    d = next((d for d in defauts if d["n"] == numero), None)
    if d is None:
        raise ValueError(f"{numero} inconnu ; défauts enregistrés : {', '.join(x['n'] for x in defauts) or 'aucun'}")
    clos, ou = etape(d)
    if clos:
        raise ValueError(f"{numero} est déjà clos ({ou}) ; un défaut qui revient est un nouveau constat")
    par = role(champs["par"])
    if action == "reponse":
        if len(d["essais"]) > len(d["rejeux"]):
            raise ValueError(f"{numero} : l'essai {len(d['essais'])} attend encore son nouveau contrôle")
        if len(d["essais"]) >= ESSAIS:
            raise ValueError(f"{numero} : {ou}")
        ligne = f"- Essai {len(d['essais']) + 1} ({par}, {version}) : {champs['correction']}"
    elif action == "rejeu":
        if len(d["essais"]) <= len(d["rejeux"]):
            raise ValueError(f"{numero} : aucune correction à recontrôler, {ou}")
        if par == d["essais"][-1]:
            raise ValueError(f"{numero} : {par} a fait la correction, le nouveau contrôle revient à un autre rôle")
        resultat = simple(champs["resultat"])
        if not re.match(r"(?:reussie?s?$|echec|bloque)", resultat):
            raise ValueError("resultat : « réussi », « échec » ou « bloqué », le reste dans preuve ; réussi en partie est un échec")
        ligne = (f"- Contrôle bloqué ({par}, {version}) : {champs['preuve']}" if resultat.startswith("bloque") else
                 f"- Nouveau contrôle {len(d['rejeux']) + 1} ({par}, {version}) : {'réussi' if resultat.startswith('reussi') else 'échec'}. {champs['preuve']}")
    else:
        if par != "PDG":
            raise ValueError("seul le PDG tranche un défaut qui ne sera pas corrigé")
        ligne = f"- Décision (PDG) : {champs['decision']}. Raison : {champs['raison']}"
    blocs = re.split(r"(?m)^(?=## D\d)", texte)
    blocs = [b.rstrip() + "\n" + ligne + "\n\n" if re.match(rf"## {numero}\b", b) else b for b in blocs]
    return "".join(blocs).rstrip() + "\n", numero


def lire_gestes(action, numeros, entree):
    """[(numéro, champs)]. Des blocs séparés par une ligne « --- » : un constat chacun, ou un bloc par numéro."""
    blocs = [b for b in re.split(r"(?m)^[ \t]*-{3,}[ \t]*$", entree) if b.strip()] or [""]
    lus, commun = [], {}
    for i, b in enumerate(blocs, 1):
        try:
            lus.append(lire_champs(b, action, commun))
        except ValueError as e:
            raise ValueError(f"bloc {i}, {e}" if len(blocs) > 1 else str(e)) from None
        commun = {c: v for c, v in lus[-1].items() if c in ("de", "a", "par", "pour")}  # valent pour les blocs suivants
    if action not in NUMEROTES:
        return [(None, c) for c in lus]
    if len(lus) not in (1, len(numeros)):
        raise ValueError(f"{len(lus)} blocs pour {len(numeros)} numéros : un seul bloc pour tous, ou un par numéro, dans le même ordre")
    return [(n, lus[i] if len(lus) > 1 else lus[0]) for i, n in enumerate(numeros)]


# --- Demandes ajoutées en route : chacune a un destinataire et une fin.
GENRES = ("ajout", "changement", "correction")
CREUX = set("a au bien bon c ca ce cela correct done est et fait faite fini finie fonctionne good la le marche ok oui ras rien signaler termine tout va valide verifie vu yes".split())  # « ok », « c'est bon » : ne dit pas où cela se voit


def lire_demandes(texte):
    """[{n, genre, pour, demande, lot, critere, avant, suites}] de demandes.md. « avant » : empreinte à la demande ; « suites » : [(rôle, état, preuve ou raison)]."""
    trouves = []
    for bloc in re.split(r"(?m)^(?=## M\d)", texte)[1:]:
        m = re.match(r"## (M\d+)(?:, (\w+))?(?: : ([^\n]+))?", bloc)
        def ligne(nom):
            x = re.search(rf"(?m)^- {nom} : (.*)", bloc)
            return x[1].strip() if x else ""
        trouves.append({"n": m[1], "genre": m[2] or "ajout", "pour": [role(x) for x in (m[3] or "PDG").split(",") if x.strip()], "demande": ligne("Demande"), "lot": ligne("Lot"), "critere": ligne("Critère"), "avant": ligne("Fichiers avant"),
                        "suites": [(role(q), e, v) for q, e, v in re.findall(r"(?m)^- Suite \(([^,)]+)[^)]*\) : (\w+)\. ?(.*)", bloc)]})
    return trouves


def issue_demande(d):
    """Où en est une demande : (close ?, phrase, à annoncer ?). Chaque rôle nommé doit avoir répondu ; le PDG peut conclure pour tous."""
    conclue = [s for s in d["suites"] if s[0] == "PDG"]
    restent = [] if conclue else [r for r in d["pour"] if r not in {s[0] for s in d["suites"]}]
    if restent:
        return False, f"attendue de {', '.join(restent)}" + (f", lot {d['lot']}" if d["lot"] else ""), False
    suites = conclue[-1:] or d["suites"]
    laissee = next((s for s in suites if not simple(s[1]).startswith("fait")), None)
    if laissee:
        return True, f"{laissee[1]} : {laissee[2]}", not simple(laissee[1]).startswith("remplac")  # la personne sait qu'elle a changé d'avis
    return True, f"faite par {', '.join(dict.fromkeys(s[0] for s in suites))}", False


def inscrire(texte, action, numero, champs, version):
    """(demandes.md complété, numéro de la demande). ValueError si la demande est inconnue ou déjà close."""
    demandes = lire_demandes(texte)
    if action == "demande":
        genre = simple(champs.get("genre") or "ajout")
        genre = next((g for g in GENRES if genre.startswith(g[:6])), None)
        if genre is None:
            raise ValueError(f"genre « {champs['genre']} » inconnu : écrire {', '.join(GENRES[:-1])} ou {GENRES[-1]} ; une question reçoit sa réponse, elle ne s'enregistre pas")
        numero = f"M{max([int(d['n'][1:]) for d in demandes], default=0) + 1}"
        pour = ", ".join(roles(champs["pour"]))
        reste = "".join(f"- {t} : {champs[c]}\n" for c, t in (("lot", "Lot"), ("critere", "Critère")) if champs.get(c))
        return texte.rstrip() + f"\n\n## {numero}, {genre} : {pour}\n- Demande : {champs['demande']}\n{reste}- Fichiers avant : {version}\n", numero
    d = next((d for d in demandes if d["n"] == numero), None)
    if d is None:
        raise ValueError(f"{numero} inconnue ; demandes enregistrées : {', '.join(x['n'] for x in demandes) or 'aucune'}")
    par = role(champs["par"])
    close, ou, _ = issue_demande(d)
    if close and (par != "PDG" or any(q == "PDG" for q, *_ in d["suites"])):  # le PDG confirme, avec sa preuve, ce qu'un rôle dit fait ; ou note qu'elle a changé d'avis
        raise ValueError(f"{numero} est déjà close ({ou}) ; une envie nouvelle est une nouvelle demande")
    etat_ecrit = simple(champs["etat"])
    mot = next((m for m, debut in (("faite", "fait"), ("reportée", "report"), ("refusée", "refus"), ("remplacée", "remplac")) if etat_ecrit.startswith(debut)), None)
    if mot is None or mot == "faite" and not re.fullmatch(r"faite?s?", etat_ecrit):
        raise ValueError("etat : « faite », « reportée », « refusée » ou « remplacée par M5 », sans rien ajouter ; faite en partie, elle reste ouverte")
    if mot == "remplacée" and not {x.upper() for x in re.findall(r"\bM\d+\b", f"{champs['etat']} {champs['preuve']}", re.I)} & {x["n"] for x in demandes if not any(e.startswith("remplac") for _, e, _ in x["suites"])} - {numero}:
        raise ValueError(f"{numero} : écrire par quelle demande, encore valable, elle est remplacée, « etat: remplacée par M5 » ; l'enregistrer d'abord si elle ne l'est pas, même pour revenir à un choix ancien")
    if mot == "faite" and not set(re.findall(r"\w+", simple(champs["preuve"]))) - CREUX:
        raise ValueError(f"{numero} : « {champs['preuve']} » ne montre rien ; preuve : où cela se voit (fichier, écran, commande rejouée)")
    if mot == "remplacée" and not re.search(r"\bM\d+\b", champs["preuve"], re.I):
        champs["preuve"] = f"par {re.search(r'M[0-9]+', champs['etat'], re.I)[0]}, {champs['preuve']}"
    if par != "PDG" and par not in d["pour"]:
        raise ValueError(f"{numero} est destinée à {', '.join(d['pour'])} ; {par} ne peut pas la clore, le PDG le peut")
    if mot != "faite" and par != "PDG":
        raise ValueError("seul le PDG reporte, refuse ou remplace une demande de l'utilisateur")
    blocs = re.split(r"(?m)^(?=## M\d)", texte)
    ligne = f"- Suite ({par}, {version}) : {mot}. {champs['preuve']}"
    return "".join(b.rstrip() + "\n" + ligne + "\n\n" if re.match(rf"## {numero}\b", b) else b for b in blocs).rstrip() + "\n", numero


REGISTRES = {"corrections.md": "# Corrections\n\nTenu par `relais.py`. Trois essais au plus par défaut.\n",
             "demandes.md": "# Demandes\n\nTenu par `relais.py`. Ce que la personne a ajouté ou changé en route, et ce qu'il en est advenu.\n"}


def suivre(racine, action, numeros, entree):
    """Ajoute une ou plusieurs étapes à un registre, toutes ou aucune. Un verrou évite que deux agents écrivent en même temps."""
    gestes = lire_gestes(action, numeros, entree)
    version = "" if action == "constat" else empreinte(racine)[0]
    nom, ajouter = ("demandes.md", inscrire) if action in ("demande", "suite") else ("corrections.md", appliquer)
    dossier = racine / ".fondateur"
    if not dossier.is_symlink():
        dossier.mkdir(exist_ok=True)
    verrou, fichier, provisoire = dossier / f".{nom[:-3]}.verrou", dossier / nom, dossier / f".{nom[:-3]}.nouveau"
    if lien := next((x for x in (dossier, fichier, provisoire, verrou) if x.is_symlink()), None):
        raise ValueError(f"{lien} est un lien vers {os.readlink(lien)} : le retirer, rien n'est écrit")
    for _ in range(100):
        try:
            os.close(os.open(verrou, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            break
        except FileExistsError:
            try:
                if time.time() - verrou.stat().st_mtime > 30:
                    verrou.unlink(missing_ok=True)  # laissé par un programme interrompu
            except FileNotFoundError:
                continue  # rendu entre-temps
            time.sleep(0.1)
    else:
        raise ValueError(f"{nom} est occupé, réessayer")
    try:
        texte = fichier.read_text(encoding="utf-8") if fichier.is_file() else REGISTRES[nom]
        faits = []
        for numero, champs in gestes:
            try:
                texte, n = ajouter(texte, action, numero, champs, version)
            except ValueError as e:
                raise ValueError(f"rien n'est enregistré : {e}" if len(gestes) > 1 else str(e)) from None
            faits.append(n)
        provisoire.write_text(texte, encoding="utf-8")
        os.replace(provisoire, fichier)
    finally:
        verrou.unlink(missing_ok=True)
    lire, dire = (lire_demandes, issue_demande) if nom == "demandes.md" else (lire_defauts, etape)
    apres = {d["n"]: d for d in lire(texte)}
    for n in faits:
        print(f"{n} : {dire(apres[n])[1]}")
    return 0


RUBRIQUES = ("Périmètre", "Données", "Résultats", "Preuves", "Dépendances", "Corrections")


def absentes(texte):
    """Rubriques qui manquent à une note de lot, en-tête compris. Le rapport final, enregistré aussi comme note, garde sa propre forme."""
    e = entete(texte) or {}
    if e.get("role") in CONCLUT and re.search(r"(?mi)^\|\s*crit[èe]re", texte):
        return []
    titres = [simple(t) for t in re.findall(r"(?m)^#{2,4}\s+(.*)", texte)]
    debut = [] if e.get("role") and e.get("statut") else ["en-tête (role, execution, statut)"]
    return debut + [r for r in RUBRIQUES if not any(t.startswith(simple(r)[:9]) for t in titres)]


def lire_lots(racine):
    """Lots du cadrage [(numéro, exécutant, contrôleur, lots attendus)] et notes de transmission {numéro: (fichier, texte)}."""
    f, prevus, tete = racine / ".fondateur/00-cadrage.md", [], None
    for l in f.read_text(encoding="utf-8", errors="replace").splitlines() if f.is_file() else []:
        if not l.strip().startswith("|"):
            tete = None
            continue
        cases = [c.strip() for c in l.strip().strip("|").split("|")]
        if tete is None:
            tete = [simple(c) for c in cases]
        elif tete and tete[0].startswith("lot") and (m := re.match(r"\W*(?:l(?:ot)?)?\W*(?:n°)?\s*(\d{1,2})[a-z]?\b", cases[0], re.I)):
            def case(*noms):
                return next((role(cases[i].split("(")[0]) for i, t in enumerate(tete) if i < len(cases) and t.startswith(noms)), "")  # « developpeur (serveur) » : le rôle seul
            apres = next((cases[i] for i, t in enumerate(tete) if i < len(cases) and t.startswith(("apres", "depend"))), "")
            qui = case("executant", "role", "agent")
            if qui in ("", "idem", "meme"):
                qui = case("specialiste")  # case vide ou « idem » : celui qui décide exécute aussi
            prevus.append((int(m[1]), qui, case("controleur"), [int(x) for x in re.findall(r"\b[Ll]?(\d{1,2})[a-z]?\b", apres)]))
    # Le contrôle final a pour note le rapport, déjà lu par « controle » : lot « verificateur », ou « relecteur » s'il est le dernier.
    rendus = {n for n, qui, *_ in prevus if (qui == "verificateur" or qui == "relecteur" and n == prevus[-1][0]) and (racine / ".fondateur/03-verification.md").is_file()}
    notes = {}
    for n in sorted((racine / ".fondateur/lots").glob("*.md")):
        if m := re.match(r"(\d{1,2})\D", n.name):
            notes.setdefault(int(m[1]), []).append((n, n.read_text(encoding="utf-8", errors="replace")))
    return prevus, notes, rendus - set(notes)


def demandes_de(racine):
    """Demandes du registre. Un rôle sans commandes annonce « M1 : faite, … » dans sa note de lot : elle compte comme sa suite."""
    f = racine / ".fondateur/demandes.md"
    demandes = lire_demandes(f.read_text(encoding="utf-8", errors="replace")) if f.is_file() else []
    for n in sorted((racine / ".fondateur/lots").glob("*.md")) if demandes else []:
        texte = n.read_text(encoding="utf-8", errors="replace")
        auteur = role((entete(texte) or {}).get("role") or re.sub(r"^\d+\w*-", "", n.stem))
        for numero, preuve in re.findall(r"(?mi)^[ \t>*_`|#+-]{0,12}(M\d+)[*_`]{0,3}\s*(?:\||:|—|–|-)\s*[*_`]{0,3}faite?\b[*_`]{0,3}(?!\s*(?:en partie|à moitié|partiel|à))(.*)", unicodedata.normalize("NFC", texte)):
            for d in demandes:
                if d["n"] == numero.upper() and auteur in d["pour"] and auteur not in {s[0] for s in d["suites"]}:
                    d["suites"].append((auteur, "faite", f"{n.name}{preuve.rstrip(' |')}"))
    return demandes


def etat(racine):
    prevus, notes, rendus = lire_lots(racine)
    f = racine / ".fondateur/corrections.md"
    defauts = lire_defauts(f.read_text(encoding="utf-8", errors="replace")) if f.is_file() else []
    print(f"empreinte actuelle : {empreinte(racine)[0]}")
    gestes = []
    def statuts(n):
        return [(entete(t) or {}).get("statut", "statut absent") for _, t in notes.get(n, [])]
    def fini(n):
        return n in rendus or n in notes and not any(simple(s).startswith("bloqu") for s in statuts(n))
    for n in sorted({n for n, *_ in prevus} | set(notes)):
        qui, attend = next(((e, a) for x, e, _, a in prevus if x == n), ("", []))
        for chemin, texte in notes.get(n, [(None, "")]):
            s = (entete(texte) or {}).get("statut", "statut absent") if chemin else "rapport 03-verification.md" if n in rendus else "sans note"
            nom = re.match(r"\d+\w*-(.+)", chemin.stem) if chemin else None  # sans en-tête, le nom du fichier dit encore qui a écrit
            auteur = (entete(texte) or {}).get("role") or (nom[1] if nom else qui) or "?"
            print(f"lot {n} : {auteur}, {s}")
            if chemin and (manque := absentes(texte)):
                gestes.append(f"{chemin.name} : rubrique absente : {', '.join(manque)} ; à faire compléter par {auteur}, le lot suivant s'appuie dessus")
        retenus = [x for x in attend if x != n and not fini(x)]
        if n in rendus:
            continue
        if n not in notes and retenus:
            gestes.append(f"lot {n} : attend le lot {', '.join(map(str, retenus))}")
        elif n not in notes:
            gestes.append(f"lot {n} : obtenir la note de {qui or 'son responsable'}")
        elif not fini(n):
            gestes.append(f"lot {n} : bloqué, lire « Dépendances » dans sa note et lever le blocage ou l'annoncer")
    for d in demandes_de(racine):
        close, ou, _ = issue_demande(d)
        print(f"{d['n']} ({d['genre']}, pour {', '.join(d['pour'])}) : {ou}")
        if not close:
            gestes.append(f"{d['n']} : {ou} ; « {d['demande'][:90]} »")
    for d in defauts:
        clos, ou = etape(d)
        print(f"{d['n']} ({d['gravite']}, {d['de']} → {d['a']}) : {ou}")
        if not clos:
            gestes.append(f"{d['n']} : {ou}")
    for r in sorted([*(racine / ".fondateur").glob("0[0-3]-*.md"), *(racine / ".fondateur/lots").glob("*.md")]):
        if q := questions_ouvertes(r.read_text(encoding="utf-8", errors="replace")):
            gestes.append(f"{r.name} : question sans réponse : {', '.join(q)}")
    print("à faire :" if gestes else "à faire : rien d'ouvert, lancer « controle »")
    for g in gestes:
        print(f"  {g}")
    return 0


CONCLUT = {"verificateur", "relecteur"}  # le relecteur conclut quand le livrable n'est que du texte : il n'exécute rien
# Écrit avant le contrôle, faux après : la note de réalisation décrit la version livrée.
PERIME = (r"(?:vérification|contrôle|relecture) indépendante? (?:non|pas|à|reste à) (?:encore )?(?:fait|venir|jou)\w*|non vérifiée? de façon indépendante"
          r"|(?:n'est|n'a|n'ont|ne sont) pas (?:encore )?(?:été )?(?:revérifi|recontrôl)\w*|non (?:revérifi|recontrôl)\w*")
CONTROLEURS = {"verificateur", "contre-verificateur", "casseur", "testeur", "securite", "gardien", "relecteur", "auditeur-telephone", "client-mystere", "juriste"}


def nommer_defauts(texte):
    """Numéros de défauts d'un rapport : D1, ou une ligne qui commence par un autre numéro (V1, M2, sauf C1, un critère) et dit sa gravité."""
    return [x.strip(" \t>*_`|#+-") for x in re.findall(r"(?m)\bD\d{1,2}\b|^[ \t>*_`|#+-]{0,12}(?!C)[A-Z]\d{1,2}\b(?=.*\b(?:grave|mineur))", texte)]


def controler_equipe(racine):
    """(défauts, à revoir, numéros encore ouverts) : lots sans note, note incomplète, contrôleur égal à l'exécutant, défauts non recontrôlés."""
    defauts, revoir = [], []
    prevus, notes, rendus = lire_lots(racine)
    revoir += [f"lots/{f.name} : nom sans numéro de lot, note non lue : numéroter les lots 1, 2, 3, ici et dans le cadrage"
               for f in sorted((racine / ".fondateur/lots").glob("*.md")) if not re.match(r"\d{1,2}\D", f.name)]
    for n, executant, controleur, _ in prevus:
        if executant and executant == controleur:
            revoir.append(f"lot {n} : {executant} exécute et contrôle, un autre rôle doit contrôler")
        if notes and n not in notes and n not in rendus:
            revoir.append(f"lot {n} ({executant or 'rôle non indiqué'}) : aucune note dans .fondateur/lots/")
    for n, liste in notes.items():
        for chemin, texte in liste:
            if manque := absentes(texte):
                revoir.append(f"lots/{chemin.name} : rubrique absente : {', '.join(manque)}, à faire compléter par son auteur ; sinon l'ajouter, signée « PDG »")
    f = racine / ".fondateur/corrections.md"
    suivis = lire_defauts(f.read_text(encoding="utf-8", errors="replace")) if f.is_file() else []
    if notes and not suivis:  # en équipe, des défauts nommés par un contrôleur sans registre : ni leur correction ni leur nouveau contrôle ne se retrouvent
        for r in [*sorted((racine / ".fondateur/lots").glob("*.md")), racine / ".fondateur/03-verification.md"]:
            texte = r.read_text(encoding="utf-8", errors="replace") if r.is_file() else ""
            role = (entete(texte) or {}).get("role") or re.sub(r"^\d+-|\.md$", "", r.name)
            if role in CONTROLEURS and (nommes := list(dict.fromkeys(nommer_defauts(texte)))):
                revoir.append(f"{r.name} nomme {', '.join(nommes[:12])}, absents de .fondateur/corrections.md : y enregistrer chaque défaut et son issue (constat, reponse, rejeu ou decision)")
    ouverts = []
    for d in suivis:
        clos, ou = etape(d)
        if not clos:
            ouverts.append(d["n"])
            (defauts if d["gravite"] == "grave" else revoir).append(f"{d['n']} ({d['gravite']}) : {ou}")
        elif not d["decision"] and d["essais"] and d["rejeux"][-1][0] == d["essais"][-1]:
            defauts.append(f"{d['n']} : {d['essais'][-1]} a contrôlé sa propre correction")
    return defauts, revoir, ouverts


def controle(racine, donne):
    actuelle, nombre = empreinte(racine)
    defauts, lus, textes = [], {}, {}
    revoir = [f"lien vers l'extérieur du projet : {l}" for l in liens_sortants(racine)]
    if nombre == 0:
        defauts.append("aucun fichier livré")
    for nom, statuts in STATUTS.items():
        f = racine / ".fondateur" / nom
        if not f.is_file():
            defauts.append(f"{nom} : absent")
            continue
        texte = textes[nom] = f.read_text(encoding="utf-8", errors="replace")
        e = entete(texte)
        if e is None:
            defauts.append(f"{nom} : en-tête absent ou non fermé")
            continue
        lus[nom] = e
        revoir += [f"{nom} cite {c}, hors du projet : cette preuve ne suivra pas la livraison, la copier dans .fondateur/preuves/ ou le signaler"
                   for c in hors_projet(texte, [racine, donne, FONDATEUR])]
        for champ in ("role", "execution", "candidat", "statut"):
            if not e.get(champ):
                defauts.append(f"{nom} : champ « {champ} » manquant")
        if e.get("statut") and e["statut"] not in statuts:
            defauts.append(f"{nom} : statut « {e['statut']} » inattendu")
        if e.get("execution") and e["execution"] not in ("agent", "direction"):
            defauts.append(f"{nom} : execution « {e['execution']} » inattendue")
        if e.get("role") and (e["role"] in CONCLUT) != (nom == "03-verification.md"):
            sans_agent = nom == "03-verification.md" and e.get("execution") == "direction"
            defauts.append(f"{nom} : rôle « {e['role']} » inattendu, " + ("sans agent, signe « role: verificateur » et « execution: direction »" if sans_agent else "celui qui produit ne vérifie pas"))
        if e.get("candidat") and e["candidat"] != actuelle:
            defauts.append(f"{nom} : porte sur {e['candidat']}, les fichiers actuels sont {actuelle}")
    for f in sorted([*(racine / ".fondateur").glob("0[0-3]-*.md"), *(racine / ".fondateur/lots").glob("*.md")]):
        ouvertes = questions_ouvertes(f.read_text(encoding="utf-8", errors="replace"))
        if ouvertes:
            revoir.append(f"{f.name} : question sans réponse : {', '.join(ouvertes)}, à transmettre au rôle nommé ou à annoncer à la livraison")
    # Jest, Vitest, ESLint et ruff lisent aussi les dossiers cachés : un essai gardé comme preuve ferait échouer les tests ou le linter chez l'utilisateur.
    revoir += [f"{f.relative_to(racine)} : les tests ou le linter du projet peuvent le lire, ajouter « .txt » à son nom, dans le rapport aussi ; copie de la version d'avant : la réunir dans une archive, sans renommer"
               for f in sorted((racine / ".fondateur").rglob("*")) if f.is_file() and re.search(r"\.(?:[cm]?[jt]sx?|py)$", f.name) and "node_modules" not in f.parts]
    v = lus.get("03-verification.md", {})
    if v.get("execution") == "agent" and (perime := re.search(PERIME, unicodedata.normalize("NFC", textes.get("02-realisation.md", "")), re.I)):
        revoir.append(f"02-realisation.md dit encore « {perime[0]} » alors que 03-verification.md existe : retirer ce qui n'est plus vrai")
    vus = resultats(textes.get("03-verification.md", ""))
    par = {i: list(dict.fromkeys(c for c, x, _ in vus if x == i)) for i in (*ISSUES, None)}
    par["réussi"] = [c for c in par["réussi"] if c not in par["échec"] + par["partiel"] + par["réserve"]]
    texte_de = {(c, x): cellule for c, x, cellule in vus}

    def citer(i):
        return ", ".join(f"{c} « {texte_de[c, i][:100].strip()} »" for c in par[i][:8])
    conforme = v.get("statut") == "conforme"
    if conforme:
        if par["échec"]:
            defauts.append(f"03-verification.md : « conforme » alors qu'un critère est en échec : {', '.join(par['échec'][:8])}")
        if par["partiel"]:
            defauts.append(f"03-verification.md : « conforme » alors qu'un critère n'est tenu qu'en partie : {', '.join(par['partiel'][:8])}")
        if par[None]:
            defauts.append(f"03-verification.md : critères au résultat illisible : {citer(None)}")
        if not par["réussi"] + par["réserve"]:
            defauts.append("03-verification.md : « conforme » sans aucun critère « réussi »")
    demandes = [(d, *issue_demande(d)) for d in demandes_de(racine)]
    # Une demande « faite » n'est tenue que si un contrôleur l'a regardée : par son critère, ou par sa ligne M1 dans le tableau. Le PDG qui conclut donne sa preuve.
    faites = [d for d, close, *_ in demandes if close and all(q != "PDG" and simple(e).startswith("fait") for q, e, _ in d["suites"])]
    promis = {d["n"]: int(m[1]) for d in faites if (m := re.match(r"\W*C(\d{1,2})\b", d["critere"])) and d["n"] not in {n for n, *_ in vus}}
    if fige := [d["n"] for d in faites if d["avant"] == actuelle]:
        revoir.append(f"{', '.join(fige)} : dite faite, mais aucun fichier n'a changé depuis la demande : la faire, ou dire où elle était déjà tenue (suite, par: PDG)")
    if v:
        # Les critères viennent du cadrage et du brief ; sans eux, de la note de réalisation. Un critère posé seulement là est rappelé s'il n'a pas de résultat.
        cadrage, brief, realisation = (
            definis(f.read_text(encoding="utf-8", errors="replace")) if (f := racine / ".fondateur" / n).is_file() else (set(),) * 3
            for n in ("00-cadrage.md", "01-brief.md", "02-realisation.md"))
        # Un brief sans partie « Critères » peut nommer des composants C1, C2… : ses numéros ne comptent que si le cadrage ne pose aucun critère.
        attendus = ((cadrage[0] or cadrage[1]) | brief[0] or brief[1] or realisation[0] or realisation[1]) | set(promis.values())
        rendus = {int(m[1]) for n, *_ in vus if (m := re.fullmatch(r"C?(\d{1,2})", n))}

        def noms(numeros):
            return ", ".join(f"C{n}" for n in sorted(numeros))
        if attendus - rendus:
            (defauts if conforme else revoir).append(f"03-verification.md : critères sans résultat : {noms(attendus - rendus)}")
        if oublies := (cadrage[2] | brief[2]) - attendus - rendus:
            revoir.append(f"{noms(oublies)} dans le cadrage ou le brief, sans résultat : si c'est un critère, le poser sur sa ligne sous « ## Critères » et le faire vérifier")
        if ajoutes := realisation[0] - attendus - rendus - cadrage[2] - brief[2]:
            revoir.append(f"02-realisation.md pose {noms(ajoutes)}, sans résultat dans la vérification : à faire vérifier ou à annoncer à la livraison")
        if attendus and rendus - attendus - realisation[0]:
            revoir.append(f"{noms(rendus - attendus - realisation[0])} : résultat d'un critère que ni le cadrage ni le brief ne pose sur sa propre ligne")
        if not attendus:
            revoir.append("aucun critère C1, C2… dans les relais : rien ne montre que la vérification les couvre tous")
        if sans := [d["n"] for d in faites if d["n"] not in promis and d["n"] not in fige and d["n"] not in {n for n, *_ in vus}]:
            revoir.append(f"{', '.join(sans)} : demande faite, mais aucun contrôle ne la cite : la donner au vérificateur (une ligne {sans[0]} dans son tableau), ou conclure avec ta preuve (suite, par: PDG)")
    if lus.get("02-realisation.md", {}).get("statut") == "bloque":
        defauts.append("02-realisation.md : réalisation bloquée")
    oubliees = [f"{d['n']} : demande sans suite, {ou} : « {d['demande'][:120]} »" for d, close, ou, _ in demandes if not close]
    if v.get("statut") == "non-conforme":
        revoir += oubliees
    else:
        defauts += oubliees
    graves, a_revoir, ouverts = controler_equipe(racine)
    if v.get("statut") == "non-conforme":
        a_revoir, graves = graves + a_revoir, []  # un verdict non conforme annonce déjà ses défauts
    defauts += graves
    revoir += a_revoir
    print(f"empreinte actuelle : {actuelle} ({nombre} fichiers)")
    if v:
        genre = "indépendante (agent distinct déclaré)" if v.get("execution") == "agent" else "auto-contrôle"
        reste = "".join(f", {len(par[i])} {quoi} : {', '.join(par[i][:8])}" for i, quoi in
                        (("réserve", "commenté(s), à relire"), ("partiel", "tenu(s) en partie"), ("non rejoué", "non rejoué(s) sur cette version"), ("non vérifié", "non vérifié(s), à annoncer")) if par[i])
        print(f"vérification : {genre} ; {len(par['réussi'] + par['réserve'])} critère(s) réussi(s), {len(par['échec'])} en échec{reste}")
    if par["réserve"]:
        revoir.append(f"03-verification.md : réussite commentée, à relire et à annoncer si c'est une réserve : {citer('réserve')}")
    for d, _, ou, annoncer in demandes:
        if annoncer:
            print(f"À ANNONCER {d['n']}, {ou} (« {d['demande'][:120]} »)")
    for r in revoir:
        print("À REVOIR", r)
    for d in defauts:
        print("DÉFAUT", d)
    if any(re.search("critère", d) for d in defauts):
        print("ATTENDU  du vérificateur : un seul tableau « Critère | Résultat | Preuve », une ligne par critère, sans les passages précédents ; "
              "en résultat, seulement « réussi », « échec », « non vérifié » ou « non rejoué, réussi sur <empreinte> », le reste en preuve")
    if ouverts:
        print(f"À FERMER {', '.join(ouverts)} : corriger et faire recontrôler, ou trancher, puis l'annoncer dans la réponse :\n"
              f"  printf 'par: PDG\\ndecision: %s\\nraison: %s\\n' '<ce qui est décidé>' '<pourquoi>' | python3 {shlex.quote(sys.argv[0])} decision {shlex.quote(str(donne))} {' '.join(ouverts)}")
    if defauts:
        print("chaîne incohérente")
    elif v.get("statut") == "non-conforme":
        print("chaîne cohérente, verdict NON CONFORME : corriger et faire revérifier, ou livrer en annonçant ce verdict")
    else:
        commente = [r for r in revoir if "réussite commentée" in r]  # rien à corriger : le rapport d'un contrôleur ne se retouche pas
        lignes = [r for r in revoir if r not in commente and not re.match(r"D\d+ \(mineur\)", r)]
        reste = ([f"{', '.join(ouverts)} à fermer"] if ouverts else []) + ([f"{len(lignes)} point(s) à régler"] if lignes else [])
        print("chaîne cohérente" + (f", mais {' et '.join(reste)}" if reste else "") + (" ; réussite commentée, à annoncer si c'est une réserve" if commente else ""))
        return 0
    return 1


def main():
    if {"-h", "--help"} & set(sys.argv[1:]):
        print(__doc__)
        return 0
    action = sys.argv[1] if len(sys.argv) > 1 else ""
    numeros = list(dict.fromkeys(re.sub(r"\W", "", a).upper() for a in sys.argv[3:]))
    if action not in ("empreinte", "etat", "controle", *CHAMPS) or len(sys.argv) < 3 or bool(numeros) != (action in NUMEROTES):
        print(__doc__)
        return 2
    donne = Path(os.path.abspath(sys.argv[2]))
    racine = donne.resolve()
    if not racine.is_dir():
        print(f"dossier introuvable : {racine}", file=sys.stderr)
        return 2
    try:
        if action == "empreinte":
            print(empreinte(racine)[0])
            code = 0
        elif action == "etat":
            code = etat(racine)
        elif action in CHAMPS:
            sys.stdin.reconfigure(encoding="utf-8")  # sous Windows, Python lirait un texte redirigé en cp1252
            code = suivre(racine, action, numeros, sys.stdin.read())
        else:
            code = controle(racine, donne)
        sys.stdout.flush()  # une sortie coupée se voit ici, pas à la fermeture du programme
        return code
    except BrokenPipeError:  # la suite a été coupée, par « | head » par exemple : aucun fichier n'est en cause
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return 1
    except ValueError as e:
        print(f"REFUSÉ {e}", file=sys.stderr)
        return 2
    except OSError as e:
        print(f"ERREUR lecture impossible : {e.filename} ({e.strerror})", file=sys.stderr)
        return 2


if __name__ == "__main__":
    for flux in (sys.stdout, sys.stderr):  # sous Windows, une sortie redirigée serait en cp1252 et s'arrêterait au premier « → »
        flux.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
