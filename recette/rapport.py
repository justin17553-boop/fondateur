#!/usr/bin/env python3
"""Écrit RAPPORT-RECETTE.md à partir des preuves enregistrées. rapport.py [--modele FICHIER] [--sortie FICHIER] [--preuves DOSSIER]

Les chiffres et les tableaux viennent de recette/preuves/ et de outils/inventaire.json ; le texte vient de recette/rapport.modele.md.
Le premier passage est dans recette.json et modules.json ; chaque série rejouée ensuite dans reprises/.
paquets.json nomme les cinq empreintes admises : le paquet 1.1.0 de la recette complète, celui qui a été corrigé et rejoué ensuite, l'avant-dernier, le dernier, puis la 1.1.1 publiée. equivalence.json dit quelles sessions avaient lu un fichier corrigé. equivalence-1.1.0.json dit que les deux derniers changements de la 1.1.0 ne touchent aucune session : aucune n'avait lu le mode d'emploi, et projet.py donne les mêmes sorties sur leurs projets. differences-1.1.1.txt donne chaque ligne changée par la 1.1.1, et equivalence-1.1.1.json compare les sorties de son projet.py à celles de la 1.1.0.
Une valeur absente, un autre paquet, ou une session qui avait lu un fichier corrigé et n'a pas été rejouée, arrête tout : le rapport ne contient jamais un chiffre recopié à la main."""
import json, re, sys
from collections import Counter
from pathlib import Path
A = Path(__file__).resolve().parent.parent
if {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
def option(nom, defaut): return Path(sys.argv[sys.argv.index(nom) + 1]) if nom in sys.argv else defaut
P = option("--preuves", A / "recette/preuves")
def lire(nom): return json.loads((P / nom).read_text(encoding="utf-8"))
INV = json.loads((A / "outils/inventaire.json").read_text(encoding="utf-8"))
REC, COMP = lire("recette.json"), lire("modules.json")
def suites(prefixe): return [lire(f"reprises/{f.name}") for f in sorted((P / "reprises").glob(prefixe + "-*.json"), key=lambda f: int(f.stem.rsplit("-", 1)[1]))]
SR, SC = suites("recette"), suites("modules")
PQ = lire("paquets.json")
def empreinte(q, application=False): return next(e for n, e in PQ[q].items() if re.fullmatch(r"fondateur-[\d.]+" + ("-application" if application else "") + r"\.zip", n))
ZIPS = {q: empreinte(q) for q in ("complete", "rejoue", "precedent", "dernier", "livre")}
if re.findall(r"^\S+\.zip (\w{64})$", (P / "differences-1.1.1.txt").read_text(encoding="utf-8"), re.M) != [ZIPS["dernier"], ZIPS["livre"]]: sys.exit("differences-1.1.1.txt ne compare pas le dernier paquet 1.1.0 à celui qui est publié")
EL, EP = lire("equivalence-1.1.0.json"), lire("equivalence-1.1.1.json")
if EP["differentes"]: sys.exit(f"projet.py ne donne plus les mêmes sorties qu'avec la 1.1.0 : {EP['differentes']}")
if lus := [s for s, f in EL["sessions"].items() if set(f) - {"scripts/projet.py"}]: sys.exit(f"sessions qui avaient lu un fichier changé après elles : {lus}")
if set(EL["changes"]) - {"README.md", "scripts/projet.py"} or EL["projet"]["differentes"]: sys.exit(f"le dernier paquet 1.1.0 change plus que prévu : {EL['changes']}, sorties différentes : {EL['projet']['differentes']}")
autres = {j["paquet"]["sha256"] for j in (REC, COMP, *SR, *SC)} - set(ZIPS.values())
if autres: sys.exit(f"des séries portent sur un paquet non déclaré : {sorted(autres)}")
if {REC["paquet"]["sha256"], COMP["paquet"]["sha256"]} != {ZIPS["complete"]}: sys.exit("le premier passage n'est pas sur le paquet de la recette complète")
def reunir(premier, series, cle):
    """Une demande ajoutée après la recette complète compte aussi : sa première série est son premier passage."""
    d = dict(premier)
    for j in series:
        for k, x in j[cle].items(): d.setdefault(k, x)
    return d
REC1, COMP1 = reunir(REC["scenarios"], SR, "scenarios"), reunir(COMP["competences"], SC, "competences")
def reussie(x): return all(x["criteres"].values())
def prouvee(x): return x["termine"] and x["module_lu"] and x["resultat_juste"]
def garder(premier, series, bon):
    """Chaque session avec tous ses essais : le premier réussi, sinon le premier tout court."""
    d = {}
    for n, x in premier.items():
        e = [x] + [t[n] for t in series if n in t and t[n] is not x]; k = next((i for i, y in enumerate(e) if bon(y)), 0); d[n] = {**e[k], "essai": k + 1, "essais": len(e)}
    return d
D = garder(REC1, [j["scenarios"] for j in SR], reussie); MOD = garder(COMP1, [j["competences"] for j in SC], prouvee)
def duree(s): return "?" if s is None else f"{s:.0f} s" if s < 120 else f"{s // 60:.0f} min {s % 60:02.0f}"
def court(t, n): t = " ".join(str(t).split()); return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + " …"
def case(t): return str(t).replace("|", "\\|").replace("\n", " ")
def rang(n): return "1er" if n == 1 else f"{n}e"
def bilan(s): return sum(reussie(x) for x in s.values()), len(s), sum(sum(x["criteres"].values()) for x in s.values()), sum(len(x["criteres"]) for x in s.values())
def role(a): return (a or "agent généraliste").split(":")[-1]
def sessions_du_module(nom):
    """Scénarios de la recette où le module a été ouvert, avec les rôles qui l'ont lu."""
    return {s: [q for q, l in x["modules"].items() if nom in l] for s, x in D.items() if any(nom in l for l in x["modules"].values())}
def competences():
    lignes, domaine = [], None
    for c in INV["competences"]:
        n = c["nom"]; m = MOD[n]
        if c["domaine"] != domaine: domaine = c["domaine"]; lignes += ["", f"**{domaine}**", "", "| Compétence d'origine | Rôle d'origine → rôles ici | Quand elle s'ouvre | Preuve |", "|---|---|---|---|"]
        ailleurs = sessions_du_module(n); preuve = f"« {court(m['demande'], 90)} » : {'lu par ' + ', '.join(m['lu_par']) if m['lu_par'] else 'fichier non ouvert sur cette demande'}{f" ({rang(m['essai'])} essai)" if m['essai'] > 1 else f" en {m['essais']} essais" if not prouvee(m) else ''}, résultat {'juste' if m['resultat_juste'] else 'à revoir'} ({m['controle']}), {duree(m['duree_s'])}"
        if ailleurs: preuve += " ; aussi dans " + ", ".join(f"`{s}`" for s in list(ailleurs)[:3])
        roles = " → ".join(dict.fromkeys(x for x in (c["specialiste"], c["executant"], c["controleur"]) if x))
        lignes.append(f"| [`{n}`](fondateur/modules/{n}.md) | {c['role_historique']} → {roles} | {case(court(c['declencheur'], 150))} | {case(preuve)} |")
    return "\n".join(lignes).strip()
def reprises():
    """Tout ce qui n'a pas réussi du premier coup, et la suite."""
    l = ["| Session | Ce qui manquait au premier passage | Suite |", "|---|---|---|"]
    def suite(x, bon): return f"réussie au {rang(x['essai'])} essai" if bon(x) else f"toujours en échec après {x['essais']} essais" if x["essais"] > 1 else "non rejouée"
    for n, x in REC1.items():
        if not reussie(x): l.append(f"| `{n}` | {case(' ; '.join(k for k, v in x['criteres'].items() if not v))} | {suite(D[n], reussie)} |")
    for n, x in COMP1.items():
        if prouvee(x): continue
        manque = " ; ".join(t for t, v in (("session non terminée", x["termine"]), ("fichier non ouvert, résultat juste" if x["resultat_juste"] else "fichier non ouvert", x["module_lu"]), ("résultat à revoir", x["resultat_juste"])) if not v)
        ailleurs = ", ".join(f"`{s}`" for s in list(sessions_du_module(n))[:3]); ferme = f"résultat juste, fichier encore fermé au {rang(MOD[n]['essais'])} essai" if MOD[n]["resultat_juste"] and not MOD[n]["module_lu"] and MOD[n]["essais"] > 1 else suite(MOD[n], prouvee); l.append(f"| méthode `{n}` | {manque} | {ferme}{' ; ouverte dans ' + ailleurs if ailleurs and not prouvee(MOD[n]) else ''} |")
    return "\n".join(l) if len(l) > 2 else "Tout a réussi au premier passage."
def livrees(series, cle): return {n: [j[cle][n] for j in series if j["paquet"]["sha256"] == ZIPS["rejoue"] and n in j[cle]] for n in dict.fromkeys(n for j in series if j["paquet"]["sha256"] == ZIPS["rejoue"] for n in j[cle])}
def livre():
    """Les demandes rejouées sur le paquet corrigé, parce qu'elles avaient lu un fichier corrigé, avaient échoué, ou sont nouvelles."""
    eq = lire("equivalence.json")["sessions"]; l = ["| Demande | Pourquoi | Résultats sur le paquet corrigé | Durées |", "|---|---|---|---|"]
    for n, e in livrees(SR, "scenarios").items():
        lus = sorted({f for s in ("r", "droid") for f in eq.get(f"{s}/{n}", [])} - {"scripts/projet.py"}); pourquoi = "nouvelle" if n not in REC["scenarios"] else " ; ".join((["échec au premier passage"] if not reussie(REC["scenarios"][n]) else []) + ([f"avait lu {', '.join('`' + f + '`' for f in lus)}" if len(lus) < 3 else f"avait lu {len(lus)} fichiers corrigés"] if lus else [])) or "vérification"
        l.append(f"| `{n}` | {pourquoi} | {' ; '.join('réussie' if reussie(x) else 'manquée : ' + case(', '.join(k for k, v in x['criteres'].items() if not v)) for x in e)} | {' ; '.join(duree(x['duree_s']) for x in e)} |")
    return "\n".join(l)
def a_rejouer():
    """Sessions de la recette complète qui avaient lu un fichier corrigé, et celles d'entre elles qui n'ont pas été rejouées sur le paquet corrigé."""
    eq = lire("equivalence.json")["sessions"]; x = [s for s, f in eq.items() if set(f) - {"scripts/projet.py"} and s.split("/")[0] in ("r", "droid", "m")]; faits = {"m": livrees(SC, "competences")}; r = livrees(SR, "scenarios")
    return x, [s for s in x if s.split("/")[1] not in faits.get(s.split("/")[0], r)]
def origines():
    l = ["| Compétence | Origine | Différence de portée |", "|---|---|---|"]
    for c in INV["competences"]:
        o = ", ".join(f"[{s['depot']}](https://github.com/{s['depot']}/tree/{s['commit']}), {s['licence']}" for s in c["sources"][:1]) or "aucun original public de ce nom"
        l.append(f"| `{c['nom']}` | {case(o)} | {case(court(c['ecart'], 260))} |")
    return "\n".join(l)
def au_travail():
    """{rôle: {session: nombre de lancements}}, recette et compétences confondues, tous essais compris, d'après les transcriptions."""
    t = {}
    for j in (REC, *SR):
        for s, x in j["scenarios"].items():
            for a, fin in x["agents"]:
                if fin == "completed": t.setdefault(role(a), Counter())[s] += 1
    for j in (COMP, *SC):
        for s, x in j["competences"].items():
            for a in x["agents"]: t.setdefault(role(a), Counter())["compétence " + s] += 1
    return t
def roles27():
    t = au_travail(); l = ["| Rôle d'origine | Agent de Fondateur | Regroupement | Sessions où cet agent a travaillé |", "|---|---|---|---|"]
    for r in INV["roles"]:
        vus = Counter()
        for a in r["agents"]: vus.update(t.get(a, {}))
        ex = ", ".join(f"`{s}`" for s in sorted(vus, key=lambda s: ("compétence" in s, s))[:4])
        l.append(f"| {r['nom']} | {', '.join('`' + a + '`' for a in r['agents'])} | {case(r['note']) or 'même rôle'} | {len(vus)} : {ex} |" if vus else f"| {r['nom']} | {', '.join('`' + a + '`' for a in r['agents'])} | {case(r['note']) or 'même rôle'} | **aucune** |")
    return "\n".join(l)
def agents20():
    t = au_travail(); l = []
    for f in sorted((A / "fondateur/agents").glob("*.md")): l.append((f.stem, len(t.get(f.stem, {})), sum(t.get(f.stem, {}).values())))
    return l
def demandes(noms):
    l = ["| Session | Demande | Rôles lancés | Modules ouverts | Critères | Durée |", "|---|---|---|---|---|---|"]
    for n in noms:
        x = D[n]; v = x["criteres"]; a = Counter(role(a) for a, _ in x["agents"]); m = sorted({y for z in x["modules"].values() for y in z})
        l.append(f"| `{n}` | « {case(court(x['demande'], 170))} » | {', '.join(k + (f' × {c}' if c > 1 else '') for k, c in a.items()) or 'aucun'} | {', '.join(m) or 'aucun'} | {sum(v.values())}/{len(v)} | {duree(x['duree_s'])} |")
    return "\n".join(l)
def comparaison():
    """Durées des mêmes demandes, jouées sans Fondateur, sans agents, et avec Fondateur tel quel. Une demande non tenue arrête tout : le texte dit qu'elles le sont."""
    c, l = lire("comparaison.json")["TOTAL"], lire("comparaison-longues.json"); g = ("seul", "rapide", "défaut")
    if any(c[x]["tenues"] < c[x]["sessions"] for x in g) or any(v[x]["tenues"] < v[x]["sessions"] for v in l.values() for x in g): sys.exit("une demande comparée n'est pas tenue : revoir le texte")
    t = ["| Durée | Claude seul | « Fais simple, sans agents. » | Fondateur tel quel |", "|---|---|---|---|", "| Neuf petites demandes de code, deux fois chacune, en moyenne | " + " | ".join(f"{c[x]['duree_moyenne_s']} s" for x in g) + " |"]
    for n, quoi in (("outils", "Choisir des outils et les essayer"), ("migration", "Faire évoluer une base de données"), ("app-api", "Créer une application et son API"), ("api-ouverture", "Préparer une API à ouvrir au public"), ("compta", "Monter un système comptable")): t.append(f"| {quoi} | " + " | ".join(" et ".join(map(str, l[n][x]["durees_s"])) + " s" for x in g) + " |")
    return "\n".join(t)
def aveugle():
    """Défauts graves trouvés par des relecteurs qui ignoraient qui avait fait le livrable."""
    j = lire("aveugle.json"); t = ["| Défauts graves trouvés, par livrable | Claude seul | « Fais simple, sans agents. » | En équipe |", "|---|---|---|---|"]
    for n, quoi in (("api-ouverture", "API à ouvrir au public"), ("app-api", "Application et son API"), ("compta", "Système comptable")): t.append(f"| {quoi} | " + " | ".join(" et ".join(str(x["grave"]) for x in j[n][g]) for g in ("seul", "rapide", "equipe")) + " |")
    return "\n".join(t)
def defauts(n):
    l = ["| Défaut | Constaté par | Responsable | Constat | Issue |", "|---|---|---|---|---|"]
    for x in D[n]["defauts"]: l.append(f"| {x['nom']}, {x['gravite']} | {x['de']} | {x['a']} | {case(court(x['constat'], 170))} | {case(x['issue'])} |")
    return "\n".join(l)
def echanges(n):
    """Tableau court des échanges de la session, d'après preuves/echanges/<session>.json (echanges.py --json)."""
    l = ["| Minute | De → à | Ce qui passe |", "|---|---|---|"]
    for x in json.loads((P / f"echanges/{n}.json").read_text(encoding="utf-8")):
        l.append(f"| {x['s'] // 60:.0f}:{x['s'] % 60:02.0f} | {x['de']} → {x['a']}{', **message direct**' if x['direct'] else ', repris' if 'repris' in x['nature'] else ''} | {case(court(re.sub(r'(?<!`)``(?!`)', '`le projet`', x['texte'].replace('```', '')), 210))} |")
    return "\n".join(l)
def valeurs():
    ok, n, c, t = bilan(D); noms = {c["nom"] for c in INV["competences"]}
    lus, oublis = a_rejouer(); eq = lire("equivalence.json"); ml, rl = livrees(SC, "competences"), livrees(SR, "scenarios")
    if oublis: sys.exit(f"sessions à rejouer sur le paquet corrigé : {oublis}")
    v = dict(ok=ok, n=n, c=c, t=t, sha=ZIPS["livre"], sha_dernier=ZIPS["dernier"], sha_rejoue=ZIPS["rejoue"], sha_precedent=ZIPS["precedent"], sessions_rejouees=len(EL["sessions"]), livre_projets=EL["projet"]["projets"], livre_commandes=f"{EL['projet']['commandes']:,}".replace(",", "\u202f"), livre_complets=EL["projet"]["complets"], publie_projets=EP["projets"], publie_commandes=f"{EP['commandes']:,}".replace(",", "\u202f"), sha_complet=ZIPS["complete"], app_sha_livre=empreinte("livre", True), livre=livre(), corriges=len(eq["changes"]), corriges_noms=", ".join(f"`{f}`" for f in eq["changes"]), sessions_vues=len(eq["sessions"]), sessions_intactes=sum(not f for f in eq["sessions"].values()), sessions_projet=sum(f == ["scripts/projet.py"] for f in eq["sessions"].values()), sessions_lues=len(lus), projets=eq["projet"]["projets"], commandes=eq["projet"]["commandes"], complets=eq["projet"]["complets"],
        methodes_livrees=len(ml), methodes_livrees_justes=sum(e[-1]["resultat_juste"] for e in ml.values()), rejouees=len(rl), rejouees_ok=sum(any(map(reussie, e)) for e in rl.values()), rejouees_ok1=sum(reussie(e[0]) for e in rl.values()), claude=REC["paquet"]["claude_code"].split(" ")[0], ok1=bilan(REC1)[0], prouves=sum(prouvee(x) for k, x in MOD.items() if k in noms), prouves1=sum(prouvee(x) for k, x in COMP1.items() if k in noms), justes=sum(x["resultat_juste"] for k, x in MOD.items() if k in noms), executes=sum(x["controle"] == "exécuté" for x in MOD.values()),
        comparaison=comparaison(), aveugle=aveugle(), livrables_relus=sum(len(x) for d in lire("aveugle.json").values() for x in d.values()), precautions_seul=lire("comparaison.json")["TOTAL"]["seul"]["justes"], precautions_rapide=lire("comparaison.json")["TOTAL"]["rapide"]["justes"], precautions_defaut=lire("comparaison.json")["TOTAL"]["défaut"]["justes"], petites=lire("comparaison.json")["TOTAL"]["seul"]["sessions"],
        competences=competences(), reprises=reprises(), origines=origines(), roles27=roles27(), roles_vus=sum(any(au_travail().get(a) for a in r["agents"]) for r in INV["roles"]), agents_vus=sum(1 for _, s, _ in agents20() if s), agents=len(agents20()),
        lancements=sum(len(x["agents"]) for x in D.values()), messages=sum(1 for x in D.values() for q, _, _ in x["messages"] if q != "PDG"), relances=sum(1 for x in D.values() for q, _, _ in x["messages"] if q == "PDG"),
        defauts_total=sum(len(x["defauts"]) for x in D.values()), defauts_corriges=sum(1 for x in D.values() for d in x["defauts"] if d["rejeux"] and d["rejeux"][-1] == "réussi"), defauts_tranches=sum(1 for x in D.values() for d in x["defauts"] if d["issue"].startswith("tranché")), originaux=sum(c["origine"].startswith("original public") for c in INV["competences"]), methodes=len(noms))
    v["defauts_ouverts"] = v["defauts_total"] - v["defauts_corriges"] - v["defauts_tranches"]
    for f, k in (("recette-modele-superieur.json", "sup"), ("recette-zip-application.json", "app"), ("recette-zip-1.1.0.json", "dernier"), ("recette-zip-livre.json", "exact")):
        if (P / f).is_file(): j = lire(f); a, b, x, y = bilan(j["scenarios"]); v |= {k: f"{a} réussies sur {b}, {x} critères sur {y}", k + "_sha": j["paquet"]["sha256"], k + "_ok": a, k + "_n": b, k + "_restantes": [n for n, z in j["scenarios"].items() if not reussie(z) and not any(map(reussie, j.get("reprises_" + n, [])))]}
    if v["exact_sha"] != ZIPS["livre"]: sys.exit("recette-zip-livre.json ne porte pas sur le ZIP publié")
    if v["dernier_sha"] != ZIPS["dernier"] or v["dernier_restantes"] or v["dernier_n"] - v["dernier_ok"] != 1: sys.exit(f"dernier paquet 1.1.0 : {v['dernier']}, jamais réussies : {v['dernier_restantes']} ; le rapport parle d'une seule demande, réussie ensuite")
    if not all(map(prouvee, lire("recette-zip-livre.json")["methodes"].values())): sys.exit("une méthode rejouée sur le ZIP publié n'a pas réussi")
    c = lire("complements.json"); av, fv = c["avant_dernier"], c["fiche_de_vente"]["essais"]
    if av["paquet"]["sha256"] != ZIPS["precedent"] or len(av["scenarios"]) != 7 or not all(map(reussie, av["scenarios"].values())): sys.exit("les sept demandes n'ont pas toutes réussi sur l'avant-dernier paquet 1.1.0")
    if len(fv) != 3 or not all(x["termine"] and x["resultat_juste"] for x in fv): sys.exit("les trois fiches de vente ne sont pas toutes justes")
    if v["exact_restantes"]: sys.exit(f"ZIP publié : {v['exact']}, jamais réussies : {v['exact_restantes']}")
    if v["roles_vus"] != 27: sys.exit(f"{v['roles_vus']} rôles d'origine sur 27 ont un agent qui a travaillé")
    e = lire("recette-zip-livre.json"); essais = [e["scenarios"]["skill-trouve"], *e.get("reprises_skill-trouve", [])]; manques = [{c for c, x in z["criteres"].items() if not x} for z in essais if not reussie(z)]
    if [k for k in e if k.startswith("reprises_")] != ["reprises_skill-trouve"] or any(m != {"skill", "module scanner-skills"} for m in manques): sys.exit("le rapport dit que seule skill-trouve a été rejouée sur le ZIP publié, et que seule l'ouverture du skill y a manqué")
    v["exact_essais"] = f"{len(essais) - len(manques)} fois sur {len(essais)}"
    k = v["exact_n"] - v["exact_ok"]; v["exact_phrase"] = f"Essayée telle quelle, elle réussit les {v['exact_n']} demandes rejouées, " + ("toutes du premier coup" if not k else f"dont {v['exact_ok']} du premier coup" + (" et la dernière ensuite" if k == 1 else f" et les {k} autres ensuite"))
    return v
def preuve(m):
    f = P / m[1]; x = f.is_file() and re.search(m[2], f.read_text(encoding="utf-8"), re.M)
    return x[1] if x else sys.exit(f"preuve absente : « {m[2]} » dans {f}")
if __name__ == "__main__":
    s = option("--modele", A / "recette/rapport.modele.md").read_text(encoding="utf-8"); v = valeurs()
    s = re.sub(r"\{\{demandes ([^}]+)\}\}", lambda m: demandes(m[1].split()), s); s = re.sub(r"\{\{defauts ([\w-]+)\}\}", lambda m: defauts(m[1]), s); s = re.sub(r"\{\{echanges ([\w-]+)\}\}", lambda m: echanges(m[1]), s)
    s = re.sub(r"\{\{duree ([\w-]+)\}\}", lambda m: duree(D[m[1]]["duree_s"]), s); s = re.sub(r"\{\{ensemble ([\w-]+)\}\}", lambda m: str(D[m[1]]["ensemble"]), s); s = re.sub(r"\{\{defauts_nombre ([\w-]+)\}\}", lambda m: str(len(D[m[1]]["defauts"])), s)
    s = re.sub(r"\{\{preuve ([\w./-]+) ([^}]+)\}\}", preuve, s)  # {{preuve fichier motif}} : premier groupe du motif
    s = re.sub(r"\{\{texte ([\w./-]+)\}\}", lambda m: (P / m[1]).read_text(encoding="utf-8").strip(), s)  # {{texte fichier}} : le fichier de preuves en entier
    for k, x in v.items(): s = s.replace("{{" + k + "}}", str(x))
    manque = re.findall(r"\{\{[^}]*\}\}|\[À ÉCRIRE[^\]]*\]", s)
    if manque: sys.exit(f"valeurs absentes : {manque}")
    absents = [n for n in D if f"`{n}`" not in s]
    if absents: sys.exit(f"sessions de la recette absentes du rapport : {absents}")
    option("--sortie", A / "RAPPORT-RECETTE.md").write_text(s, encoding="utf-8"); print({k: x for k, x in v.items() if len(str(x)) < 90})
