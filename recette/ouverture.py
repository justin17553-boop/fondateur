#!/usr/bin/env python3
"""Fondateur s'ouvre-t-il sans être appelé par son nom ? ouverture.py <zip> <dossier> [répétitions] [modèle, ou - pour le sien] [compétence…] [--coupe N]
Les demandes de modules.py, ou celles de lancer.py que l'on nomme, avec leurs fichiers de départ, dans un dossier au nom neutre : le nom de la compétence dans le chemin soufflerait la réponse.
Chaque session est neuve et s'arrête dès l'ouverture du skill, ou à la fin de la réponse. --coupe N : aussi après N appels d'outil sans ouverture, pour comparer vite deux descriptions. Les demandes Stripe sont hors mesure : elles n'ouvrent leur méthode que sur demande."""
import json, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
if len(sys.argv) < 3 or {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
COUPE = int(sys.argv.pop(sys.argv.index("--coupe") + 1)) if "--coupe" in sys.argv else 0
if COUPE: sys.argv.remove("--coupe")
Z, T, N, M, NOMS = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), int((sys.argv[3:4] or [1])[0]), [x for x in sys.argv[4:5] if x != "-"], sys.argv[5:]
import lancer, modules
S = {**lancer.S, **modules.S}; NOMS = NOMS or [n for n in modules.S if "stripe" not in n]  # un nom donné peut aussi être une demande complète de lancer.py
def un(a):
    n, _ = a
    with tempfile.TemporaryDirectory(dir=T, ignore_cleanup_errors=True) as base:
        d = Path(base) / "projet"; lancer.preparer(S[n], d)
        q = subprocess.Popen(["claude", "-p", S[n]["p"], "--setting-sources", "project", "--strict-mcp-config", "--output-format", "stream-json", "--verbose", "--permission-mode", "acceptEdits", "--allowedTools", lancer.OUTILS, *(["--model", *M] if M else []), "--plugin-dir", str(Z)],
            cwd=d, env=lancer.environnement(Path(base) / "config"), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True)
        vu, reponse, gestes = False, None, 0
        for l in q.stdout:
            try: e = json.loads(l)
            except ValueError: continue
            if e.get("type") == "assistant" and any(b["type"] == "tool_use" and b["name"] == "Skill" and "fondateur" in str(b["input"]) for b in e["message"]["content"]): vu = True; break
            if e.get("type") == "assistant" and not e.get("parent_tool_use_id"): gestes += sum(b["type"] == "tool_use" for b in e["message"]["content"])
            if COUPE and gestes >= COUPE: reponse = True; break
            if e.get("type") == "result": reponse = not e.get("is_error"); break
        q.terminate()  # une fenêtre de retouche ou un serveur d'essai peut garder la session ouverte après sa réponse
        try: q.wait(20)
        except subprocess.TimeoutExpired: q.kill(); q.wait()
        q.stdout.close()
    return n, vu, vu or reponse
if __name__ == "__main__":
    T.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(8) as x: r = list(x.map(un, [(n, i) for i in range(N) for n in NOMS]))
    if rates := [n for n, _, fini in r if not fini]: sys.exit(f"sessions sans réponse, rien n'est mesuré : {rates}")
    for n in NOMS:
        v = [vu for m, vu, _ in r if m == n]
        if not all(v): print(f"{sum(v)}/{len(v)}  {n}")
    print(f"{sum(vu for _, vu, _ in r)}/{len(r)} ouvertures, {len(NOMS)} demandes, modèle {M[0] if M else 'par défaut'}")
