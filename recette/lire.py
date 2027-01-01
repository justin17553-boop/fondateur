#!/usr/bin/env python3
"""Résume les transcriptions : lire.py <dossier de travail> [--json]

modules : pour chaque rôle, les modules dont le texte est réellement revenu d'une lecture. PDG désigne la session principale.
messages : ceux qu'un rôle a envoyés à un agent déjà lancé, avec l'expéditeur et le destinataire."""
import json, sys, re
from pathlib import Path
# Une session qui s'arrête sur « je rédige la réponse » n'a rien livré à la personne, même si le travail est fait.
ANNONCE = re.compile(r"\b(?:je (?:vous |te |t['’]|le |la |les )*(?:rédige|résume|prépare|termine|finalise|finis|écris|récapitule|passe (?:à|au|aux)|lance|vérifie|conclus|donne (?:maintenant|tout de suite))|j['’]attends)\b[^.!?\n]*[.!…:]?\s*$", re.I)
def annonce(texte): return len(texte) < 700 and "?" not in texte and bool(ANNONCE.search(texte.strip()))  # une question posée attend une réponse : le tour finit là, à juste titre
F = Path(__file__).resolve().parent.parent / "fondateur/skills/fondateur"
REFERENCES = {p.stem for p in (F / "references").glob("*.md")}; TITRES = {p.read_text(encoding="utf-8").split("\n")[0]: p.stem for p in (F / "references").glob("*.md")}; MODULES = {p.stem for p in (F / "modules").glob("*.md")} - {"INDEX"}
def etendre(s):
    """« dossier/{a,b}.md », raccourci du shell, écrit en toutes lettres."""
    while m := re.search(r"([\w./$-]*)\{([\w.-]+(?:,[\w.-]+)+)\}([\w./-]*)", s): s = s[:m.start()] + " ".join(m[1] + x + m[3] for x in m[2].split(",")) + s[m.end():]
    return s
if len(sys.argv) < 2 or {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
T = Path(sys.argv[1]); tout = {}
for f in sorted(T.glob("*.jsonl")):
    r = dict(skills=[], refs=[], agents=[], scripts=[], refus=[], init={}, texte="", modeles=[], modules={}, messages=[]); retours = {}; outils = {}; roles = {}; taches = {}
    for l in open(f, errors="replace"):
        try: d = json.loads(l)
        except ValueError: continue
        if d.get("subtype") == "init" and not r["init"]:
            r["init"] = dict(version=d["claude_code_version"], modele=d["model"], skill=[s for s in d["skills"] if "fondateur" in s], agents=[a for a in d["agents"] if "fondateur" in a], mcp=d["mcp_servers"])
        qui = roles.get(d.get("parent_tool_use_id"), "PDG")
        if d.get("subtype") == "task_started" and d.get("tool_use_id") in roles: taches[d["task_id"]] = roles[d["tool_use_id"]]
        c = d["message"].get("content") if isinstance(d.get("message"), dict) else None
        for b in c if d.get("type") == "user" and isinstance(c, list) else []:  # le titre « # nom : … » n'apparaît que si le module a vraiment été lu
            if b.get("type") != "tool_result": continue
            x = b.get("content"); x = x if isinstance(x, str) else "\n".join(y.get("text", "") for y in x or [] if isinstance(y, dict))
            for m in re.findall(r"^\s*(?:\d+[\t→])?# ([a-z-]+) : ", x, re.M):
                if m in MODULES and m not in r["modules"].setdefault(qui, []): r["modules"][qui].append(m)
            for m in re.findall(r"^\s*(?:\d+[\t→])?(# .+?)\s*$", x, re.M) if qui == "PDG" else []:  # référence lue par une commande groupée
                if m in TITRES and f"references/{TITRES[m]}.md" not in r["refs"]: r["refs"].append(f"references/{TITRES[m]}.md")
        if d.get("type") == "assistant":
            for b in d["message"]["content"]:
                if b["type"] != "tool_use": continue
                i = b["input"]; outils[b["name"]] = outils.get(b["name"], 0) + 1
                if b["name"] == "Skill": r["skills"].append(i.get("skill"))
                if b["name"] == "SendMessage": r["messages"].append([qui, taches.get(i.get("to"), i.get("to")), i.get("summary") or (i.get("message") or "")[:120]])
                s = etendre(json.dumps(i))
                # Lectures réelles de la session principale : Read ou Bash, une ou plusieurs références par commande.
                if b["name"] in ("Read", "Bash") and "fondateur" in s and not d.get("parent_tool_use_id"):
                    lus = re.findall(r"\b(?:references|agents)/[a-z-]+\.md", s)
                    if "fondateur/references" in s: lus += [f"references/{x}.md" for x in re.findall(r"\$\{?\w+\}?/([a-z-]+)\.md", s) if x in REFERENCES]  # R=…/references; cat $R/web.md
                    r["refs"] += [n for n in dict.fromkeys(lus) if n not in r["refs"]]
                if b["name"] == "Bash":
                    for x in ("controle_web.mjs", "tableau.py", "relais.py", "compta.py"):
                        if x in s: r["scripts"].append(x)
                if b["name"] in ("Agent", "Task"): retours[b["id"]] = len(r["agents"]); r["agents"].append([i.get("subagent_type"), "lancé"]); roles[b["id"]] = (i.get("subagent_type") or "agent généraliste").split(":")[-1]
        if d.get("type") == "system" and d.get("subtype") == "task_notification" and d.get("tool_use_id") in retours: r["agents"][retours[d["tool_use_id"]]][1] = d.get("status")
        if d.get("type") == "result":
            r["texte"] = d.get("result", ""); r["annonce"] = annonce(r["texte"]); r["refus"] = [x["tool_name"] for x in d.get("permission_denials", [])]; r["fin"] = d["subtype"]; r["duree_s"] = d["duration_ms"] // 1000; r["agents_stats"] = d.get("subagent_stats", {}).get("by_type"); r["modeles"] = list(d.get("modelUsage", {})); r["cout_usd"] = round(d.get("total_cost_usd") or 0, 3)
            r["couts"] = {}  # par niveau de modèle, au prix affiché : le dernier relevé cumule les tours
            for m, u in d.get("modelUsage", {}).items(): a = next((x for x in ("haiku", "sonnet", "opus", "fable") if x in m), m); r["couts"][a] = round(r["couts"].get(a, 0) + u.get("costUSD", 0), 4)
    r["scripts"] = {x: r["scripts"].count(x) for x in set(r["scripts"])}; r["outils"] = outils; tout[f.stem] = r
if "--json" in sys.argv: print(json.dumps(tout, ensure_ascii=False, indent=1))
else:
    for n, r in tout.items(): print(f"\n######## {n} | " + " | ".join(f"{k}={r.get(k)}" for k in ("fin", "duree_s", "skills", "refs", "modules", "agents", "messages", "agents_stats", "scripts", "refus", "outils")) + "\n" + r["texte"])
