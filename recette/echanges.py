#!/usr/bin/env python3
"""Chronologie des échanges entre rôles dans une session de lancer.py. echanges.py <dossier de travail> <scénario> [caractères par message] [--json]

Tout vient de la transcription brute : lancements, messages d'un rôle à un autre, retours. Les rôles sont ceux des lancements.
PDG désigne la session principale ; un message entre deux autres rôles n'est pas passé par elle."""
import datetime, json, re, sys
from pathlib import Path
if len(sys.argv) < 3 or {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
ARG = [x for x in sys.argv[1:] if x != "--json"]; F = Path(__file__).resolve().parent.parent / "fondateur/skills/fondateur"; T, N, L = Path(ARG[0]), ARG[1], int(ARG[2]) if len(ARG) > 2 else 420
SUITE = []
def noter(s, de, a, nature, t, avant="", agent=""):
    """« agent » distingue deux agents du même rôle : developpeur#1, developpeur#2, dans l'ordre des lancements. C'est celui qui agit ou qui reçoit, jamais le PDG."""
    SUITE.append(dict(s=round(s), de=de, a=a, nature=nature, direct=nature == "message direct", agent=agent, texte=t)); "--json" in sys.argv or print(f"{avant}{s:5.0f} s  {de} → {a}, {nature}\n         {t}")
def court(t): t = " ".join(t.split()); return t if len(t) <= L else t[:L].rsplit(" ", 1)[0] + " […]"
def texte(c): return c if isinstance(c, str) else "\n".join(x.get("text", "") for x in c or [] if isinstance(x, dict))
def propre(t): return re.sub(r"\ba[0-9a-f]{16}\b", "identifiant-retiré", re.sub(r"/tmp/(?:tmp\.\w+|[\w.-]+)", "dossier-temporaire", re.sub(r"([?&]cle=)[\w-]{16,}", r"\1clé-retirée", chemins(t))))
def chemins(t): return re.sub(r"/tmp/[c]laude-plugin-session-[0-9a-f]+/inline-\d+-fondateur-\d+-\d+-\d+(?:-application)?/(?:fondateur/)?(?:skills/)?fondateur", "<Fondateur>", re.sub(rf"/srv/(?:espace|{N})/projet/?", "le projet", re.sub(rf"/srv/(?:espace|{N})/projet/(?=\.?[\w*<\[-])", "", t)))
def rapport(t):
    """Texte du rôle, sans l'emballage ajouté par Claude Code."""
    t = re.sub(r"agentId: [\s\S]*", "", t); t = re.split(r"The report follows:\s*", t)[-1]
    t = re.sub(r"^\s*<tools-used[^>]*>.*?</tools-used[^>]*>\s*", "", t, flags=re.S); s = re.search(r"^\s*statut:\s*(\S+)", t, re.M)
    return (s[1] if s else ""), court(propre(re.sub(r"^(?:```\w*\s*\n)?\s*---\n[\s\S]*?\n\s*---\n(?:\s*```\s*\n)?", "", t.lstrip())))
def champ(p, nom): m = re.search(rf"^\W*{nom}\W*:\s*(.+)$", p, re.M | re.I); return propre(m[1]) if m else ""
def heure(e):
    try: return datetime.datetime.fromisoformat((e.get("timestamp") or e["written_at"]).replace("Z", "+00:00")).timestamp()
    except (KeyError, ValueError): return None
debut = None; appels = {}; agents = {}; rang = {}; numero = {}; attendus = set(); dernier = 0; vus = {}
for l in open(T / f"{N}.jsonl", encoding="utf-8", errors="replace"):
    try: e = json.loads(l)
    except ValueError: continue
    h = heure(e)
    if h: debut = debut or h; dernier = h - debut
    if e.get("subtype") == "task_started" and e.get("tool_use_id") in appels: agents[e["task_id"]] = appels[e["tool_use_id"]]; numero[e["task_id"]] = numero.get(e["tool_use_id"], "")
    if e.get("subtype") == "task_notification" and e.get("task_id") in attendus:  # retour d'un agent repris
        attendus.discard(e["task_id"]); s, x = rapport(e.get("summary") or ""); noter(dernier, agents[e["task_id"]], "PDG", "rapport" + (f", statut {s}" if s else ""), x, agent=numero.get(e["task_id"], ""))
    m = e.get("message")
    if not isinstance(m, dict) or not isinstance(m.get("content"), list): continue
    if e.get("parent_tool_use_id"):  # à l'intérieur d'un agent : ses modules et ses messages
        qui = appels.get(e["parent_tool_use_id"], "agent")
        for b in m["content"]:
            if b.get("type") == "tool_use" and b["name"] == "SendMessage":
                i = b["input"]; attendus.add(i.get("to")); noter(dernier, qui, agents.get(i.get("to"), i.get("to")), "message direct", court(propre(i.get("message") or "")), "\n", numero.get(i.get("to"), ""))
            elif b.get("type") == "tool_result":
                for x in re.findall(r"^\s*(?:\d+[\t→])?# ([a-z-]+) : ", texte(b.get("content")), re.M):
                    if (F / "modules" / f"{x}.md").is_file() and x not in vus.setdefault(e["parent_tool_use_id"], set()): vus[e["parent_tool_use_id"]].add(x); "--json" in sys.argv or print(f"{dernier:5.0f} s  {qui} ouvre le module {x}")
        continue
    for b in m["content"]:
        i = b.get("input") or {}
        if b.get("type") == "tool_use" and b["name"] in ("Agent", "Task"):
            p = i.get("prompt", ""); r = (i.get("subagent_type") or "agent généraliste").split(":")[-1]; appels[b["id"]] = r; rang[r] = rang.get(r, 0) + 1; numero[b["id"]] = f"{r}#{rang[r]}"
            noter(dernier, "PDG", r, "nouvel agent", court(champ(p, "Mission") or propre(p)), "\n", numero[b["id"]])
        elif b.get("type") == "tool_use" and b["name"] == "SendMessage":
            r = agents.get(i.get("to"), i.get("to")); attendus.add(i.get("to"))
            noter(dernier, "PDG", r, "même agent repris", court(propre(i.get("message", ""))), "\n", numero.get(i.get("to"), ""))
        elif b.get("type") == "tool_result" and b.get("tool_use_id") in appels:
            t = texte(b.get("content")); r = appels[b["tool_use_id"]]
            for a in re.findall(r"agentId: (\w+)", t): agents[a] = r; numero[a] = numero.get(b["tool_use_id"], "")
            if t.lstrip().startswith("Async agent launched"): attendus.update(re.findall(r"agentId: (\w+)", t)); continue  # travaille en arrière-plan : son rapport arrivera plus tard
            s, x = rapport(t); noter(dernier, r, "PDG", "rapport" + (f", statut {s}" if s else ""), x, agent=numero.get(b["tool_use_id"], ""))
print(json.dumps(SUITE, ensure_ascii=False, indent=1) if "--json" in sys.argv else f"\n{dernier:5.0f} s  fin")
