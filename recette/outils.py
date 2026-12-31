#!/usr/bin/env python3
"""Rejoue les commandes npx et uvx de fondateur/references/outils-code.md, telles qu'elles y sont écrites, sur un petit projet à défauts plantés.

  outils.py [--bin DOSSIER] [--sortie FICHIER]

Chaque commande doit retrouver le défaut qui la concerne. Tout est téléchargé dans un dossier temporaire, effacé à la fin.
--bin : un dossier qui contient gitleaks, hyperfine et lychee, à installer à part. Sans lui, ces trois lignes sont « NON JOUÉ »."""
import os, random, re, shutil, string, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
if {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
def option(nom): return Path(sys.argv[sys.argv.index(nom) + 1]).resolve() if nom in sys.argv else None
FICHE = Path(__file__).resolve().parent.parent / "fondateur/references/outils-code.md"
# Ce que chaque outil doit trouver : un morceau de sa commande, le défaut planté, et la preuve dans sa sortie.
ATTENDU = [("ast-grep", "une comparaison « == »", r"a === total"), ("biome", "la même, signalée", r"noDoubleEquals"), ("ruff@{v} check", "un import inutile", r"F401"), ("ruff@{v} format", "une mise en forme à refaire", r"reformatted"),
    ("ty@", "un texte rendu à la place d'un nombre", r"expected `int`, found"), ("knip@", "un fichier que rien n'utilise", r"src/mort\.js"), ("vulture@", "un import mort", r"unused import 'os'"), ("deptry@", "un paquet importé sans être déclaré", r"DEP001"),
    ("jscpd@", "deux fichiers copiés", r"Clone found"), ("lizard@", "une fonction à vingt branches", r"complique"), ("shellcheck", "une boucle sur la sortie de ls", r"SC2045"), ("actionlint", "une machine au nom faux", r"ubuntu-latst"),
    ("zizmor", "un titre inséré dans une commande", r"template-injection"), ("squawk", "un index qui bloque la table", r"require-concurrent-index-creation"), ("npm-check-updates", "un paquet en retard", r"left-pad\s+1\.2\.0\s+→\s+1\.3\.0"), ("git-cliff", "le journal de l'enregistrement", r"[Pp]remier")]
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
def commandes():
    """Les commandes de la fiche, lues dans son tableau, version comprise."""
    vues = []
    for l in FICHE.read_text(encoding="utf-8").splitlines():
        if l.startswith("|"): vues += [c for c in re.findall(r"`((?:npx --yes|uvx) [^`]+)`", l.split("|")[2]) if c not in vues]
    return vues
def jouer(cmd, d, env):
    t = time.time()
    try: r = subprocess.run(["bash", "-c", cmd], cwd=d, env=env, capture_output=True, text=True, errors="replace", timeout=170, stdin=subprocess.DEVNULL); s = r.stdout + r.stderr
    except subprocess.TimeoutExpired: s = "délai dépassé"
    return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\]8;;[^\x1b]*\x1b\\", "", s), time.time() - t
def main():
    base = Path(tempfile.mkdtemp(prefix="outils-")); d = base / "projet"; d.mkdir(); projet(d); b = option("--bin")
    env = {**os.environ, "npm_config_cache": str(base / "npm"), "UV_CACHE_DIR": str(base / "uv"), "UV_TOOL_DIR": str(base / "uvt"), "CI": "1", "NO_COLOR": "1", "npm_config_update_notifier": "false"}
    try:
        cs = commandes(); sans = [c for c in cs if not any(re.search(m.replace("{v}", r"[\d.]+"), c) for m, _, _ in ATTENDU)]
        def un(c):
            m, quoi, motif = next(x for x in ATTENDU if re.search(x[0].replace("{v}", r"[\d.]+"), c)); reel = c
            for a, z in REMPLACER.items(): reel = reel.replace(a, z)
            s, t = jouer(reel, d, env); ok = re.search(motif, s); return f"{'TROUVÉ' if ok else 'MANQUÉ':8}{t:5.0f} s  {quoi} : {c}" + ("" if ok else "\n         " + " ".join(s.split())[-400:]), bool(ok)
        def part(x):
            n, a, quoi, motif = x; p = b and shutil.which(n, path=str(b)); c = f"{n} {a}"
            if not p: return f"NON JOUÉ         {quoi} : {c}", True
            v = " ".join(re.findall(r"\d+\.\d+\.\d+", jouer(f"'{p}' --version", d, env)[0])[:1]); s, t = jouer(f"'{p}' {a}", d, env); ok = re.search(motif, s)
            return f"{'TROUVÉ' if ok else 'MANQUÉ':8}{t:5.0f} s  {quoi} : {c} (version {v or '?'})" + ("" if ok else "\n         " + " ".join(s.split())[-400:]), bool(ok)
        with ThreadPoolExecutor(4) as e: r = list(e.map(un, [c for c in cs if c not in sans]))
        q = [part(x) for x in A_PART]; bons = sum(k for _, k in r)
        l = [f"Commandes de {FICHE.relative_to(FICHE.parents[2])}, jouées telles quelles le {time.strftime('%d/%m/%Y')} sur un projet à défauts plantés.", ""] + [x for x, _ in r] + ["", "Programmes à installer à part, sans version dans la commande :", ""] + [x for x, _ in q] + ["", f"{bons} commande(s) sur {len(r)} retrouvent leur défaut."] + [f"SANS CONTRÔLE : {c}" for c in sans]
        print("\n".join(l)); o = option("--sortie")
        if o: o.write_text("\n".join(l) + "\n", encoding="utf-8")
        return 0 if bons == len(r) and not sans and all(k for _, k in q) else 1
    finally: shutil.rmtree(base, ignore_errors=True)
if __name__ == "__main__": sys.exit(main())
