#!/usr/bin/env python3
"""Écrit RAPPORT-RECETTE.md pour une version corrective, jouée en partie. rapport_correctif.py [--preuves DOSSIER] [--modele FICHIER] [--sortie FICHIER]

Le rapport complet reste celui de la version précédente (rapport-1.2.md, preuves à la racine de preuves/). Celui-ci dit ce qui a été rejoué sur le nouveau paquet et le compare à elle.
Preuves de la version : preuves/1.2.1/, avec recette.json et modules.json (premier passage), reprises/ (séries rejouées), conversations/ et les relevés en texte. paquet.json nomme le ZIP livré.
Une série jouée avec un autre paquet, un chiffre absent ou une session passée sous silence arrête tout : aucun chiffre n'est recopié à la main."""
import json, re, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from lancer import S as TOUTES
from pathlib import Path
if {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
ICI = Path(__file__).resolve().parent; A = ICI.parent
def option(nom, defaut): return Path(sys.argv[sys.argv.index(nom) + 1]) if nom in sys.argv else defaut
P, AVANT = option("--preuves", ICI / "preuves/1.2.1") if __name__ == "__main__" else ICI / "preuves/1.2.1", ICI / "preuves"  # importé par documents.py, dont l'option --preuves désigne un autre dossier
def lire(f): return json.loads(Path(f).read_text(encoding="utf-8"))
PAQUET = lire(P / "paquet.json"); SHA = PAQUET["sha256"]; VERSION = PAQUET["version"]
def verifier(j, f):
    e = j["paquet"]["sha256"] if isinstance(j["paquet"], dict) else j["paquet"]
    if e != SHA: sys.exit(f"{f} porte sur un autre paquet : {e[:12]}")
    return j
def duree(s): return "" if s is None else f"{s:.0f} s" if s < 120 else f"{s // 60:.0f} min {s % 60:02.0f}"
def court(t, n): t = " ".join(str(t).split()); return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + " …"
def case(t): return str(t).replace("|", "\\|")
def rang(n): return "1er" if n == 1 else f"{n}e"
def reussie(x): return all(x["criteres"].values())
def juste(x): return x["termine"] and x["resultat_juste"]
def ouverts(D, noms=None):
    """(ouverts, attendus) au premier passage : les demandes dont un critère veut que le skill s'ouvre."""
    o = [e[0]["criteres"]["skill"] for n, e in D.items() if "skill" in e[0]["criteres"] and (noms is None or n in noms)]; return f"{sum(o)} sur {len(o)}"
def suites(d, prefixe, cle): return [verifier(lire(f), f.name)[cle] if d == P else lire(f)[cle] for f in sorted((d / "reprises").glob(prefixe + "-*.json"), key=lambda f: int(f.stem.rsplit("-", 1)[1]))]
def essais(d, premier, prefixe, cle):
    """{nom: [premier passage, reprises…]}"""
    r = {n: [x] for n, x in (verifier(lire(d / premier), premier) if d == P else lire(d / premier))[cle].items()}
    for s in suites(d, prefixe, cle):
        for n, x in s.items(): r.setdefault(n, []).append(x)
    return r
DEM, MET = essais(P, "recette.json", "recette", "scenarios"), essais(P, "modules.json", "modules", "competences")
DEM0, MET0 = essais(AVANT, "recette.json", "recette", "scenarios"), essais(AVANT, "modules.json", "modules", "competences")
CONV = {f.stem: verifier(lire(f), f.name) for f in sorted((P / "conversations").glob("*.json"))} if (P / "conversations").is_dir() else {}
CONV0 = {f.stem: lire(f) for f in sorted((AVANT / "conversations").glob("*.json"))}
NOMS = {c["nom"] for c in lire(A / "outils/inventaire.json")["competences"]}  # les autres sessions de modules.py sont des témoins : une demande où la méthode doit rester fermée
def issue(e, bon):
    k = next((i for i, x in enumerate(e) if bon(x)), None)
    return "réussie" if k == 0 else f"réussie au {rang(k + 1)} essai" if k else f"manquée, {len(e)} essai{'s' if len(e) > 1 else ''}"
def retenu(e, bon): return next((x for x in e if bon(x)), e[-1])
def demandes():
    l = [f"| Session | Demande | 1.2.0 | {VERSION} | Durée, 1.2.0 | Durée, {VERSION} |", "|---|---|---|---|---|---|"]
    for n, e in DEM.items():
        a = DEM0.get(n); l.append(f"| `{n}` | « {case(court(e[0]['demande'], 150))} » | {issue(a, reussie) if a else 'nouvelle'} | {issue(e, reussie)} | {duree(a[0]['duree_s']) if a else ''} | {duree(e[0]['duree_s'])} |")
    return "\n".join(l)
def manques():
    l = ["| Session | Ce qui manquait au premier passage | Suite |", "|---|---|---|"]
    for n, e in DEM.items():
        if not reussie(e[0]): l.append(f"| `{n}` | {case(' ; '.join(k for k, v in e[0]['criteres'].items() if not v))} | {issue(e, reussie)} |")
    for n, e in MET.items():
        if not juste(e[0]): l.append(f"| méthode `{n}` | {'résultat à revoir' if e[0]['termine'] else 'session non terminée'} | {issue(e, juste)} |")
    for n, j in CONV.items():
        if not all(j["criteres"].values()): l.append(f"| conversation `{n}` | {case(' ; '.join(k for k, v in j['criteres'].items() if not v))} | {'même manque dans la 1.2.0' if [k for k, v in j['criteres'].items() if not v] == [k for k, v in CONV0.get(n, j)['criteres'].items() if not v] and n in CONV0 else 'non rejouée'} |")
    return "\n".join(l) if len(l) > 2 else "Tout a réussi au premier passage."
def methodes():
    l = [f"| Méthode | Demande | Méthode ouverte | Résultat |", "|---|---|---|---|"]
    for n, e in MET.items(): l.append(f"| {f'[`{n}`](fondateur/skills/fondateur/modules/{n}.md)' if n in NOMS else f'`{n}`, témoin : les méthodes Stripe doivent rester fermées'} | « {case(court(e[0]['demande'], 110))} » | {'oui' if e[0]['module_lu'] else 'non'} | {'juste' if juste(e[0]) else issue(e, juste)} ({retenu(e, juste)['controle']}) |")
    return "\n".join(l)
def conversations():
    l = [f"| Conversation | Critères, 1.2.0 | Critères, {VERSION} | Durée, 1.2.0 | Durée, {VERSION} |", "|---|---|---|---|---|"]; c = lambda j: f"{sum(j['criteres'].values())}/{len(j['criteres'])}"
    for n, j in CONV.items(): l.append(f"| [`{n}`](recette/preuves/{P.name}/conversations/{n}.md) | {c(CONV0[n]) if n in CONV0 else ''} | {c(j)} | {duree(CONV0[n]['duree_s']) if n in CONV0 else ''} | {duree(j['duree_s'])} |")
    return "\n".join(l)
def preuve(m):
    """{{preuve fichier motif}} : le premier groupe du motif, lu dans preuves/<version>/, ou dans preuves/ si le fichier commence par « / »."""
    f = AVANT / m[1][1:] if m[1].startswith("/") else P / m[1]; x = f.is_file() and re.search(m[2], f.read_text(encoding="utf-8"), re.M)
    return x[1] if x else sys.exit(f"preuve absente : « {m[2]} » dans {f}")
def valeurs():
    rej = NOMS & set(MET); liste = lambda l: ", ".join(f"`{x}`" for x in sorted(l)) or "aucune"
    defauts = [d for e in DEM.values() for d in retenu(e, reussie)["defauts"]]; somme = lambda D, k: sum(e[0]["duree_s"] or 0 for n, e in D.items() if k(n))
    veulent = {n for n in DEM if n in DEM0 and all('skill' in D[n][0]['criteres'] for D in (DEM, DEM0))}  # la même base des deux côtés
    communes = set(DEM) & set(DEM0); avant = {n: DEM0[n] for n in communes}; met0 = {n: MET0[n] for n in rej if n in MET0}; t0, t1 = somme(DEM0, lambda n: n in communes), somme(DEM, lambda n: n in communes)
    return dict(version=VERSION, fichier=PAQUET["fichier"], sha=SHA, claude=lire(P / "recette.json")["paquet"]["claude_code"].split(" ")[0],
        n=len(DEM), n_total=len(TOUTES), nc=len(communes), okc=sum(any(map(reussie, e)) for e in avant.values()), okc1=sum(reussie(e[0]) for e in avant.values()), absentes=liste(set(TOUTES) - set(DEM)), skc=ouverts(DEM0, veulent), sk=ouverts(DEM, veulent), met_absentes=liste(NOMS - rej), ok=sum(any(map(reussie, e)) for e in DEM.values()), ok1=sum(reussie(e[0]) for e in DEM.values()), n0=len(DEM0), ok0=sum(any(map(reussie, e)) for e in DEM0.values()), ok01=sum(reussie(e[0]) for e in DEM0.values()),
        c=sum(sum(retenu(e, reussie)["criteres"].values()) for e in DEM.values()), t=sum(len(retenu(e, reussie)["criteres"]) for e in DEM.values()),
        methodes=len(NOMS), met=len(rej), justesc1=sum(juste(e[0]) for e in met0.values()), lusc=sum(e[0]["module_lu"] for e in met0.values()), justes=sum(any(map(juste, e)) for n, e in MET.items() if n in NOMS), justes1=sum(juste(e[0]) for n, e in MET.items() if n in NOMS), lus=sum(e[0]["module_lu"] for n, e in MET.items() if n in NOMS), justes01=sum(juste(e[0]) for n, e in MET0.items() if n in NOMS), lus0=sum(e[0]["module_lu"] for n, e in MET0.items() if n in NOMS),
        conv=len(CONV), total_conv0=len(CONV0), conv_ok=sum(all(j["criteres"].values()) for j in CONV.values()), conv_c=sum(sum(j["criteres"].values()) for j in CONV.values()), conv_t=sum(len(j["criteres"]) for j in CONV.values()),
        defauts=len(defauts), corriges=sum(bool(d["rejeux"]) and d["rejeux"][-1] == "réussi" for d in defauts), tranches=sum(d["issue"].startswith("tranché") for d in defauts), agents=len({(a or "").split(":")[-1] for e in DEM.values() for a, _ in retenu(e, reussie)["agents"] if (a or "").startswith("fondateur:")}),
        temps0=duree(t0), temps=duree(t1), ecart=f"{'−' if t1 <= t0 else '+'} {abs(t1 - t0) / t0 * 100:.0f} %", demandes=demandes(), manques=manques(), table_methodes=methodes(), conversations=conversations())
if __name__ == "__main__":
    s, v = option("--modele", ICI / "rapport-correctif.modele.md").read_text(encoding="utf-8"), valeurs()
    s = re.sub(r"\{\{preuve (\S+) ([^}]+)\}\}", preuve, s)
    for k, x in v.items(): s = s.replace("{{" + k + "}}", str(x))
    if manque := re.findall(r"\{\{[^}]*\}\}|\[À ÉCRIRE[^\]]*\]", s): sys.exit(f"valeurs absentes : {manque}")
    if muettes := [n for n in (*DEM, *MET, *CONV) if f"`{n}`" not in s]: sys.exit(f"sessions absentes du rapport : {muettes}")
    option("--sortie", A / "RAPPORT-RECETTE.md").write_text(s, encoding="utf-8"); print({k: x for k, x in v.items() if len(str(x)) < 70})
