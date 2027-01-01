#!/usr/bin/env python3
"""Réunit plusieurs maquettes dans une seule page, pour les comparer et les essayer côte à côte. Aucune dépendance.

  comparer.py <dossier>        lit a.html, b.html, c.html… du dossier et écrit comparer.html à côté
      --titre "…"              titre de la page ; sinon « Trois styles à comparer »
      --ordinateur             montre d'abord la vue ordinateur (1280 px) au lieu du téléphone (390 px)
      --essayer                essaie ensuite chaque maquette dans un navigateur (maquettes.mjs : contrôle de page, geste principal, images)
      --inconnu                dossier reçu ou téléchargé : l'essai ne lance pas le Playwright qu'il contient

Le nom de chaque style vient de son <title>, son idée de <meta name="description">. La page tient dans un seul fichier, sans
ressource extérieure : elle s'ouvre d'un double-clic et peut être envoyée telle quelle. Chaque maquette y tourne dans un cadre isolé.
Codes de retour : 0 page écrite ; 1 page écrite, avec des défauts à corriger dans une maquette ; 2 mauvais usage, moins de deux maquettes ;
3 page écrite, mais l'essai demandé n'a pas pu se faire (Node ou Playwright absent).
"""
import argparse
import html
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

TEXTES = {
    "fr": {"nombres": {2: "Deux", 3: "Trois", 4: "Quatre", 5: "Cinq"}, "titre": "{} styles à comparer", "aide": "Les écrans répondent. Pour choisir : une lettre, ou un mélange, « A avec les couleurs de C ».",
           "telephone": "Téléphone", "ordinateur": "Ordinateur", "vue": "Taille de l'écran", "choix": "Style affiché", "seul": "Ouvrir seul", "cadre": "Maquette du style {} : {}"},
    "en": {"nombres": {2: "Two", 3: "Three", 4: "Four", 5: "Five"}, "titre": "{} styles to compare", "aide": "The screens respond. To choose: a letter, or a mix, “A with the colours of C”.",
           "telephone": "Phone", "ordinateur": "Computer", "vue": "Screen size", "choix": "Style shown", "seul": "Open alone", "cadre": "Mock-up of style {}: {}"},
}


class Lecture(HTMLParser):
    """Titre, idée, langue et ressources extérieures d'une maquette."""
    def __init__(self):
        super().__init__()
        self.titre, self.idee, self.langue, self.dehors, self._dans = "", "", "", [], False

    def handle_starttag(self, balise, attributs):
        a = {k: v or "" for k, v in attributs}
        self._dans = balise == "title" and not self.titre
        if balise == "html":
            self.langue = a.get("lang", "")
        if balise == "meta" and a.get("name", "").lower() == "description":
            self.idee = a.get("content", "")
        lien = a.get("src") or (a.get("href", "") if balise == "link" and re.search("stylesheet|preload|icon", a.get("rel", "")) else "")
        if lien and not re.match(r"data:|#|blob:", lien):
            self.dehors.append(lien)

    def handle_endtag(self, balise):
        self._dans = False

    def handle_data(self, texte):
        if self._dans:
            self.titre += texte


def lire(fichier):
    texte = fichier.read_text(encoding="utf-8-sig", errors="replace")
    l = Lecture()
    l.feed(texte)
    l.dehors += [u for u in re.findall(r"(?:url\(|@import\s+)\s*['\"]?([^'\")\s;]+)", texte) if not re.match(r"data:|#", u)]
    l.dehors += re.findall(r"""(?:\bfrom|\bimport|\bimport\(|\bfetch\(|<(?:image|use|base|object)\b[^>]*?\b(?:href|data)=|\b(?:srcset|poster)=)\s*['"`](https?://[^'"`\s,]+)""", texte)
    return texte, l


PAGE = """<!doctype html>
<html lang="{langue}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titre}</title>
<style>
:root {{ color-scheme: light dark; --fond: #f2f3f5; --carte: #fff; --encre: #14161a; --calme: #565c66; --trait: #d5d8de; --actif: #14161a; --surActif: #fff; }}
@media (prefers-color-scheme: dark) {{ :root {{ --fond: #101216; --carte: #1a1d23; --encre: #f2f3f5; --calme: #a8afba; --trait: #343943; --actif: #f2f3f5; --surActif: #14161a; }} }}
* {{ box-sizing: border-box; }}
html {{ background: var(--fond); }}
body {{ --bord: clamp(1rem, 4vw, 3rem); display: grid; grid-template-columns: minmax(0, 1fr) auto; align-items: end; max-width: 92rem; margin: auto; color: var(--encre); font: 1rem/1.5 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }}
header {{ padding: 1.25rem var(--bord) .75rem; }}
h1 {{ margin: 0; font-size: clamp(1.15rem, .9rem + 1.2vw, 1.85rem); line-height: 1.2; letter-spacing: -.02em; text-wrap: balance; }}
header p {{ margin: 0; color: var(--calme); }}
nav {{ background: var(--fond); }}
nav > div {{ display: flex; flex-wrap: wrap; justify-content: end; gap: .75rem 1.5rem; padding: .75rem var(--bord); }}
fieldset {{ display: inline-flex; gap: 2px; margin: 0; padding: 3px; border: 1px solid var(--trait); border-radius: .75rem; background: var(--carte); min-width: 0; }}
legend {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }}
button {{ font: inherit; font-size: .9375rem; min-height: 2.75rem; min-width: 2.75rem; padding: 0 .9rem; border: 0; border-radius: .55rem; background: none; color: inherit; cursor: pointer; }}
button:hover {{ background: var(--fond); }}
button[aria-pressed="true"] {{ background: var(--actif); color: var(--surActif); }}
:focus-visible {{ outline: 3px solid #2f6fed; outline-offset: 2px; }}
main {{ grid-column: 1 / -1; display: grid; align-items: end; gap: 2rem clamp(1rem, 2.5vw, 2.5rem); padding: .5rem var(--bord) 3rem; grid-template-columns: repeat({nombre}, minmax(0, 1fr)); }}
section {{ min-width: 0; display: flex; flex-direction: column; align-items: center; }}
.texte {{ align-self: stretch; margin-bottom: 1rem; }}
h2 {{ margin: 0 0 .35rem; font-size: 1.2rem; line-height: 1.25; display: flex; gap: .6rem; align-items: center; }}
h2 b {{ flex: none; width: 2rem; height: 2rem; border-radius: 50%; display: grid; place-items: center; background: var(--actif); color: var(--surActif); font-size: 1rem; }}
.texte p {{ margin: 0 0 .35rem; color: var(--calme); }}
.texte button {{ padding: 0; min-width: 0; text-decoration: underline; text-underline-offset: .2em; border-radius: .25rem; }}
.texte button:hover {{ background: none; text-decoration-thickness: 2px; }}
.ecran {{ position: relative; overflow: hidden; background: #fff; border: 1px solid var(--trait); box-shadow: 0 1px 2px rgb(0 0 0 / .08), 0 12px 32px rgb(0 0 0 / .12); }}
iframe {{ border: 0; display: block; transform-origin: 0 0; background: #fff; }}
.un main {{ grid-template-columns: minmax(0, 1fr); }}
.un section:not(.vu) {{ display: none; }}
#choix {{ display: none; }}
.un #choix {{ display: inline-flex; }}
#choix button {{ display: flex; align-items: center; gap: .4rem; line-height: 1.15; text-align: start; }}
/* Petit écran : la maquette à essayer passe devant, les noms en haut, le texte dessous. */
@media (max-width: 900px) {{
  body {{ display: block; }}
  header {{ padding-block: .75rem 0; }}
  nav {{ position: sticky; top: 0; z-index: 2; }} nav > div {{ justify-content: start; padding-block: .5rem; }}
  main {{ padding-top: .25rem; }} .un .texte {{ order: 1; margin: 1rem 0 0; }} .un .texte h2 {{ display: none; }}
}}
@media (max-width: 600px) {{
  header p, #vues {{ display: none; }}
  #choix {{ flex: 1; }} #choix button {{ flex: 1 1 0; min-width: 0; justify-content: center; padding: 0 .4rem; font-size: .875rem; }} #choix span {{ overflow-wrap: anywhere; }}
}}
</style>
</head>
<body>
<header><h1>{titre}</h1><p>{aide}</p></header>
<nav aria-label="{vue}"><div>
<fieldset id="vues"><legend>{vue}</legend><button type="button" data-vue="390,844" aria-pressed="false">{telephone}</button><button type="button" data-vue="1280,800" aria-pressed="false">{ordinateur}</button></fieldset>
<fieldset id="choix"><legend>{choix}</legend>{lettres}</fieldset>
</div></nav>
<main>
{sections}
</main>
<script>
const corps = document.body, cadres = [...document.querySelectorAll("iframe")], blocs = [...document.querySelectorAll("section")];
let vue = [{depart}], style = 0;
function placer() {{
  corps.classList.toggle("un", vue[0] > 500 || innerWidth < 300 * blocs.length);
  blocs.forEach((b, i) => b.classList.toggle("vu", i === style));
  document.querySelectorAll("[data-vue]").forEach(b => b.setAttribute("aria-pressed", b.dataset.vue === vue.join(",")));
  document.querySelectorAll("[data-style]").forEach(b => b.setAttribute("aria-pressed", +b.dataset.style === style));
  cadres.forEach(c => {{
    const place = c.closest("section").clientWidth; if (!place) return;
    const e = Math.min(1, place / vue[0], Math.max(.7, (innerHeight - 110) / vue[1]));
    c.style.width = vue[0] + "px"; c.style.height = vue[1] + "px"; c.style.transform = "scale(" + e + ")";
    c.parentNode.style.width = Math.floor(vue[0] * e) + "px"; c.parentNode.style.height = Math.floor(vue[1] * e) + "px"; c.parentNode.style.borderRadius = (vue[0] < 500 ? 36 * e : 10) + "px";
  }});
}}
document.addEventListener("click", e => {{
  const b = e.target.closest("button"); if (!b) return;
  if (b.dataset.seul) {{ const page = URL.createObjectURL(new Blob([cadres[+b.dataset.seul].srcdoc], {{ type: "text/html" }})); return void open(page, "_blank"); }}
  if (b.dataset.vue) vue = b.dataset.vue.split(",").map(Number); else style = +b.dataset.style;
  placer();
}});
addEventListener("resize", placer); placer();
</script>
</body>
</html>
"""


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("dossier", type=Path)
    a.add_argument("--titre")
    a.add_argument("--ordinateur", action="store_true")
    a.add_argument("--essayer", action="store_true")
    a.add_argument("--inconnu", action="store_true")
    o = a.parse_args()
    fichiers = sorted(f for f in o.dossier.glob("*.html") if re.fullmatch(r"[a-z]", f.stem) and not f.is_symlink()) if o.dossier.is_dir() else []
    if len(fichiers) < 2:
        print(f"il faut au moins deux maquettes nommées a.html, b.html… dans {o.dossier}", file=sys.stderr)
        return 2
    lus = [lire(f) for f in fichiers]
    langue = next((l.langue for _, l in lus if l.langue), "fr")
    t = TEXTES["en" if langue.lower().startswith("en") else "fr"]
    defauts, sections, lettres = [], [], []
    for i, (f, (texte, l)) in enumerate(zip(fichiers, lus)):
        lettre, nom = f.stem.upper(), re.sub(r"\s+", " ", l.titre).strip() or f.name
        defauts += [f"{f.name} : {x}" for x in ([] if l.titre.strip() else ["<title> absent, il donne son nom au style"]) + ([] if l.idee.strip() else ["<meta name=\"description\"> absente, elle dit l'idée du style"])
                    + ([] if re.search(r"<meta[^>]+viewport", texte, re.I) else ["pas de balise viewport, la vue téléphone sera fausse"])
                    + [f"ressource extérieure au fichier, à intégrer : {u[:80]}" for u in dict.fromkeys(l.dehors)]]
        e = html.escape
        sections.append(f'<section><div class="texte"><h2><b>{lettre}</b><span>{e(nom)}</span></h2><p>{e(l.idee)}</p><button type="button" data-seul="{i}" aria-label="{t["seul"]} : {e(nom)}">{t["seul"]}</button></div>'
                        f'<div class="ecran"><iframe title="{e(t["cadre"].format(lettre, nom))}" sandbox="allow-scripts allow-forms" srcdoc="{e(texte)}"></iframe></div></section>')
        lettres.append(f'<button type="button" data-style="{i}" aria-pressed="false"><b>{lettre}</b><span>{e(nom)}</span></button>')
    titre = o.titre or t["titre"].format(t["nombres"].get(len(fichiers), str(len(fichiers))))
    page = PAGE.format(langue=html.escape(langue), titre=html.escape(titre), aide=html.escape(t["aide"]), vue=html.escape(t["vue"]), telephone=t["telephone"], ordinateur=t["ordinateur"], choix=t["choix"],
                       lettres="".join(lettres), sections="\n".join(sections), nombre=len(fichiers), depart="1280,800" if o.ordinateur else "390,844")
    sortie = o.dossier / "comparer.html"
    sortie.unlink(missing_ok=True)  # un lien posé là mènerait la page sur un fichier de la personne
    sortie.write_text(page, encoding="utf-8")
    print(f"{sortie} : {len(fichiers)} styles, " + ", ".join(f"{f.stem.upper()} « {re.sub(chr(10), ' ', l.titre).strip() or '?'} »" for f, (_, l) in zip(fichiers, lus)))
    for d in defauts:
        print("DÉFAUT", d)
    code = 1 if defauts else 0
    if o.essayer:
        node = shutil.which("node")
        sys.stdout.flush()
        if not node:
            print("NON EXÉCUTÉ : Node est absent. Aucune maquette n'a été essayée dans un navigateur.")
        essai = subprocess.run([node, str(Path(__file__).resolve().with_name("maquettes.mjs")), str(o.dossier), *(["--inconnu"] if o.inconnu else [])]).returncode if node else 3
        code = code or essai
    return code


if __name__ == "__main__":
    for flux in (sys.stdout, sys.stderr):  # sous Windows, une sortie redirigée serait en cp1252
        flux.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
