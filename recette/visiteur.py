#!/usr/bin/env python3
"""Fait ce que fait un visiteur du dépôt, avec une configuration vierge. visiteur.py [dossier du dépôt ou d'un clone] [modèle] [--github propriétaire/dépôt]
Ajoute le catalogue, installe le plug-in, puis tape l'appel seul. Contrôle : version, agents, skill, trois propositions, dossier intact.
Avec --github, le catalogue vient de GitHub, et non du dossier."""
import hashlib, json, re, subprocess, sys, tempfile
from pathlib import Path
if {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
GITHUB = sys.argv[sys.argv.index("--github") + 1] if "--github" in sys.argv else None
if GITHUB: i = sys.argv.index("--github"); del sys.argv[i:i + 2]
D = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent).resolve(); M = sys.argv[2:3]  # sans modèle, celui de la personne
from lancer import environnement
V = json.loads((D / "fondateur/.claude-plugin/plugin.json").read_text(encoding="utf-8"))["version"]; defauts = 0
def dire(ok, quoi):
    global defauts
    defauts += not ok; print("OK    " if ok else "ÉCHEC ", quoi)
with tempfile.TemporaryDirectory() as t:
    t = Path(t); env = environnement(t / "config"); p = t / "projet"; p.mkdir(); (p / "depenses.csv").write_text("date;montant\n2026-11-02;12,50\n2026-11-03;abc\n", encoding="utf-8")
    empreinte = lambda: {str(f.relative_to(p)): hashlib.sha256(f.read_bytes()).hexdigest() for f in p.rglob("*") if f.is_file()}; avant = empreinte()
    for a in (["marketplace", "add", GITHUB or str(D)], ["install", "fondateur@fondateur-public"], ["list"]):
        r = subprocess.run(["claude", "plugin", *a], cwd=p, env=env, capture_output=True, text=True, timeout=100); dire(r.returncode == 0, "claude plugin " + a[0])
    dire(f"Version: {V}" in r.stdout, f"version {V} installée")
    r = subprocess.run(["claude", "-p", "/fondateur:fondateur", "--output-format", "stream-json", "--verbose", *(["--model", *M] if M else []), "--permission-mode", "acceptEdits", "--allowedTools", "Bash,Read,Glob,Grep,Skill"], cwd=p, env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=110)
    e = [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]; debut = next((x for x in e if x.get("subtype") == "init"), {}); fin = next((x.get("result") or "" for x in e if x.get("type") == "result"), "")
    N = len(list((D / "fondateur/agents").glob("*.md"))); dire(sum("fondateur" in str(x) for x in debut.get("agents", [])) == N, f"{N} agents enregistrés"); dire("fondateur:fondateur" in debut.get("skills", []), "skill enregistré")
    dire(all(re.search(rf"^\W*{i}[.)]", fin, re.M) for i in (1, 2, 3)) and "depenses.csv" in fin, "trois propositions tirées du dossier"); dire(empreinte() == avant, "dossier intact")
print(f"{defauts} échec(s)"); sys.exit(bool(defauts))
