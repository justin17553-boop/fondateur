#!/usr/bin/env python3
"""Rejoue les commandes de fondateur/skills/fondateur/references/outils-code.md, telles qu'elles y sont écrites, sur un petit projet à défauts plantés.

  outils.py [--bin DOSSIER] [--sortie FICHIER]

Fondateur n'installe rien : il suppose l'outil présent, et demande sinon. Ici, c'est ce programme qui installe chaque outil, dans la version que la fiche dit avoir essayée,
dans un dossier temporaire effacé à la fin. Chaque commande doit retrouver le défaut qui la concerne, et « npx --no-install » doit refuser un outil absent.
--bin : un dossier qui contient gitleaks, hyperfine et lychee, à installer à part. Sans lui, ces trois lignes sont « NON JOUÉ »."""
import os, random, re, shutil, string, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
if {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
def option(nom): return Path(sys.argv[sys.argv.index(nom) + 1]).resolve() if nom in sys.argv else None
FICHE = Path(__file__).resolve().parent.parent / "fondateur/skills/fondateur/references/outils-code.md"
# Ce que chaque commande doit trouver : son début, le défaut planté, et la preuve dans sa sortie.
ATTENDU = [("ast-grep", "une comparaison « == »", r"a === total"), ("biome", "la même, signalée", r"noDoubleEquals"), ("ruff check", "un import inutile", r"F401"), ("ruff format", "une mise en forme à refaire", r"reformatted"),
    ("ty ", "un texte rendu à la place d'un nombre", r"expected `int`, found"), ("knip", "un fichier que rien n'utilise", r"src/mort\.js"), ("vulture", "un import mort", r"unused import 'os'"), ("deptry", "un paquet importé sans être déclaré", r"DEP001"),
    ("jscpd", "deux fichiers copiés", r"Clone found"), ("lizard", "une fonction à vingt branches", r"complique"), ("shellcheck", "une boucle sur la sortie de ls", r"SC2045"), ("actionlint", "une machine au nom faux", r"ubuntu-latst"),
    ("zizmor", "un titre inséré dans une commande", r"template-injection"), ("squawk", "un index qui bloque la table", r"require-concurrent-index-creation"), ("ncu", "un paquet en retard", r"left-pad\s+1\.2\.0\s+→\s+1\.3\.0"), ("git-cliff", "le journal de l'enregistrement", r"[Pp]remier")]
# Le nom du paquet n'est pas toujours celui de la commande : la fiche le dit, et cette table le répète pour installer.
NPM = {"ast-grep": "@ast-grep/cli", "biome": "@biomejs/biome", "knip": "knip", "jscpd": "jscpd", "squawk": "squawk-cli", "ncu": "npm-check-updates", "git-cliff": "git-cliff"}
PYTHON = {"ruff": "ruff", "ty": "ty", "vulture": "vulture", "deptry": "deptry", "lizard": "lizard", "shellcheck": "shellcheck-py", "actionlint": "actionlint-py", "zizmor": "zizmor"}
TYPESCRIPT = "7.1.2"  # la fiche ne fixe pas de version : le projet a la sienne
TSC = [("npx --no-install tsc --noEmit", "ts", "un texte donné pour un nombre", r"TS2322", "2"), ("npx --no-install tsc -b --noEmit", "ts-refs", "le même, quand tsconfig.json ne contient que des références", r"TS2322", "[12]"),
    ("npx --no-install tsc --noEmit", "ts-refs", "le piège du §3 : sans « -b », rien n'est contrôlé, et le code est 0", r"^\s*$", "0")]  # TypeScript 5.9 finit « -b » avec le code 1, TypeScript 7.1 avec le code 2
A_PART = [("gitleaks", "git --redact --no-banner .", "une clé fictive, retirée depuis mais restée dans l'historique", r"leaks found: 1"), ("hyperfine", "-r 3 'sleep 0.01' 'sleep 0.03'", "la commande la plus lente", r"x slower\)"), ("lychee", "--offline LISEZMOI.md", "un lien vers un fichier absent", r"absent\.md")]
REMPLACER = {"<dossier>": "py", "<scripts>": "nettoie.sh", "<fichiers.sql>": "sql/1.sql"}
def projet(d):
    f = {"package.json": '{"name":"essai","version":"1.0.0","type":"module","main":"src/index.js","dependencies":{"left-pad":"1.2.0"}}\n', "src/index.js": "import { total } from './total.js'\nimport { complique } from './complique.js'\nconst a = 1\nif (a == total([1])) { console.log('égal', complique(3)) }\n",
        "src/total.js": "export function total(l) { let s = 0; for (const x of l) { s += x } return s }\n", "src/mort.js": "export const mort = 1\n", "src/complique.js": "export function complique(a) {\n" + "".join(f"  if (a === {i}) {{ return {i} }}\n" for i in range(20)) + "  return 0\n}\n",
        "py/app.py": "import os\nimport requests\n\ndef age(x: int) -> int:\n    return 'a'\n\nprint(age(2), requests)\n", "pyproject.toml": '[project]\nname = "essai"\nversion = "0.1.0"\nrequires-python = ">=3.9"\ndependencies = ["flask"]\n',
        "nettoie.sh": "#!/bin/bash\nfor f in $(ls *.txt); do rm $f; done\n", ".github/workflows/ci.yml": "name: x\non: [pull_request]\njobs:\n  a:\n    runs-on: ubuntu-latst\n    steps:\n      - run: echo ${{ github.event.pull_request.title }}\n",
        "sql/1.sql": "create index idx on commandes (client);\n", "LISEZMOI.md": "[le mode d'emploi](absent.md)\n"}
    corps = "".join(f"  const v{i} = l[{i}] * {i} + {i}; r.push(v{i} - {i})\n" for i in range(12))
    for n in "ab": f[f"src/copie_{n}.js"] = f"export function calcul(l) {{\n  const r = []\n{corps}  return r\n}}\n"
    for n, t in f.items(): (d / n).parent.mkdir(parents=True, exist_ok=True); (d / n).write_text(t, encoding="utf-8")
    g = lambda *a: subprocess.run(["git", "-c", "user.name=Essai", "-c", "user.email=essai@example.com", *a], cwd=d, check=True, capture_output=True)
    cle = "gh" + "p_" + "".join(random.Random(4).choices(string.ascii_letters + string.digits, k=36))  # fabriquée ici : aucune clé n'est écrite dans ce fichier
    g("init", "-q", "."); (d / "reglage.js").write_text(f"export const jeton = '{cle}'\n"); g("add", "-A"); g("commit", "-qm", "feat: premier"); (d / "reglage.js").unlink(); g("add", "-A"); g("commit", "-qm", "fix: retire la clé")
    defaut, regle = "export const age: number = 'a';\n", '{"compilerOptions":{"strict":true,"composite":true,"types":[]},"include":["*.ts"]}\n'
    for n, e in (("ts", {"tsconfig.json": regle, "a.ts": defaut}), ("ts-refs", {"tsconfig.json": '{"files":[],"references":[{"path":"./app"}]}\n', "app/tsconfig.json": regle, "app/a.ts": defaut})):
        for k, x in e.items(): (d.parent / n / k).parent.mkdir(parents=True, exist_ok=True); (d.parent / n / k).write_text(x, encoding="utf-8")
def commandes():
    """[(commande, outil, version essayée)], lues dans le tableau de la fiche."""
    vues = []
    for l in FICHE.read_text(encoding="utf-8").splitlines():
        if not l.startswith("|"): continue
        for groupe, version in re.findall(r"((?:`[^`]+`(?: et )?)+) \([^()]*?(\d+\.\d+(?:\.\d+)*)\)", l.split("|")[2]):
            for c in re.findall(r"`([^`]+)`", groupe): vues.append((c, c.removeprefix("npx --no-install ").split()[0], version))
    return vues
def installer(cs, base, d, env):
    """Chaque outil dans la version de la fiche : npm dans le projet d'essai, Python dans un environnement à part."""
    def lancer(*c, **k):
        r = subprocess.run(c, env=env, capture_output=True, text=True, **k)
        if r.returncode: sys.exit(f"installation impossible : {' '.join(map(str, c))[:200]}\n{(r.stdout + r.stderr)[-900:]}")
    npm = sorted({f"{NPM[o]}@{v}" for _, o, v in cs if o in NPM}); py = sorted({f"{PYTHON[o]}=={v}" for _, o, v in cs if o in PYTHON})
    lancer("npm", "install", "--no-save", "--no-audit", "--no-fund", *npm, cwd=d)
    for n in ("ts", "ts-refs"): (base / n / "package.json").write_text('{"name":"essai-ts","private":true}\n'); lancer("npm", "install", "--no-save", "--no-audit", "--no-fund", f"typescript@{TYPESCRIPT}", cwd=base / n)
    lancer(sys.executable, "-m", "venv", str(base / "py")); lancer(str(base / "py/bin/python"), "-m", "pip", "install", "-q", *py)
    return npm + py
def jouer(cmd, d, env):
    t = time.time()
    try: r = subprocess.run(["bash", "-c", cmd], cwd=d, env=env, capture_output=True, text=True, errors="replace", timeout=170, stdin=subprocess.DEVNULL); s = r.stdout + r.stderr
    except subprocess.TimeoutExpired: s = "délai dépassé"
    return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\]8;;[^\x1b]*\x1b\\", "", s), time.time() - t
def main():
    base = Path(tempfile.mkdtemp(prefix="outils-")); d = base / "projet"; d.mkdir(); projet(d); b = option("--bin")
    env = {**os.environ, "npm_config_cache": str(base / "npm"), "PIP_DISABLE_PIP_VERSION_CHECK": "1", "CI": "1", "NO_COLOR": "1", "npm_config_update_notifier": "false"}
    try:
        cs = commandes(); inconnus = sorted({o for _, o, _ in cs if o not in NPM and o not in PYTHON}); sans = [c for c, _, _ in cs if not any(c.removeprefix("npx --no-install ").startswith(m) for m, _, _ in ATTENDU)]
        if inconnus or len(cs) < 16: sys.exit(f"{len(cs)} commandes lues, 16 au moins attendues ; paquet inconnu : {inconnus}")
        (d / ".gitignore").write_text("node_modules\n"); poses = installer(cs, base, d, env); env["PATH"] = os.pathsep.join([str(base / "py/bin"), str(d / "node_modules/.bin"), env["PATH"]])
        def ligne(ok, t, quoi, c, s): return f"{'TROUVÉ' if ok else 'MANQUÉ':8}{t:5.0f} s  {quoi} : {c}" + ("" if ok else "\n         " + " ".join(s.split())[-400:]), bool(ok)
        def un(x):
            c, _, v = x; _, quoi, motif = next(a for a in ATTENDU if c.removeprefix("npx --no-install ").startswith(a[0])); reel = c
            for a, z in REMPLACER.items(): reel = reel.replace(a, z)
            s, t = jouer(reel, d, env); return ligne(re.search(motif, s), t, quoi, f"{c} (version {v})", s)
        def types(x):
            c, n, quoi, motif, code = x; s, t = jouer(f"{c}; echo code=$?", base / n, env); fin = re.search(rf"code={code}\s*$", s); return ligne(fin and re.search(motif, s[:fin.start()]), t, quoi, f"{c} (TypeScript {TYPESCRIPT})", s)
        def part(x):
            n, a, quoi, motif = x; p = b and shutil.which(n, path=str(b)); c = f"{n} {a}"
            if not p: return f"NON JOUÉ         {quoi} : {c}", True
            v = " ".join(re.findall(r"\d+\.\d+\.\d+", jouer(f"'{p}' --version", d, env)[0])[:1]); s, t = jouer(f"'{p}' {a}", d, env); return ligne(re.search(motif, s), t, quoi, f"{c} (version {v or '?'})", s)
        with ThreadPoolExecutor(4) as e: r = list(e.map(un, [x for x in cs if x[0] not in sans]))
        r += [types(x) for x in TSC]
        s, t = jouer("npx --no-install cowsay@1.6.0 bonjour; echo code=$?", d, env); refus = ligne("code=0" not in s and not list((base / "npm").glob("_npx/*/node_modules/cowsay")), t, "un outil absent est refusé, rien n'est téléchargé", "npx --no-install cowsay@1.6.0", s)
        q = [part(x) for x in A_PART]; bons = sum(k for _, k in r)
        l = [f"Commandes de {FICHE.relative_to(FICHE.parents[4])}, jouées telles quelles le {time.strftime('%d/%m/%Y')} sur un projet à défauts plantés.", f"Outils installés par ce programme, pas par Fondateur : {', '.join(poses)}.", ""] + [x for x, _ in r] + ["", refus[0], "", "Programmes à installer à part, sans version dans la fiche :", ""] + [x for x, _ in q] + [""] + [f"SANS ATTENTE : {c}" for c in sans] + [f"{bons} commande(s) sur {len(r) + len(sans)} retrouvent leur défaut."]
        print("\n".join(l)); o = option("--sortie")
        if o: o.write_text("\n".join(l) + "\n", encoding="utf-8")
        return 0 if bons == len(r) and not sans and refus[1] and all(k for _, k in q) else 1
    finally: shutil.rmtree(base, ignore_errors=True)
if __name__ == "__main__": sys.exit(main())
