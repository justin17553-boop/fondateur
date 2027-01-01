#!/usr/bin/env python3
"""Écrit RAPPORT-RECETTE.md à partir des preuves enregistrées. rapport.py [--modele FICHIER] [--sortie FICHIER] [--preuves DOSSIER]

Les chiffres et les tableaux viennent de recette/preuves/ et de outils/inventaire.json ; le texte vient de recette/rapport.modele.md.
Demandes et méthodes : le premier passage est dans recette.json et modules.json ; chaque série rejouée ensuite dans reprises/. Conversations : conversations/, une par fichier, et reprises/conversations/ pour celles qui ont été rejouées.
paquets.json nomme les empreintes admises : « complete », le paquet de la recette ; « rejoue », le paquet corrigé d'après elle ; « livre », celui qui est publié.
equivalence.json dit quelles sessions avaient reçu un passage corrigé entre les deux premiers, ou lancé un programme corrigé : chacune doit avoir été rejouée. equivalence-publie.json doit montrer qu'aucune n'a reçu ce qui change encore du deuxième au troisième.
Les preuves de la version précédente sont dans preuves/1.1/, avec leur propre rapport ; une session y est nommée « 1.1/… ».
Une valeur absente, un autre paquet, ou une session qui avait lu un fichier corrigé et n'a pas été rejouée, arrête tout : le rapport ne contient jamais un chiffre recopié à la main."""
import ast, json, re, sys
from collections import Counter
from pathlib import Path
A = Path(__file__).resolve().parent.parent
if {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
def option(nom, defaut): return Path(sys.argv[sys.argv.index(nom) + 1]) if nom in sys.argv else defaut
P = option("--preuves", A / "recette/preuves")
def lire(nom): return json.loads((P / nom).read_text(encoding="utf-8"))
def lire_si(nom, defaut): return lire(nom) if (P / nom).is_file() else defaut
INV = json.loads((A / "outils/inventaire.json").read_text(encoding="utf-8"))
PQ = lire("paquets.json")
def empreinte(q, application=False): return next(e for n, e in PQ[q].items() if re.fullmatch(r"fondateur-[\d.]+" + ("-application" if application else "") + r"\.zip", n))
ZIPS = {q: empreinte(q) for q in ("complete", "rejoue", "livre")}
def suites(dossier, prefixe): return [lire(f"{dossier}reprises/{f.name}") for f in sorted((P / dossier / "reprises").glob(prefixe + "-*.json"), key=lambda f: int(f.stem.rsplit("-", 1)[1]))]
def reunir(premier, series, cle):
    """Une demande ajoutée après la recette complète compte aussi : sa première série est son premier passage."""
    d = dict(premier)
    for j in series:
        for k, x in j[cle].items(): d.setdefault(k, x)
    return d
def reussie(x): return all(x["criteres"].values())
def prouvee(x): return x["termine"] and x["module_lu"] and x["resultat_juste"]
def garder(premier, series, bon):
    """Chaque session avec tous ses essais : le premier réussi, sinon le premier tout court."""
    d = {}
    for n, x in premier.items():
        e = [x] + [t[n] for t in series if n in t and t[n] is not x]; k = next((i for i, y in enumerate(e) if bon(y)), 0); d[n] = {**e[k], "essai": k + 1, "essais": len(e)}
    return d
def charger(dossier=""):
    """Les deux premiers passages, leurs reprises, puis ce qu'on retient de chaque session."""
    r, m, sr, sc = lire(dossier + "recette.json"), lire(dossier + "modules.json"), suites(dossier, "recette"), suites(dossier, "modules")
    r1, m1 = reunir(r["scenarios"], sr, "scenarios"), reunir(m["competences"], sc, "competences")
    return r, m, sr, sc, r1, m1, garder(r1, [j["scenarios"] for j in sr], reussie), garder(m1, [j["competences"] for j in sc], prouvee)
REC, COMP, SR, SC, REC1, COMP1, D, MOD = charger()
autres = {j["paquet"]["sha256"] for j in (REC, COMP, *SR, *SC)} - set(ZIPS.values())
if autres: sys.exit(f"des séries portent sur un paquet non déclaré : {sorted(autres)}")
if {REC["paquet"]["sha256"], COMP["paquet"]["sha256"]} != {ZIPS["complete"]}: sys.exit("le premier passage n'est pas sur le paquet de la recette complète")
CONV = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in sorted((P / "conversations").glob("*.json"))}
CONV2 = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in sorted((P / "reprises/conversations").glob("*.json"))}
if intrus := [n for c in (CONV, CONV2) for n, j in c.items() if j["paquet"] not in ZIPS.values()]: sys.exit(f"conversations jouées avec un autre paquet : {intrus}")
if seules := set(CONV2) - set(CONV): sys.exit(f"conversations rejouées sans premier passage : {sorted(seules)}")
ANCIEN = charger("1.1/")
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
        lignes.append(f"| [`{n}`](fondateur/skills/fondateur/modules/{n}.md) | {c['role_historique']} → {roles} | {case(court(c['declencheur'], 150))} | {case(preuve)} |")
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
    for s, j in (*CONV.items(), *CONV2.items()):
        for a, _, _ in j["agents"]: t.setdefault(a, Counter())["conversation " + s] += 1
    return t
def roles27():
    t = au_travail(); l = ["| Rôle d'origine | Agent de Fondateur | Regroupement | Sessions où cet agent a travaillé |", "|---|---|---|---|"]
    for r in INV["roles"]:
        vus = Counter()
        for a in r["agents"]: vus.update(t.get(a, {}))
        ex = ", ".join(f"`{s}`" for s in sorted(vus, key=lambda s: (" " in s, s))[:4])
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
def questions(j):
    """Quand viennent la première question et le choix du style, par carte ou par écrit. Le choix du style est la question posée après la première maquette."""
    m = j["moments"]; cartes = [x["s"] for x in m if x["quoi"] == "question"]; dessin = next((x["s"] for x in m if x["quoi"] == "fichier" and x["nom"].startswith("maquettes/")), None)
    ecrite = lambda apres: next((a["s"] for a, b in zip(m, m[1:]) if a["quoi"] == "dit" and b["quoi"] == "réponse écrite" and a["s"] > apres), None)
    avant = [s for s in cartes if dessin is None or s < dessin]; choix = [s for s in cartes if dessin is not None and s > dessin]; par_ecrit = not cartes and "première question en moins de 45 s" in j["criteres"]
    return duree(avant[0]) if avant else f"par écrit, {duree(ecrite(0))}" if par_ecrit else "aucune", duree(choix[-1]) if choix else f"par écrit, {duree(ecrite(dessin))}" if par_ecrit and dessin is not None else ""
def conversations(*noms):
    """Une ligne par conversation : les moments qui comptent pour la personne, le prix, les critères, d'après le premier passage ; et les critères de la reprise, s'il y en a une."""
    l = ["| Conversation | Modèle de la session | Première question | Choix du style | Premier fichier du produit | Agents | Coût | Critères |", "|---|---|---|---|---|---|---|---|"]
    for n in noms or CONV:
        j = CONV[n]; premiere, styles = questions(j)
        debut = next((x["s"] for x in j["moments"] if x["quoi"] == "construction"), None); c = j["criteres"]; c2 = CONV2[n]["criteres"] if n in CONV2 else None
        l.append(f"| [`{n}`](recette/preuves/conversations/{n}.md) | {j['modele'].capitalize()} | {premiere} | {styles} | {duree(debut) if debut else ''} | {len(j['agents'])} | {str(round(j['cout_usd'] or 0, 2)).replace('.', ',')} $ | {sum(c.values())}/{len(c)}{f', puis [{sum(c2.values())}/{len(c2)}](recette/preuves/reprises/conversations/{n}.md)' if c2 else ''} |")
    return "\n".join(l)
def durees():
    """Les mêmes demandes sur la version précédente et sur celle-ci, au premier passage. Le tableau montre celles qui prenaient trois minutes ou plus ; le total les compte toutes."""
    avant = ANCIEN[4]; noms = sorted((n for n in REC1 if n in avant and avant[n]["duree_s"] and REC1[n]["duree_s"]), key=lambda n: -avant[n]["duree_s"])
    l = ["| Demande | 1.1.0 | 1.2.0 | Écart |", "|---|---|---|---|"]; ecart = lambda x, y: f"{'−' if y <= x else '+'} {abs(y - x) / x * 100:.0f} %"
    for n in noms:
        x, y = avant[n]["duree_s"], REC1[n]["duree_s"]
        if x >= 180: l.append(f"| `{n}` | {duree(x)}{'' if reussie(avant[n]) else ', manquée'} | {duree(y)}{'' if reussie(REC1[n]) else ', manquée'} | {ecart(x, y)} |")
    total = lambda s, noms: sum(s[n]["duree_s"] for n in noms); long = max(noms, key=lambda n: avant[n]["duree_s"]); reste = [n for n in noms if n != long]
    for titre, q in ((f"**Les {len(noms)} demandes communes**", noms), (f"Les mêmes, sans `{long}`", reste)): l.append(f"| {titre} | {duree(total(avant, q))} | {duree(total(REC1, q))} | **{ecart(total(avant, q), total(REC1, q))}** |")
    return "\n".join(l)
def comparaison():
    """Les mêmes demandes sans Fondateur, avec lui sans agents, et avec lui tel quel : comparaison.py (petites et longues), sur ce paquet."""
    c, g = lire("comparaison.json"), lire("comparaison-longues.json"); noms = ("seul", "rapide", "défaut"); s = lambda x: " et ".join(duree(y) for y in x)
    l = ["| Durée | Claude seul | « Fais simple, sans agents. » | Fondateur tel quel |", "|---|---|---|---|", "| Neuf petites demandes de code, deux fois chacune, en moyenne | " + " | ".join(duree(c["TOTAL"][n]["duree_moyenne_s"]) for n in noms) + " |"]
    titres = {"outils": "Choisir des outils et les essayer", "migration": "Faire évoluer une base de données", "app-api": "Créer une application et son API", "api-ouverture": "Préparer une API à ouvrir au public", "compta": "Monter un système comptable"}
    for d, t in titres.items(): l.append(f"| {t} | " + " | ".join(s(g[d][n]["durees_s"]) + ("" if g[d][n]["tenues"] == g[d][n]["sessions"] else f", tenue {g[d][n]['tenues']} fois sur {g[d][n]['sessions']}") for n in noms) + " |")
    return "\n".join(l)
def aveugle():
    """Défauts graves trouvés par des sessions neuves qui ignoraient qui avait fait le travail : aveugle.py."""
    a = lire("aveugle.json"); l = ["| Défauts graves trouvés, par livrable | Claude seul | « Fais simple, sans agents. » | Fondateur tel quel |", "|---|---|---|---|"]
    for d, t in {"api-ouverture": "API à ouvrir au public", "app-api": "Application et son API", "compta": "Système comptable"}.items(): l.append(f"| {t} | " + " | ".join(" et ".join(str(x["grave"]) for x in a[d][n]) for n in ("seul", "rapide", "equipe")) + " |")
    return "\n".join(l)
def conversations_manques():
    """Chaque critère non tenu, avec ce qui a été constaté."""
    l = ["| Conversation | Ce qui n'a pas été tenu | Constat |", "|---|---|---|"] + [f"| `{n}`{quand} | {case(k)} | {case(court(q[n]['constats'][k], 200))} |" for n in CONV for quand, q in (("", CONV), (", à la reprise", CONV2)) if n in q for k, x in q[n]["criteres"].items() if not x]
    return "\n".join(l) if len(l) > 2 else "Tous les critères sont tenus."
def niveaux():
    """Qui a travaillé sur quel modèle, d'après les transcriptions des conversations."""
    t = {}
    for j in (*CONV.values(), *CONV2.values()):
        for a, m, _ in j["agents"]: t.setdefault(a, Counter())[next((x for x in ("haiku", "sonnet", "opus", "fable") if x in m), m or "?")] += 1
    return "\n".join(["| Agent | Modèles utilisés, nombre de lancements |", "|---|---|"] + [f"| `{a}` | {', '.join(f'{m} {c}' for m, c in x.most_common())} |" for a, x in sorted(t.items())])
REGLAGES = {"session-haiku": ("Haiku", ""), "sonnet": ("Sonnet", ""), "economise": ("Opus", "« Économise, je fais attention à ma consommation. »"), "opus": ("Opus", ""), "autorise-fable": ("Opus", "« Tu peux utiliser Fable pour le design. »"), "qualite-maximale": ("Opus", "« C'est très important pour moi, je veux la qualité maximale. »"), "session-fable": ("Fable", "")}
def reglages():
    """La même demande, selon le modèle de la session et ce que la personne dit de sa consommation : modeles/<réglage>.json, résumés par converser.py. Les durées vont jusqu'à une minute et demie de construction."""
    l = ["| Session | Ce qu'elle ajoute à sa demande | Modèle des agents | Durée | Coût |", "|---|---|---|---|---|"]; famille = lambda m: next((x.capitalize() for x in ("haiku", "sonnet", "opus", "fable") if x in m), m or "?")
    for k, (session, phrase) in REGLAGES.items():
        if not (P / f"modeles/{k}.json").is_file(): continue
        j = lire(f"modeles/{k}.json"); t = {}
        for a, m, _ in j["agents"]: t.setdefault(famille(m), Counter())[a] += 1
        l.append(f"| {session} | {phrase or 'rien'} | {' ; '.join(f'**{m}** : ' + ', '.join(f'`{a}`' + (f' ×{n}' if n > 1 else '') for a, n in c.items()) for m, c in t.items()) or 'aucun agent'} | {duree(j['duree_s'])} | {str(round(j['cout_usd'] or 0, 2)).replace('.', ',')} $ |")
    return "\n".join(l)
def arretees():
    """Conversations que le banc d'essai arrête exprès au début de la construction, d'après leur réglage « arret » dans converser.py."""
    c = next(n for n in ast.parse((A / "recette/converser.py").read_text(encoding="utf-8")).body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "C").value
    return {k.value for k, v in zip(c.keys, c.values) if isinstance(v, ast.Call) and any(x.arg == "arret" for x in v.keywords)}
def prix(x): return str(round(x or 0, 2)).replace(".", ",") + " $"
def avec_opus():
    """Les conversations jouées avec les deux modèles : modeles/opus-<nom>.json, face à conversations/<nom>.json. La dernière ligne est la reprise sur le paquet corrigé."""
    l = ["| Conversation | Avec Sonnet | Avec Opus |", "|---|---|---|"]; x = lambda j, f: f"{duree(j['duree_s'])}, {prix(j['cout_usd'])}, [{sum(j['criteres'].values())}/{len(j['criteres'])}](recette/preuves/{f}.md)"
    for n, titre, suite in (("livraison", "Une demande de livraison, arrêtée au début de la construction", ""), ("colis-complet", "La gestion de colis, menée jusqu'à la livraison", ""), ("colis-complet", "La même, rejouée sur le paquet corrigé", "-reprise")):
        s, q = (CONV2, "reprises/conversations") if suite else (CONV, "conversations"); l.append(f"| {titre} | {x(s[n], f'{q}/{n}')} | {x(lire(f'modeles/opus-{n}{suite}.json'), f'modeles/opus-{n}{suite}')} |")
    return "\n".join(l)
def opus_manques():
    """Ce que les conversations avec Opus n'ont pas tenu, au premier passage et à la reprise."""
    d = {n: lire(f"modeles/opus-{n}.json") for n in ("livraison", "colis-complet", "colis-complet-reprise")}; m = {n: [k for k, x in j["criteres"].items() if not x] for n, j in d.items()}
    return " ; ".join(f"dans {t}, « {' », « '.join(m[n])} »" for n, t in (("livraison", "la première"), ("colis-complet", "la deuxième"), ("colis-complet-reprise", "la dernière")) if m[n]) or "rien"
def rapport_opus(cle):
    """Combien de fois le temps, ou le prix, de Sonnet, sur les demandes complètes jouées avec les deux modèles."""
    o = lire("recette-modele-superieur.json")["scenarios"]; return f"{sum(x[cle] for x in o.values()) / sum(REC1[n][cle] for n in o):.1f}".replace(".", ",")
def a_rejouer():
    """Demandes, méthodes et conversations de la recette complète qui avaient lu un fichier corrigé depuis, et celles d'entre elles qui n'ont pas été rejouées sur le paquet corrigé."""
    if touchees := [s for s, f in lire("equivalence-publie.json")["sessions"].items() if f]: sys.exit(f"sessions qui ont reçu un passage changé depuis, dans le paquet publié : {touchees}")
    eq = lire("equivalence.json")["sessions"]; faits = {n for j in SR if j["paquet"]["sha256"] == ZIPS["rejoue"] for n in j["scenarios"]}, {n for j in SC if j["paquet"]["sha256"] == ZIPS["rejoue"] for n in j["competences"]}
    if sans := set(eq) - set(lire("equivalence-publie.json")["sessions"]): sys.exit(f"sessions non comparées au paquet publié : {sorted(sans)}")
    lus = {s: f for s, f in eq.items() if f}
    def redite(q, n):
        if q == "conversations": return n in CONV2 and CONV2[n]["paquet"] == ZIPS["rejoue"]
        if q == "conversations-opus": return lire_si(f"modeles/opus-{n}-reprise.json", {}).get("paquet") == ZIPS["rejoue"]
        return n in faits[q == "methodes"]
    return lus, [s for s in lus if not redite(*s.split("/", 1))]
def valeurs():
    ok, n, c, t = bilan(D); noms = {c["nom"] for c in INV["competences"]}; lus, oublis = a_rejouer()
    if oublis: sys.exit(f"sessions à rejouer sur le paquet corrigé : {oublis}")
    if noms - set(MOD): sys.exit(f"méthodes sans demande jouée : {sorted(noms - set(MOD))}")
    derniers = {**CONV, **CONV2}; crit = [x for j in derniers.values() for x in j["criteres"].values()]  # comme pour les demandes : la dernière tentative compte, la première reste dite
    v = dict(opus=avec_opus(), opus_manques=opus_manques(), opus_temps=rapport_opus("duree_s"), opus_cout=rapport_opus("cout_usd"), ok=ok, n=n, c=c, t=t, ok1=bilan(REC1)[0], sha=ZIPS["livre"], app_sha=empreinte("livre", True), sha_complet=ZIPS["complete"], sha_rejoue=ZIPS["rejoue"], claude=REC["paquet"]["claude_code"].split(" ")[0], sessions_lues=len(lus), changes=", ".join(f"`{x}`" for x in lire("equivalence.json")["changes"]), sessions_comparees=len(lire("equivalence-publie.json")["sessions"]),
        methodes=len(noms), justes=sum(x["resultat_juste"] for k, x in MOD.items() if k in noms), justes1=sum(x["resultat_juste"] for k, x in COMP1.items() if k in noms), lus1=sum(x["module_lu"] for k, x in COMP1.items() if k in noms), prouves=sum(prouvee(x) for k, x in MOD.items() if k in noms), prouves1=sum(prouvee(x) for k, x in COMP1.items() if k in noms), executes=sum(x["controle"] == "exécuté" for x in MOD.values()),
        conv=len(CONV), conv_arretees=len(arretees() & set(CONV)), conv_ok=sum(all(j["criteres"].values()) for j in derniers.values()), conv_ok1=sum(all(j["criteres"].values()) for j in CONV.values()), conv_c=sum(crit), conv_t=len(crit), conversations_manques=conversations_manques(), niveaux=niveaux(), reglages=reglages(), durees=durees(), comparaison=comparaison(), aveugle=aveugle(), precautions={n: f"{x['justes']} fois sur {x['sessions']}" for n, x in lire("comparaison.json")["TOTAL"].items()},
        competences=competences(), reprises=reprises(), origines=origines(), roles27=roles27(), roles_vus=sum(any(au_travail().get(a) for a in r["agents"]) for r in INV["roles"]), agents_vus=sum(1 for _, s, _ in agents20() if s), agents=len(agents20()),
        lancements=sum(len(x["agents"]) for x in D.values()), messages=sum(1 for x in D.values() for q, _, _ in x["messages"] if q != "PDG"), relances=sum(1 for x in D.values() for q, _, _ in x["messages"] if q == "PDG"),
        defauts_total=sum(len(x["defauts"]) for x in D.values()), defauts_corriges=sum(1 for x in D.values() for d in x["defauts"] if d["rejeux"] and d["rejeux"][-1] == "réussi"), defauts_tranches=sum(1 for x in D.values() for d in x["defauts"] if d["issue"].startswith("tranché")), originaux=sum(c["origine"].startswith("original public") for c in INV["competences"]))
    v["defauts_ouverts"] = v["defauts_total"] - v["defauts_corriges"] - v["defauts_tranches"]
    v["fenetre_scenarios"] = len(re.findall(r"^  async '", (A / "recette/fenetre/parcours.mjs").read_text(encoding="utf-8"), re.M))
    for f, k, q in (("recette-modele-superieur.json", "sup", "complete"), ("recette-zip-application.json", "app", "complete")):
        if not (P / f).is_file(): continue
        j = lire(f); x = j["scenarios"]; o, n1, c1, t1 = bilan(x); v[k + "_n"] = n1; v[k] = f"{o} réussie{'s' if o > 1 else ''} sur {n1}, {c1} critères sur {t1}"; v[k + "_manques"] = " ; ".join(f"`{s}` : {' ; '.join(y for y, z in d['criteres'].items() if not z)}" for s, d in x.items() if not reussie(d)) or "aucun"
        if j["paquet"]["sha256"] != empreinte(q, k == "app"): sys.exit(f"{f} porte sur un autre paquet")
    if v["roles_vus"] != 27: sys.exit(f"{v['roles_vus']} rôles d'origine sur 27 ont un agent qui a travaillé")
    return v
def preuve(m):
    f = P / m[1]; x = f.is_file() and re.search(m[2], f.read_text(encoding="utf-8"), re.M)
    return x[1] if x else sys.exit(f"preuve absente : « {m[2]} » dans {f}")
if __name__ == "__main__":
    s = option("--modele", A / "recette/rapport.modele.md").read_text(encoding="utf-8"); v = valeurs()
    s = re.sub(r"\{\{conversations(?: ([^}]*))?\}\}", lambda m: conversations(*(m[1] or "").split()), s)
    s = re.sub(r"\{\{demandes ([^}]+)\}\}", lambda m: demandes(m[1].split()), s); s = re.sub(r"\{\{defauts ([\w-]+)\}\}", lambda m: defauts(m[1]), s); s = re.sub(r"\{\{echanges ([\w-]+)\}\}", lambda m: echanges(m[1]), s)
    s = re.sub(r"\{\{duree_avant ([\w-]+)\}\}", lambda m: duree(ANCIEN[6][m[1]]["duree_s"]), s)
    s = re.sub(r"\{\{duree ([\w-]+)\}\}", lambda m: duree(D[m[1]]["duree_s"]), s); s = re.sub(r"\{\{ensemble ([\w-]+)\}\}", lambda m: str(D[m[1]]["ensemble"]), s); s = re.sub(r"\{\{defauts_nombre ([\w-]+)\}\}", lambda m: str(len(D[m[1]]["defauts"])), s)
    s = re.sub(r"\{\{preuve ([\w./-]+) ([^}]+)\}\}", preuve, s)  # {{preuve fichier motif}} : premier groupe du motif
    s = re.sub(r"\{\{texte ([\w./-]+)\}\}", lambda m: (P / m[1]).read_text(encoding="utf-8").strip(), s)  # {{texte fichier}} : le fichier de preuves en entier
    for n, x in v.pop("precautions").items(): s = s.replace("{{precautions " + n + "}}", x)
    for k, x in v.items(): s = s.replace("{{" + k + "}}", str(x))
    manque = re.findall(r"\{\{[^}]*\}\}|\[À ÉCRIRE[^\]]*\]", s)
    if manque: sys.exit(f"valeurs absentes : {manque}")
    absents = [n for n in D if f"`{n}`" not in s]
    if absents: sys.exit(f"sessions de la recette absentes du rapport : {absents}")
    if muettes := [n for n in CONV if f"`{n}`" not in s]: sys.exit(f"conversations absentes du rapport : {muettes}")
    option("--sortie", A / "RAPPORT-RECETTE.md").write_text(s, encoding="utf-8"); print({k: x for k, x in v.items() if len(str(x)) < 90})
