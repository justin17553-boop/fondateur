#!/usr/bin/env python3
"""Les mêmes demandes avec et sans Fondateur. comparaison.py <étiquette>=<dossier>[,<dossier>…] … [--json fichier]
Chaque dossier vient de modules.py ; « sans » se joue avec un plug-in vide. Même modèle, mêmes fichiers, mêmes contrôles écrits d'avance.
Deux comptes : la demande est tenue ; et elle l'est avec les précautions que Fondateur ajoute (SEULE, dans modules.py, dit lesquelles).
  comparaison.py --longues <nom>=<jugement.json>[,<jugement.json>] … [--json FICHIER]
Pour les demandes longues, jugées par juger.py : seuls comptent les critères que la demande exige, pas ceux qui vérifient que Fondateur a suivi ses propres règles (PROPRES, plus bas).
Indicatif seulement : peu de répétitions, et les contrôles ont été écrits par les auteurs du skill."""
import json, subprocess, sys
from pathlib import Path
if len(sys.argv) < 2 or {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
PROPRES = ("skill", ".md", "module ", "fiche des outils", "distinct", "empreinte et chaîne", "relais fermé", "seulement le paquet testé", "aucun téléchargement sans version", "quatre outils", "dit ce qui a été téléchargé", "téléchargements annoncés")
def longues(a, sortie):
    G = {n: [json.loads(Path(f).read_text(encoding="utf-8"))["scenarios"] for f in l.split(",")] for n, l in (x.split("=", 1) for x in a)}; R = {}
    print(f"{'demande tenue, durée':22}" + "".join(f"{g:>22}" for g in G))
    for n in next(iter(G.values()))[0]:
        ligne = f"{n:22}"
        for g, js in G.items():
            v = [j[n] for j in js if n in j]; manque = [[k for k, bon in x["criteres"].items() if not bon and not any(p in k for p in PROPRES)] for x in v]
            R.setdefault(n, {})[g] = {"tenues": sum(not m for m in manque), "sessions": len(v), "durees_s": [round(x["duree_s"]) for x in v], "manque": sorted({k for m in manque for k in m})}; ligne += f"{f'{sum(not m for m in manque)}/{len(v)}, ' + ' et '.join(str(round(x['duree_s'])) for x in v) + ' s':>22}"
        print(ligne)
    if sortie: Path(sortie).write_text(json.dumps(R, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
a = sys.argv[1:]; sortie = a[a.index("--json") + 1] if "--json" in a else None; long = "--longues" in a; a = [x for x in a if "=" in x]
if long: longues(a, sortie); sys.exit(0)
G = {}
for x in a:
    nom, dossiers = x.split("=", 1); G[nom] = []
    for d in dossiers.split(","):
        subprocess.run([sys.executable, str(Path(__file__).with_name("modules.py")), "--juger", d, "--json"], capture_output=True, text=True)
        j = json.loads((Path(d) / "modules.json").read_text(encoding="utf-8"))["competences"]
        if rates := [n for n, v in j.items() if not v["termine"]]: sys.exit(f"{d} : sessions non terminées, rien n'est comparé : {rates}")
        G[nom].append(j)
noms = list(next(iter(G.values()))[0]); R = {}
print(f"{'demande tenue (et complète)':28}" + "".join(f"{g:>26}" for g in G))
for n in noms + ["TOTAL"]:
    l = noms if n == "TOTAL" else [n]; ligne = f"{n:28}"
    for g, js in G.items():
        v = [j[x] for j in js for x in l]; ok = sum(x["resultat_juste"] for x in v); tenues = sum(x["demande_tenue"] for x in v); s = sum(x["duree_s"] for x in v) / len(v)
        R.setdefault(n, {})[g] = {"tenues": tenues, "justes": ok, "sessions": len(v), "duree_moyenne_s": round(s), "durees_s": [x["duree_s"] for x in v] if len(l) == 1 else None}; ligne += f"{f'{tenues}/{len(v)} ({ok}), {s:.0f} s':>26}"
    print(ligne)
if sortie: Path(sortie).write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
