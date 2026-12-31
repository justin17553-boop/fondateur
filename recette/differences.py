#!/usr/bin/env python3
"""Ce qui change entre deux ZIP du paquet : chaque ligne retirée ou ajoutée, fichier par fichier. differences.py <ancien.zip> <nouveau.zip>
Pour un programme Python, il dit aussi si seuls des commentaires ont bougé : les deux versions donnent alors le même arbre de code."""
import ast, difflib, hashlib, sys, zipfile
from pathlib import Path
if len(sys.argv) < 3 or {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
def lire(z): return {n: zipfile.ZipFile(z).read(n).decode("utf-8", "replace") for n in zipfile.ZipFile(z).namelist() if not n.endswith("/")}
a, b = Path(sys.argv[1]), Path(sys.argv[2]); x, y = lire(a), lire(b)
for z in (a, b): print(f"{z.name} {hashlib.sha256(z.read_bytes()).hexdigest()}")
touches = [n for n in sorted(set(x) | set(y)) if x.get(n) != y.get(n)]; print(f"{len(touches)} fichier(s) sur {len(set(x) | set(y))} changent.")
for n in touches:
    note = " (seuls des commentaires changent)" if n.endswith(".py") and n in x and n in y and ast.dump(ast.parse(x[n])) == ast.dump(ast.parse(y[n])) else " (nouveau)" if n not in x else " (retiré)" if n not in y else ""
    print(f"\n## {n}{note}")
    for l in difflib.unified_diff(x.get(n, "").splitlines(), y.get(n, "").splitlines(), lineterm="", n=0):
        if l[:1] in "+-" and l[:3] not in ("+++", "---") and l[1:].strip(): print(l)
