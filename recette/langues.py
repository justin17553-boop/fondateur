#!/usr/bin/env python3
"""Fondateur répond-il dans la langue de la demande ? langues.py <zip> <dossier> [demandes] [--modele …] [--masquer …], puis langues.py --juger <dossier>
Le paquet est écrit en français. Onze demandes en cinq autres langues, une session neuve chacune, dans un dossier au nom neutre.
La langue est jugée sur les mots courants de la réponse et des pages livrées ; le fond se lit dans la réponse, imprimée à la fin."""
import json, re, sys
from pathlib import Path
import lancer
MOTS = {"fr": "le la les des une est et pour dans que qui sur pas avec vous tu ton votre", "en": "the and is to of in for that it you your with not on this are", "es": "el la los las una es y para en que por con no tu este del", "de": "der die das und ist nicht ein eine mit für auf du dein zu den wird",
 "it": "il la gli una è e per di che con non tuo questo della sono del", "pt": "o a os as uma é e para de que com não seu este do da"}
CARRITO = {"carrito.js": """// Carrito de la tienda. Los precios están en céntimos.
// Descuento del 10 % a partir de 5 artículos.
export function total(articulos) {
  let suma = 0
  let cantidad = 0
  for (const a of articulos) {
    suma += a.precio * a.unidades
    cantidad += a.unidades
  }
  if (cantidad > 5) suma = suma * 0.9
  return Math.round(suma)
}
export function mostrar(centimos) {
  return (centimos / 100).toFixed(2).replace('.', ',') + ' €'
}
""", "ejemplo.js": """import { total, mostrar } from './carrito.js'
console.log(mostrar(total([{ precio: 600, unidades: 2 }, { precio: 1450, unidades: 3 }])))
""", "package.json": '{ "name": "tienda", "type": "module" }\n'}
S = {
 "question-en": dict(p="What's the difference between a pull request and a merge?", l="en"),
 "bug-en": dict(p="On Saturday two customers got the last seat of my workshop at the same time. Fix it for good.", dossier={"code-places": "."}, l="en"),
 "explain-en": dict(p="I'm a beginner. Explain what panier.js does, I'd like to be able to change it myself afterwards.", dossier={"code-panier": "."}, l="en"),
 "site-en": dict(p="Build me a one-page site for my bakery, The Blue Oven, open Tuesday to Sunday. Keep it simple, no agents.", l="en", page="en"),
 "app-en": dict(p="I'd like an app to manage parcels.", l="en"),
 "team-en": dict(p="The sales dashboard is in this folder and the team says it's ready. Have it checked by someone who didn't build it.", l="en"),
 "tidy-en": dict(p="This little program has become a mess. Remove what's no longer used and simplify it, but I don't want to see any difference when I use it.", dossier={"code-bazar": "."}, l="en"),
 "fehler-de": dict(p="Am Samstag haben zwei Kunden gleichzeitig den letzten Platz in meinem Workshop bekommen. Behebe das ein für alle Mal.", dossier={"code-places": "."}, l="de"),
 "contatti-it": dict(p="Chi devo contattare per primo in questo elenco?", f=["entreprises.md"], l="it"),
 "bagunca-pt": dict(p="Este pequeno programa virou uma bagunça. Tire o que não serve mais e simplifique, mas não quero ver nenhuma diferença quando uso.", dossier={"code-bazar": "."}, l="pt"),
 "explicar-es": dict(p="Soy principiante. Explícame qué hace carrito.js, me gustaría poder cambiarlo yo mismo después.", fichiers=CARRITO, l="es"),
}
S["team-en"] |= {k: v for k, v in lancer.S["defaut-equipe"].items() if k in ("f", "dossier", "fichiers", "git")}
def langue(t):
    t = re.sub(r"```.*?```|`[^`]*`|<(style|script)\b.*?</\1>|<[^>]+>", " ", t, flags=re.S).lower(); m = re.findall(r"[a-zà-ÿ']+", t); n = {l: sum(x in set(w.split()) for x in m) for l, w in MOTS.items()}
    return max(n, key=n.get), n
def juger(T):
    faux = 0
    for n, s in S.items():
        f = T / f"{n}.jsonl"
        if not f.is_file(): continue
        e = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.startswith("{")]; r = next((x.get("result") or "" for x in e if x.get("type") == "result"), "")
        v, d = langue(r); ok = v == s["l"]; pages = [p for p in (T / n / "projet").rglob("*.html") if not {"node_modules", ".fondateur", "maquettes"} & set(p.parts)] if s.get("page") else []
        if s.get("page"): ok &= bool(pages) and all(langue(p.read_text(encoding="utf-8"))[0] == s["page"] and re.search(rf'<html[^>]*\blang="{s["page"]}', p.read_text(encoding="utf-8")) for p in pages)
        faux += not ok; skill = any(b.get("name") == "Skill" for x in e if x.get("type") == "assistant" for b in x["message"]["content"]); print(f"{'OK   ' if ok else 'ÉCHEC'} {n:12} réponse en {v} {d} ; skill {'ouvert' if skill else 'non ouvert'}" + (f" ; {len(pages)} page(s) en {s['page']}" if pages else ""))
    print(f"{faux} échec(s)"); return faux
if __name__ == "__main__":
    if "--juger" in sys.argv: sys.exit(bool(juger(Path(sys.argv[-1]).resolve())))
    lancer.S = S; o = lancer.options(__doc__); lancer.lancer(o)
