#!/usr/bin/env python3
"""Ce qu'une correction de dernière minute oblige à rejouer. Le paquet a changé après la recette : quelles sessions ont reçu un passage corrigé, ou lancé un programme corrigé ?
  equivalence.py <dossier de recette> <ancien.zip> <nouveau.zip> [séries…] [--projets N] [--depots] [--json FICHIER]
Une session qui n'en a reçu aucun a travaillé avec exactement les mêmes consignes : son résultat vaut pour les deux paquets.
Lecture d'après les résultats d'outils des transcriptions, agents compris : on y cherche les lignes changées, leur voisine d'avant et celle d'après.
Un programme Python dont seuls les commentaires et la documentation ont changé se comporte pareil : l'avoir lancé ne compte pas, l'avoir lu compte.
Pour projet.py, un programme, on compare en plus ses sorties, ancienne et nouvelle version, sur les projets produits (N par série, tous par défaut) : carte, impact, outils,
et les contrôles complets, tests du projet compris, sur une copie de chacun. Avec --depots, chaque projet est d'abord copié dans un dépôt git neuf, avec un fichier
modifié et un fichier ajouté : de quoi éprouver tout ce que projet.py demande à git."""
import difflib, json, os, re, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path

def contenu(z):
    """Fichiers d'un paquet, sous le même nom quel que soit son rangement : jusqu'à la 1.2.0, le skill était à la racine du dossier. Les copies des fiches d'agents et de la licence ne comptent qu'une fois."""
    z = zipfile.ZipFile(z); d = {}
    for n in sorted((n for n in z.namelist() if not n.endswith("/")), key=lambda n: "/skills/" in n): d.setdefault(n.replace("fondateur/skills/fondateur/", "fondateur/"), z.read(n))
    return d

def ecarts(a, b):
    x, y = contenu(a), contenu(b); return sorted(n for n in set(x) | set(y) if x.get(n) != y.get(n))

def passages(a, b, changes):
    """Ce qui a changé dans chaque fichier, ligne par ligne, avec la ligne d'avant et celle d'après : qui a reçu l'une d'elles aurait reçu la correction."""
    x, y = contenu(a), contenu(b); d = {}
    for c in changes:
        if c not in x or c not in y: d[c] = None; continue  # fichier ajouté ou retiré : son nom suffit
        u, v = (z[c].decode("utf-8", "replace").splitlines() for z in (x, y)); d[c] = set()
        for t, i, j, _, _ in difflib.SequenceMatcher(None, u, v, autojunk=False).get_opcodes():
            if t != "equal": d[c] |= {l.strip()[:60] for l in u[max(0, i - 1):j + 1] if len(l.strip()) > 40}
    return d

def memes_programmes(a, b, changes):
    """Programmes Python identiques, instruction pour instruction et ligne pour ligne, une fois ôtés les commentaires et la documentation."""
    x, y = contenu(a), contenu(b)
    def pareils(p, q):
        if any(getattr(p, k, None) != getattr(q, k, None) for k in ("co_code", "co_names", "co_varnames", "co_freevars", "co_linetable", "co_exceptiontable")) or len(p.co_consts) != len(q.co_consts): return False
        return all(pareils(i, j) if hasattr(i, "co_code") and hasattr(j, "co_code") else type(i) is type(j) and i == j for i, j in zip(p.co_consts, q.co_consts))
    return [c for c in changes if c.endswith(".py") and c in x and c in y and pareils(*(compile(z[c], "programme", "exec", optimize=2) for z in (x, y)))]

def lus(f, changes, muets=()):
    """Fichiers changés dont cette session, agents compris, a reçu un passage corrigé, ou programmes corrigés qu'elle a lancés. Un nom vu dans une liste de fichiers ne compte pas."""
    def textes(c):
        if isinstance(c, str): yield c
        for x in c if isinstance(c, list) else []:
            if isinstance(x, dict): yield from textes(x.get("text"))
    vus = set()
    for l in open(f, encoding="utf-8", errors="replace"):
        if '"tool_use"' not in l and '"tool_result"' not in l: continue
        try: e = json.loads(l)
        except ValueError: continue
        m = e.get("message"); m = m.get("content") if isinstance(m, dict) else None
        for b in m if isinstance(m, list) else []:
            if not isinstance(b, dict): continue
            recu = "\n".join(textes(b.get("content"))) if b.get("type") == "tool_result" else ""; lance = b["input"].get("command") or "" if b.get("type") == "tool_use" and b.get("name") == "Bash" else ""
            for c, v in changes.items():
                court, nom = c.split("/", 1)[1], c.rsplit("/", 1)[-1]
                if v is None: touche = nom in recu or nom in json.dumps(b.get("input", ""), ensure_ascii=False)
                else: touche = any(x in recu for x in v) or (c.endswith((".py", ".mjs", ".js")) and c not in muets and re.search(re.escape(nom) + r"[\"']?\s+[\w./$\"'-]", lance))
                if touche: vus.add(court)
    return vus

def en_depot(p, d):
    c = Path(d) / "projet"; shutil.copytree(p, c, symlinks=True, ignore=shutil.ignore_patterns(".git"))
    def g(*a): subprocess.run(["git", "-C", str(c), "-c", "user.name=x", "-c", "user.email=x@example.com", *a], check=True, capture_output=True)
    g("init", "-q", "-b", "main"); g("add", "-A"); g("commit", "-qm", "départ", "--allow-empty")
    suivis = [c / x for x in subprocess.run(["git", "-C", str(c), "ls-files", "-z"], capture_output=True, text=True, check=True).stdout.split("\0") if x.endswith((".md", ".html", ".py", ".js", ".mjs", ".ts", ".tsx", ".txt", ".csv")) and ".fondateur/" not in x]
    if suivis and suivis[0].is_file() and not suivis[0].is_symlink():
        with open(suivis[0], "a", encoding="utf-8") as f: f.write("\n")
        g("commit", "-qam", "suite")
        with open(suivis[-1], "a", encoding="utf-8") as f: f.write("\n")
    (c / "ajout-non-suivi.txt").write_text("x\n", encoding="utf-8"); return c

def pareil(ancien, nouveau, projets, depots=False):
    """Sorties de projet.py, ancienne et nouvelle version. Seules les versions écrites dans les commandes et les guillemets des messages peuvent changer."""
    def net(t):
        for motif, x in ((r"/tmp/[\w./-]+|\b\d+(?:[.,]\d+)? ?m?s\b", "…"), (r"(?:@|==)\d[\w.]*", ""), (r"[`«»]", ""), (r"[ .]+$", ""), (r" +", " ")): t = re.sub(motif, x, t, flags=re.M)
        return t
    def jouer(s, a): r = subprocess.run([sys.executable, "-B", str(s), *a], capture_output=True, text=True, timeout=300, stdin=subprocess.DEVNULL, env={**os.environ, "PYTHONHASHSEED": "0"}); return r.returncode, net(r.stdout + r.stderr)  # graine fixe : sans elle, des fichiers à égalité changent de place d'un lancement à l'autre
    n, ko, complets = 0, [], 0
    if depots:  # un dépôt à la fois, effacé ensuite
        faits = 0
        for p in projets:
            if sum(x.stat().st_size for x in p.rglob("*") if x.is_file() and not x.is_symlink()) > 150e6: continue
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d: a, b, c = pareil(ancien, nouveau, [en_depot(p, Path(d) / p.parent.name)]); n += a; ko += b; complets += c; faits += 1
        projets[:] = projets[:faits]; return n, ko, complets
    for p in projets:
        f = [x for x in sorted(p.rglob("*")) if x.is_file() and x.suffix in (".js", ".mjs", ".ts", ".tsx", ".jsx", ".py", ".html") and not {"node_modules", ".git", ".fondateur"} & set(x.parts)]
        for a in [("carte", str(p)), ("controle", str(p), "--inconnu"), ("outils", str(p))] + [("impact", str(x), "--dossier", str(p)) for x in f[:: max(1, len(f) // 3)][:4]]:
            n += 1
            if jouer(ancien, a) != jouer(nouveau, a): ko.append(f"{p.parent.name} : {a[0]}")
        if sum(x.stat().st_size for x in p.rglob("*") if x.is_file() and not x.is_symlink()) < 150e6:  # contrôles complets : ils lancent les tests, donc sur une copie neuve à chaque fois
            r = []
            for s in (ancien, nouveau):
                with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d: shutil.copytree(p, Path(d) / "projet", symlinks=True); r.append(jouer(s, ("controle", str(Path(d) / "projet"))))
            n += 1; complets += 1
            if r[0] != r[1]: ko.append(f"{p.parent.name} : controle, tests compris")
    return n, ko, complets

def main():
    a = sys.argv[1:]; depots = "--depots" in a; a = [x for x in a if x != "--depots"]; opt = {k: a[a.index(k) + 1] for k in ("--projets", "--json") if k in a}
    for k, v in opt.items(): i = a.index(k); del a[i:i + 2]
    if len(a) < 3 or {"-h", "--help"} & set(a): sys.exit(__doc__)
    borne = int(opt["--projets"]) if "--projets" in opt else None
    G, A, B, series = Path(a[0]), a[1], a[2], a[3:]; changes = ecarts(A, B); series = series or sorted(p.name for p in G.iterdir() if p.is_dir() and list(p.glob("*.jsonl")))
    print(f"{len(changes)} fichiers changés : " + ", ".join(c.split("/", 1)[1] for c in changes))
    P = passages(A, B, changes); muets = memes_programmes(A, B, changes)
    if muets: print("même programme, commentaires mis à part : " + ", ".join(c.split("/", 1)[1] for c in muets))
    S = {f"{s}/{f.stem}": lus(f, P, muets) for s in series for f in sorted((G / s).glob("*.jsonl"))}
    rien = [s for s, v in S.items() if not v]; script = [s for s, v in S.items() if v == {"scripts/projet.py"}]; autres = {s: v for s, v in S.items() if v - {"scripts/projet.py"}}
    print(f"{len(S)} sessions : {len(rien)} n'ont reçu aucun passage corrigé, {len(script)} n'ont utilisé que projet.py, {len(autres)} en ont reçu un, ou ont lancé un programme corrigé, donc à rejouer")
    for s, v in autres.items(): print(f"  à rejouer : {s} ({', '.join(sorted(v))})")
    j = {"changes": [c.split("/", 1)[1] for c in changes], "memes_programmes": [c.split("/", 1)[1] for c in muets], "sessions": {s: sorted(v) for s, v in S.items()}, "projet": None}; ko = []
    if script or autres:
        with tempfile.TemporaryDirectory() as t:
            for nom, z in (("a", A), ("b", B)): zipfile.ZipFile(z).extractall(Path(t) / nom)
            P = [p for s in series for p in sorted((G / s).glob("*/projet"))[:borne]]; n, ko, complets = pareil(*(next((Path(t) / nom).rglob("scripts/projet.py")) for nom in "ab"), P, depots)
        print(f"projet.py, ancienne et nouvelle version, sur {len(P)} projets produits{', chacun dans un dépôt git' if depots else ''} : {n} commandes, dont {complets} contrôles complets avec les tests, {n - len(ko)} sorties identiques, {len(ko)} différente(s)"); print("\n".join("  différente : " + k for k in ko[:20]), end="\n" if ko else "")
        j["projet"] = {"projets": len(P), "commandes": n, "complets": complets, "differentes": ko}
    if "--json" in opt: Path(opt["--json"]).write_text(json.dumps(j, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 1 if ko else 0

if __name__ == "__main__": sys.exit(main())
