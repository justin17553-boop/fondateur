#!/usr/bin/env python3
"""Ouvre un site ou une application dans une fenêtre où l'on change un texte, une image ou une couleur d'un clic.
Chaque changement est écrit aussitôt dans le code source. Aucune dépendance.

  retoucher.py <projet>                ouvre la fenêtre, et rend la main quand la personne la ferme : à lancer en arrière-plan
      --page app/index.html            page à montrer d'abord ; sinon l'index.html le plus proche de la racine
      --adresse http://127.0.0.1:5173  projet qui a son propre serveur (Vite, Next, Astro, Expo web…), déjà lancé : la fenêtre passe par lui
      --langue en                      fenêtre en anglais ; sinon en français
      --sans-ouvrir                    donne l'adresse sans ouvrir le navigateur
  retoucher.py attendre <projet>       attend ce que la personne demande à Claude dans la fenêtre, l'affiche, puis rend la main
  retoucher.py bilan <projet>          ce qu'elle a changé : fichier, ligne, avant, après
  retoucher.py seule <projet>          écrit une page à emporter, quand la fenêtre ne peut pas s'ouvrir chez elle (cloud, téléphone, conversation)
      --page, --langue, --sortie f     page montrée d'abord, langue, fichier à écrire ; sinon dans .fondateur/retouches/
  retoucher.py appliquer <projet> <f>  écrit dans le code le message qu'elle a renvoyé depuis cette page (f, ou « - » pour l'entrée)
      --images dossier                 où se trouvent les photos jointes à son message

Le programme n'écoute que cette machine (127.0.0.1). Écrire demande sa clé, tirée au hasard ; lire aussi, sauf dans un navigateur sans cookies.
Il ne change que les fichiers du projet, jamais un fichier caché ni à travers un lien, et n'envoie rien ailleurs. Les demandes passent par un
dossier temporaire privé, effacées quand Claude a lu la fermeture. La page montrée et ses bibliothèques peuvent lire les fichiers non cachés
du projet, et leurs propres requêtes partent, comme avec tout serveur de développement. Avant le premier changement, chaque fichier est copié
dans .fondateur/retouches/avant/. Codes de retour : 0 fini ; 1 un changement n'a pas pu être écrit ; 2 mauvais usage ou rien à montrer.
"""
import argparse
import base64
import bisect
import collections
import colorsys
import difflib
import fnmatch
import hashlib
import html
import html.entities
import http.client
import http.server
import itertools
import json
import mimetypes
import os
import posixpath
import re
import secrets
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata
import urllib.parse
import webbrowser
from pathlib import Path

ICI = Path(__file__).resolve().parent
PAGES = {".html", ".htm"}
BALISES = PAGES | {".php", ".vue", ".svelte", ".astro"}
SCRIPTS = {".js", ".mjs", ".cjs", ".jsx", ".ts", ".tsx"}
JSX = {".jsx", ".tsx", ".js"}
STYLES = {".css", ".scss", ".less"}
SOURCES = BALISES | SCRIPTS | STYLES | {".json", ".webmanifest", ".md", ".mdx"}
IGNORES = {"node_modules", "__pycache__", "venv", "vendor", "coverage", "target", "maquettes"}
FABRIQUES = {"dist", "build", "out"}  # refaits à chaque construction : y écrire ne servirait à rien
ESSAIS = re.compile(r"(?:^|/)(?:tests?|__tests__|e2e|cypress|recette|fixtures)(?:/|$)|\.(?:test|spec|stories)\.\w+$|(?:^|/)(?:package(?:-lock)?|tsconfig[\w.]*|composer)\.json$")
TAILLE_PAGE, TAILLE_TEXTE, TAILLE_IMAGE, NOMBRE = 12_000_000, 3_000_000, 15_000_000, 4000  # une page peut porter ses photos en elle
PATIENCE = 600  # secondes laissées à la personne pour ouvrir la fenêtre ; ensuite Claude reprend la main
CHANGEE = "La page vient de changer : elle est relue."
ENTETE_BILAN = "# Retouches\n\nTenu par `retoucher.py`. Ce que la personne a changé elle-même dans les fichiers de ce projet. Avant de revenir sur l'un de ces changements, lui demander.\n"
ANGLAIS = {  # une phrase de refus par ligne, telle qu'elle est écrite plus bas
    CHANGEE: "The page has just changed: reading it again.",
    "Ce fichier n'est pas dans le projet.": "This file is not in the project.",
    "Ce fichier passe par un lien : il n'est pas touché.": "This file goes through a link: it is left alone.",
    "Deux changements se chevauchent.": "Two changes overlap.",
    "Le programme calcule plusieurs tailles de cette image : la nouvelle ne se verrait pas partout. À demander à Claude, en bas du panneau.": "The app works out several sizes of this image: the new one would not show everywhere. Ask Claude, at the bottom of the panel.",
    "{f} est un lien : rien n'est écrit tant qu'il est là.": "{f} is a link: nothing is written while it is there.",
    "Rien à annuler.": "Nothing to undo.",
    "Rien à refaire.": "Nothing to redo.",
    "{f} n'est plus là.": "{f} is no longer there.",
    "{f} est trop lourd pour cette fenêtre : elle lit les pages jusqu'à 12 Mo.": "{f} is too heavy for this window: it reads pages up to 12 MB.",
    "{f} n'est pas écrit en UTF-8 : à demander à Claude, en bas du panneau.": "{f} is not written in UTF-8: ask Claude, at the bottom of the panel.",
    "Cette taille sort des limites.": "This size is out of range.",
    "Cette taille n'est pas comprise.": "This size is not understood.",
    "Cette police n'est pas comprise.": "This font is not understood.",
    "Cette couleur n'est pas comprise.": "This color is not understood.",
    "Ce réglage est à demander à Claude, en bas du panneau.": "Ask Claude for this one, at the bottom of the panel.",
    "Ce texte ne peut pas être vide. Pour l'enlever : « Supprimer ».": "This text cannot be empty. To take it out, use Delete.",
    "Ce texte est trop long pour cet endroit.": "This text is too long for this spot.",
    "Cet élément ne se change pas seul. À demander à Claude, en bas du panneau.": "This element cannot be changed on its own. Ask Claude, at the bottom of the panel.",
    "Ce bloc n'est plus au même endroit.": "This block has moved.",
    "Ce bloc est déjà au bout.": "This block is already at the end.",
    "Il faut le nom actuel et le nouveau.": "The current name and the new one are both needed.",
    "Ici, il faut un nombre, par exemple 12 ou 8,50.": "A number is needed here, for example 12 or 8.50.",
    "Cette image est trop lourde pour une page en un seul fichier.": "This image is too heavy for a single-file page.",
    "Ce dessin SVG contient un programme ou un lien extérieur. Il faut l'enregistrer en PNG d'abord.": "This SVG contains a script or an outside link. Save it as a PNG first.",
    "Ce fichier n'est pas une image PNG, JPEG, WebP, AVIF, GIF ou SVG.": "This file is not a PNG, JPEG, WebP, AVIF, GIF or SVG image.",
    "Ce n'est pas une adresse : il faut une adresse web, un e-mail, un numéro ou une page du site.": "This is not an address: use a web address, an email, a phone number or a page of the site.",
    "Ce passage de {f} a changé depuis : il reste comme il est. Un nouvel appui passe au changement suivant.": "This part of {f} has changed since: it stays as it is. Press again for the next change.",
    "Ici, le signe « < » ne peut pas être collé à une lettre : il faut une espace entre les deux.": "Here, “<” cannot touch a letter: put a space between them.",
    "Cette page se regarde dans la fenêtre de retouche.": "This page can only be seen in the editing window.",
    "La ligne « fondateur-retouches » a été abîmée en route : écrire les changements à la main, d'après la liste du message.": "The “fondateur-retouches” line was damaged on the way: make the changes by hand, from the list in the message.",
    "Il manque la demande.": "The request is empty.",
    "La demande n'a pas pu être notée. Il faut l'écrire dans la conversation.": "The request could not be saved. Write it in the conversation instead.",
    "C'est trop lourd : 15 Mo au plus pour une image.": "Too heavy: 15 MB at most for an image.",
    "Geste inconnu.": "Unknown action.",
    "{f} ne s'enregistre pas : fichier protégé, ou disque plein. Rien n'a changé.": "{f} cannot be saved: protected file, or full disk. Nothing has changed.",
    "Ce changement abîmerait le reste de la page : il n'est pas écrit. À demander à Claude, en bas du panneau.": "This change would damage the rest of the page: it is not written. Ask Claude, at the bottom of the panel.",
    "{f} appartient à un autre compte.": "{f} belongs to another account.",
    "Le programme de la page se sert de ce bloc : sans lui, elle ne marcherait plus. À demander à Claude, en bas du panneau.": "The page's program uses this block: without it, the page would stop working. Ask Claude, at the bottom of the panel.",
}
VIDES = set("area base br col embed hr img input link meta param source track wbr".split())
BRUTS = {"script", "style", "textarea", "title", "xmp", "iframe", "noembed", "noframes"}
FERME_P = set("address article aside blockquote details dialog div dl fieldset figcaption figure footer form h1 h2 h3 h4 h5 h6 header hr main menu nav ol p pre section table ul".split())
FERME = {"li": ({"li"}, {"ul", "ol", "menu"}), "dt": ({"dt", "dd"}, {"dl"}), "dd": ({"dt", "dd"}, {"dl"}), "option": ({"option"}, {"select", "datalist"}),
         "tr": ({"tr", "td", "th"}, {"table", "tbody", "thead", "tfoot"}), "td": ({"td", "th"}, {"tr"}), "th": ({"td", "th"}, {"tr"})}
COMMUNES = ("header", "nav", "footer")  # ce qui se répète d'une page à l'autre
PROVISOIRES = ("", "#", "/")  # adresses qui ne désignent rien de précis
LOCALE = re.compile(r"(?![/?#]|[a-z][\w+.-]*:)([^?#]+)(.*)", re.I | re.S)  # « ../contact.html#plan » : une adresse lue à partir du dossier de la page
LUS = {"alt", "title", "placeholder", "aria-label", "content", "label", "value", "aria-description", "data-label"}  # attributs que la personne voit ou entend
TECHNIQUES = set("class classname id key name type to role htmlfor for ref slot style rel target method action lang dir tabindex xmlns viewbox d fill stroke".split())  # jamais montrés tels quels
BALISE = re.compile(r"""<!--.*?(?:-->|\Z)|<\?.*?(?:\?>|\Z)|<![^>]*>|</([a-zA-Z][^\s/>]*)[^>]*>|<([a-zA-Z][^\s/>]*)((?:"[^"]*"|'[^']*'|[^>"'])*)>""", re.S)
BALISE_CALCULEE = re.compile(BALISE.pattern.replace("|[^>\"'])*)>", r"|\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\}" + "|[^>\"'{])*)>"), re.S)  # Svelte, Astro : onclick={() => n++}
BALISE_PHP = re.compile(BALISE.pattern.replace(r"<\?.*?(?:\?>|\Z)|", ""), re.S)  # <?= $nom ?> au milieu d'une phrase en est une partie calculée
ATTRIBUT = re.compile(r"""([^\s=/"'>]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'>]+)))?""")
JSON_LU = re.compile(r"""(["'`])((?:\$\{[^}]*\}|(?!\1)[^\s"'`])+\.json)\1|["']([^"'\s]*/)["']\s*\+[^;\n]{1,60}?\+\s*["']([^"'\s]*\.json)["']""")  # adresse d'un fichier de données dans un programme
CHAINE_JSON = re.compile(r'"((?:[^"\\]|\\.)*)"(\s*:)?')
TROU = "\ue000"  # tient la place d'une valeur calculée dans un texte lu à plat
NOMMEES = set("""aliceblue antiquewhite aqua aquamarine azure beige bisque black blanchedalmond blue blueviolet brown burlywood cadetblue chartreuse chocolate coral
cornflowerblue cornsilk crimson cyan darkblue darkcyan darkgoldenrod darkgray darkgreen darkgrey darkkhaki darkmagenta darkolivegreen darkorange darkorchid darkred
darksalmon darkseagreen darkslateblue darkslategray darkslategrey darkturquoise darkviolet deeppink deepskyblue dimgray dimgrey dodgerblue firebrick floralwhite
forestgreen fuchsia gainsboro ghostwhite gold goldenrod gray green greenyellow grey honeydew hotpink indianred indigo ivory khaki lavender lavenderblush lawngreen
lemonchiffon lightblue lightcoral lightcyan lightgoldenrodyellow lightgray lightgreen lightgrey lightpink lightsalmon lightseagreen lightskyblue lightslategray
lightslategrey lightsteelblue lightyellow lime limegreen linen magenta maroon mediumaquamarine mediumblue mediumorchid mediumpurple mediumseagreen mediumslateblue
mediumspringgreen mediumturquoise mediumvioletred midnightblue mintcream mistyrose moccasin navajowhite navy oldlace olive olivedrab orange orangered orchid
palegoldenrod palegreen paleturquoise palevioletred papayawhip peachpuff peru pink plum powderblue purple rebeccapurple red rosybrown royalblue saddlebrown salmon
sandybrown seagreen seashell sienna silver skyblue slateblue slategray slategrey snow springgreen steelblue tan teal thistle tomato turquoise violet wheat white
whitesmoke yellow yellowgreen""".split())
COULEUR = re.compile(r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b|\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color)\([^()]*\)|(?<![\w#$.-])(?:" + "|".join(sorted(NOMMEES, key=len, reverse=True)) + r")(?![\w-]|\()", re.I)
PORTE_COULEUR = re.compile(r"(?:^|-)(?:color|background|background-image|border|border-(?:top|right|bottom|left|block|inline)(?:-\w+)?|outline|fill|stroke|box-shadow|text-shadow|text-decoration)$")
TRIPLET = re.compile(r"^\s*(?:(\d+(?:\.\d+)?)(?:deg)?\s+(\d+(?:\.\d+)?)%\s+(\d+(?:\.\d+)?)%|(\d{1,3})[\s,]+(\d{1,3})[\s,]+(\d{1,3}))\s*$")  # « 222 47% 11% » ou « 59 130 246 », employés dans hsl(var(--x)) et rgb(var(--x))
LONGUEUR = re.compile(r"(?<![\w.#-])(\d*\.?\d+)(px|rem|em|vw|vh|vmin|vmax|svh|dvh|cqi|cqw|ch|ex|pt|mm|cm|%)(?![\w%])")
TAILLE_POLICE = re.compile(r"(?:^|\s)((?:clamp|min|max|calc)\((?:[^()]|\([^()]*\))*\)|var\([^()]*\)|\d*\.?\d+(?:px|rem|em|vw|vh|pt|%))(?=\s*/|\s+[\w\"'-])")  # dans « font: 700 1.2rem/1.3 Georgia », la taille
IMAGES_WEB = {".png", ".jpg", ".jpeg", ".webp", ".avif", ".gif", ".svg"}
IMAGES = {b"\x89PNG\r\n\x1a\n": ".png", b"\xff\xd8\xff": ".jpg", b"GIF87a": ".gif", b"GIF89a": ".gif"}


class Refus(Exception):
    """Changement impossible, avec la phrase à montrer. « relire » : le code a changé entre-temps, la fenêtre redemande où elle en est."""
    def __init__(self, phrase, relire=False, **valeurs):
        super().__init__(phrase.format(**valeurs) if valeurs else phrase)
        self.phrase, self.relire, self.valeurs = phrase, relire, valeurs

    def dire(self, langue):
        phrase = ANGLAIS.get(self.phrase, self.phrase) if langue == "en" else self.phrase
        return phrase.format(**self.valeurs) if self.valeurs else phrase


# --- Lecture : où se trouve chaque chose dans le code.
def unique(t, bloc):
    """Ce passage n'est qu'une fois dans le texte. « count » se trompe quand deux lignes pareilles se suivent : leurs entourages se chevauchent."""
    return 0 <= t.find(bloc) == t.rfind(bloc)


# Pour deviner le nom du site : ce qui ne s'affiche pas, la marque en haut de page, la ligne « © 2027 … », et les mots qui nomment une page, pas la maison.
CACHES = re.compile(r"""<style\b.*?</style>|<!--.*?-->|\b(?:id|class|className|href|src|srcset|for|htmlFor|name|data-[\w-]+|aria-(?:controls|labelledby|describedby))\s*=\s*(?:"[^"]*"|'[^']*')""", re.S | re.I)
PORTE_NOM = re.compile(r"""<(\w[\w-]*)\b[^<>]*?\b(?:class|className|id)\s*=\s*["']([^"'<>]*)["'][^<>]*>((?:(?!</\1\b).){1,400}?)</\1\b""", re.S | re.I)
ENSEIGNE = re.compile(r"(?!(?:bg|text|border|ring|from|to|via|fill|stroke|outline|divide|accent|decoration|shadow)-)(?:\w+[-_]+)*(?:marque|logo|brand|enseigne|site[-_]?(?:name|title)|nom[-_]?(?:du[-_]?)?site)(?:[-_]+(?:texte?|name|nom|title|titre|lien|link))?", re.I)
SIGNATURE = re.compile(r"(?:©|\(c\))\s*(?:\d{4}(?:\s*[-–]\s*\d{4})?)?[\s,·-]*(?:<[^<>]*>\s*)*([^<>|]{2,60})", re.I)
A_COMPLETER = re.compile(r"\[[^\[\]:]{2,30}:[^\[\]]{2,60}\]")  # « [à compléter : téléphone] » ; « [à compléter] » seul peut vouloir dire une chose ici et une autre là
MENU = re.compile(r"accueil|home|index|document|untitled|sans titre|contact|nous contacter|contactez-nous|menu|(?:la |notre )?carte|(?:nos |les )?(?:tarifs|prix|horaires|prestations|services)(?: et [\w ]+)?|blog|actualités|(?:la )?boutique|shop|album|photos|galerie|venir|nous trouver|accès"
    r"|à propos|about(?: us)?|qui sommes-nous ?\??|faq|aide|help|mentions légales|(?:politique de )?confidentialité|privacy(?: policy)?|cookies|cgu|cgv|(?:conditions|terms)\b.*|(?:commander|réserver|gestion|espace|mes|my|book)\b.*|commandes|(?:mon )?(?:panier|compte|profil)|cart|checkout"
    r"|réservation|(?:prendre )?rendez-vous|admin|administration|tableau de bord|dashboard|connexion|se connecter|log ?in|sign (?:in|up)|inscription|account|profile|paramètres|réglages|settings|recherche|search|404|page (?:introuvable|not found)", re.I)


def norme(t):
    return re.sub(r"\s+", " ", t).strip()


def coeur(t, a, b):
    """Le passage sans les blancs qui l'entourent : ils tiennent à la mise en forme du code."""
    s = t[a:b]
    return a + len(s) - len(s.lstrip()), b - len(s) + len(s.rstrip())


class Element:
    __slots__ = ("n", "balise", "debut", "ouvre", "ferme", "fin", "attributs", "parent", "textes", "enfants")

    def __init__(self, n, balise, debut, ouvre, parent):
        self.n, self.balise, self.debut, self.ouvre, self.parent = n, balise, debut, ouvre, parent
        self.ferme = self.fin = None  # début et fin de la balise fermante, si elle est écrite
        self.attributs, self.textes, self.enfants = {}, [], []


def lire_balises(t, suffixe=""):
    """Éléments d'une page dans l'ordre du code, avec la place exacte de chaque attribut et de chaque texte."""
    elements, pile, i, b, balise = [], [], 0, len(t), BALISE_CALCULEE if suffixe in (".svelte", ".astro") else BALISE_PHP if suffixe == ".php" else BALISE

    def texte(d, f):
        if pile and html.unescape(t[d:f]).strip():  # « &nbsp; » seul est un blanc, comme dans le navigateur
            pile[-1].textes.append((d, f))

    while m := balise.search(t, i, b):
        texte(i, m.start())
        i = m.end()
        if m[1]:
            nom = m[1].lower()
            rang = next((k for k in range(len(pile) - 1, -1, -1) if pile[k].balise == nom), None)
            if rang is not None:
                pile[rang].ferme, pile[rang].fin = m.start(), m.end()
                del pile[rang:]
        elif m[2]:
            nom = m[2].lower()
            fermes, limite = FERME.get(nom, ({"p"}, {"button", "td", "th", "table"}) if nom in FERME_P else (set(), set()))
            for k in range(len(pile) - 1, -1, -1):
                if pile[k].balise in limite:
                    break
                if pile[k].balise in fermes:
                    del pile[k:]
                    break
            e = Element(len(elements), nom, m.start(), m.end(), pile[-1] if pile else None)
            for x in ATTRIBUT.finditer(m[3]):
                if x[1].lower() not in e.attributs:
                    k = next((k for k in (2, 3, 4) if x[k] is not None), None)
                    e.attributs[x[1].lower()] = (m.start(3) + x.start(k), m.start(3) + x.end(k), {2: '"', 3: "'", 4: ""}[k]) if k else (m.start(3) + x.end(1),) * 2 + (None,)
            elements.append(e)
            if e.parent:
                e.parent.enfants.append(e)
            dessin = any(p.balise in ("svg", "math") for p in pile)
            if nom in VIDES or dessin and m[3].rstrip().endswith("/"):
                e.ferme = e.fin = m.end()
            elif nom in BRUTS and not (dessin and nom == "title"):
                f = re.compile(rf"</{nom}\s*>", re.I).search(t, i, b)
                e.ferme, e.fin = (f.start(), f.end()) if f else (b, b)
                if t[i:e.ferme].strip():
                    e.textes.append((i, e.ferme))
                i = e.fin
            else:
                pile.append(e)
    texte(i, b)
    return elements


JETON = re.compile(r"""//[^\n]*|/\*.*?\*/|'(?:[^'\\\n]|\\.)*'|"(?:[^"\\\n]|\\.)*"|[`{}<\[\]]|/(?=[^/*\s])""", re.S)
EXPRESSION = re.compile(r"/(?:[^/\\\n\[]|\\.|\[(?:[^\]\\\n]|\\.)*\])+/[a-z]*")
GABARIT = re.compile(r"(?:[^`\\$]|\\.|\$(?!\{))*", re.S)
AVANT_VALEUR = re.compile(r"(?:^|[(,=:\[!&|?{};+\-*%~^<>]|\b(?:return|typeof|case|in|of|default|else|do|yield|await))\s*$")
BALISE_JSX = re.compile(r"<(?:[A-Za-z][\w.:-]*(?=[\s/>])|(?=>))")


def lire_script(t, a, b, jsx=False, objets=None, muets=None):
    """Textes d'un programme, dans l'ordre : [(sorte, portions, balise)]. Sorte : le guillemet, ou « jsx » entre deux balises, ou « jsx attribut ».
    Une portion est (début, fin) ; (début, None) tient la place d'une valeur calculée.
    « objets » reçoit les accolades et les crochets, « muets » les textes et les commentaires : [(début, fin)]."""
    sortie, objets, muets = [], [] if objets is None else objets, [] if muets is None else muets

    def code(i):
        """Lit jusqu'à l'accolade qui ferme, ou jusqu'au bout."""
        crochets = []
        while m := JETON.search(t, i, b):
            i, x = m.end(), m[0]
            if len(x) > 1:
                muets.append((m.start(), i))
            if x[0] in "'\"":
                sortie.append((x[0], [(m.start() + 1, i - 1)], ""))
            elif x == "[":
                crochets.append(m.start())
            elif x == "]":
                if crochets:
                    objets.append((crochets.pop(), i))
            elif x == "`":
                portions = []
                while True:
                    f = GABARIT.match(t, i, b).end()
                    portions.append((i, f))
                    muets.append((i, f))
                    if f >= b:
                        return b
                    i = f + 1
                    if t[f] == "`":
                        break
                    portions.append((f, None))
                    i = code(f + 2)
                sortie.append(("`", portions, ""))
            elif x == "{":
                i = code(i)
                objets.append((m.start(), i))
            elif x == "}":
                return i
            elif x in "/<" and AVANT_VALEUR.search(t[max(a, m.start() - 400):m.start()].rstrip()[-12:]):  # ailleurs, une division ou une comparaison
                if x == "/":
                    i = r.end() if (r := EXPRESSION.match(t, m.start(), b)) else i
                    muets.append((m.start(), i))
                elif jsx and BALISE_JSX.match(t, m.start(), b):
                    rangs = len(sortie), len(objets), len(muets)
                    f = element(m.start())
                    if f is None:  # jamais refermée : ce n'était pas une balise
                        del sortie[rangs[0]:], objets[rangs[1]:], muets[rangs[2]:]
                    else:
                        i = f
        return b

    def element(i):
        """Lit une balise, ce qu'elle contient et sa fermeture."""
        e = BALISE_JSX.match(t, i, b).end()
        while True:
            m = re.compile(r"""/>|[>"'{]""").search(t, e, b)
            if not m:
                return None
            if m[0] in ("/>", ">"):
                e = m.end()
                break
            if m[0] == "{":
                e = code(m.end())
                continue
            f = t.find(m[0], m.end(), b)
            if f < 0:
                return None
            sortie.append(("jsx attribut", [(m.end(), f)], t[i:m.start()]))
            e = f + 1
        if m[0] == "/>":
            return e
        portions, balise = [], t[i:e]
        while m := re.compile(r"[<{]").search(t, e, b):
            portions.append((e, m.start()))
            if m[0] == "{":
                e = code(m.end())
                fixe = re.fullmatch(r"\{\s*(['\"])(\s*)\1\s*\}", t[m.start():e])  # {" "} : une espace écrite exprès
                portions.append((m.start() + fixe.start(2), m.start() + fixe.end(2)) if fixe else (m.start(), None))
                continue
            sortie.append(("jsx", portions, balise))
            portions, balise = [], ""
            if t.startswith("</", m.start()):
                f = t.find(">", m.start(), b)
                return f + 1 if f >= 0 else None
            if not BALISE_JSX.match(t, m.start(), b) or (e := element(m.start())) is None:
                return None
        return None

    i = a
    while i < b:
        i = code(i)  # une accolade en trop ne fait pas perdre la suite
    return sortie


def lu_script(s):
    s = re.sub(r"\\(?:u\{([0-9a-fA-F]{1,6})\}|u([0-9a-fA-F]{4})|x([0-9a-fA-F]{2})|(\r?\n)|(.))",
               lambda m: chr(min(int(m[1] or m[2] or m[3], 16), 0x10FFFF)) if m[1] or m[2] or m[3] else "" if m[4] else {"n": "\n", "t": "\t", "r": "\r", "b": "", "f": "", "v": "", "0": ""}.get(m[5], m[5]), s, flags=re.S)
    return s.encode("utf-16", "surrogatepass").decode("utf-16", "replace")


CHAMPS = {"textarea": "html champ", "option": "html ligne"}  # là, <br> se lirait tel quel


def lu(contexte, brut):
    """Ce que la personne voit à l'écran pour ce passage du code."""
    if contexte.startswith("js"):
        brut = lu_script(brut)
    if contexte.startswith("json"):
        try:
            return json.loads(f'"{brut}"')
        except ValueError:
            return brut
    return html.unescape(brut) if "html" in contexte or contexte.startswith(("attribut", "jsx")) else brut


def ecrit(contexte, valeur, dans_page=False):
    """Le même texte, écrit pour cet endroit du code : rien de ce que tape la personne ne peut y devenir une balise ou une instruction."""
    v = valeur.replace("\r\n", "\n").replace("\r", "\n")
    if contexte in ("js'", 'js"', "js`") and re.search(r"<[a-zA-Z/!?]|&(?:#\w+|\w+);", v):
        raise Refus("Ici, le signe « < » ne peut pas être collé à une lettre : il faut une espace entre les deux.")
    if "html" in contexte or contexte.startswith(("attribut", "jsx")):
        v = html.escape(v, quote=False).replace("\xa0", "&nbsp;")
        if contexte.startswith("jsx") or contexte == "html{":
            v = v.replace("{", "&#123;").replace("}", "&#125;")
        if contexte.startswith("attribut") or contexte.endswith(" attribut"):
            v = v.replace('"', "&quot;").replace("'", "&#39;").replace("\n", " ")
            if contexte == "attribut":
                v = f'"{v}"'
        elif contexte in ("html", "html{") or contexte.endswith("html"):
            v = v.replace("\n", "<br>")
        elif contexte != "html champ":
            v = v.replace("\n", " ")
    if contexte.startswith("js") and contexte[2:3] in "'\"`":
        v = v.replace("\\", "\\\\").replace(contexte[2], "\\" + contexte[2]).replace("\n", " ").replace("\u2028", " ").replace("\u2029", " ")
        if contexte[2] == "`":
            v = v.replace("${", "\\${")
        if dans_page:
            v = re.sub(r"</(?=script)", r"<\\/", v, flags=re.I).replace("<!--", "<\\!--")
    if contexte.startswith("json"):
        v = json.dumps(v.replace("\n", " "), ensure_ascii=False)[1:-1].replace("</", "<\\/" if contexte != "json" else "</")
    if contexte == "md":
        v = v.replace("\n", " ")
    return v


class Passage:
    """Un texte du code. « parts » : ses portions fixes et, entre elles, None pour une valeur calculée par l'application."""
    __slots__ = ("fichier", "debut", "fin", "contexte", "genre", "texte", "avant", "parts")

    def __init__(self, fichier, debut, fin, contexte, genre, texte, avant="", parts=None):
        self.fichier, self.debut, self.fin, self.contexte, self.genre = fichier, debut, fin, contexte, genre
        self.texte, self.avant, self.parts = texte, avant, parts


def passages(fichier, t):
    """Tous les textes d'un fichier que la personne peut voir à l'écran."""
    suffixe, sortie = Path(fichier).suffix.lower(), []

    def poser(plat, places, d, f, contexte, genre, avant):
        """Un texte lu à plat, avec ou sans valeurs calculées dedans."""
        d, f = coeur(plat, d, f)
        if d >= f or not re.search(r"[^\W_]", plat[d:f].replace(TROU, "")):
            return
        if TROU not in plat[d:f]:
            sortie.append(Passage(fichier, places[d], places[f - 1] + 1, contexte, genre, norme(lu(contexte, plat[d:f])), avant))
            return
        parts, i = [], d
        for morceau in re.split(f"({TROU})", plat[d:f]):
            if morceau == TROU:
                parts.append(None)
            elif morceau:
                parts.append((places[i], places[i + len(morceau) - 1] + 1, lu(contexte, morceau)))
            i += len(morceau)
        if re.search(r"[^\W\d_]{2}", "".join(p[2] for p in parts if p)):
            sortie.append(Passage(fichier, places[d], places[f - 1] + 1, contexte, genre, "", avant, parts))

    def balises(plat, places, contexte, attributs):
        i, avant = 0, ""
        for m in BALISE.finditer(plat):
            poser(plat, places, i, m.start(), contexte, "texte", avant)
            i, avant = m.end(), m[0] if m[2] else ""
            for x in ATTRIBUT.finditer(m[3] or ""):
                k = next((k for k in (2, 3) if x[k]), None)
                if k and (x[1].lower() in LUS or contexte[:2] == "js" and x[1].lower() in ("href", "src") and TROU not in x[k]):
                    poser(plat, places, m.start(3) + x.start(k), m.start(3) + x.end(k), attributs, "attribut:" + x[1].lower(), m[0])
        poser(plat, places, i, len(plat), contexte, "texte", avant)

    def script(a, b, jsx=False):
        for sorte, portions, avant in lire_script(t, a, b, jsx):
            plat, places = "", []
            for d, f in portions:
                plat, places = (plat + TROU, places + [d]) if f is None else (plat + t[d:f], places + list(range(d, f)))
            if not plat.strip(TROU + " \n\t"):
                continue
            if sorte == "jsx":
                poser(plat, places, 0, len(plat), "jsx", "texte", avant)
            elif sorte == "jsx attribut":
                nom = re.search(r"([\w:-]+)\s*=\s*$", avant)
                if nom and nom[1].lower() not in TECHNIQUES and nom[1][:5] != "data-":
                    poser(plat, places, 0, len(plat), "jsx attribut", "attribut:" + nom[1].lower(), avant)
            elif re.search(r"<[a-zA-Z/!]", plat):
                balises(plat, places, f"js{sorte}html", f"js{sorte} html attribut")
            else:
                poser(plat, places, 0, len(plat), f"js{sorte}", "texte", "")

    if suffixe in BALISES:
        gabarit = r"<\?.*?(?:\?>|\Z)|\{\{.*?\}\}" if suffixe == ".php" else r"\{\{.*?\}\}" if suffixe in (".vue", *PAGES) else r"\{[^{}]*\}"
        for e in lire_balises(t, suffixe):
            if e.balise == "script" and e.textes:
                sorte = t[slice(*e.attributs["type"][:2])].lower() if "type" in e.attributs else ""
                if sorte == "application/ld+json":  # ce que lisent les moteurs de recherche : seul le changement de nom s'en sert
                    for m in CHAINE_JSON.finditer(t[slice(*e.textes[0])]):
                        if not m[2]:
                            poser(t, range(len(t)), e.textes[0][0] + m.start(1), e.textes[0][0] + m.end(1), "json page", "donnees", "")
                elif not re.search("json|template|x-", sorte):
                    script(*e.textes[0], jsx="babel" in sorte)
            if e.balise in ("script", "style"):
                continue
            ouvrante = t[e.debut:e.ouvre]
            for d, f in e.textes:
                plat, places, i = "", [], d
                for bout in re.split(f"({gabarit})", t[d:f], flags=re.S):
                    calcule = re.fullmatch(gabarit, bout, re.S)
                    plat, places = plat + (TROU if calcule else bout), places + ([i] if calcule else list(range(i, i + len(bout))))
                    i += len(bout)
                poser(plat, places, 0, len(plat), "html" if suffixe in PAGES else "html{", "texte", ouvrante)
            composant = suffixe in (".vue", ".svelte", ".astro") and t[e.debut + 1:e.debut + 2].isupper()  # <Carte titre="…"> : ce que reçoit un morceau de page peut s'afficher
            for nom, (d, f, g) in e.attributs.items():
                if (nom in LUS or nom in ("src", "href", "poster") or composant and nom not in TECHNIQUES and re.fullmatch(r"[\w-]+", nom) and nom[:5] != "data-") and g is not None and d < f and not (nom == "value" and not re.search(r"type\s*=\s*[\"']?(?:button|submit|reset)", ouvrante, re.I)):
                    poser(t[d:f], range(d, f), 0, f - d, "attribut" + g, "attribut:" + nom, ouvrante)
        if suffixe == ".astro" and (m := re.match(r"\s*---\n(.*?)\n---", t, re.S)):
            script(*m.span(1))
    elif suffixe in SCRIPTS:
        script(0, len(t), suffixe in JSX)
    elif suffixe in (".json", ".webmanifest"):
        for m in CHAINE_JSON.finditer(t):
            if not m[2]:  # suivi de « : », c'est un nom de réglage, pas un texte
                poser(t, range(len(t)), *m.span(1), "json", "texte", "")
    elif suffixe in (".md", ".mdx"):
        for m in re.finditer(r"(?m)^[ \t]*(?:#{1,6}[ \t]+|[-*+][ \t]+|\d+[.)][ \t]+|>[ \t]*)?([^\n`*_\[\]<>|]+)$", t):
            poser(t, range(len(t)), *m.span(1), "md", "texte", "")
    return sortie


def fiches(fichier, t, textes):
    """Les données rangées dans un programme ou un fichier JSON : {(début, fin): (textes, nombres)} pour chaque objet ou ligne de tableau qui porte un texte.
    Textes : {ce qui s'affiche: passage}, None s'il y est deux fois. Nombres : [(début, fin, valeur)]."""
    suffixe, zones, sortie = Path(fichier).suffix.lower(), [], {}
    if suffixe in SCRIPTS or suffixe == ".json":
        zones = [(0, len(t), suffixe in JSX)]
    elif suffixe in BALISES:
        for e in lire_balises(t, suffixe):
            sorte = t[slice(*e.attributs["type"][:2])].lower() if e.balise == "script" and "type" in e.attributs else ""
            if e.balise == "script" and e.textes and not re.search("json|template|x-", sorte):
                zones.append((*e.textes[0], "babel" in sorte))
        if suffixe == ".astro" and (m := re.match(r"\s*---\n(.*?)\n---", t, re.S)):
            zones.append((*m.span(1), False))
    for a, b, jsx in zones:
        objets, muets, nu, i = [], [], [], a
        lire_script(t, a, b, jsx, objets, muets)
        for d, f in sorted(muets):
            if d >= i:
                nu += [t[i:d], " " * (f - d)]
                i = f
        nombres = [(a + m.start(), a + m.end(), float(m[0])) for m in re.finditer(r"(?<![\w.$])\d{1,12}(?:\.\d{1,6})?(?![\w.])", "".join(nu) + t[i:b])]
        debuts, objets, pile, k = [d for d, _, _ in nombres], sorted(objets, key=lambda x: (x[0], -x[1])), [], 0
        for p in sorted((p for p in textes if a <= p.debut < b and p.contexte in ("js'", 'js"', "js`", "json") and not p.parts and re.search(r"[^\W\d_]{3}", p.texte)), key=lambda p: p.debut):
            while k < len(objets) and objets[k][0] <= p.debut:
                while pile and pile[-1][1] <= objets[k][0]:
                    pile.pop()
                pile.append(objets[k])
                k += 1
            while pile and pile[-1][1] <= p.debut:
                pile.pop()
            borne = pile[-1] if pile and pile[-1][1] - pile[-1][0] < 4000 else (t.rfind("\n", a, p.debut) + 1 or a, max(t.find("\n", p.fin, b), p.fin))  # hors de tout objet : sa ligne
            mots, _ = sortie.setdefault(borne, ({}, nombres[bisect.bisect_left(debuts, borne[0]):bisect.bisect_left(debuts, borne[1])]))
            mots[p.texte] = None if p.texte in mots else p
    return sortie


NOMBRE_VU = re.compile(r"(?<![\w.,])(?:\d{1,3}(?:[ \u00a0\u202f]\d{3})+|\d{1,12})(?:[.,]\d+)?(?!\w)")


def seul_mot(mot, texte):
    """Ce mot, entier, dans un texte affiché."""
    return re.search(rf"(?<!\w){re.escape(mot)}(?!\w)", texte)


def nom_de_donnee(t, i):
    """Le nom que le programme donne à cette valeur : « prix » dans « prix: 8 »."""
    m = re.search(r"""(?:(?:^|[{,;\n])\s*(?:(["'])([^\W\d][\w$-]*)\1|([^\W\d][\w$-]*))\s*:|\b([^\W\d][\w$-]*)\s*=)\s*["'`]?$""", t[max(0, i - 60):i])
    return m[2] or m[3] or m[4] if m else ""  # pas « oui » dans « x ? 'oui' : 'non' »


def ecrire_nombre(contexte, valeur, avant):
    """Un nombre tapé par la personne, écrit comme le programme le range."""
    nu = re.sub(r"[\s\u00a0\u202f]", "", str(valeur)).replace(",", ".")
    if not re.fullmatch(r"\d{1,12}(?:\.\d{1,4})?", nu) or contexte == "centimes" and re.search(r"\.\d{3}", nu):
        raise Refus("Ici, il faut un nombre, par exemple 12 ou 8,50.")
    return str(round(float(nu) * 100)) if contexte == "centimes" else re.sub(r"^0+(?=\d)", "", nu)


def lire_style(t, a, b, imbrique=False):
    """Règles d'une feuille de style : [(sélecteur, [conditions], [(propriété, début, fin de la valeur)])], dans l'ordre."""
    regles, pile, depart, profondeur = [], [], a, 0
    motif = re.compile(r"""/\*.*?\*/|"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|[(){};]""" + (r"|(?<![:\w])//[^\n]*" if imbrique else ""), re.S)

    def declarer(d, f):
        s = re.sub(r"/\*.*?\*/", lambda m: " " * len(m[0]), t[d:f], flags=re.S)
        m = re.match(r"\s*([\w$@-]+)\s*:\s*", s)
        if m and (pile or m[1][0] in "$@") and s[m.end():].strip():
            x, y = coeur(s, m.end(), len(s))
            if y - x >= 10 and (i := re.search(r"\s*!\s*important$", s[x:y], re.I)):
                y = x + i.start()
            (pile[-1] if pile else regles_libres)[2].append((m[1], d + x, d + y))

    regles_libres = (":root", [], [])
    for m in motif.finditer(t, a, b):
        x = m[0]
        if len(x) > 1:
            continue
        if x == "(":
            profondeur += 1
        elif x == ")":
            profondeur = max(0, profondeur - 1)
        elif profondeur:
            continue
        elif x == "{":
            tete = norme(re.sub(r"/\*.*?\*/|(?<![:\w])//[^\n]*" if imbrique else r"/\*.*?\*/", "", t[depart:m.start()], flags=re.S))
            dessus, conditions = (pile[-1][0], pile[-1][1]) if pile else ("", [])
            if re.match(r"@theme\b", tete):
                selecteur = ":root"
            elif re.match(r"@(?:media|supports|container|layer|scope|starting-style)\b", tete):
                selecteur, conditions = dessus, conditions + [tete]
            elif tete[:1] == "@" or any(re.match(r"@(?:-\w+-)?keyframes|@font-face", c) for c in conditions):
                selecteur, conditions = "", conditions + [tete]
            elif dessus:
                selecteur = ", ".join(s.strip().replace("&", f":is({dessus})") if "&" in s else f":is({dessus}) {s.strip()}" for s in tete.split(","))
            else:
                selecteur = tete
            regle = (selecteur, conditions, [])
            regles.append(regle)
            pile.append(regle)
            depart = m.end()
        else:
            declarer(depart, m.start())
            if x == "}" and pile:
                pile.pop()
            depart = m.end()
    return ([regles_libres] if regles_libres[2] else []) + regles


COMPARE = re.compile(r"""(?:[=!]==?|\bcase|\b(?:includes|indexOf|has|get)\(|[\w)\]]\[)\s*(['"`])((?:(?!\1)[^\\\n]){1,120})\1|(['"`])((?:(?!\3)[^\\\n]){1,120})\3\s*[=!]==?""")
MARQUE = re.compile(r"""\sdata-(?!label\b|title\b|tooltip\b|text\b|content\b)[\w-]+\s*=\s*(["'])([^"'\n]{1,120})\1|<(?:option|input|button)\b[^<>]{0,400}?\svalue\s*=\s*(["'])([^"'\n]{1,120})\3([^<>]*)""", re.I)  # <button data-type="Vélos">, <option value="Vélos">
LISTE_LUE = re.compile(r"\[([^\[\]]{1,2000})\]\s*\.(?:includes|indexOf)\(")  # ['Prête', 'Livrée'].includes(statut)
RANGE_SOUS = re.compile(r"(?:\b(?:const|let|var)\s+([\w$]+)\s*(?::[^=\n]{1,200})?=\s*(?:Object\.freeze\(|new\s+(?:Set|Map)\b(?:<[^=\n]{0,120}?>)?\()?\s*|(?<=[(\[={,?:&|>])\s*)(?=[{\[])")  # COULEURS = { 'Prête': 'vert' }
CHERCHE_DANS = re.compile(r"([\w$]+)\s*(?:\?\.)?\[(?!\s*['\"`\d\]])|([\w$]+)\.(?:includes|indexOf|has|get)\(")  # COULEURS[statut], FINIES.includes(statut), FINIES.has(statut)
PROPRIETE_COMPAREE = re.compile(r"\.([\w$]+)\s*[=!]==?|[=!]==?\s*[\w$.]*\.([\w$]+)")  # p.categorie === filtre


def reperes_de(t):
    """Ce qu'un programme compare : (mots comparés, {table ou liste: ses mots}, celles où il cherche un mot (« [COULEURS » : la table COULEURS[statut] ; « .FINIES » : la liste FINIES.includes(statut) ; une liste lue par son rang n'en est pas une), propriétés comparées, [(propriété, sa valeur)], combien de fois chaque mot est écrit)."""
    mots = {norme(m[2] or m[4]) for m in COMPARE.finditer(t)} | {norme(m[2] or m[4]) for m in MARQUE.finditer(t) if m[2] or not re.search(r"""\btype\s*=\s*["']?(?:submit|button|reset)""", m[0], re.I)} | {norme(x[1]) for m in LISTE_LUE.finditer(t) for x in re.findall(r"""(['"`])([^'"`\n]+)\1""", m[1])}
    tables = {}
    for m in RANGE_SOUS.finditer(t):
        fond, mot, dedans, fin, dernier = 0, "", set(), 0, ""
        for r in REPERES.finditer(t, m.end(), m.end() + 6000):
            signe, nom = r[4], r[1] or r[2] or r[3] or ""
            if signe and signe in "{[(":
                fond += 1
            elif signe and signe in "}])":
                fond -= 1
                if not fond:
                    dedans |= {norme(mot)} if t[m.end()] == "[" else set()
                    fin = r.end()
                    break
            elif fond == 1 and signe == (":" if t[m.end()] == "{" else ",") or fond == 2 and signe == "," and dernier == "[" and t[m.end()] == "[":  # new Map([['Prête', 'vert']])
                dedans.add(norme(mot))
            dernier = signe or dernier
            mot = nom
        if fin and m[1]:
            tables.setdefault(("." if t[m.end()] == "[" else "[") + m[1], set()).update(dedans)
        elif fin and t[m.end()] == "{" and re.match(r"\s*\)?\s*(?:\?\.)?\[(?!\s*['\"`\d\]])", t[fin:fin + 20]):  # { 'Prête': 'vert' }[statut]
            mots |= dedans
    valeurs = [(nom, norme(x)) for nom, _, x in re.findall(r"""([\w$]+)["']?\s*:\s*(['"`])([^'"`\n]{1,120})\2""", t)]
    return mots - {""}, tables, {"[" + x[1] if x[1] else "." + x[2] for x in CHERCHE_DANS.finditer(t)}, {x[1] or x[2] for x in PROPRIETE_COMPAREE.finditer(t)}, valeurs, collections.Counter(norme(x) for _, x in re.findall(r"""(['"`])([^'"`\n]{1,120})\1""", t))


# --- L'atelier : le projet ouvert, ce qui s'y change, et le journal de ce qui a changé.
class Place:
    __slots__ = ("fichier", "debut", "fin", "contexte", "version", "nom")

    def __init__(self, fichier, debut, fin, contexte, version, nom=""):
        self.fichier, self.debut, self.fin, self.contexte, self.version, self.nom = fichier, debut, fin, contexte, version, nom


class Atelier:
    def __init__(self, projet, page=None, adresse=None):
        self.racine, self.adresse = Path(projet).resolve(), adresse
        self.verrou, self.places, self.textes, self.index, self.anciens, self.poids = threading.RLock(), {}, {}, {}, {}, 0
        self.journal, self.refaits, self.ecrits, self.reperes, self.suivant = [], [], {}, {}, 0
        self.dossier, self.anciennes, self.rendues, self.titres = self.racine / ".fondateur" / "retouches", None, {}, {}
        self.accueils, self.ouverture = (float("-inf"), []), {}
        self.page = page or self.premiere_page()

    # Fichiers
    def fichiers(self):
        """Sources du projet, chemins relatifs. Ni caché, ni installé, ni fabriqué, ni lien, ni test."""
        trouves = []
        for dossier, sous, noms in os.walk(self.racine):
            ici = Path(dossier)
            fabrique = (ici / "package.json").is_file()
            sous[:] = sorted(d for d in sous if d[0] != "." and d not in IGNORES and not (fabrique and d in FABRIQUES) and not (ici / d).is_symlink())
            for n in sorted(noms):
                rel = (ici / n).relative_to(self.racine).as_posix()
                if n[0] != "." and Path(n).suffix.lower() in SOURCES and not n.endswith((".min.js", ".min.css")) and not ESSAIS.search(rel) and not (ici / n).is_symlink():
                    trouves.append(rel)
            if len(trouves) > NOMBRE:
                break
        return trouves

    def chemin(self, rel, ecrire=False):
        """Chemin réel d'un fichier du projet. Refuse ce qui est caché, dehors, ou atteint par un lien."""
        parts = [p for p in str(rel).replace("\\", "/").split("/") if p not in ("", ".")]
        if not parts or any(p == ".." or p[0] == "." and p != ".well-known" or ":" in p or "\0" in p for p in parts) or "node_modules" in parts and ecrire:
            raise Refus("Ce fichier n'est pas dans le projet.")
        p = self.racine
        for x in parts:
            p = p / x
            if p.is_symlink():
                raise Refus("Ce fichier passe par un lien : il n'est pas touché.")
        return p

    def lire(self, rel):
        """(texte, version) d'un fichier source, ou None s'il n'est pas du texte lisible."""
        p = self.chemin(rel)
        try:
            s = p.stat()
            garde = self.textes.get(rel)
            if garde and garde[0] == (s.st_mtime_ns, s.st_size):
                return garde[1], garde[2]
            if s.st_size > (TAILLE_PAGE if Path(rel).suffix.lower() in PAGES else TAILLE_TEXTE):
                return None
            octets = p.read_bytes()
            texte = octets.decode("utf-8")
        except (OSError, UnicodeDecodeError):
            return None
        version = hashlib.sha256(octets).hexdigest()[:16]
        if garde and garde[2] != version:
            self.retenir(garde[2], garde[1])
        self.textes[rel] = ((s.st_mtime_ns, s.st_size), texte, version)
        return texte, version

    def illisible(self, rel):
        """Pourquoi ce fichier ne se lit pas : dit à la personne, au lieu de « n'est plus là »."""
        p = self.racine / rel
        if not p.is_file():
            return Refus("{f} n'est plus là.", f=rel)
        if p.stat().st_size > (TAILLE_PAGE if p.suffix.lower() in PAGES else TAILLE_TEXTE):
            return Refus("{f} est trop lourd pour cette fenêtre : elle lit les pages jusqu'à 12 Mo.", f=rel)
        return Refus("{f} n'est pas écrit en UTF-8 : à demander à Claude, en bas du panneau.", f=rel)

    def retenir(self, version, texte):
        """Les dernières versions lues ou écrites : un endroit repéré dans l'une se retrouve dans la suivante."""
        if version not in self.anciens:  # un endroit repéré dans une version remplacée se retrouve dans la suivante, même longtemps après
            self.anciens[version] = texte
            self.poids += len(texte)
            while self.poids > 20_000_000 and len(self.anciens) > 1:
                self.poids -= len(self.anciens.pop(next(iter(self.anciens))))

    def ecrire(self, *fichiers):
        """[(fichier, octets attendus aujourd'hui ou None, octets à écrire)] : tout passe, ou rien ne change. Jamais de fichier à moitié écrit."""
        prets, faits, rel = [], [], ""
        try:
            for rel, avant, neuf in fichiers:
                p = self.chemin(rel, ecrire=True)
                if p.exists() and not p.stat().st_mode & 0o200:
                    raise PermissionError
                p.parent.mkdir(parents=True, exist_ok=True)
                provisoire = p.with_name(f".{p.name}.{secrets.token_hex(4)}")
                prets.append((rel, p, avant, provisoire))
                with os.fdopen(os.open(provisoire, os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0), 0o644), "wb") as sortie:
                    sortie.write(neuf)
                if p.exists():
                    os.chmod(provisoire, p.stat().st_mode & 0o777)
            for rel, p, avant, _ in prets:  # relu juste avant d'être remplacé : ce que Claude vient d'y écrire n'est pas perdu
                if avant is not None and p.read_bytes() != avant:
                    if rel in self.textes:
                        self.textes[rel] = (None, *self.textes[rel][1:])  # même taille, même date : relu quand même
                    self.lire(rel)
                    raise Refus(CHANGEE, relire=True)
            for rel, p, avant, provisoire in prets:
                for essai in range(6):
                    try:
                        os.replace(provisoire, p)
                        break
                    except PermissionError:  # Windows : un autre programme lit le fichier
                        if essai == 5:
                            raise
                        time.sleep(0.15)
                faits.append((p, avant))
        except BaseException as e:
            for p, avant in faits:
                p.unlink() if avant is None else p.write_bytes(avant)
            if isinstance(e, OSError):
                raise Refus("{f} ne s'enregistre pas : fichier protégé, ou disque plein. Rien n'a changé.", f=rel) from None
            raise
        finally:
            for *_, provisoire in prets:
                provisoire.unlink(missing_ok=True)

    def premiere_page(self):
        pages = [f for f in self.fichiers() if Path(f).suffix.lower() in PAGES]
        return min(pages, key=lambda f: (f.count("/"), Path(f).stem.lower() != "index", bool(re.search(r"(?:^|/)(?:admin|gestion|back-?office|dashboard)/", f)), f)) if pages else None

    def pages(self):
        """Pages à montrer, avec leur titre."""
        sortie = []
        for f in self.fichiers():
            if Path(f).suffix.lower() in PAGES and (r := self.lire(f)):
                m = re.search(r"<title[^>]*>(.*?)</title>", r[0], re.S | re.I)
                sortie.append({"fichier": f, "titre": m and norme(html.unescape(sans_gabarit(m[1]))).strip("| ") or f})
        return sorted(sortie, key=lambda p: (p["fichier"].count("/"), Path(p["fichier"]).stem != "index", p["fichier"]))[:400]

    def departs(self, page=None):
        """D'où partent les adresses en « / » : la racine, les dossiers au-dessus de la page, public/, puis celui de chaque page d'accueil. Un site rangé dans docs/ garde ainsi la même racine d'une page à l'autre."""
        ici, vus = Path(page or self.page or "").parent, set()

        def tous():
            yield from (Path(), *reversed([ici, *ici.parents]), Path("public"))
            if time.monotonic() - self.accueils[0] > 2:
                self.accueils = (time.monotonic(), sorted({Path(f).parent for f in self.fichiers() if Path(f).name.lower() == "index.html"}, key=lambda d: (len(d.parts), d)))
            yield from self.accueils[1]
        for d in tous():
            if d not in vus:
                vus.add(d)
                yield d

    def servi(self, url):
        """Fichier du projet servi pour cette adresse."""
        chemin = urllib.parse.unquote(url.split("?")[0].split("#")[0]).lstrip("/")
        for base in self.departs():
            rel = "/".join(x for x in (base.as_posix(), chemin) if x and x != ".")
            try:
                p = self.chemin(rel) if rel else self.racine
            except Refus:
                continue
            if p.is_dir():
                p, rel = p / "index.html", f"{rel.rstrip('/')}/index.html".lstrip("/")
            if p.is_file() and not p.is_symlink():
                return rel
            if not p.suffix and p.with_suffix(".html").is_file():
                return rel + ".html"
        return None

    # Repères
    def poser(self, fichier, debut, fin, contexte, nom=""):
        """Donne une clé à un endroit du code ; elle suit ses déplacements."""
        self.suivant += 1
        cle = f"p{self.suivant}"
        self.places[cle] = Place(fichier, debut, fin, contexte, self.lire(fichier)[1], nom)
        return cle

    def place(self, cle):
        p = self.places.get(cle)
        r = self.lire(p.fichier) if p else None
        if r and r[1] != p.version and p.version in self.anciens and (ou := self.retrouver(p.fichier, self.anciens[p.version], p.debut, p.fin)):
            p.debut, p.fin, p.version = *ou, r[1]
        if not p or not r or r[1] != p.version:
            raise Refus(CHANGEE, relire=True)
        return p, r[0]

    def elements(self, rel):
        texte, version = self.lire(rel)
        garde = self.index.get(("elements", rel))
        if not garde or garde[0] != version:
            garde = self.index["elements", rel] = (version, lire_balises(texte, Path(rel).suffix.lower()))
        return garde[1]

    def passages(self, rel):
        r = self.lire(rel)
        if not r:
            return []
        garde = self.index.get(("passages", rel))
        if not garde or garde[0] != r[1]:
            garde = self.index["passages", rel] = (r[1], passages(rel, r[0]))
        return garde[1]

    def fiches(self, rel):
        r = self.lire(rel)
        if not r:
            return {}
        garde = self.index.get(("fiches", rel))
        if not garde or garde[0] != r[1]:
            garde = self.index["fiches", rel] = (r[1], fiches(rel, r[0], self.passages(rel)))
        return garde[1]

    def relever_donnees(self):
        """Garde les programmes et les données tels qu'ils étaient à l'ouverture, pour « périmées »."""
        for f in [f for f in self.fichiers() if Path(f).suffix.lower() in SCRIPTS | BALISES | {".json"}][:300]:
            with self.verrou:
                if r := self.lire(f):
                    self.ouverture.setdefault(f, r[0])

    def perimees(self):
        """Les fiches que le code n'a plus telles quelles : [[textes], [nombres]]. Une application qui les avait rangées dans le navigateur les montre encore."""
        sortie, avant = [], self.dossier / "avant"
        copies = {p.relative_to(avant).as_posix(): p for p in sorted(avant.rglob("*"))[:300] if p.is_file() and not p.is_symlink()} if avant.is_dir() else {}
        for f in dict.fromkeys([*self.ouverture, *copies]):
            if Path(f).suffix.lower() not in SCRIPTS | BALISES | {".json"} or not (self.racine / f).is_file() or not (r := self.lire(f)):
                continue
            try:
                vieux = {t for t in (self.ouverture.get(f), copies[f].read_text(encoding="utf-8") if f in copies else None) if t and t != r[0]}
            except (OSError, UnicodeDecodeError):
                continue
            garde = self.index.get(("perimees", f))
            if vieux and (not garde or garde[0] != (r[1], vieux)):
                en_cle = lambda l: {(tuple(sorted(mots)), tuple(sorted(n for _, _, n in nombres))) for mots, nombres in l.values()}
                ici = en_cle(self.fiches(f))
                garde = self.index["perimees", f] = ((r[1], vieux), sorted(set().union(*(en_cle(fiches(f, t, passages(f, t))) for t in vieux)) - ici))
            sortie += garde[1] if vieux else []
        return [[list(mots), list(nombres)] for mots, nombres in sortie[:200]]

    def structure(self, rel):
        """Empreinte des balises, dans l'ordre : tant qu'elle ne change pas, les numéros portés par la page montrée restent justes."""
        return hashlib.sha256(" ".join(e.balise for e in self.elements(rel)).encode()).hexdigest()[:12]

    def meme_structure(self, page, d):
        if page and d.get("structure") and d["structure"] != self.structure(page):
            raise Refus(CHANGEE, relire="page")

    def ligne(self, fichier, position):
        t, version = self.lire(fichier)
        if self.index.get(("lignes", fichier), ("",))[0] != version:
            self.index["lignes", fichier] = (version, [m.start() for m in re.finditer("\n", t)])
        return bisect.bisect_left(self.index["lignes", fichier][1], position) + 1

    def ou(self, fichier, position):
        return [fichier, self.ligne(fichier, position)]

    def numeroter(self, rel):
        """La page telle qu'elle est servie : chaque balise porte son numéro, et la couche de retouche est chargée en premier. Le fichier n'est pas touché."""
        return self.ajouter_couche(self.numeros(rel), f'<script src="/__fdr__/couche.js" data-structure="{self.structure(rel)}"></script>')

    def rendue(self, url, texte):
        """Page rendue par le serveur du projet. Si c'est un de ses fichiers, mot pour mot, elle est numérotée comme lui."""
        f = next((f for f in self.fichiers() if Path(f).suffix.lower() in PAGES and (self.lire(f) or ("",))[0] == texte), None)
        self.rendues[url] = f
        if not f and (m := re.search(r"<title[^>]*>(.*?)</title>", texte, re.S | re.I)):
            self.titres[url] = m[1]
        return self.numeroter(f) if f else self.ajouter_couche(texte)

    def numeros(self, rel, autres=()):
        """Le texte de la page avec un numéro par balise, et d'autres remplacements [(début, fin, texte)] s'il y en a."""
        texte, bouts, i = self.lire(rel)[0], [], 0
        numeros = [(j := e.debut + 1 + len(e.balise), j, f' data-fdr="{e.n}"') for e in self.elements(rel) if e.balise not in ("html", "head", "meta", "title", "script", "style", "link", "base")]
        for d, f, neuf in sorted([*numeros, *autres], key=lambda x: (x[0], x[1])):
            if d >= i:
                bouts += [texte[i:d], neuf]
                i = f
        return "".join(bouts) + texte[i:]

    @staticmethod
    def ajouter_couche(page, couche='<script src="/__fdr__/couche.js"></script>'):
        page = re.sub(r"<meta[^>]+http-equiv\s*=\s*[\"']?content-security-policy[^>]*>", "", page, flags=re.I)  # la copie servie seulement : le fichier garde sa protection
        m = re.search(r"<head[^>]*>", page, re.I) or re.search(r"<html[^>]*>", page, re.I) or re.search(r"<!doctype[^>]*>", page, re.I)
        i = m.end() if m else 0
        return page[:i] + couche + page[i:]

    # Que peut-on changer ici ?
    def chercher(self, texte, genre, indices, page):
        """Passages du code qui donnent ce texte à l'écran, le plus probable d'abord : [(passage, points)]."""
        voulu, trouves = norme(texte), []
        if not voulu:
            return []
        proches = {page, *self.liens(page)} if page else set()
        classes = set(indices.get("classes") or [])
        for f in self.fichiers():
            if Path(f).suffix.lower() in STYLES or page and Path(f).suffix.lower() in PAGES and f != page:
                continue
            for p in self.passages(f):
                recu = genre == "texte" and p.genre[:9] == "attribut:" and re.match(r"<[A-Z]", p.avant)  # donné à un composant, qui l'affiche
                if p.texte != voulu or not (p.genre == genre or p.contexte in ("js'", 'js"', "js`", "json") or recu):
                    continue
                balise = re.match(r"<([\w-]+)", p.avant)
                points = 4 * (f in proches) + 3 * bool(balise and balise[1].lower() == indices.get("balise")) - 2 * bool(balise and balise[1].lower() != indices.get("balise"))
                points += 2 * len(classes & set(re.findall(r"[\w-]+", " ".join(re.findall(r"class(?:Name)?\s*=\s*[\"']([^\"']*)", p.avant)))))
                points += 5 * bool(indices.get("id") and re.search(rf"\bid\s*=\s*[\"']?{re.escape(indices['id'])}\b", p.avant)) + bool(p.avant) - 6 * (Path(f).suffix in (".md", ".mdx"))
                trouves.append((p, points))
        return sorted(trouves, key=lambda x: (-x[1], x[0].fichier, x[0].debut))

    def liens(self, page):
        """Scripts et feuilles de style locaux qu'une page charge, avec leurs imports."""
        vus, reste = [], [page]
        while reste and len(vus) < 200:
            f = reste.pop()
            try:
                r = self.lire(f) if f and Path(f).suffix.lower() in SOURCES else None
            except Refus:  # atteint par un lien : ni lu ni touché
                continue
            if not r or f in vus:
                continue
            vus.append(f)
            liens = re.findall(r"""(?:src|href)\s*=\s*["']([^"'#?]+)""", r[0]) if Path(f).suffix.lower() in BALISES else []
            liens += re.findall(r"""(?:from|import)\s*\(?\s*["']([^"']+)["']|@import\s+(?:url\()?["']?([^"')\s;]+)""", r[0]) and [a or b for a, b in re.findall(r"""(?:from|import)\s*\(?\s*["']([^"']+)["']|@import\s+(?:url\()?["']?([^"')\s;]+)""", r[0])]
            for l in liens:
                if re.match(r"[a-z][\w+.-]*:|//|data:", l) or Path(l).suffix.lower() in PAGES:
                    continue
                for base in self.departs(page) if l[0] == "/" else (Path(f).parent,):
                    rel = os.path.normpath((base / l.lstrip("/")).as_posix()).replace(os.sep, "/")
                    x = next((x for x in (rel, *(rel + s for s in (".js", ".ts", ".jsx", ".tsx", ".css"))) if not x.startswith("..") and Path(x).suffix.lower() in SOURCES and (self.racine / x).is_file()), None)
                    if x:
                        reste.append(x)
                        break
            if ".json" in r[0] and Path(f).suffix.lower() in SCRIPTS | BALISES:
                reste += self.donnees_lues(page, f, r[0])
        return vus

    def donnees_lues(self, page, f, t):
        """Les fichiers de données qu'un programme va chercher : fetch('lang/fr.json'), mais aussi `lang/${langue}.json`, dont chaque langue est un fichier."""
        sortie = []
        for m in JSON_LU.finditer(t):
            l = re.sub(r"\$\{[^}]*\}|\{\{[^}]*\}\}", "*", m[2] or f"{m[3]}*{m[4]}")
            if re.match(r"[a-z][\w+.-]*:|//", l) or l.strip("*") == ".json":
                continue
            for base in self.departs(page) if l[0] == "/" else (Path(page or "").parent, Path(f).parent):
                motif = os.path.normpath((base / l.lstrip("/")).as_posix()).replace(os.sep, "/")
                trouves = [x for x in self.fichiers() if fnmatch.fnmatchcase(x, glob_sur(motif).replace("[*]", "*"))] if "*" in l else [motif] * (not motif.startswith("..") and (self.racine / motif).is_file())
                if trouves:
                    sortie += trouves[:60]
                    break
        return sortie

    def champ(self, p, genre, valeur=None):
        """Un champ de la fenêtre pour ce passage du code."""
        t = self.lire(p.fichier)[0]
        return {"cle": self.poser(p.fichier, p.debut, p.fin, p.contexte, genre), "genre": genre, "valeur": valeur if valeur is not None else norme_douce(lu(p.contexte, t[p.debut:p.fin])),
                "ou": self.ou(p.fichier, p.debut), "lignes": p.contexte in ("html", "html{", "html champ") or p.contexte.endswith("html")}

    def champ_texte(self, page, x, indices, genre="texte"):
        """Champ d'un texte affiché : par son numéro dans la page, sinon par son contenu dans le code, sinon par la phrase dont l'application remplit les trous."""
        texte = x.get("texte") or ""
        if page and x.get("n") is not None:
            elements = self.elements(page)
            if 0 <= x["n"] < len(elements):
                e, t = elements[x["n"]], self.lire(page)[0]
                if genre == "texte":
                    d, f = e.textes[x["i"]] if 0 <= x.get("i", 0) < len(e.textes) else (0, 0)
                    contexte = CHAMPS.get(e.balise, "html")
                else:
                    d, f, g = e.attributs.get(genre[9:], (0, 0, None))
                    contexte = "attribut" + (g or "")
                    if g is None:
                        f = d
                if d < f and norme(html.unescape(t[d:f])) == norme(texte):
                    d, f = coeur(t, d, f)
                    p = Passage(page, d, f, contexte, genre, norme(texte), t[e.debut:e.ouvre])
                    champ = self.champ(p, genre, re.sub(r"[ \t]*\r?\n[ \t]*", "\n", lu(contexte, t[d:f])) if x.get("pre") else None)
                    champ["jumeaux"] = [self.jumeau(q.fichier, q.debut, q.fin, q.contexte, q.genre) for q in self.jumeaux(p, e)]
                    champ["repete"] = self.zone(page, d) in COMMUNES or any(j["code"] for j in champ["jumeaux"])
                    return self.partout(champ)
        trouves = self.chercher(texte, genre, x if x.get("balise") else indices, page)
        if len(trouves) > 1 and (langue := str(indices.get("langue") or "")[:2].lower()) and self.langue_suivie():  # le même mot dans deux dictionnaires : celui de la langue affichée
            trouves = [y for y in trouves if self.langue(y[0]) in ("", langue)] or trouves
        if trouves and trouves[0][0].contexte[:2] == "js" and norme(texte) in self.compares():
            return {"cle": None, "genre": genre, "valeur": texte}
        if trouves:
            champ = self.partout(self.champ(trouves[0][0], genre))
            egaux = [p for p, points in trouves if points >= trouves[0][1] - 1]
            if len(egaux) > 1 and "endroits" not in champ:  # un numéro n'a pas à être choisi : il change partout
                champ["choix"] = [{"cle": self.poser(p.fichier, p.debut, p.fin, p.contexte, genre), "ou": self.ou(p.fichier, p.debut),
                                   "extrait": self.legende(p)} for p in egaux[:12]]
            return champ
        autour = str(x.get("autour") or "")
        return self.champ_a_trous(texte, genre, page, autour) or self.champ_des_donnees(texte, genre, page, autour) or {"cle": None, "genre": genre, "valeur": texte}

    def langue(self, p):
        return langue_de(p.fichier, cles_autour(self.lire(p.fichier)[0], p.debut)) if p.contexte.startswith("js") else ""

    def langue_suivie(self):
        """Le programme tient-il <html lang> à jour ? Sinon, rien ne dit la langue affichée : la personne choisit l'endroit elle-même."""
        return any((r := self.lire(f)) and re.search(r"\.lang\s*=(?!=)|\blang\s*=\s*\{|setAttribute\(\s*[\"'`]lang|\bhtmlAttrs\b", r[0]) for f in self.fichiers() if Path(f).suffix.lower() not in STYLES)

    def compares(self):
        """Les mots dont l'application se sert comme repères, pas seulement pour l'affichage : « statut === 'En attente' », « COULEURS[statut] », ou une catégorie écrite plusieurs fois et comparée par « p.categorie === filtre ». Les changer à un seul endroit la casserait."""
        lus = [(f, r) for f in self.fichiers() if Path(f).suffix.lower() in SCRIPTS | BALISES | {".json"} and (r := self.lire(f))]
        versions = [(f, r[1]) for f, r in lus]
        if self.reperes.get("", ("",))[0] != versions:
            for f, r in lus:
                if self.reperes.get(f, ("",))[0] != r[1]:
                    self.reperes[f] = (r[1], *reperes_de(r[0]))
            vus = [self.reperes[f][1:] for f, _ in lus]
            cherches, comparees, nombre = {x for v in vus for x in v[2]}, {x for v in vus for x in v[3]}, sum((v[5] for v in vus), collections.Counter())
            self.reperes[""] = (versions, {x for v in vus for x in v[0]} | {x for v in vus for nom, l in v[1].items() if nom in cherches for x in l} | {x for v in vus for nom, x in v[4] if nom in comparees and nombre[x] > 1})
        return self.reperes[""][1]

    def legende(self, p):
        """Les mots écrits dans la même fiche du code : « Café noisette · Une pointe de lait · 2,50 € ». Dans une page, ceux qui se lisent juste avant."""
        t = self.lire(p.fichier)[0]
        if p.contexte[:2] == "js" and p.contexte[2:3] in tuple("'\"`"):
            a, b = p.debut, p.fin
            for _ in range(3):  # la fiche, sinon ce qui la contient : « {…} », « ['Café', '2,50 €'] » ou « plat('Café', '2,50 €') »
                fond, a = 0, a - 1
                while a > max(0, p.debut - 400) and (fond or t[a] not in "{[("):
                    fond += (t[a] in "}])") - (t[a] in "{[(")
                    a -= 1
                fond = 0
                while b < min(len(t), p.fin + 400) and (fond or t[b] not in "}])"):
                    fond += (t[b] in "{[(") - (t[b] in "}])")
                    b += 1
                mots = [m[1] for m in re.findall(r"""(['"`])([^'"`\n]{2,60})\1""", t[a:b])]
                if len(set(mots)) > 1:
                    return " · ".join(mots)[:160]
                b += 1
        avant = re.sub(r"\{(?:[^{}]|\{[^{}]*\})*\}", " ", t[max(0, p.debut - 400):p.debut])
        avant = norme(html.unescape(re.sub(r"<[^<>]*>|^[^<>]*>", " ", avant[avant.find("<"):] if "<" in avant else avant)))
        return ("… " + avant[-50:].partition(" ")[2] if len(avant) > 50 else avant) + (" " if avant else "") + f"« {norme(html.unescape(t[p.debut:p.fin]))[:60]} »"

    def champ_a_trous(self, texte, genre, page, autour=""):
        """« Il reste 3 pots » : la phrase est écrite dans le code avec un trou. Ce qui remplit le trou se change aussi, s'il vient des données."""
        voulu, trouves = norme(texte), []
        if len(voulu) > 400:
            return None
        for f in self.fichiers():
            if page and Path(f).suffix.lower() in PAGES and f != page:
                continue
            for p in self.passages(f):
                if p.parts:
                    if (m := trous([x and x[2] for x in p.parts], voulu)) is not None:
                        trouves.append((sum(len(x[2].strip()) for x in p.parts if x), p, m))
        trouves.sort(key=lambda x: -x[0])
        if not trouves or len(trouves) > 1 and trouves[0][0] == trouves[1][0]:
            return None
        _, p, m = trouves[0]
        parts, k, t = [], 0, self.lire(p.fichier)[0]
        for x in p.parts:
            if x is None:
                d = self.champ_des_donnees(m[k], genre, page, f"{voulu} {autour}")
                parts += d["parts"] if d else [{"calcule": m[k]}]
                k += 1
            elif not re.search(r"[^\W_]", x[2]):
                parts.append({"calcule": x[2]})  # deux points, un tiret : rien à changer
            else:
                d, f = coeur(t, x[0], x[1])
                parts.append(self.partout({"cle": self.poser(p.fichier, d, f, p.contexte, genre), "valeur": norme_douce(lu(p.contexte, t[d:f])), "avant": x[2][:len(x[2]) - len(x[2].lstrip())], "apres": x[2][len(x[2].rstrip()):]}))
        return {"cle": None, "genre": genre, "valeur": texte, "parts": parts, "ou": self.ou(p.fichier, p.debut)}

    def champ_des_donnees(self, texte, genre, page, autour):
        """« Acacia : 8 € » n'est écrit nulle part, mais « Acacia » et 8 le sont, côte à côte, dans les données du programme : ce qui n'y est qu'une fois se change là.
        « autour » : ce qu'affiche le bloc du texte touché ; il dit de quelle fiche vient un « 8 € » tout seul."""
        voulu = norme(texte)
        if genre != "texte" or not 0 < len(voulu) <= 200:
            return None
        reperes = self.compares()
        for voisin in (voulu, norme(autour)[:600]):  # d'abord ce que dit le texte lui-même, puis ce qui l'entoure
            essais = []
            for f in self.fichiers():
                if Path(f).suffix.lower() in STYLES or page and Path(f).suffix.lower() in PAGES and f != page:
                    continue
                for (a, b), (mots, nombres) in self.fiches(f).items():
                    if ici := {m: p if m not in reperes else None for m, p in mots.items() if m in voisin and seul_mot(m, voisin)}:
                        essais.append((f, a, sum(map(len, ici)), self.dans_la_fiche(f, ici, nombres, voulu)))
            if essais:
                break
        else:
            return None
        fort = max(x[2] for x in essais)
        essais = sorted(((sum(g - d for d, g, _ in x[3]), x) for x in essais if x[2] == fort), key=lambda x: -x[0])
        if not essais[0][0] or len(essais) > 1 and essais[0][0] == essais[1][0] and [x[:2] for x in reperer(voulu)] != [(0, len(voulu))]:
            return None  # rien de sûr : deux fiches donneraient ce texte (un numéro, lui, change partout à la fois)
        f, a, _, bouts = essais[0][1]
        parts, i, t = [], 0, self.lire(f)[0]
        for d, g, (x, y, contexte) in bouts:
            parts += [{"calcule": voulu[i:d]}] * bool(voulu[i:d].strip()) + [self.partout({"cle": self.poser(f, x, y, contexte, genre), "valeur": voulu[d:g], "nom": nom_de_donnee(t, x), "nombre": contexte in ("nombre", "centimes"), "ou": self.ou(f, x)})]
            i = g
        return {"cle": None, "genre": genre, "valeur": texte, "parts": parts + [{"calcule": voulu[i:]}] * bool(voulu[i:].strip()), "ou": self.ou(f, a)}

    @staticmethod
    def dans_la_fiche(f, mots, nombres, voulu):
        """Les morceaux de ce texte écrits une seule fois dans la fiche : [(début, fin dans le texte, (début, fin dans le code, contexte))]."""
        bouts, reste = [], voulu
        for mot, p in sorted(mots.items(), key=lambda x: -len(x[0])):
            if m := seul_mot(mot, reste):
                bouts += [(m.start(), m.end(), (p.debut, p.fin, p.contexte))] if p else []
                reste = reste[:m.start()] + " " * len(mot) + reste[m.end():]
        for m in NOMBRE_VU.finditer(reste):
            v = float(re.sub(r"[ \u00a0\u202f]", "", m[0]).replace(",", "."))
            la = [(d, g, "nombre") for d, g, x in nombres if x == v] + [(d, g, "centimes") for d, g, x in nombres if v and abs(x - v * 100) < 1e-6]  # un prix se range souvent en centimes
            if len(la) == 1:
                bouts.append((m.start(), m.end(), la[0]))
        return sorted(bouts)

    def modele(self, p):
        """Un texte à parties calculées, tel que la page à emporter le reconnaît sans le programme : ses parties fixes, et None entre elles."""
        t, parts = self.lire(p.fichier)[0], []
        for x in p.parts:
            fixe = x and re.sub(r"\s+", " ", x[2])
            d, f = coeur(t, x[0], x[1]) if x else (0, 0)
            parts.append(x and {"fixe": fixe, **({"cle": self.poser(p.fichier, d, f, p.contexte, p.genre), "valeur": norme_douce(lu(p.contexte, t[d:f]))} if re.search(r"[^\W_]", fixe) else {})})
        return {"parts": parts, "ou": self.ou(p.fichier, p.debut)}

    def coordonnees(self, f):
        """Tous les numéros et tous les e-mails écrits dans ce fichier, où que ce soit : une phrase, un lien, un réglage du programme."""
        t, version = self.lire(f)
        if self.index.get(("coordonnees", f), ("",))[0] != version:
            self.index["coordonnees", f] = (version, reperer(t))
        return self.index["coordonnees", f][1]

    def partout(self, champ, poser=None):
        """Le même numéro ou le même e-mail, écrits ailleurs : ils changent ensemble, case déjà cochée. Un site qui en donne deux fait perdre des appels."""
        p = self.places.get(champ.get("cle"))
        if not p or p.contexte in ("nombre", "centimes") or p.contexte.startswith("css"):
            return champ
        vu, hors = lu(p.contexte, self.lire(p.fichier)[0][p.debut:p.fin]), [p, *(self.places[x["cle"]] for x in champ.get("jumeaux") or [])]
        if lien := AUTOUR.search(self.lire(p.fichier)[0], max(0, p.debut - 1500), p.debut):
            hors.append(Place(p.fichier, lien.start(3), lien.end(3), "", ""))
        trouves, liens = [], 0
        for i, (d, g, genre) in enumerate(siens := reperer(vu)):
            ici = []
            for f in self.fichiers():
                if Path(f).suffix.lower() in STYLES or re.fullmatch(r"[^/]+\.mdx?", f):  # à la racine : des notes de travail, pas une page
                    continue
                t = self.lire(f)[0] if self.lire(f) else ""
                for a, b, k in self.coordonnees(f) if t else ():
                    if k == genre and (pays := meme(vu[d:g], t[a:b], genre)) is not None:
                        ici.append((f, a, b, f"{genre} {i} {len(siens)} {pays}", t[a - 4:a].lower() == "tel:" or t[a - 7:a].lower() == "mailto:"))
            if genre == "mail" or re.match(r"\+|00", vu[d:g]) or FRANCAIS.fullmatch(vu[d:g]) or any(x[4] for x in ici):  # sinon : une date, un horaire, une référence
                trouves += [x for x in ici if not any(q.fichier == x[0] and q.debut <= x[1] < q.fin for q in hors)]
        if trouves:
            poser = poser or self.poser
            champ["jumeaux"] = [*(champ.get("jumeaux") or []), *({"cle": poser(f, a, b, "coordonnee", nom), "fichier": f, "ligne": self.ligne(f, a), "code": False} for f, a, b, nom, _ in trouves)]
            for f, a, _, _, lien in trouves:  # un numéro et son lien : un seul endroit pour la personne
                t = self.lire(f)[0]
                fin = t.find("</a", a, a + 1500)
                liens += lien and any(x[0] == f and a < x[1] < fin for x in [*trouves, *((q.fichier, q.debut) for q in hors)])
            champ["endroits"], champ["repete"] = len(champ["jumeaux"]) - liens, True
        return champ

    def zone(self, f, i):
        """Partie de la page où se trouve cet endroit : en-tête, menu, bas de page…"""
        return next((e.balise for e in reversed(self.elements(f)) if e.balise in ("header", "nav", "footer", "aside", "main") and e.debut < i < (e.fin or 0)), "")

    def jumeau(self, fichier, debut, fin, contexte, genre):
        return {"cle": self.poser(fichier, debut, fin, contexte, genre), "fichier": fichier, "ligne": self.ligne(fichier, debut), "code": contexte.startswith("js")}

    def ailleurs(self, page, e, nom, valeur):
        """La même adresse, dans la même balise et la même partie, sur les autres pages : un logo ou un lien de menu est recopié sur chacune."""
        def dit(f, x):
            return norme(html.unescape(re.sub(r"<[^>]*>", " ", self.lire(f)[0][x.debut:x.fin or x.ouvre])))
        zone, vers, sortie = self.zone(page, e.debut), visee(page, valeur), []
        for f in self.fichiers():
            for x in self.elements(f) if (f != page or zone in COMMUNES) and Path(f).suffix.lower() in PAGES else ():
                a, b, g = x.attributs.get(nom, (0, 0, None))
                if (f, x.debut) != (page, e.debut) and x.balise == e.balise and g is not None and visee(f, html.unescape(self.lire(f)[0][a:b])) == vers and self.zone(f, x.debut) == zone and (vers not in PROVISOIRES or dit(f, x) == dit(page, e)):
                    sortie.append(self.jumeau(f, a, b, "attribut" + g, "attribut:" + nom))
        return sortie

    def communs(self):
        """Ce qui est recopié d'une page à l'autre, relevé une fois pour toutes les pages : {marque: [(fichier, début, fin, contexte, genre)]}. Même règle que « jumeaux » et « ailleurs »."""
        groupes = {}
        for f in (f for f in self.fichiers() if Path(f).suffix.lower() in PAGES):
            t, zones = self.lire(f)[0], [(e.debut, e.fin, e.balise) for e in self.elements(f) if e.balise in ("header", "nav", "footer", "aside", "main") and e.fin]
            zone = lambda i: next((b for d, g, b in reversed(zones) if d < i < g), "")
            for e in self.elements(f):
                if e.balise in ("script", "style", "title", "head", "meta", "link"):
                    continue
                for d, g in e.textes:
                    d, g = coeur(t, d, g)
                    groupes.setdefault(("texte", zone(d), e.balise, norme(html.unescape(t[d:g]))), []).append((f, d, g, "html", "texte"))
                for nom, (d, g, k) in e.attributs.items():
                    if k is not None and (nom in LUS or nom in ("href", "src") and e.balise in ("a", "img")) and (v := html.unescape(t[d:g])).strip():
                        vers = visee(f, v) if nom in ("href", "src") else norme(v)
                        if vers in PROVISOIRES:
                            vers += norme(html.unescape(re.sub(r"<[^>]*>", " ", t[e.debut:e.fin or e.ouvre])))
                        groupes.setdefault((nom, zone(e.debut), e.balise, vers), []).append((f, d, g, "attribut" + k, "attribut:" + nom))
        return groupes

    def jumeaux(self, p, e):
        """Le même texte, dans la même balise et la même partie, sur les autres pages : un menu ou un bas de page est recopié sur chacune. Et dans les programmes de cette page, qui le réécrivent."""
        zone = self.zone(p.fichier, p.debut)
        return [q for f in self.fichiers() if (f != p.fichier or zone in COMMUNES) and Path(f).suffix.lower() in PAGES for q in self.passages(f)
                if (f, q.debut) != (p.fichier, p.debut) and q.genre == p.genre and q.texte == p.texte and re.match(rf"<{re.escape(e.balise)}\b", q.avant, re.I) and self.zone(f, q.debut) == zone] + self.reecrit(p, e)

    def reecrit(self, p, e):
        """Où les programmes de cette page réécrivent ce texte : réglages, dictionnaire de sa langue, script écrit dans la page. Changé dans la page seulement, l'ancien reviendrait. Quand la balise nomme la clé (data-i18n="hero.titre"), seul cet endroit compte."""
        if p.texte in self.compares():
            return []
        t, trouves = self.lire(p.fichier)[0], []
        langue = next((t[slice(*x.attributs["lang"][:2])][:2].lower() for x in self.elements(p.fichier)[:6] if x.balise == "html" and "lang" in x.attributs), "")
        chemin = lambda x: "." + re.sub(r"[^\w$]+", ".", x)
        noms, chemins = set(re.findall(r"[\w$]+", t[e.debut:e.ouvre])), {chemin(x) for y in re.findall(r"""=\s*["']([^"']+)""", t[e.debut:e.ouvre]) for x in y.split()}
        for f in self.liens(p.fichier):
            for q in self.passages(f) if Path(f).suffix.lower() in SCRIPTS | PAGES | {".json"} else ():
                if q.contexte.startswith("js") and q.genre == "texte" and q.texte == p.texte and not q.parts:
                    cles = cles_autour(self.lire(f)[0], q.debut)
                    if not langue or langue_de(f, cles) in ("", langue):
                        trouves.append((max((x.count(".") for x in chemins if chemin(".".join(cles)).endswith(x)), default=0) or .5 * (bool(cles) and cles[-1] in noms), q))  # la clé la plus complète, sinon son dernier mot
        surs = max((sur for sur, _ in trouves), default=0)
        return [q for sur, q in trouves if sur == surs and (surs or p.genre == "texte")]

    def quoi(self, d):
        """Ce que la personne peut changer dans l'élément qu'elle a touché."""
        page = self.page_de(d.get("page"))
        self.meme_structure(page, d)
        champs = [self.champ_texte(page, x, d) for x in d.get("textes", [])[:24]]
        for nom, valeur in list(d.get("attributs", {}).items())[:8]:
            if nom in LUS and norme(valeur):
                champs.append(self.champ_texte(page, {"n": d.get("n"), "texte": valeur, "balise": d.get("balise"), "classes": d.get("classes"), "id": d.get("id")}, d, "attribut:" + nom))
        tenu = d.get("tenu")  # le champ où se trouve le curseur : son rang, et l'endroit du code qu'il change
        if isinstance(tenu, list) and len(tenu) == 2 and isinstance(tenu[0], int) and 0 <= tenu[0] < len(champs) and isinstance(tenu[1], str):
            champs[tenu[0]]["suit"] = self.suivi(tenu[1], champs[tenu[0]].get("cle"))
        reponse = {"champs": champs, "blocs": []}
        elements = self.elements(page) if page else []
        n = d.get("n")
        e = elements[n] if page and isinstance(n, int) and 0 <= n < len(elements) and elements[n].balise == d.get("balise") else None
        if e:
            t, version = self.lire(page)
            reponse["ou"] = self.ou(page, e.debut)
            if e.balise == "img" and "alt" not in d.get("attributs", {}):
                champs.append({"cle": self.poser(page, e.ouvre - (2 if t[e.ouvre - 2] == "/" else 1), e.ouvre - (2 if t[e.ouvre - 2] == "/" else 1), "ajout alt", "attribut:alt"), "genre": "attribut:alt", "valeur": "", "ou": reponse["ou"]})
            for a in [e, *ascendants(e)]:
                if a.fin is not None and a.parent and a.balise not in ("body", "html", "main"):
                    freres = [x for x in a.parent.enfants if x.balise not in ("script", "style", "template", "link", "noscript")]
                    k = freres.index(a) if a in freres else 0
                    reponse["blocs"].append({"cle": self.poser(page, a.debut, a.fin, "bloc", str(a.n)), "n": a.n, "monter": k > 0 and freres[k - 1].fin is not None, "descendre": k + 1 < len(freres) and freres[k + 1].fin is not None})
        for nom, valeur, genre in (("lien", d.get("lien"), "attribut:href"), ("image", d.get("image"), "attribut:src")):
            if valeur is not None:
                reponse[nom] = self.adresse_dans_le_code(page, valeur, genre, d)
        return reponse

    def suivi(self, cle, neuve):
        """Le champ ouvert parle-t-il de ce même endroit du code, dont le texte vient de changer ? Un bandeau qui tourne montre un autre endroit."""
        p, q = self.places.get(cle), self.places.get(neuve)
        if not p or not q or (p.fichier, p.contexte) != (q.fichier, q.contexte):
            return False
        debut = p.debut
        if p.version != q.version:
            if p.version not in self.anciens:
                return False
            for a, b, c, d in ecarts(self.anciens[p.version], self.lire(q.fichier)[0]):
                if a < p.debut < b:
                    return False
                if b <= p.debut:
                    debut += (d - c) - (b - a)
        return debut == q.debut

    def adresse_dans_le_code(self, page, x, genre, indices):
        """Où est écrite l'adresse d'un lien ou d'une image."""
        valeur, elements = x.get("valeur") or "", self.elements(page) if page else []
        if page and isinstance(x.get("n"), int) and 0 <= x["n"] < len(elements):
            e, t = elements[x["n"]], self.lire(page)[0]
            d, f, g = e.attributs.get(genre[9:], (0, 0, None))
            if g is not None and html.unescape(t[d:f]).strip() == valeur.strip():
                return self.partout({"cle": self.poser(page, d, f, "attribut" + g, genre), "valeur": valeur, "ou": self.ou(page, d), "jumeaux": self.ailleurs(page, e, genre[9:], valeur), "repete": self.zone(page, e.debut) in COMMUNES})
            if genre == "attribut:src" and e.balise == "svg" and e.fin:
                return {"cle": self.poser(page, e.debut, e.fin, "dessin", genre), "valeur": "", "dessin": True, "ou": self.ou(page, e.debut)}
        for voulu, fin in [(norme(valeur), False)] + ([(nom, True) for nom in self.noms_image(valeur)] if genre == "attribut:src" else []):
            trouves = [p for f in self.fichiers() if Path(f).suffix.lower() not in STYLES for p in self.passages(f) if p.texte == voulu or fin and p.texte.endswith("/" + voulu)]
            if page and x.get("n") is None:  # dessiné par le programme : il n'est pas dans la page
                trouves = [p for p in trouves if Path(p.fichier).suffix.lower() not in PAGES or p.contexte.startswith("js")] or trouves
            if trouves:
                trouves = self.plus_proches(trouves, x, genre, page)
            if voulu and (len(trouves) == 1 or 1 < len(trouves) <= 12 and voulu not in PROVISOIRES and len({p.texte for p in trouves}) == 1):
                p = trouves[0]  # rien ne les distingue : ils changent ensemble, et la fenêtre le dit
                return {"cle": self.poser(p.fichier, p.debut, p.fin, p.contexte, genre), "valeur": valeur, "ou": self.ou(p.fichier, p.debut), "ensemble": len(trouves),
                        "jumeaux": [self.jumeau(q.fichier, q.debut, q.fin, q.contexte, genre) for q in trouves[1:]]}
        return {"cle": None, "valeur": valeur}

    def plus_proches(self, trouves, x, genre, page):
        """Parmi les endroits du code qui portent la même adresse, ceux dont la balise et le texte ressemblent le plus à l'élément touché."""
        proches, classes, dit = set(self.liens(page)) if page else set(), set(x.get("classes") or []), x.get("texte")

        def points(p):
            t = self.lire(p.fichier)[0]
            a, fin = max(0, t.rfind("<", 0, p.debut)), re.compile(r"(?<!=)>").search(t, p.fin)
            note, balise = 8 * (p.genre in (genre, "attribut:to", "attribut:url", "attribut:lien")) + 4 * (p.fichier in proches), re.match(r"<([A-Za-z][\w.:-]*)[\s/]", t[a:p.debut])
            if not balise or not fin or re.search(r"(?<!=)>", t[a:p.debut]):  # hors d'une balise, une liste du programme : l'entrée où se trouve aussi le texte touché
                return note + 6 * bool(dit and norme(dit) in norme(self.legende(p)))
            dedans = t[a:fin.end()]
            sien = valeur_ecrite("alt", dedans) if genre == "attribut:src" else "{}" if t[fin.start() - 1] == "/" else t[fin.end():][:3000].partition("</" + balise[1])[0]
            juste = None if dit is None else se_lit(p.contexte, sien, str(dit))
            if juste is False:
                return -99  # un autre lien, une autre image : même adresse, autre texte
            portees = set(re.findall(r"[\w-]+", CALCULE.sub(" ", valeur_ecrite("class(?:Name)?", dedans))))
            return note + 2 * len(classes & portees) - len(portees - classes) + 6 * bool(juste) + 5 * bool(x.get("id") and re.search(rf"\bid\s*=\s*\{{?[\"']{re.escape(str(x['id']))}[\"']", dedans))
        notes = [points(p) for p in trouves]
        return [p for p, n in zip(trouves, notes) if n == max(notes) > -99]

    def noms_image(self, url):
        """Noms sous lesquels le code peut appeler cette image : le sien, celui d'avant l'empreinte ajoutée par l'outil de construction, celui du fichier recopié dans la page."""
        if url.startswith("data:"):
            tete, _, corps = url.partition(",")
            octets = (base64.b64decode(corps + "==") if ";base64" in tete else urllib.parse.unquote_to_bytes(corps))[:TAILLE_IMAGE]
            serre = lambda o: re.sub(rb"\s+", b"", o).replace(b'"', b"'")  # un SVG recopié change de guillemets et de blancs
            noms = [x.name for d, sous, _ in os.walk(self.racine) if not sous.__setitem__(slice(None), [n for n in sous if n[0] != "." and n not in IGNORES | FABRIQUES]) for x in Path(d).iterdir()
                    if x.suffix.lower() in IMAGES_WEB and not x.is_symlink() and x.stat().st_size < 60_000 and (x.read_bytes() == octets or x.suffix.lower() == ".svg" and serre(x.read_bytes()) == serre(octets))]
            return noms if len(noms) == 1 else []
        u = urllib.parse.urlsplit(url)
        for interne in (v for n in ("url", "href") for v in urllib.parse.parse_qs(u.query).get(n, [])):  # Next, Astro : /_next/image?url=%2Fphoto.png&w=640
            return self.noms_image(interne)
        nom = urllib.parse.unquote(u.path.rsplit("/", 1)[-1])
        return [n for n in dict.fromkeys([nom, re.sub(r"[.-][\w-]{8,}(?=\.\w+$)", "", nom)]) if n]

    def page_de(self, url):
        """Fichier de la page affichée. Avec le serveur du projet : seulement s'il a rendu ce fichier tel quel."""
        if self.adresse or not url:
            return self.rendues.get(url)
        rel = self.servi(url)
        return rel if rel and Path(rel).suffix.lower() in PAGES else None

    # Couleurs et style
    def en_triplet(self):
        """Variables employées dans hsl(var(--x)) ou rgb(var(--x)), où que ce soit : Tailwind l'écrit dans son réglage, pas dans la feuille."""
        noms = set()
        for f in self.fichiers():
            if (r := self.lire(f)) and self.index.get(("triplets", f), ("",))[0] != r[1]:
                self.index["triplets", f] = (r[1], set(re.findall(r"(?:hsl|rgb)a?\(\s*var\(\s*(--[\w-]+)", r[0])))
            noms |= self.index["triplets", f][1] if r else set()
        return noms

    def feuilles(self, page):
        """[(fichier, début, fin)] de chaque feuille de style qui habille la page, dans l'ordre."""
        fichiers = self.liens(page) if page else self.fichiers()
        sortie = []
        for f in fichiers:
            suffixe, r = Path(f).suffix.lower(), self.lire(f)
            if suffixe in STYLES and r:
                sortie.append((f, 0, len(r[0])))
            elif suffixe in BALISES and r:
                sortie += [(f, *e.textes[0]) for e in (self.elements(f) if suffixe in PAGES else lire_balises(r[0], suffixe)) if e.balise == "style" and e.textes]
        return sortie

    def style(self, page):
        """Variables, couleurs écrites en dur, polices et règles de couleur de la page."""
        variables, dures, regles, polices, usages = [], {}, [], [], {}
        versions = {f: (self.lire(f) or (0, 0))[1] for f in {p.fichier for p in self.places.values()}}
        connus = {(p.fichier, p.debut, p.fin, p.contexte, p.nom): cle for cle, p in self.places.items() if versions[p.fichier] == p.version}
        poser = lambda *x: connus.get(x) or self.poser(*x)
        for f in self.fichiers():
            for nom in re.findall(r"var\(\s*(--[\w-]+)", (self.lire(f) or ("",))[0]):
                usages[nom] = usages.get(nom, 0) + 1
        triplets = self.en_triplet()
        for f, a, b in self.feuilles(page):
            t = self.lire(f)[0]
            base = re.match(r"(.+)\.module\.\w+$", Path(f).name)  # Next, Vite… : « .titre » y devient « page_titre__Ab1Cd » dans la page
            module = "|".join(re.sub(r"[^\w-]", "_", x) for x in (base[1], Path(f).parent.name) if x) if base else None
            for selecteur, conditions, declarations in lire_style(t, a, b, Path(f).suffix != ".css"):
                utiles = {}
                for nom, d, g in declarations:
                    valeur = t[d:g]
                    libre = nom[:2] == "--" or nom[0] in "$@"
                    couleurs = [(d + m.start(), d + m.end()) for m in COULEUR.finditer(re.sub(r"url\([^)]*\)|\"[^\"]*\"|'[^']*'", lambda m: " " * len(m[0]), valeur))] if libre or PORTE_COULEUR.search(nom) else []
                    if libre and TRIPLET.match(valeur) and nom in triplets:
                        couleurs = [(d, g)]
                    if libre:
                        genre = "couleur" if len(couleurs) == 1 and couleurs[0] == (d, g) else "police" if re.search(r"font|police|typo", nom) and re.search(r"[a-z]{3}", valeur, re.I) and not LONGUEUR.search(valeur) else "taille" if LONGUEUR.search(valeur) and not couleurs and "url(" not in valeur else "autre"
                        cle = poser(f, d, g, {"couleur": "css couleur", "taille": "css taille", "police": "css police"}.get(genre, "css"), nom)
                        variables.append({"cle": cle, "nom": nom, "valeur": valeur, "genre": genre, "selecteur": selecteur, "conditions": conditions, "usages": usages.get(nom, 0), "ou": self.ou(f, d)})
                        utiles[nom] = {"valeur": valeur, "cle": cle, "couleurs": [{"cle": cle, "de": 0, "a": len(valeur)}] if genre == "couleur" else []}
                        continue
                    cles = [poser(f, x, y, "css couleur", nom) for x, y in couleurs]
                    for cle, (x, y) in zip(cles, couleurs):
                        dures.setdefault(t[x:y].lower(), []).append(cle)
                    portes = [{"cle": cle, "de": x - d, "a": y - d} for cle, (x, y) in zip(cles, couleurs)]
                    if couleurs or PORTE_COULEUR.search(nom) and ("var(" in valeur or valeur.lower() in ("inherit", "unset")):
                        utiles[nom] = {"valeur": valeur, "couleurs": portes}
                    elif nom in ("font-size", "font") and (m := TAILLE_POLICE.search(valeur) if nom == "font" else re.match("(.+)", valeur, re.S)):
                        utiles["font-size"] = {"valeur": m[1], "cle": poser(f, d + m.start(1), d + m.end(1), "css taille", "font-size")}
                    elif nom == "font-family" and "var(" not in valeur and valeur != "inherit" and "@font-face" not in conditions:
                        polices.append({"cle": poser(f, d, g, "css police", nom), "valeur": valeur, "selecteur": selecteur, "ou": self.ou(f, d)})
                    if nom in ("background", "background-image") and (m := re.search(r"url\(\s*(['\"]?)([^'\")]+)\1\s*\)", valeur)):
                        utiles.setdefault(nom, {"valeur": valeur, "couleurs": portes})["image"] = {"cle": poser(f, d + m.start(2), d + m.end(2), "css adresse", nom), "valeur": m[2]}
                if utiles and selecteur and not re.search(r"::|:(?:hover|focus|active|visited|before|after|checked|disabled|target)", selecteur):
                    regles.append({"selecteur": selecteur, "conditions": conditions, "proprietes": utiles})
                    if module:
                        regles[-1]["module"] = [module, {c: t.count("\n", 0, t.index("." + c)) + 1 for c in re.findall(r"\.(-?[A-Za-z_][\w-]*)", selecteur) if "." + c in t}]
        return {"variables": variables, "couleurs": [{"valeur": v, "cles": c} for v, c in sorted(dures.items(), key=lambda x: -len(x[1]))][:40], "polices": polices[:12], "regles": regles}

    # Changer
    def changer(self, gestes, quoi, garder=None, plus=()):
        """Écrit plusieurs remplacements d'un seul geste : [(clé, texte à écrire tel quel)]. Tout passe, ou rien."""
        with self.verrou:
            par_fichier = {}
            for cle, neuf in gestes:
                p, t = self.place(cle)
                par_fichier.setdefault(p.fichier, []).append((p.debut, p.fin, neuf, cle))
            return self.appliquer({f: [(d, g, n) for d, g, n, _ in x] for f, x in par_fichier.items()}, quoi, garder, plus=plus)

    def intact(self, fichier, avant, apres, plus=(), moins=()):
        """Relit le fichier tel qu'il serait. Hors du passage voulu, tout doit se lire comme avant : mêmes balises, mêmes règles de style, autant de textes dans les programmes."""
        suffixe = Path(fichier).suffix.lower()

        def forme(t, neuf):
            if suffixe in BALISES:
                elements = lire_balises(t, suffixe)
                n = collections.Counter(e.balise for e in elements if e.balise != "br")
                dedans = [forme_de(t, *e.textes[0], e.balise == "script") for e in elements if e.balise in ("style", "script") and e.textes]
                return (n - collections.Counter(plus) if neuf else n - collections.Counter(moins)), dedans if not plus and not moins else None
            if suffixe in (".json", ".webmanifest"):
                try:
                    return isinstance(json.loads(t), object)
                except ValueError:
                    return False
            return forme_de(t, 0, len(t), suffixe in SCRIPTS) if suffixe in SCRIPTS | STYLES else None

        def forme_de(t, a, b, programme):
            return [x[0] for x in lire_script(t, a, b, suffixe in JSX)] if programme else [(x[0], [d[0] for d in x[2]]) for x in lire_style(t, a, b, suffixe in (".scss", ".less"))]
        return forme(avant, False) == forme(apres, True)

    def appliquer(self, par_fichier, quoi, garder=None, images=(), plus=(), moins=()):
        prets = []
        for f, remplacements in par_fichier.items():
            t, version = self.lire(f)
            remplacements.sort()
            if any(a[1] > b[0] for a, b in zip(remplacements, remplacements[1:])):
                raise Refus("Deux changements se chevauchent.")
            bouts, i = [], 0
            for d, g, neuf in remplacements:
                bouts += [t[i:d], neuf]
                i = g
            neuf = "".join(bouts) + t[i:]
            if neuf != t and not self.intact(f, t, neuf, plus, moins.get(f, ()) if isinstance(moins, dict) else moins):
                raise Refus("Ce changement abîmerait le reste de la page : il n'est pas écrit. À demander à Claude, en bas du panneau.")
            prets.append((f, t, version, neuf, remplacements))
        if all(t == neuf for _, t, _, neuf, _ in prets) and not images:
            return None
        if self.journal and garder and self.journal[-1].get("garder") == garder and time.time() - self.journal[-1]["quand"] < 20 and all(self.journal[-1]["fichiers"].get(f, {"apres": t})["apres"] == t for f, t, *_ in prets):
            precedent = self.journal[-1]  # la personne continue à taper dans le même champ : un seul geste à annuler
        else:
            precedent = None
        for f, t, version, neuf, _ in prets:
            self.sauver(f, t)
        self.ecrire(*((f, t.encode("utf-8"), neuf.encode("utf-8")) for f, t, _, neuf, _ in prets))
        fichiers = {}
        for f, t, version, neuf, remplacements in prets:
            apres = hashlib.sha256(neuf.encode("utf-8")).hexdigest()[:16]
            self.deplacer(f, version, apres, remplacements)
            self.retenir(apres, neuf)
            self.ecrits[f] = apres
            d, g, n = remplacements[0]
            fichiers[f] = {"avant": t, "apres": neuf, "ligne": t.count("\n", 0, d) + 1}
        if precedent:
            for f, x in fichiers.items():
                precedent["fichiers"].setdefault(f, x)["apres"] = x["apres"]
            precedent["quand"], precedent["vers"] = time.time(), quoi["vers"]
            geste = precedent
        else:
            geste = {**quoi, "quand": time.time(), "fichiers": fichiers, "garder": garder, "images": list(images)}
            self.journal.append(geste)
        self.refaits.clear()
        self.noter_sans_risque()
        return geste

    def sauver(self, f, texte):
        """Copie du fichier tel qu'il était avant la première retouche."""
        copie = self.dossier / "avant" / f
        if not copie.exists() and not copie.is_symlink():
            self.dans_retouches(copie)
            provisoire = copie.with_name(copie.name + ".provisoire")
            try:
                copie.parent.mkdir(parents=True, exist_ok=True)
                provisoire.write_bytes(texte.encode("utf-8"))
                os.replace(provisoire, copie)
            except OSError:
                try:
                    provisoire.unlink()
                except OSError:
                    pass
                raise Refus("{f} ne s'enregistre pas : fichier protégé, ou disque plein. Rien n'a changé.", f=f) from None

    def dans_retouches(self, p):
        for x in (self.racine / ".fondateur", self.dossier, *[a for a in p.parents if self.dossier in a.parents], p):
            if x.is_symlink():
                raise Refus("{f} est un lien : rien n'est écrit tant qu'il est là.", f=x.relative_to(self.racine).as_posix())

    def deplacer(self, fichier, avant, apres, remplacements):
        """Les endroits déjà repérés suivent le texte quand ce qui les précède change de longueur."""
        for cle, p in list(self.places.items()):
            if p.fichier != fichier:
                continue
            if p.version != avant:
                continue
            dd = df = 0
            for d, f, neuf in remplacements:
                delta = len(neuf) - (f - d)
                if (p.debut, p.fin) == (d, f):
                    df += delta
                elif p.debut >= f:
                    dd, df = dd + delta, df + delta
                elif p.debut <= d and p.fin >= f:
                    df += delta
                elif p.fin > d:
                    del self.places[cle]
                    break
            else:
                p.debut, p.fin, p.version = p.debut + dd, p.fin + df, apres

    def noter(self):
        """Tient .fondateur/retouches/bilan.md : ce que la personne a choisi elle-même, pour que personne ne revienne dessus."""
        f = self.dossier / "bilan.md"
        self.dans_retouches(f)
        self.dossier.mkdir(parents=True, exist_ok=True)
        if self.anciennes is None:  # la suite d'une séance précédente s'ajoute à ses lignes
            self.anciennes = f.read_text(encoding="utf-8", errors="replace").rstrip() if f.is_file() else ENTETE_BILAN
        f.write_text("\n".join([self.anciennes, *map(ligne_bilan, self.journal), ""]), encoding="utf-8")

    def noter_sans_risque(self):
        try:
            self.noter()
        except (OSError, Refus) as e:  # le code, lui, est écrit
            print(f"BILAN NON TENU ({e}) : relever les changements dans le code.", file=sys.stderr, flush=True)

    def annuler(self, sens=-1):
        """Revient d'un geste, ou le refait. Si le fichier a changé depuis, seul le passage est remis, et seulement s'il est encore là : sinon il est laissé, et le geste d'avant devient le prochain."""
        with self.verrou:
            source, cible = (self.journal, self.refaits) if sens < 0 else (self.refaits, self.journal)
            reste = [g for g in source if not g.get("perdu")]
            if not reste:
                raise Refus("Rien à annuler." if sens < 0 else "Rien à refaire.")
            geste, prets = reste[-1], []
            for f, x in geste["fichiers"].items():
                de, vers = (x["apres"], x["avant"]) if sens < 0 else (x["avant"], x["apres"])
                r = self.lire(f)
                try:
                    if not r:
                        raise self.illisible(f)
                    prets.append((f, r, vers if r[0] == de else reporter(de, vers, r[0], f)))
                except Refus:
                    geste["perdu"] = True
                    raise
            self.ecrire(*((f, t.encode("utf-8"), neuf.encode("utf-8")) for f, (t, _), neuf in prets))
            for f, _, neuf in prets:
                self.ecrits[f] = hashlib.sha256(neuf.encode("utf-8")).hexdigest()[:16]
            for nom in geste.get("images", ()):  # l'image ajoutée est rangée, pas perdue : « refaire » la remet
                ici, la = self.chemin(nom), self.dossier / "images" / Path(nom).name
                self.dans_retouches(la)
                la.parent.mkdir(parents=True, exist_ok=True)
                if sens < 0 and ici.is_file():
                    shutil.move(str(ici), str(la))
                elif sens > 0 and la.is_file():
                    ici.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(la), str(ici))
            self.places.clear()
            source.remove(geste)
            cible.append(geste)
            self.noter_sans_risque()
            return geste

    def ecrire_champ(self, d):
        """Un champ rempli par la personne : texte, adresse, couleur, taille ou police."""
        p, t = self.place(d["cle"])
        valeur, avant, plus = str(d.get("valeur", "")), t[p.debut:p.fin], ()
        vu = lu(p.contexte, avant)
        if p.contexte.startswith("ajout "):
            if not valeur.strip():
                return None
            neuf, vu, plus = (f' alt="{html.escape(valeur)}"', "", ()) if p.contexte == "ajout alt" else (f'\n  <meta name="description" content="{html.escape(valeur)}">', "", ("meta",))
        elif p.contexte in ("nombre", "centimes"):
            neuf = ecrire_nombre(p.contexte, valeur, avant)
            vu = f"{int(avant) / 100:.2f}".replace(".", "." if "." in valeur else ",") if p.contexte == "centimes" and avant.isdigit() else avant
        elif p.contexte == "css couleur":
            neuf = ecrire_couleur(valeur, avant)
        elif p.contexte == "css taille":
            if "facteur" in d:
                k = float(d["facteur"])
                if not 0.2 <= k <= 5:
                    raise Refus("Cette taille sort des limites.")
                valeur = LONGUEUR.sub(lambda m: f"{round(float(m[1]) * k, 3):.10g}{m[2]}", avant)
            if not re.fullmatch(r"[\w\s.,%+*/()-]{1,160}", valeur) or not LONGUEUR.search(valeur):
                raise Refus("Cette taille n'est pas comprise.")
            neuf = valeur
        elif p.contexte == "css police":
            if not re.fullmatch(r"[\w\s,.'\"()-]{1,300}", valeur) or valeur.count('"') % 2 or valeur.count("'") % 2:
                raise Refus("Cette police n'est pas comprise.")
            neuf = valeur
        elif p.contexte.startswith("css"):
            raise Refus("Ce réglage est à demander à Claude, en bas du panneau.")
        else:
            if p.nom == "attribut:href":
                valeur = adresse(valeur)
                if vu[:4] == valeur[:4] == "tel:":  # l'indicatif de l'ancien lien est gardé
                    valeur = "tel:" + (redire(vu[4:], valeur[4:]) or valeur[4:])
            if not valeur.strip() and p.nom not in ("attribut:alt",):
                raise Refus("Ce texte ne peut pas être vide. Pour l'enlever : « Supprimer ».")
            if len(valeur) > 20000:
                raise Refus("Ce texte est trop long pour cet endroit.")
            neuf = ecrit(p.contexte, valeur, Path(p.fichier).suffix.lower() in BALISES)
        gestes, faits, adresses, lien = [(d["cle"], neuf)], {(p.fichier, p.debut)}, p.nom == "attribut:href", ""
        def suivre(q):
            """Le lien « tel: » ou « mailto: » qui entoure ce texte dit toujours le numéro que l'on y lit."""
            for cle, x, tout in self.lien_dit(q, valeur) if not adresses else ():
                if (la := (q.fichier, self.places[cle].debut)) not in faits:
                    faits.add(la)
                    gestes.append((cle, x))
                    return tout
            return ""
        lien = suivre(p)
        pareil = lambda f, x: visee(f, x) if adresses else norme(x)
        ici = {pareil(p.fichier, x) for x in (vu, str(d.get("de", vu)))}
        for f in d.get("jumeaux") or []:
            try:
                q, u = self.place(f["cle"])
            except Refus:  # sur cette page-là, l'endroit a changé entre-temps : elle garde son texte
                continue
            if (q.fichier, q.debut) in faits:
                continue
            if q.contexte == "coordonnee":
                if (x := self.redite(q, u, valeur)) is not None:
                    faits.add((q.fichier, q.debut))
                    gestes.append((f["cle"], x))
            elif pareil(q.fichier, lu(q.contexte, u[q.debut:q.fin])) in ici:
                faits.add((q.fichier, q.debut))
                gestes.append((f["cle"], ecrit(q.contexte, depuis(q.fichier, p.fichier, valeur) if adresses else valeur, Path(q.fichier).suffix.lower() in BALISES)))
                suivre(q)
        for cle in d.get("aussi") or []:
            q, u = self.place(cle)
            gestes.append((cle, ecrire_couleur(valeur, u[q.debut:q.fin]) if q.contexte == "css couleur" else ecrit(q.contexte, valeur, Path(q.fichier).suffix.lower() in BALISES)))
        genre = {"css couleur": "couleur", "css taille": "taille", "css police": "police"}.get(p.contexte, "lien" if p.nom == "attribut:href" else "texte")
        return self.changer(gestes, {"genre": genre, "nom": p.nom, "de": norme(vu), "vers": norme(valeur), "lien": lien}, garder=d["cle"], plus=plus)

    def redite(self, q, t, valeur):
        """Ce que devient cet autre endroit quand le texte change : None si le numéro n'y est plus, ou pas encore en entier."""
        genre, i, n, pays = (q.nom + " ").split(" ")[:4]
        l, forme = [valeur[d:g] for d, g, k in reperer(valeur) if k == genre or n != "1"], t[q.debut:q.fin]
        if not l or n != "1" and len(l) != int(n) or n == "1" and any(meme(x, forme, genre) is not None for x in l):
            return None
        x = l[int(i) if n != "1" else 0]
        return x if genre == "mail" else redire(forme, x, pays)

    def lien_dit(self, p, valeur):
        """Le lien qui entoure ce texte : [(clé, nouvelle écriture, adresse entière)] dès que le texte dit un autre numéro ou un autre e-mail, en entier."""
        m = AUTOUR.search(self.lire(p.fichier)[0], max(0, p.debut - 1500), p.debut)
        if not m:
            return []
        genre = "tel" if m[2].lower() == "tel" else "mail"
        q = Place(p.fichier, m.start(3), m.end(3), "coordonnee", "", f"{genre} 0 1")
        x = self.redite(q, self.lire(p.fichier)[0], valeur)
        return [(self.poser(q.fichier, q.debut, q.fin, q.contexte, q.nom), x, f"{m[2]}:{x}")] if x else []

    def style_ici(self, d):
        """Une couleur ou une taille pour cet élément seulement : écrite dans son attribut style. Sans valeur, elle en est retirée et l'élément redevient comme les autres."""
        page = self.page_de(d.get("page"))
        self.meme_structure(page, d)
        elements = self.elements(page) if page else []
        n, propriete, valeur = d.get("n"), d.get("propriete"), str(d.get("valeur", ""))
        if not page or not isinstance(n, int) or not 0 <= n < len(elements) or propriete not in ("color", "background-color", "font-size", "fill"):
            raise Refus("Cet élément ne se change pas seul. À demander à Claude, en bas du panneau.")
        valeur = ecrire_couleur(valeur, "#000") if valeur and propriete != "font-size" else valeur
        if valeur and propriete == "font-size" and not re.fullmatch(r"\d+(?:\.\d+)?(?:px|rem|em)", valeur):
            raise Refus("Cette taille n'est pas comprise.")
        e, t = elements[n], self.lire(page)[0]
        if "style" in e.attributs and e.attributs["style"][2] is not None:
            a, b, g = e.attributs["style"]
            reste = [x.strip() for x in re.findall(r"""(?:&#?\w+;|"[^"]*"|'[^']*'|\((?:[^()"']|"[^"]*"|'[^']*')*\)|[^;])+""", t[a:b]) if x.strip() and x.split(":")[0].strip().lower() != propriete]
            neuf, avant = "; ".join([*reste, *([f"{propriete}: {valeur}"] if valeur else [])]), t[a:b]
            avant_lui = re.search(r"\s+style\s*=\s*[\"']?$", t[e.debut:a], re.I)
            gestes = {page: [(a, b, neuf if g else f'"{neuf}"')] if neuf or not avant_lui else [(e.debut + avant_lui.start(), b + len(g), "")]}
        elif not valeur:
            return None
        else:
            a = e.debut + 1 + len(e.balise)
            gestes, avant = {page: [(a, a, f' style="{propriete}: {valeur}"')]}, ""
        with self.verrou:
            return self.appliquer(gestes, {"genre": "couleur" if propriete != "font-size" else "taille", "nom": propriete, "de": avant, "vers": valeur or "comme partout"}, garder=f"ici {page} {n} {propriete}")

    def bloc(self, d):
        """Supprime, recopie, monte ou descend un bloc de la page. Rend le numéro du bloc après le geste."""
        with self.verrou:
            p, t = self.place(d["cle"])
            geste, elements = d.get("geste"), self.elements(p.fichier)
            e = next((e for e in elements if e.debut == p.debut and e.fin == p.fin), None)
            if not e or geste not in ("supprimer", "dupliquer", "monter", "descendre"):
                raise Refus("Ce bloc n'est plus au même endroit.", relire=True)
            marge = re.search(r"[ \t]*$", t[:e.debut])[0]
            debut, fin = e.debut, e.fin
            if geste == "supprimer":
                code = "\n".join([self.lire(f)[0] for f in self.liens(p.fichier) if Path(f).suffix.lower() in SCRIPTS] + [t[x:y] for s in elements if s.balise == "script" for x, y in s.textes])

                def noms(dedans):
                    """Ce qui peut désigner un bloc dans un programme : son identifiant, ses classes, sa balise."""
                    for x in elements:
                        if (e.debut <= x.debut < e.fin) == dedans:
                            yield "", x.balise
                            for k in ("id", "class"):
                                a, b, g = x.attributs.get(k, (0, 0, None))
                                yield from ((k, n) for n in t[a:b].split() if g is not None)
                for k, n in set(noms(True)) - set(noms(False)):  # ce que ce bloc est seul à porter
                    nu = re.escape(n)
                    motif = {"id": rf"[\"'`#]{nu}(?![\w-])", "class": rf"(?<!All\()[\"'`](?:[\w-]*|[^\"'`\n]*[\s>+~,(\]])\.{nu}(?![\w-])", "": rf"querySelector\(\s*[\"'`]{nu}(?![\w-])"}[k]
                    if k == "id" and (m := re.match(r"[a-z]+[-_]", n)):
                        motif += rf"|[\"'`#]{re.escape(m[0])}(?:[\"'`]|\$\{{)"  # `erreur-${nom}`
                    if re.search(motif, code):
                        raise Refus("Le programme de la page se sert de ce bloc : sans lui, elle ne marcherait plus. À demander à Claude, en bas du panneau.")
                if t[:debut - len(marge)].endswith("\n") and t[fin:fin + 1] in ("\n", "\r", ""):
                    debut = debut - len(marge) - (2 if t[:debut - len(marge)].endswith("\r\n") else 1)
                remplacements, ou = [(debut, fin, "")], None
            elif geste == "dupliquer":
                copie = re.sub(r"(<[^<>]*?)\s+id\s*=\s*(?:\"[^\"]*\"|'[^']*'|[^\s>]+)", r"\1", t[debut:fin])  # deux blocs ne peuvent pas porter le même identifiant
                saut = ("\r\n" if t[:debut - len(marge)].endswith("\r\n") else "\n") + marge if t[:debut - len(marge)].endswith("\n") else ""
                remplacements, ou = [(fin, fin, saut + copie)], fin + len(saut)
            else:
                freres = [x for x in e.parent.enfants if x.balise not in ("script", "style", "template", "link", "noscript")]
                k = freres.index(e) + (-1 if geste == "monter" else 1)
                if not 0 <= k < len(freres) or freres[k].fin is None:
                    raise Refus("Ce bloc est déjà au bout.")
                x, y = (freres[k], e) if geste == "monter" else (e, freres[k])
                remplacements = [(x.debut, x.fin, t[y.debut:y.fin]), (y.debut, y.fin, t[x.debut:x.fin])]
                ou = x.debut if geste == "monter" else y.debut + (y.fin - y.debut) - (x.fin - x.debut)
            nom = norme(html.unescape(re.sub(r"<[^>]*>", " ", t[e.debut:e.fin])))[:80] or f"<{e.balise}>"
            bloc = [x.balise for x in elements if e.debut <= x.debut < e.fin and x.balise != "br"]
            g = self.appliquer({p.fichier: remplacements}, {"genre": geste, "nom": e.balise, "de": nom, "vers": ""}, plus=bloc if geste != "supprimer" else (), moins=bloc if geste != "dupliquer" else ())
            return g, next((x.n for x in self.elements(p.fichier) if x.debut == ou), None) if ou is not None else None

    def retrouver(self, fichier, ancien, debut, fin):
        """Où se trouve aujourd'hui un passage repéré dans une version précédente du fichier, d'après ce qui l'entoure."""
        r = self.lire(fichier)
        if r and r[0] == ancien:
            return debut, fin
        for marge in (80, 40, 20, 8) if r else ():
            a = max(0, debut - marge)
            bloc = ancien[a:fin + marge]
            if unique(ancien, bloc) and unique(r[0], bloc):  # avant et maintenant : sinon c'est peut-être un autre passage, qui lui ressemble
                d = r[0].index(bloc) + debut - a
                return d, d + fin - debut
        return None

    # Nom, page, images
    def nom_actuel(self, page):
        """Nom du site ou de l'application : ce que déclare la page, ou la partie du titre qui revient d'une page à l'autre."""
        lus = [(f, r) for f in self.fichiers() if (r := self.lire(f))]
        vu = (tuple(self.titres.values()), tuple((f, r[1]) for f, r in lus))
        if self.index.get("noms", (None,))[0] != vu:
            self.index["noms"] = (vu, *self.noms_possibles(lus))
        _, notes, titres, places = self.index["noms"]
        notes = dict(notes)
        for f, parts in titres:
            for x in parts:
                notes[x] = notes.get(x, 0) + 1 + (f == page)
        return max(notes, key=lambda x: (2 * min(8, notes[x]) + places[x], -len(x))) if notes else ""

    def dit_du_nom(self, f, r):
        """Ce qu'un fichier dit du nom du site : ce qui s'y affiche, ses lignes « © », la marque en haut de page, son titre, le nom qu'il déclare. Relu seulement quand il change."""
        if self.index.get(("nom dit", f), ("",))[0] != r[1]:
            sorte, marques, titre, declares = Path(f).suffix.lower(), [], None, {}
            affiche = "" if sorte in STYLES else norme(html.unescape(CACHES.sub(" ", r[0])))
            if sorte in (".json", ".webmanifest") and ("manifest" in f.lower() or Path(f).name == "app.json"):
                for court, x in re.findall(r'"(short_)?name"\s*:\s*"((?:[^"\\]|\\.)*)"', r[0]):
                    declares[norme(lu("json", x))] = 3 if court else 4  # « Ambre » n'est que l'abrégé de « Le Four d'Ambre »
            if sorte in PAGES:
                for x in re.findall(r"""<meta[^>]+(?:og:site_name|application-name|apple-mobile-web-app-title)["'][^>]+content=["']([^"']+)""", r[0]):
                    declares[norme(html.unescape(x))] = 5
                if m := re.search(r"<title[^>]*>(.*?)</title>", r[0], re.S | re.I):
                    titre = sans_gabarit(m[1])
            if sorte in BALISES | JSX:
                for m in PORTE_NOM.finditer(r[0]):
                    bouts = [y for z in re.split(r"<[^<>]*>", sans_gabarit(m[3])) if (y := norme(html.unescape(z)))]
                    if bouts and "{" not in "".join(bouts) and any(ENSEIGNE.fullmatch(c) for c in m[2].split()):
                        marques.append((" ".join(bouts), bouts[0]))
            self.index["nom dit", f] = (r[1], (affiche, SIGNATURE.findall(affiche), marques, titre, declares))
        return self.index["nom dit", f][1]

    def noms_possibles(self, lus):
        """Noms déclarés, morceaux des titres, marque écrite en haut de page, et ce que vaut leur présence dans ce qui s'affiche."""
        hors = r"(?![^\[\]]*\])"  # « [à compléter : nom du salon] » ne se coupe pas
        decouper = lambda x: {y for z in re.split(rf"\s+[|–—·:-]\s+{hors}|\s*[|:]\s+{hors}", norme(html.unescape(x))) for y in (z, *re.split(f", {hors}", z)) if 1 < len(y) < 60}
        porte = lambda entier, x: entier == x or entier.startswith(x + " ")  # « Chez Lou » et son slogan, « Martin <b>Dupont</b> »
        dits = [(f, self.dit_du_nom(f, r)) for f, r in lus]
        textes, signes, marques = [x[0] for _, x in dits], [s for _, x in dits for s in x[1]], {m for _, x in dits for m in x[2]}
        titres = [(f, decouper(x[3])) for f, x in dits if x[3]] + [(None, decouper(x)) for x in self.titres.values()]
        notes, places = {n: v for _, x in dits for n, v in x[4].items()}, {}
        vus = collections.Counter(y for _, parts in titres for y in parts)
        for entier, debut in sorted(marques):
            x = re.match(r"\[[^\]]+\]|.*", debut)[0]  # « [à compléter : nom du salon] »
            if 1 < len(x) < 60 and not any(porte(entier, y) for y in (*notes, *vus)):
                notes[x] = 0
        frequents = {*notes, *(x for x, _ in vus.most_common(40))}  # quatre cents pages, quatre cents titres : on ne compte que ce qui revient
        for x in {*notes, *vus}:
            n, motif = 0, re.compile(rf"(?<!\w){re.escape(x)}(?!\w)")
            for t in textes if x in frequents else ():
                n += len(motif.findall(t)) if n < 10 and x in t else 0
            places[x] = min(10, n) / 2 + 6 * any(porte(e, x) for e, _ in marques) + 3 * any(motif.match(s) for s in signes) - 3 * x[0].islower() - 5 * bool(MENU.fullmatch(x))
        return notes, titres, places

    def renommer(self, ancien, neuf, essai):
        """Change le nom partout où il s'affiche. Une adresse, un identifiant ou une clé qui le contient ne bouge pas : ils sont signalés."""
        ancien, neuf = norme(ancien), norme(neuf)
        if len(ancien) < 2 or not neuf or len(neuf) > 80:
            raise Refus("Il faut le nom actuel et le nouveau.")
        def forme(c):
            """Ce caractère, tel que le code peut l'écrire : « & » ou « &amp; », une apostrophe droite ou courbe, une espace insécable."""
            if c.isspace():
                return r"(?:\s|&nbsp;|&#160;)+"
            memes = "'’" if c in "'’" else c
            noms = [n for x in memes if (n := html.entities.codepoint2name.get(ord(x)))] + ["apos"] * ("'" in memes)
            return "(?:" + "|".join([(r"\\?" if x in "'\"`" else "") + re.escape(x) for x in memes] + [f"&#0?{ord(x)};" for x in memes] + [f"&{n};" for n in noms]) + ")"
        large = "".join(map(forme, ancien))
        motif = re.compile(rf"(?<![\w@./#$-]){large}(?![\w@/$-]|\.\w)")
        gestes, ou, laisses = {}, [], {}
        for f in self.fichiers():
            r = self.lire(f)
            if not r or Path(f).suffix.lower() in (".md", ".mdx", *STYLES):
                continue
            t, vus = r[0], set()
            for p in self.passages(f):
                if p.genre in ("attribut:src", "attribut:href"):
                    continue
                for d, g in [(x[0], x[1]) for x in p.parts if x] if p.parts else [(p.debut, p.fin)]:
                    for m in motif.finditer(t, d, g):
                        if m.start() not in vus and not (p.contexte in ("js'", 'js"', "js`") and not p.avant and re.fullmatch(r"[\w.:/-]+", p.texte or " ") and p.texte != ancien):
                            vus.add(m.start())
                            gestes.setdefault(f, []).append((m.start(), m.end(), ecrit(p.contexte if p.contexte != "attribut" else 'attribut"', neuf, True)))
                            ou.append({"fichier": f, "ligne": t.count("\n", 0, m.start()) + 1, "extrait": norme(t[max(0, m.start() - 30):m.end() + 30])})
            autres = len(re.findall(large, t)) - len(vus)
            if autres > 0:
                laisses[f] = autres
        colle = lambda x: re.sub(r"\s+", "", x).replace("’", "'")
        nu = lambda f, e: colle(html.unescape(re.sub(r"<[^>]*>", "", self.lire(f)[0][e.ouvre:e.ferme])))
        coupes = sorted({tuple(self.ou(f, e.debut)) for f in self.fichiers() if Path(f).suffix.lower() in PAGES for e in self.elements(f)
                         if e.ferme and e.ferme - e.ouvre < 600 and e.enfants and nu(f, e) == colle(ancien) and not any(nu(f, x) == colle(ancien) for x in e.enfants if x.ferme) and not any(e.ouvre <= d < e.ferme for d, *_ in gestes.get(f, []))})
        if essai or not gestes:
            return {"ou": ou[:200], "nombre": len(ou), "laisses": laisses, "coupes": coupes}
        with self.verrou:
            self.appliquer(gestes, {"genre": "nom", "nom": "nom", "de": ancien, "vers": neuf})
            self.places.clear()
        return {"ou": ou[:200], "nombre": len(ou), "laisses": laisses, "coupes": coupes, "fait": True}

    def noms_restes(self):
        """À la fermeture : où un nom changé reste à l'ancien, parce qu'il y est écrit en deux morceaux."""
        lignes = []
        for ancien in dict.fromkeys(g["de"] for g in self.journal if g["genre"] == "nom"):
            try:
                lignes += [nom_coupe(ancien, *x) for x in self.renommer(ancien, ancien, True)["coupes"]]
            except (OSError, Refus):
                pass
        return lignes

    def noms_a_confirmer(self):
        """À la fermeture : le nom du site, ou un « [à compléter : …] », changé à un seul endroit sans toucher « Mettre … partout »."""
        vus = {}
        for g in self.journal:
            de, vers = norme(g["de"]), norme(g["vers"])
            trou = A_COMPLETER.search(de)
            nom = "" if g["genre"] != "texte" else trou[0] if trou else self.nom_actuel(next(iter(g["fichiers"]), None))
            m = re.search(rf"(?<!\w){re.escape(nom)}(?!\w)", de) if len(nom) > 1 else None
            if m and nom not in vers and len(vers) > len(de) - len(nom) and vers.startswith(de[:m.start()]) and vers.endswith(de[m.end():]):
                vus[nom] = vers[m.start():len(vers) - len(de) + m.end()].strip()
        lignes = []
        for nom, neuf in vus.items():
            try:
                n = self.renommer(nom, neuf, True)["nombre"]
            except (OSError, Refus):
                continue
            if n:
                lignes.append(f"{'À COMPLÉTER AUSSI' if nom[0] == '[' else 'NOM À CONFIRMER'} : « {nom} » est devenu « {neuf} » là où elle a cliqué, et reste écrit à {n} autre{'s' * (n > 1)} endroit{'s' * (n > 1)} : " + ("y écrire la même chose" if nom[0] == "[" else "lui demander s'il change partout"))
        return lignes

    def infos_page(self, page):
        """Titre de l'onglet et phrase pour les moteurs de recherche : ce qui se change sans se voir dans la page."""
        if not page or not self.lire(page):
            return []
        t, elements, champs = self.lire(page)[0], self.elements(page), []
        titre = next((e for e in elements if e.balise == "title" and not (e.parent and e.parent.balise == "svg")), None)
        if titre and titre.textes:
            d, f = coeur(t, *titre.textes[0])
            champs.append({"nom": "titre", **self.champ(Passage(page, d, f, "html", "texte", ""), "texte"), "lignes": False})
        e = next((e for e in elements if e.balise == "meta" and "name" in e.attributs and t[slice(*e.attributs["name"][:2])].lower() == "description" and "content" in e.attributs), None)
        if e and e.attributs["content"][2]:
            d, f, g = e.attributs["content"]
            champs.append({"nom": "description", **self.champ(Passage(page, d, f, "attribut" + g, "attribut:content", ""), "attribut:content"), "lignes": False})
        elif not e and titre and titre.fin:
            champs.append({"nom": "description", "cle": self.poser(page, titre.fin, titre.fin, "ajout description", "attribut:content"), "valeur": "", "ou": self.ou(page, titre.fin), "lignes": False})
        return champs

    def image(self, d, octets):
        """Range l'image dans le projet et change l'adresse dans le code. L'ancienne image reste où elle est."""
        with self.verrou:
            p, t = self.place(d["cle"])
            suffixe = genre_image(octets)
            ancienne = html.unescape(t[p.debut:p.fin])
            largeur, hauteur = (int(d.get(x) or 0) for x in ("largeur", "hauteur"))
            images = []
            if ancienne.startswith("data:") and p.contexte != "dessin":
                if len(octets) > 900_000 or (self.racine / p.fichier).stat().st_size + len(octets) * 4 // 3 > (TAILLE_PAGE if Path(p.fichier).suffix.lower() in PAGES else TAILLE_TEXTE):
                    raise Refus("Cette image est trop lourde pour une page en un seul fichier.")
                url = f"data:{mimetypes.types_map.get(suffixe, 'image/webp')};base64,{base64.b64encode(octets).decode()}"
            else:
                dossier, prefixe = self.dossier_images(p, ancienne)
                nom = libre(self.racine / dossier, nettoyer(d.get("nom") or "image"), suffixe)
                rel = "/".join(x for x in (dossier, nom) if x and x != ".")
                images.append(rel)
                url = prefixe + urllib.parse.quote(nom)
            par_fichier, plus, moins = {}, ["img"] if p.contexte == "dessin" else [], {}
            for q in [p, *self.memes_images(p, ancienne, d.get("jumeaux") or [])]:
                remplacements, retires = self.montrer_image(q, depuis(q.fichier, p.fichier, url), largeur, hauteur, str(d.get("alt") or ""))
                par_fichier.setdefault(q.fichier, []).extend(remplacements)
                moins.setdefault(q.fichier, []).extend(retires)
            for rel in images:
                self.ecrire((rel, None, octets))
            g = self.appliquer(par_fichier, {"genre": "image", "nom": p.nom, "de": ancienne[:120] if p.contexte != "dessin" else "dessin", "vers": url[:120]}, images=images, plus=plus, moins=moins)
            return g, url

    def memes_images(self, p, ancienne, jumeaux):
        """Les autres endroits où changer aussi cette image : ceux qui la montrent encore."""
        sortie = []
        for j in jumeaux:
            try:
                q, u = self.place(j["cle"])
            except Refus:
                continue
            if visee(q.fichier, html.unescape(u[q.debut:q.fin])) == visee(p.fichier, ancienne) and (q.fichier, q.debut) not in {(x.fichier, x.debut) for x in (p, *sortie)}:
                sortie.append(q)
        return sortie

    def montrer_image(self, p, url, largeur, hauteur, alt):
        """Ce qui se réécrit à cet endroit pour que la nouvelle image se voie vraiment : son adresse, la hauteur réservée, et les variantes par taille d'écran, qui montreraient encore l'ancienne. Rend (remplacements, balises retirées)."""
        t, suffixe, elements = self.lire(p.fichier)[0], Path(p.fichier).suffix.lower(), self.elements(p.fichier) if Path(p.fichier).suffix.lower() in BALISES else []
        if p.contexte == "dessin":
            e = next(e for e in elements if e.debut == p.debut)
            boite = "".join(f' {x}="{t[slice(*e.attributs[x][:2])]}"' for x in ("class", "width", "height", "id") if x in e.attributs and e.attributs[x][2] is not None)
            return [(p.debut, p.fin, f'<img src="{html.escape(url)}" alt="{html.escape(alt)}"{boite} style="object-fit: contain">')], [x.balise for x in elements if p.debut <= x.debut < p.fin]
        if p.contexte == "css adresse":
            return [(p.debut, p.fin, url.replace("'", "%27").replace('"', "%22").replace(")", "%29"))], []
        r, retires = [(p.debut, p.fin, ecrit(p.contexte, url, True))], []
        e = next((e for e in elements if e.debut <= p.debut and p.fin <= e.ouvre), None) if p.contexte.startswith("attribut") else None
        debut = e.debut if e else t.rfind("<", 0, p.debut)
        fin = e.ouvre if e else t.find(">", p.fin)
        if re.match(r"<img\b", t[max(0, debut):debut + 5], re.I) and ">" not in t[debut:p.debut].replace("=>", ""):
            zone = debut
            if x := re.search(r"<picture\b[^<>]*>(?:\s*<source\b(?:[^<>]|=>)*>)+\s*$", t[max(0, debut - 3000):debut], re.I):
                zone = debut - len(x[0])
            if VARIANTES_CALCULEES.search(t[zone:fin]):
                raise Refus("Le programme calcule plusieurs tailles de cette image : la nouvelle ne se verrait pas partout. À demander à Claude, en bas du panneau.")
            if not e:  # dans un programme, retirer un texte se remarquerait : les variantes reçoivent la nouvelle adresse
                r += [(zone + m.start(1), zone + m.end(1), url) for m in re.finditer(r"\ssrcset\s*=\s*\{?\s*[\"'`]([^\"'`]+)", t[zone:fin], re.I)]
        if e and suffixe in PAGES:
            if largeur and hauteur and all(re.fullmatch(r"\d+", t[slice(*e.attributs.get(x, (0, 0))[:2])]) for x in ("width", "height")):
                a, b, _ = e.attributs["height"]
                r.append((a, b, str(max(1, round(int(t[slice(*e.attributs["width"][:2])]) * hauteur / largeur)))))  # la page garde la bonne place avant que l'image arrive
        elif largeur and hauteur and p.nom == "attribut:src" and (h := hauteur_ecrite(t, p.debut, hauteur / largeur)):
            r.append(h)
        if e:
            for x in ("srcset", "sizes"):
                if x in e.attributs and e.attributs[x][2] is not None:
                    a, b, g = e.attributs[x]
                    r.append((re.search(rf"\s+{x}\s*=\s*[\"']?$", t[e.debut:a], re.I).start() + e.debut, b + len(g), ""))
            if e.parent and e.parent.balise == "picture":
                retires = [x.balise for x in e.parent.enfants if x.balise == "source"]
                r += [(x.debut, x.fin, "") for x in e.parent.enfants if x.balise == "source"]
        return r, retires

    def dossier_images(self, p, ancienne):
        """(dossier du projet, début de l'adresse à écrire) pour la nouvelle image : à côté de l'ancienne, sinon dans images/."""
        chemin, _, nom = ancienne.split("?")[0].rpartition("/")
        if nom and p.contexte != "dessin" and not re.match(r"[a-z][\w+.-]*:|//", ancienne):
            base = Path(p.fichier).parent
            for d in ([x / chemin.lstrip("/") for x in self.departs()] if ancienne[0] == "/" else [base / chemin, Path(self.page or "").parent / chemin, Path("public") / chemin]):
                rel = os.path.normpath(d.as_posix()).replace(os.sep, "/")
                if not rel.startswith("..") and (self.racine / rel / urllib.parse.unquote(nom)).is_file():
                    return rel, chemin + "/" if chemin or ancienne[0] == "/" else ""
            seul = [x for x in self.racine.rglob(glob_sur(urllib.parse.unquote(nom))) if not {"node_modules", ".git", ".fondateur"} & set(x.relative_to(self.racine).parts)]
            if len(seul) == 1:
                return seul[0].parent.relative_to(self.racine).as_posix(), chemin + "/" if chemin else ""
        if self.adresse and (self.racine / "public").is_dir():
            return "public/images", "/images/"
        base = Path(p.fichier).parent
        existant = next((d for d in ("images", "img", "assets/images", "assets/img", "assets") if (self.racine / base / d).is_dir()), "images")
        return (base / existant).as_posix(), existant + "/"


# --- Petites conversions
LANGUES = set("ar bg bn br ca cs cy da de el en es et eu fa fi fr ga gl he hi hr hu id is it ja ko lb lt lv mt nb nl nn no oc pl pt ro ru sk sl sq sr sv th tr uk vi zh".split())
REPERES = re.compile(r"""//[^\n]*|/\*.*?\*/|"((?:[^"\\\n]|\\.)*)"|'((?:[^'\\\n]|\\.)*)'|`(?:[^`\\]|\\.)*`|([\w$]+)|([{}\[\]():,;])""", re.S)


def cles_autour(t, i):
    """Les clés qui mènent à cet endroit d'un programme ou d'un dictionnaire : « fr », « hero », « titre »."""
    pile, nom, cle = [], "", ""
    for m in REPERES.finditer(t, max(0, t.rfind("<script", 0, i)) if t[:200].lstrip()[:1] == "<" else 0, i):
        signe = m[4]
        if not signe:
            nom = m[1] or m[2] or m[3] or ""
        elif signe == ":":
            cle = nom
        else:
            if signe in "{[(":
                pile.append(cle)
            elif signe in "}])" and pile:
                pile.pop()
            cle = nom = ""
    return [x for x in pile if x] + [cle] * bool(cle)


def langue_de(fichier, cles):
    """La langue que disent le nom du fichier ou les clés : « lang/fr.json », « messages.en.json », « fr: { … } ». Vide si rien ne la dit."""
    *dossiers, nom = fichier.split("/")
    for x in [*cles, *(m[1] for m in [re.search(r"(?:^|[._-])([a-z]{2}(?:[-_][a-z]{2,4})?)$", nom.rpartition(".")[0], re.I)] if m), *reversed(dossiers)]:
        if (m := re.fullmatch(r"([a-z]{2})(?:[-_][a-z]{2,4})?", x, re.I)) and m[1].lower() in LANGUES:
            return m[1].lower()
    return ""


def norme_douce(t):
    """Texte montré dans un champ : les retours à la ligne du code n'en sont pas à l'écran, les espaces insécables restent."""
    return re.sub(r"[ \t\r\n\f]+", " ", t).strip(" ")


def sans_gabarit(t):
    """« {% block titre %}{{ nom }} | Miel{% endblock %} » : ce que le serveur calcule n'est pas un texte."""
    return re.sub(r"\{\{.*?\}\}|\{[%#].*?[%#]\}|<[%?].*?[%?]>", " ", t, flags=re.S)


def ascendants(e):
    while e := e.parent:
        yield e


def glob_sur(nom):
    return re.sub(r"([\[\]*?])", r"[\1]", nom)


def nettoyer(nom):
    """« Photo d'été.JPG » → « photo-d-ete »."""
    nom = unicodedata.normalize("NFD", Path(nom.replace("\\", "/")).stem).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", nom).strip("-")[:60] or "image"


def libre(dossier, nom, suffixe):
    k = 1
    while (dossier / f"{nom}{'' if k == 1 else f'-{k}'}{suffixe}").exists():
        k += 1
    return f"{nom}{'' if k == 1 else f'-{k}'}{suffixe}"


def genre_image(o):
    """Extension d'après le contenu, jamais d'après le nom. Un SVG n'est accepté que sans script ni ressource extérieure."""
    for debut, suffixe in IMAGES.items():
        if o.startswith(debut):
            return suffixe
    if o[:4] == b"RIFF" and o[8:12] == b"WEBP":
        return ".webp"
    if o[4:12] in (b"ftypavif", b"ftypavis"):
        return ".avif"
    if re.match(rb"(?:\xef\xbb\xbf)?\s*(?:<\?xml[^>]*>\s*)?(?:<!--.*?-->\s*)*(?:<!DOCTYPE svg[^>\[]*>\s*)?<svg[\s>]", o, re.S | re.I):
        if re.search(rb"<script|<foreignObject|\son\w+\s*=|javascript:|<!ENTITY|(?:href|src)\s*=\s*[\"']\s*(?!#|data:image/)", o, re.I):
            raise Refus("Ce dessin SVG contient un programme ou un lien extérieur. Il faut l'enregistrer en PNG d'abord.")
        return ".svg"
    raise Refus("Ce fichier n'est pas une image PNG, JPEG, WebP, AVIF, GIF ou SVG.")


VARIANTES_CALCULEES = re.compile(r"\s(?::|v-bind:)srcset\s*=|\ssrcset\s*=\s*\{(?!\s*(?:\"[^\"]*\"|'[^']*'|`[^`$]*`)\s*\})", re.I)


def hauteur_ecrite(t, debut, rapport):
    """Dans du React, du Vue, du Svelte… : la hauteur écrite à côté de l'image, avec celle qui garde ses proportions. Suit aussi « import photo from … »."""
    a = t.rfind("<", 0, debut)
    if m := re.search(r"\bimport\s+(\w+)\s+from\s+[\"']$", t[:debut]):
        x = re.search(rf"<[\w.]+\s(?:[^<>]*\s)?:?src=[{{\"']+{m[1]}(?:\.src)?[}}\"']+", t)
        a = x.start() if x else -1
    b = t.find(">", max(a, debut if not m else a))
    if a < 0 or b < 0 or not re.match(r"<(?:\w+\.)?(?:img|image)\b", t[a:a + 30], re.I):
        return None
    largeur, haut = (re.search(rf"\s:?{n}=[{{\"']+\s*(\d+)\s*[}}\"']+", t[a:b]) for n in ("width", "height"))
    return (a + haut.start(1), a + haut.end(1), str(max(1, round(int(largeur[1]) * rapport)))) if largeur and haut else None


def adresse(v):
    """« 06 39 98 12 34 » devient un numéro à toucher, « moi@fleurs.example » un message, « www.fleurs.example » une adresse complète."""
    v = v.strip()
    if re.fullmatch(r"\+?[\d\s().-]{8,20}", v) and len(re.sub(r"\D", "", v)) >= 8:
        return "tel:" + re.sub(r"[^\d+]", "", v)
    if re.fullmatch(r"[^\s@/:]+@[^\s@/:]+\.[a-zA-Z]{2,}", v):
        return "mailto:" + v
    if re.match(r"(?:[\w-]+\.)+(?!(?:html?|php|pdf|png|jpe?g|webp|avif|gif|svg|css|m?js|json|xml|txt|csv|zip|docx?|xlsx?|pptx?|od[tsp]|rtf|rss|atom|ics|vcf|epub|heic|mov|webm|ogg|wav|webmanifest|aspx?|jsp)(?:[/?#]|$))[a-z]{2,}(?:[/?#:]|$)", v, re.I):
        return "https://" + v
    if re.match(r"\s*(?:javascript|data|vbscript|file)\s*:", v, re.I) or re.search(r"[\s<>\"]", v):
        raise Refus("Ce n'est pas une adresse : il faut une adresse web, un e-mail, un numéro ou une page du site.")
    return v


# --- Numéros et e-mails : écrits à plusieurs endroits et sous plusieurs formes, ils doivent dire partout la même chose.
ECART = r"(?:[ \t.()/\u00a0\u202f\u2009-]|&nbsp;|&#(?:160|8239);)"
NUMERO = re.compile(rf"(?:(?<=wa\.me/)|(?<=phone=)|(?<![\w.,/+&#-]))(?:\+{ECART}?)?\(?\d(?:{ECART}{{0,3}}\d){{6,15}}(?!\w|[.,/-]\d)")
FRANCAIS = re.compile(rf"0[1-9]({ECART}?)\d\d(?:\1\d\d){{3}}")
COURRIEL = re.compile(r"(?<![\w.+%-])[\w.+%-]+@[\w-]+(?:\.[\w-]+)*\.[a-zA-Z]{2,}(?![\w@-])")
INDICATIF = re.compile(r"1|7|2[07]|3[0-469]|4[013-9]|5[1-8]|6[0-6]|8[1246]|9[0-58]|\d{3}")  # indicatifs de pays, à un, deux ou trois chiffres
AUTOUR = re.compile(r"""<([a-zA-Z][\w.]*)(?=\s)[^<]*?\shref\s*=\s*\{?\s*["'`](tel|mailto):([^"'`{}?;]+)["'`?;](?:(?!</\1\b|<a\s).)*\Z""", re.S | re.I)


def reperer(texte):
    """Les numéros et les e-mails d'un texte, dans l'ordre : [(début, fin, « tel » ou « mail »)]."""
    return sorted([(m.start(), m.end(), "mail") for m in COURRIEL.finditer(texte)] + [(m.start(), m.end(), "tel") for m in NUMERO.finditer(texte)])


def noyau(n, pays=""):
    """(indicatif, chiffres) : « 05 36 49 45 67 », « +33 (0)5 36 49 45 67 » et « 0033536494567 » sont le même numéro."""
    c = re.sub(r"&#?\w+;|\(0\)|\D", "", n)
    if "+" in n or c.startswith("00"):
        c = c if "+" in n else c[2:]
        pays = INDICATIF.match(c)[0] if INDICATIF.match(c) else ""
    return pays, c[len(pays):].lstrip("0")


def meme(a, b, genre):
    """Le même numéro, le même e-mail ? Rend l'indicatif sous lequel « b » est écrit, vide s'il n'en a pas ; None si ce n'est pas le même."""
    if genre == "mail":
        return "" if a.lower() == b.lower() else None
    (p, x), (q, y) = noyau(a), noyau(b)
    if x == y and (p == q or not p or not q):
        return q
    devant = y[:-len(x)] if x and not q and y.endswith(x) else ""  # wa.me/33536494567 : l'indicatif, sans « + »
    return devant if devant and INDICATIF.fullmatch(devant) and p in ("", devant) else None


def redire(forme, neuf, pays=""):
    """Le nouveau numéro, écrit comme l'ancien l'était à cet endroit : avec son indicatif, avec ses espaces. None tant qu'il est incomplet."""
    (pays, vieux), (autre, n) = noyau(forme, pays), noyau(neuf)
    colle = not re.search(r"[^\d+]", forme)
    if len(n) < (len(vieux) if autre in ("", pays or "33") else 7):
        return None
    if pays:
        zero = "0" * re.sub(r"&#?\w+;|\(0\)|\D", "", forme).startswith(("00" + pays + "0", pays + "0"))  # l'Italie garde le sien
        c = "00" * forme.startswith("00") + (autre or pays) + zero + n
    elif autre and not (autre == "33" and forme.lstrip("(").startswith("0")):
        return "+" + autre + n if colle else neuf.strip()
    else:
        c = "0" + n if autre else re.sub(r"\D", "", neuf)
    morceaux = re.split(r"(&#?\w+;|\(0\)|\d)", forme)
    if sum(x.isdigit() for x in morceaux) == len(c):
        suite = iter(c)
        return "".join(next(suite) if x.isdigit() else x for x in morceaux)
    return "+" * ("+" in forme) + c if colle else neuf.strip() if bool(autre) == bool(pays) else f"+{autre or pays} {re.sub(r'^[(]?0', '', neuf.strip())}" if pays else c


CALCULE = re.compile(r"""\$?\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\}|<[?%].*?(?:[?%]>|\Z)|["'`]\s*\+.*?(?:\+\s*["'`]|\Z)""", re.S)


def valeur_ecrite(nom, balise):
    """Un attribut tel que le code l'écrit : « L'équipe », « Photo de ${nom} » ; « {} » quand le programme le calcule ou qu'il n'est pas là."""
    m = re.search(rf"""(?<![\w.$-])(:|v-bind:)?{nom}\s*=\s*(?:\{{\s*((?:[^{{}}]|\{{[^{{}}]*\}})*?)\s*\}}|\\?(["'])(.*?)\\?\3)""", balise, re.S | re.I)
    if not m:
        return "{}"
    v = m[4] if m[2] is None else m[2]
    if m[1] or m[2] is not None:  # une expression : « 'Photo de ' + nom »
        v = v[1:-1] if re.fullmatch(r"([\"'`])(?:\\.|(?!\1).)*\1", v, re.S) else v[1:] if re.match(r"([\"'`])(?:\\.|(?!\1).)*\1\s*\+", v, re.S) else "{}"
    return v


def se_lit(contexte, code, vu):
    """Ce passage du code peut-il donner ce texte à l'écran ? Ses parties calculées valent n'importe quoi, les autres s'y suivent dans l'ordre. None si tout est calculé."""
    code = BALISE_CALCULEE.sub(lambda m: "{}" if m[0][1] in "?%" or re.match(r"[A-Z]|[a-z]+-", m[2] or "") else "", re.sub(r"([\"'`])\s*\+\s*[\"'`]", "", code))
    texte, i = re.sub(r"[\s\\]+", "", vu), 0
    morceaux = [re.sub(r"[\s\\]+", "", lu(contexte, x)) for x in CALCULE.split(code)]
    if len(morceaux) == 1:
        return morceaux[0][:150] == texte[:150]
    for rang, x in enumerate(morceaux):
        j = texte.find(x, i)
        if j < 0 or j and not rang:
            return bool(rang and len(vu) > 280)  # un long texte n'est transmis qu'en partie
        i = j + len(x)
    return any(morceaux) or None


def visee(fichier, v):
    """Ce que désigne une adresse écrite dans ce fichier, quel que soit le dossier d'où on la lit."""
    m = LOCALE.fullmatch(v := v.strip())
    return posixpath.normpath(posixpath.join("/", posixpath.dirname(fichier), m[1])) + m[2] if m else v


def depuis(fichier, de, v):
    """La même adresse, écrite dans une autre page : « logo.png » dans l'accueil est « ../logo.png » dans blog/article.html."""
    a, b = posixpath.dirname(fichier), posixpath.dirname(de)
    m = LOCALE.fullmatch(v) if a != b else None
    return posixpath.relpath(posixpath.join("/", b, m[1]), "/" + a) + "/" * m[1].endswith("/") + m[2] if m else v


def ecrire_couleur(valeur, avant):
    """Une couleur vérifiée, écrite dans la forme de celle qu'elle remplace quand cette forme compte."""
    m = re.fullmatch(r"#([0-9a-fA-F]{6})([0-9a-fA-F]{2})?", valeur.strip())
    if not m:
        raise Refus("Cette couleur n'est pas comprise.")
    r, v, b = (int(m[1][i:i + 2], 16) for i in (0, 2, 4))
    if x := TRIPLET.match(avant):
        if x[1] is None:
            return f"{r}, {v}, {b}" if "," in avant else f"{r} {v} {b}"
        h, l, s = colorsys.rgb_to_hls(r / 255, v / 255, b / 255)
        return f"{h * 360:.4g} {s * 100:.4g}% {l * 100:.4g}%"
    if m[2]:
        return f"#{m[1]}{m[2] if m[2].lower() != 'ff' else ''}".lower()
    # La transparence d'origine reste : « / 40% », « , 0.4) » ou les deux derniers chiffres d'un #rrggbbaa
    if x := re.search(r"/\s*([\d.]+%?)\s*\)$", avant) or avant.count(",") == 3 and re.search(r",\s*([\d.]+%?)\s*\)$", avant):
        return f"rgb({r} {v} {b} / {x[1]})"
    if x := re.fullmatch(r"#(?:[0-9a-f]{6}([0-9a-f]{2})|[0-9a-f]{3}([0-9a-f]))", avant, re.I):
        return f"#{m[1]}{x[1] or x[2] * 2}".lower()
    return "#" + m[1].lower()


def reporter(de, vers, actuel, fichier):
    """Refait à l'envers un changement dans un fichier qui a bougé depuis, passage par passage, chacun retrouvé avec ce qui l'entoure."""
    for a, b, c, d in reversed(ecarts(de, vers)):
        for marge in (60, 25, 10, 4):
            bloc, neuf = de[max(0, a - marge):b + marge], de[max(0, a - marge):a] + vers[c:d] + de[b:b + marge]
            if len(bloc) >= 10 and unique(de, bloc) and unique(actuel, bloc):
                actuel = actuel.replace(bloc, neuf)
                break
        else:
            raise Refus("Ce passage de {f} a changé depuis : il reste comme il est. Un nouvel appui passe au changement suivant.", f=fichier)
    return actuel


def trous(parts, texte):
    """Ce que valent les parties calculées (None) d'une phrase dans ce texte, ou None. Chaque partie fixe est cherchée après la précédente, sans retour en arrière : le temps reste court, même pour un long texte."""
    valeurs, i, trou = [], 0, 0
    for rang, fixe in enumerate(parts):
        if fixe is None:
            trou += 1
            continue
        motif = re.compile(r"\s*".join(map(re.escape, re.split(r"\s+", fixe))) + (r"\Z" if rang == len(parts) - 1 else ""))
        m = motif.search(texte, i) if trou else motif.match(texte, i)
        if not m:
            return None
        valeurs += [""] * (trou - 1) + [texte[i:m.start()]] * (trou > 0)
        i, trou = m.end(), 0
    if not trou and i < len(texte):
        return None
    return valeurs + [""] * (trou - 1) + [texte[i:]] * (trou > 0)


def ecarts(de, vers):
    """Les passages qui diffèrent, dans l'ordre : [(début, fin, début, fin)]. Deux passages proches n'en font qu'un : l'un entoure l'autre."""
    x, y, liste = de.splitlines(True), vers.splitlines(True), []
    px, py = ([0, *itertools.accumulate(map(len, lignes))] for lignes in (x, y))
    for genre, i1, i2, j1, j2 in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes():
        if genre != "equal":
            a, b, c, d = px[i1], px[i2], py[j1], py[j2]
            k = len(os.path.commonprefix([de[a:b], vers[c:d]]))
            a, c = a + k, c + k
            k = len(os.path.commonprefix([de[a:b][::-1], vers[c:d][::-1]]))
            b, d = b - k, d - k
            if liste and a - liste[-1][1] <= 125:
                liste[-1] = (liste[-1][0], b, liste[-1][2], d)
            else:
                liste.append((a, b, c, d))
    return liste


NOMS_GENRES = {"texte": "texte", "couleur": "couleur", "taille": "taille", "police": "police", "lien": "lien", "image": "image", "nom": "nom", "supprimer": "bloc supprimé", "dupliquer": "bloc recopié", "monter": "bloc monté", "descendre": "bloc descendu"}


def nom_coupe(ancien, f, ligne):
    return f"NON ÉCRIT : {f}, ligne {ligne} : le nom « {ancien} » y est écrit en deux morceaux ; à changer à la main"


def ligne_bilan(g):
    ou = " et ".join(f"{f}, ligne {x['ligne']}" for f, x in list(g["fichiers"].items())[:3]) + (f" et {len(g['fichiers']) - 3} autres fichiers" if len(g["fichiers"]) > 3 else "")
    nom = f" {g['nom']}" if g["genre"] in ("couleur", "taille", "police") and g["nom"] else ""
    return f"- {'complété partout' if g['genre'] == 'nom' and g['de'][:1] == '[' else NOMS_GENRES.get(g['genre'], g['genre'])}{nom}, {ou} : " + " → ".join("photo écrite dans la page" if x.startswith("data:") else f"« {norme(x)[:160].replace('`', chr(39))} »" for x in (g["de"], g["vers"]) if x)


# --- La fenêtre : un serveur pour elle, un autre pour la page montrée. Deux origines : un programme de la page ne peut pas écrire dans le code.
GENRES = {".html": "text/html; charset=utf-8", ".htm": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".mjs": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
          ".json": "application/json; charset=utf-8", ".webmanifest": "application/manifest+json; charset=utf-8", ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
          ".webp": "image/webp", ".avif": "image/avif", ".gif": "image/gif", ".ico": "image/x-icon", ".woff2": "font/woff2", ".woff": "font/woff", ".ttf": "font/ttf", ".otf": "font/otf", ".mp4": "video/mp4",
          ".webm": "video/webm", ".mp3": "audio/mpeg", ".wasm": "application/wasm", ".pdf": "application/pdf", ".txt": "text/plain; charset=utf-8", ".xml": "application/xml"}
COUPES = {"content-security-policy", "content-security-policy-report-only", "x-frame-options", "transfer-encoding", "connection", "keep-alive", "content-length", "content-encoding", "strict-transport-security", "cross-origin-resource-policy"}


def dossier_seance(projet):
    """Dossier privé de la séance, hors du projet : les serveurs de développement surveillent le projet et recommenceraient sans fin."""
    qui = getattr(os, "getuid", lambda: 0)()
    d = Path(tempfile.gettempdir()) / f"fondateur-retouches-{qui}-{hashlib.sha256(str(Path(projet).resolve()).encode()).hexdigest()[:12]}"
    d.mkdir(mode=0o700, exist_ok=True)
    if d.is_symlink() or hasattr(os, "getuid") and d.stat().st_uid != qui:
        raise Refus("{f} appartient à un autre compte.", f=d)
    return d


class Seance:
    def __init__(self, atelier, langue):
        self.atelier, self.langue, self.cle = atelier, langue, secrets.token_urlsafe(24)
        self.cle_page, self.ouverte = secrets.token_urlsafe(24), False
        self.dossier = dossier_seance(atelier.racine)
        self.nouvelles, self.signal, self.fin = [], threading.Condition(), threading.Event()
        self.avant = (atelier.dossier / "bilan.md").is_file()  # retouches d'une autre fois
        self.clients, self.vue, self.partie = 0, False, None
        self.demandes, self.adresse, self.origine, self.origine_page, self.depart, self.nee = [], "", "", "", "/", time.time()
        for n in ("nouvelles.jsonl", "lu"):
            (self.dossier / n).unlink(missing_ok=True)

    def se_ferme(self):
        """Vide son adresse sans l'enlever : une relance à cet instant attend la fin de cette séance, au lieu de la croire ouverte."""
        (self.dossier / "vivante").write_text("", encoding="utf-8")

    def dire(self, **nouvelle):
        """Prévient la fenêtre."""
        with self.signal:
            self.nouvelles.append(nouvelle)
            self.signal.notify_all()

    def raconter(self, phrase):
        """Prévient Claude : une ligne sur la sortie, et dans le fichier que lit « attendre »."""
        with open(self.dossier / "nouvelles.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(phrase, ensure_ascii=False) + "\n")
        try:
            print(phrase, flush=True)
        except OSError:  # Claude Code s'est fermé entre-temps : le bilan reste dans le projet
            pass

    def demander(self, d):
        """Ce que la fenêtre ne sait pas faire part au registre des demandes : la conversation le reçoit et le traite."""
        texte = norme(str(d.get("texte", "")))[:4000]
        if len(texte) < 2:
            raise Refus("Il manque la demande.")
        sur = norme(str(d.get("sur", "")).translate(str.maketrans("()", "[]")))[:300]
        demande = texte + (f" (montré dans la fenêtre : {sur})" if sur else "")
        r = subprocess.run([sys.executable, "-I", str(ICI / "relais.py"), "demande", str(self.atelier.racine)], input=f"pour: PDG\ngenre: changement\ndemande: {demande}".encode(), capture_output=True, timeout=60)
        m = re.match(r"(M\d+)", r.stdout.decode("utf-8", "replace"))
        if not m:
            raise Refus("La demande n'a pas pu être notée. Il faut l'écrire dans la conversation.")
        self.raconter(f"DEMANDE {m[1]} : {demande}")
        self.relever()
        return {"n": m[1], "liste": self.demandes}

    def relever(self):
        """Où en est chaque demande, d'après le registre."""
        try:
            if str(ICI) not in sys.path:  # « python3 -I » ne cherche pas dans le dossier du programme
                sys.path.append(str(ICI))
            sys.dont_write_bytecode = True  # rien ne s'écrit dans le dossier du plug-in
            import relais
            toutes = relais.demandes_de(self.atelier.racine)
            liste = []
            for x in toutes[-30:]:
                close, ou, _ = relais.issue_demande(x)
                texte, _, sur = x["demande"].partition(" (montré dans la fenêtre : ")
                liste.append({"n": x["n"], "texte": texte[:300], "faite": close, "etat": ou[:200]})
        except (OSError, ValueError, AttributeError):
            return
        if liste != self.demandes:
            self.demandes = liste
            self.dire(genre="demandes", liste=liste)

    def surveiller(self):
        """Voit ce que Claude change pendant que la fenêtre est ouverte, et si la fenêtre est encore là."""
        a, avant, registre, attente = self.atelier, None, None, set()
        try:
            a.relever_donnees()
        except (OSError, Refus):
            pass
        while not self.fin.is_set():
            debut = time.time()
            try:
                os.utime(self.dossier / "vivante")
                actuels = {}
                for f in a.fichiers():
                    s = (a.racine / f).stat()
                    actuels[f] = (s.st_mtime_ns, s.st_size)
                if avant is not None and actuels != avant:
                    changes = [f for f in actuels.keys() | avant.keys() if actuels.get(f) != avant.get(f)]
                    with a.verrou:  # un fichier que la fenêtre est en train d'écrire n'est pas un changement de Claude
                        attente |= {f for f in changes if f not in actuels or (a.lire(f) or ("", ""))[1] != a.ecrits.get(f)}
                elif attente:  # plus rien ne bouge depuis un tour : Claude a fini d'écrire, la page se recharge une seule fois
                    self.dire(genre="fichiers", liste=sorted(attente)[:20])
                    attente = set()
                avant = actuels
                f = a.racine / ".fondateur" / "demandes.md"
                r = f.stat().st_mtime_ns if f.is_file() else None
                if r != registre:
                    registre = r
                    self.relever()
                if (self.dossier / "rouvrir").exists():
                    (self.dossier / "rouvrir").unlink()
                    ouvrir(self.adresse)
            except OSError:
                pass
            if self.vue and not self.clients and self.partie and time.time() - self.partie > 12:
                self.fin.set()
            if not self.vue and time.time() - self.nee > PATIENCE:
                self.fin.set()
            self.fin.wait(max(0.6, 4 * (time.time() - debut)))


class Guichet(http.server.BaseHTTPRequestHandler):
    protocol_version, server_version, sys_version, timeout = "HTTP/1.1", "retoucher", "", 120

    def log_message(self, *_):
        pass

    def rendre(self, code, corps=b"", genre="application/json; charset=utf-8", entetes=()):
        corps = json.dumps(corps, ensure_ascii=False).encode() if isinstance(corps, (dict, list)) else corps.encode() if isinstance(corps, str) else corps
        self.send_response(code)
        for n, v in (("Content-Type", genre), ("Content-Length", str(len(corps))), ("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff"), ("Referrer-Policy", "same-origin"), *entetes):
            self.send_header(n, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(corps)

    def de_la_maison(self, ailleurs=False):
        """Refuse une page d'internet qui viserait ce programme : autre nom d'hôte, ou requête venue d'un autre site."""
        port = self.server.server_address[1]
        if self.headers.get("Host", "") in (f"127.0.0.1:{port}", f"localhost:{port}") and (ailleurs or self.headers.get("Sec-Fetch-Site") != "cross-site"):
            return True
        self.close_connection = True
        self.rendre(403, "Refusé.", "text/plain; charset=utf-8")
        return False

    def corps(self, limite):
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = -1
        if not 0 <= n <= limite:
            self.close_connection = True
            raise Refus("C'est trop lourd : 15 Mo au plus pour une image.")
        return self.rfile.read(n)


class Bureau(Guichet):
    """La fenêtre et ses gestes. Tout demande la clé tirée au lancement."""
    def do_GET(self):
        s, u = self.server.seance, urllib.parse.urlsplit(self.path)
        if not self.de_la_maison(ailleurs=u.path == "/"):  # un éditeur affiche parfois la fenêtre depuis une page à lui : la clé suffit alors
            return
        cle = urllib.parse.parse_qs(u.query).get("cle", [""])[0] or self.headers.get("X-Cle", "")
        if not secrets.compare_digest(cle.encode(), s.cle.encode()):
            return self.rendre(403, "Cette adresse n'est plus valable. Demande à Claude de rouvrir la fenêtre.", "text/plain; charset=utf-8")
        if u.path == "/":
            sel = secrets.token_urlsafe(12)
            page = fenetre(s.langue, sel, {"cle": s.cle, "origine": s.origine_page, "page": s.cle_page, "depart": s.depart})
            regles = f"default-src 'none'; script-src 'nonce-{sel}'; style-src 'nonce-{sel}'; img-src 'self' data: blob: {s.origine_page}; connect-src 'self'; frame-src {s.origine_page}; base-uri 'none'; form-action 'none'"
            return self.rendre(200, page, "text/html; charset=utf-8", [("Content-Security-Policy", regles)])
        if u.path == "/suivre":
            return self.suivre(s)
        if u.path == "/etat":
            return self.repondre(lambda: etat(s, urllib.parse.parse_qs(u.query).get("url", [None])[0]))
        self.rendre(404, {"erreur": "Inconnu."})

    def suivre(self, s):
        self.close_connection = True
        self.send_response(200)
        for n, v in (("Content-Type", "text/event-stream; charset=utf-8"), ("Cache-Control", "no-store"), ("X-Accel-Buffering", "no")):
            self.send_header(n, v)
        self.end_headers()
        with s.signal:
            s.clients, s.vue, rang = s.clients + 1, True, len(s.nouvelles)
        try:
            self.wfile.write(b": ouvert\n\n")
            while not s.fin.is_set():
                with s.signal:
                    s.signal.wait_for(lambda: len(s.nouvelles) > rang, timeout=2)
                    lot, rang = s.nouvelles[rang:], len(s.nouvelles)
                self.wfile.write("".join(f"data: {json.dumps(x, ensure_ascii=False)}\n\n" for x in lot).encode() or b": la\n\n")
                self.wfile.flush()
        except OSError:
            pass
        finally:
            with s.signal:
                s.clients -= 1
                s.partie = time.time()

    def do_POST(self):
        if not self.de_la_maison():
            return
        s = self.server.seance
        if not secrets.compare_digest(self.headers.get("X-Cle", "").encode(), s.cle.encode()) or self.headers.get("Origin", "") not in (f"http://{self.headers['Host']}", ""):
            self.close_connection = True
            return self.rendre(403, {"erreur": "Refusé."})
        def faire():
            fait = self.geste(s, self.path.strip("/"))
            if "gestes" in fait and not fait.get("rien"):  # écrit pour de bon : les autres onglets de la fenêtre se relisent
                s.dire(genre="ailleurs", de=self.headers.get("X-Onglet", ""))
            return fait
        self.repondre(faire)

    def geste(self, s, nom):
        a = s.atelier
        if nom == "image":
            octets = self.corps(TAILLE_IMAGE)
            geste, url = a.image(json.loads(urllib.parse.unquote(self.headers.get("X-Infos", "{}"))), octets)
            return resultat(a, geste, url=url, recharger=True)
        d = json.loads(self.corps(2 * TAILLE_IMAGE if nom == "quoi" else 400_000) or b"{}")  # l'adresse d'une photo écrite dans la page, c'est la photo entière
        if nom == "quoi":
            return a.quoi(d)
        if nom == "changer":
            return resultat(a, a.ecrire_champ(d))
        if nom == "ici":
            return resultat(a, a.style_ici(d))
        if nom == "bloc":
            geste, n = a.bloc(d)
            return resultat(a, geste, n=n, recharger=True)
        if nom == "nom":
            r = a.renommer(d.get("ancien", ""), d.get("neuf", ""), bool(d.get("essai")))
            return {**r, **(resultat(a, a.journal[-1], recharger=True) if r.get("fait") else {})}
        if nom in ("annuler", "refaire"):
            return resultat(a, a.annuler(-1 if nom == "annuler" else 1), recharger=True)
        if nom == "demande":
            return s.demander(d)
        if nom == "libre":  # le navigateur ne garde pas la clé de la page : elle se lira sans
            s.ouverte = True
            return {}
        if nom == "fermer":
            s.se_ferme()
            threading.Timer(0.3, s.fin.set).start()
            return {"nombre": len(a.journal)}
        raise Refus("Geste inconnu.")

    def repondre(self, faire):
        try:
            self.rendre(200, faire())
        except Refus as e:
            self.rendre(409 if e.relire else 422, {"erreur": e.dire(self.server.seance.langue), "relire": e.relire})
        except Exception as e:  # un défaut du programme : la fenêtre reste ouverte et relit la page
            ou = e.__traceback__
            while ou.tb_next:
                ou = ou.tb_next
            print(f"ERREUR {type(e).__name__} : {e} (retoucher.py, ligne {ou.tb_lineno})", file=sys.stderr, flush=True)
            try:
                self.rendre(500, {"erreur": "", "relire": "page"})
            except OSError:
                pass


def fenetre(langue, sel, reglages):
    page = (ICI / "retouche" / "fenetre.html").read_text(encoding="utf-8").replace("__SEL__", sel).replace("__LANGUE__", langue)
    return page.replace("/*__REGLAGES__*/null", json.dumps({**reglages, "langue": langue}, ensure_ascii=False).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))


def etat(s, url=None):
    """Tout ce que la fenêtre montre de la page en cours, hors de l'élément choisi."""
    a = s.atelier
    if (page := a.page_de(url)) and page != a.page:
        a.page = page
    page = a.page if not a.adresse else a.page_de(url)
    if page and not a.lire(page):  # retirée du projet pendant que la fenêtre la montre
        page = a.page = None if a.adresse else a.premiere_page()
    return {**etat_page(a, page), "pages": a.pages() if not a.adresse else [], "demandes": s.demandes, "avant": s.avant, "perimees": a.perimees(), **historique(a)}


def etat_page(a, page):
    t = (a.lire(page) or ("",))[0] if page else ""
    return {"projet": a.racine.name, "page": page, "nom": a.nom_actuel(page), "infos": a.infos_page(page), "style": a.style(page),
            "telephone": bool(re.search(r"<link[^>]+rel=[\"']?manifest|<meta[^>]+mobile-web-app", t, re.I) or re.search(r"(?:^|/)(?:app|application|mobile)/", page or ""))}


def historique(a):
    return {"gestes": [{"genre": g["genre"], "nom": g["nom"], "de": g["de"][:120], "vers": g["vers"][:120], "ou": [[f, x["ligne"]] for f, x in g["fichiers"].items()][:4]} for g in a.journal][-200:], "annuler": sum(not g.get("perdu") for g in a.journal), "refaire": sum(not g.get("perdu") for g in a.refaits)}


def resultat(a, geste, **plus):
    if geste is None:
        return {"rien": True, **historique(a), **plus}
    f, x = next(iter(geste["fichiers"].items()))
    return {"ou": [f, x["ligne"]], "lien": geste.get("lien", ""), **historique(a), **plus}


OUBLIER = """<!doctype html><meta charset="utf-8"><title>…</title><script>(async () => {
  try { localStorage.clear(); sessionStorage.clear(); } catch {}
  try { for (const { name } of await indexedDB.databases()) await new Promise(r => { const d = indexedDB.deleteDatabase(name); d.onsuccess = d.onerror = d.onblocked = r; }); } catch {}
  try { for (const c of await caches.keys()) await caches.delete(c); } catch {}
  location.replace(VERS);
})()</script>"""


class Vitrine(Guichet):
    """La page montrée, telle qu'elle est dans le projet, plus la couche qui repère ce que l'on touche."""
    def servir(self):
        if not self.de_la_maison():
            return
        s, a = self.server.seance, self.server.seance.atelier
        chemin, _, suite = self.path.partition("?")
        jeton = f"fdr{self.server.server_address[1]}={s.cle_page}"
        if chemin == "/__fdr__/entrer":  # la fenêtre donne la clé une fois ; le navigateur la garde dans un cookie, que la page ne peut pas lire
            cle, vers = (urllib.parse.parse_qs(suite).get(x, [""])[0] for x in ("cle", "vers"))
            if secrets.compare_digest(cle.encode(), s.cle_page.encode()) and re.fullmatch(r"/(?![/\\])[!-~]*", vers):
                return self.rendre(302, entetes=[("Location", vers), ("Set-Cookie", jeton + "; Path=/; HttpOnly; SameSite=Strict")])
        if not s.ouverte and jeton not in re.split(r";\s*", self.headers.get("Cookie", "")):
            self.close_connection = True
            phrase = Refus("Cette page se regarde dans la fenêtre de retouche.").dire(s.langue)
            return self.rendre(403, f"<!doctype html><meta charset=utf-8><title>{phrase}</title><p>{phrase}</p><script>parent.postMessage({{retouche:'fermee'}},'{s.origine}')</script>", GENRES[".html"])
        if chemin == "/__fdr__/oublier":  # seule à cette adresse, l'application est fermée : ce qu'elle garde dans le navigateur peut s'effacer
            vers = urllib.parse.parse_qs(suite).get("vers", [""])[0]
            return self.rendre(200, OUBLIER.replace("VERS", json.dumps(vers if re.fullmatch(r"/(?![/\\])[!-~]*", vers) else "/").replace("<", "\\u003c")), GENRES[".html"])
        if chemin == "/__fdr__/couche.js":
            return self.rendre(200, (ICI / "retouche" / "couche.js").read_text(encoding="utf-8").replace("__ORIGINE__", s.origine), GENRES[".js"])
        if a.adresse:
            return self.relayer(a.adresse)
        if self.command not in ("GET", "HEAD"):
            self.corps(60_000_000)
            return self.rendre(405, "Ce projet est montré sans serveur.", "text/plain; charset=utf-8")
        rel = a.servi(self.path)
        if not rel and urllib.parse.unquote(chemin).lstrip("/") in ("", a.page, urllib.parse.unquote(s.depart).lstrip("/")) and (suite := a.premiere_page()):
            a.page, s.depart = suite, "/" + urllib.parse.quote(suite)  # la page montrée a été renommée ou supprimée
            return self.rendre(302, entetes=[("Location", s.depart)])
        if not rel:
            return self.rendre(404, "Cette page n'existe pas dans le projet.", "text/plain; charset=utf-8")
        suffixe = Path(rel).suffix.lower()
        if suffixe in PAGES and a.lire(rel):
            return self.rendre(200, a.numeroter(rel), GENRES[".html"])
        self.fichier(a.chemin(rel), GENRES.get(suffixe) or mimetypes.guess_type(rel)[0] or "application/octet-stream")

    do_GET = do_HEAD = do_POST = do_PUT = do_PATCH = do_DELETE = do_OPTIONS = servir

    def fichier(self, p, genre):
        taille, a, b = p.stat().st_size, 0, None
        if m := re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range", "")):  # une vidéo se lit par morceaux
            a, b = int(m[1]), min(int(m[2] or taille - 1), taille - 1)
            if a > b:
                return self.rendre(416, b"", genre, [("Content-Range", f"bytes */{taille}")])
        with open(p, "rb") as f:
            f.seek(a)
            octets = f.read((b - a + 1) if b is not None else -1)
        self.rendre(206 if b is not None else 200, octets, genre, [("Accept-Ranges", "bytes")] + ([("Content-Range", f"bytes {a}-{b}/{taille}")] if b is not None else []))

    def entetes_relais(self, cible):
        ici = f"http://{self.headers.get('Host')}"
        for n, v in self.headers.items():
            if n.lower() in ("origin", "referer"):
                v = v.replace(ici, f"http://{cible.netloc}", 1)
            if n.lower() == "cookie":
                v = "; ".join(x for x in re.split(r";\s*", v) if not x.startswith(f"fdr{self.server.server_address[1]}="))
            if n.lower() not in ("host", "accept-encoding", "if-none-match", "if-modified-since"):
                yield n, v

    def relayer(self, adresse_cible):
        cible = urllib.parse.urlsplit(adresse_cible)
        if self.headers.get("Upgrade", "").lower() == "websocket":
            return self.tunnel(cible)
        corps = self.corps(60_000_000)
        try:
            c = http.client.HTTPConnection(cible.hostname, cible.port or 80, timeout=90)
            c.request(self.command, self.path, corps or None, {**{n: v for n, v in self.entetes_relais(cible) if n.lower() not in ("connection", "content-length")}, "Host": cible.netloc, "Accept-Encoding": "identity"})
            r = c.getresponse()
        except (OSError, http.client.HTTPException):
            return self.rendre(502, f"Le serveur du projet ne répond pas sur {adresse_cible}.", "text/plain; charset=utf-8")
        entetes = [(n, v.replace(f"{cible.scheme}://{cible.netloc}", "") if n.lower() == "location" else v) for n, v in r.getheaders() if n.lower() not in COUPES]
        if "text/html" in r.getheader("Content-Type", ""):
            page = r.read()
            m = re.search(r"charset=([\w-]+)", r.getheader("Content-Type", ""))
            octets = self.server.seance.atelier.rendue(self.path.split("?")[0], page.decode(m[1] if m else "utf-8", "replace")).encode() if self.command != "HEAD" and page else page
            self.send_response(r.status)
            for n, v in entetes:
                if n.lower() not in ("content-type", "etag", "last-modified"):
                    self.send_header(n, v)
            self.send_header("Content-Type", GENRES[".html"])
            self.send_header("Content-Length", str(len(octets)))
            self.end_headers()
            self.wfile.write(octets)
            return c.close()
        self.send_response(r.status)
        for n, v in entetes:
            self.send_header(n, v)
        self.close_connection = True
        self.send_header("Connection", "close")
        self.end_headers()
        while self.command != "HEAD" and (bout := r.read1(65536)):
            self.wfile.write(bout)
            self.wfile.flush()
        c.close()

    def tunnel(self, cible):
        """Rechargement à chaud des serveurs de développement : la liaison passe telle quelle."""
        self.close_connection = True
        try:
            amont = socket.create_connection((cible.hostname, cible.port or 80), timeout=10)
        except OSError:
            return self.rendre(502, "", "text/plain")
        amont.settimeout(None)
        self.connection.settimeout(None)
        amont.sendall("\r\n".join([self.requestline, f"Host: {cible.netloc}", *(f"{n}: {v}" for n, v in self.entetes_relais(cible)), "", ""]).encode("latin-1"))

        def pousser(de, vers):
            try:
                while bout := de.recv(65536):
                    vers.sendall(bout)
            except OSError:
                pass
            for x in (de, vers):
                try:
                    x.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass
        t = threading.Thread(target=pousser, args=(amont, self.connection), daemon=True)
        t.start()
        pousser(self.connection, amont)
        t.join(5)
        amont.close()


class Serveur(http.server.ThreadingHTTPServer):
    daemon_threads, request_queue_size, allow_reuse_address = True, 64, os.name != "nt"  # sous Windows, réutiliser l'adresse laisserait deux programmes sur le même port

    def __init__(self, guichet, seance, rang):
        port = 20000 + int(hashlib.sha256(str(seance.atelier.racine).encode()).hexdigest()[:8], 16) % 12000 * 2 + rang  # le même à chaque fois : ce que l'application garde sur l'appareil s'y retrouve
        try:
            super().__init__(("127.0.0.1", port), guichet)
        except OSError:
            super().__init__(("127.0.0.1", 0), guichet)
        self.seance = seance

    def handle_error(self, *_):  # un onglet fermé en plein chargement n'est pas une erreur
        if not isinstance(sys.exc_info()[1], OSError):
            super().handle_error(*_)


# --- La page à emporter : quand la fenêtre ne peut pas s'ouvrir chez la personne (téléphone, session dans le cloud, simple conversation).
def seule(o):
    """Écrit une page unique qui contient la fenêtre et la page à retoucher. La personne y choisit, copie un message, et « appliquer » l'écrit dans le code."""
    a, limite = Atelier(Path(o.projet), o.page), 12_000_000
    if not a.page or not a.lire(a.page):
        print(str(a.illisible(a.page)) if a.page else "Aucune page HTML à montrer dans ce projet.", file=sys.stderr)
        return 2
    if m := a_construire(a):
        print(f"{m} doit être construit par son propre serveur : il ne tient pas dans une page seule.", file=sys.stderr)
        return 2
    pages, blocs, taille, poses, ensemble, groupes = [], {}, 0, {}, {}, {}

    def poser(f, d, g, contexte, genre):  # un endroit du code garde la même clé, d'où qu'on le voie
        k = (f, d, genre if contexte == "coordonnee" else "")
        if k not in poses:
            poses[k] = a.poser(f, d, g, contexte, genre)
        return poses[k]
    for rang, (marque, l) in enumerate(a.communs().items()):
        for x in l:
            groupes[x[:2]] = (rang, marque[1] in COMMUNES, l)
    titres, suivie = {p["fichier"]: p["titre"] for p in a.pages()}, a.langue_suivie()
    toutes = [a.page, *(f for f in titres if f != a.page)]
    if len(toutes) > 20:
        print(f"20 pages sur {len(toutes)} dans ce fichier. Pour une autre : --page <chemin>.", file=sys.stderr)
    for f in toutes[:20]:
        a.page = f
        t, cles, textes, reperes = a.lire(f)[0], {"textes": {}, "attributs": {}, "js": {}, "blocs": [], "communs": {}}, {}, a.compares()
        for x in a.liens(f):
            for p in a.passages(x):
                if p.contexte.startswith(("js", "json")) and p.texte and not p.parts:
                    textes.setdefault(p.texte, []).append(p)

        def aussi(cle, e, d, g, contexte, genre, texte):
            """Ce même texte, ce lien ou cette image, sur les autres pages et dans les programmes de celle-ci."""
            rang, partout, l = groupes.get((f, d), (None, False, []))
            l, code = [x for x in l if x[0] != f or partout and x[1] != d], [(p.fichier, p.debut, p.fin, p.contexte, p.genre) for p in a.reecrit(Passage(f, d, g, contexte, genre, texte), e)] if texte in textes else []
            if l or code:
                ensemble[cle] = [poser(*x) for x in l + code]
                ici = bool(code) or any(x[0] == f for x in l)
                cles["communs"][cle] = [rang, len(l + code) if ici else len({x[0] for x in l}), ici, partout or bool(code)]
            suivre(cle, rang)

        def suivre(cle, rang=None):
            """Un numéro ou un e-mail : tous ses autres endroits changent avec lui."""
            x = a.partout({"cle": cle, "jumeaux": [{"cle": k} for k in ensemble.get(cle, [])]}, poser)
            if "endroits" in x:
                ensemble[cle] = [y["cle"] for y in x["jumeaux"]]
                cles["communs"][cle] = [rang, x["endroits"], True, True, True]
        for e in a.elements(f):
            if e.balise in ("script", "style", "title", "head", "html", "meta", "link"):
                continue
            for i, (d, g) in enumerate(e.textes):
                d, g = coeur(t, d, g)
                cles["textes"][f"{e.n}.{i}"] = [cle := poser(f, d, g, CHAMPS.get(e.balise, "html"), "texte"), texte := norme(html.unescape(t[d:g]))]
                aussi(cle, e, d, g, "html", "texte", texte)
            for nom, (d, g, guillemet) in e.attributs.items():
                if guillemet is not None and nom in (LUS | {"href", "src"}):
                    cles["attributs"][f"{e.n}.{nom}"] = cle = poser(f, d, g, "attribut" + guillemet, "attribut:" + nom)
                    aussi(cle, e, d, g, "attribut" + guillemet, "attribut:" + nom, norme(html.unescape(t[d:g])))
            if e.fin is not None and e.parent and e.balise not in ("body", "main"):
                cles["blocs"].append(e.n)
                blocs.setdefault(f, {})[e.n] = [e.debut, e.fin]
        cles["js"] = {k: [{"cle": a.poser(p.fichier, p.debut, p.fin, p.contexte, p.genre), "ou": a.ou(p.fichier, p.debut), "extrait": a.legende(p), "langue": a.langue(p) if suivie else ""} for p in v] for k, v in textes.items() if len(v) <= 6 and k not in reperes}
        cles["modeles"] = [m for x in a.liens(f) for p in a.passages(x) if p.parts and (m := a.modele(p)) and sum(len(y["fixe"].strip()) for y in m["parts"] if y) > 3]
        cles["donnees"] = []
        for x in a.liens(f):
            t = a.lire(x)[0]
            for (d, _), (mots, nombres) in list(a.fiches(x).items())[:600]:
                mots = {m: [a.poser(x, p.debut, p.fin, p.contexte, "texte"), nom_de_donnee(t, p.debut)] for m, p in list(mots.items())[:12] if p and len(m) <= 120 and m not in reperes}
                if mots:
                    cles["donnees"].append({"ou": a.ou(x, d), "mots": mots, "nombres": [[v, a.poser(x, y, z, "nombre", "texte"), a.poser(x, y, z, "centimes", "texte") if v >= 10 and v % 1 == 0 else "", nom_de_donnee(t, y)] for y, z, v in nombres[:20]]})
        for cle in [x["cle"] for k, v in cles["js"].items() if reperer(k) for x in v] + [y["cle"] for m in cles["modeles"] for y in m["parts"] if y and "cle" in y and reperer(y["valeur"])] + [v[0] for d in cles["donnees"] for m, v in d["mots"].items() if reperer(m)]:
            suivre(cle)
        contenu = embarquer(a, f)
        taille += len(contenu)
        if pages and taille > limite:
            print(f"Pages laissées de côté, trop lourdes ensemble : {f} et les suivantes.", file=sys.stderr)
            break
        pages.append({"fichier": f, "titre": titres.get(f, f), "html": contenu, "cles": cles, "etat": etat_page(a, f)})
    sources = {p.fichier for p in a.places.values()}
    garde = {"places": {c: [p.fichier, p.debut, p.fin, p.contexte, p.nom] for c, p in a.places.items()}, "communs": ensemble, "blocs": blocs, "textes": {f: a.lire(f)[0] for f in sorted(sources)}}
    code = json.dumps(garde, ensure_ascii=False)
    numero = hashlib.sha256(code.encode()).hexdigest()[:10]
    f = a.dossier / "seule" / f"{numero}.json"
    a.dans_retouches(f)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(code, encoding="utf-8")
    sortie = Path(o.sortie) if o.sortie else a.dossier / f"retoucher-{nettoyer(a.racine.name)}.html"
    sortie.write_text(fenetre(o.langue, "", {"seule": {"id": numero, "pages": pages}}), encoding="utf-8")
    print(f"PAGE {sortie} ({len(pages)} page(s), {sortie.stat().st_size // 1024} Ko)\nÀ donner à la personne. Quand elle renvoie son message, l'enregistrer dans un fichier puis : retoucher.py appliquer {o.projet} <fichier>")
    return 0


def a_construire(a):
    """Fichier que seul un outil de construction sait transformer (React, Vue, Svelte…), si la page en charge un."""
    t = a.lire(a.page)[0]
    if m := re.search(r"<script[^>]+src=[\"']?/?([^\"'\s>]+\.(?:jsx|tsx|ts|vue|svelte))", t):
        return m[1]
    for f in a.liens(a.page) if re.search(r"<script[^>]+type=[\"']?module", t) else ():  # « import './style.css' » ou « import x from 'paquet' » : aucun navigateur ne sait le faire seul
        for m in re.finditer(r"^[ \t]*import\s+(?:[^'\";]*?\sfrom\s*)?['\"]([^'\"]+)['\"](?!\s*with\b)", a.lire(f)[0], re.M) if Path(f).suffix.lower() in SCRIPTS else ():
            if re.search(r"\.(?:css|scss|svg|png|jpe?g|webp|vue|svelte|ts|jsx|tsx)$", m[1]) or not re.match(r"[./]|[a-z][\w+.-]*:", m[1]) and "importmap" not in t:
                return f
    return None


def embarquer(a, page):
    """La page avec ses styles, ses programmes et ses images dedans : elle ne demande rien au réseau du projet."""
    t, autres, fin, modules = a.lire(page)[0], [], [], {}

    def fichier(url, base):
        url = html.unescape(url).strip().split("?")[0].split("#")[0]
        if not url or re.match(r"[a-z][\w+.-]*:|//", url, re.I):
            return None
        for b in a.departs(page) if url[0] == "/" else (base,):
            rel = os.path.normpath((b / urllib.parse.unquote(url).lstrip("/")).as_posix()).replace(os.sep, "/")
            try:
                if not rel.startswith("..") and a.chemin(rel).is_file():
                    return rel
            except Refus:
                pass
        return None

    def donnees(url, base):
        f = fichier(url, base)
        if not f or (p := a.chemin(f)).stat().st_size > 1_500_000:
            return None
        return f"data:{(GENRES.get(p.suffix.lower()) or 'application/octet-stream').split(';')[0]};base64,{base64.b64encode(p.read_bytes()).decode()}"

    def style(f, vus=()):
        if not (r := a.lire(f)) or f in vus:
            return ""
        base = Path(f).parent
        css = re.sub(r"""@import\s+(?:url\()?["']?([^"')\s;]+)["']?\)?\s*;""", lambda m: style(x, (*vus, f)) if (x := fichier(m[1], base)) else m[0], r[0])
        return re.sub(r"""url\(\s*(['"]?)([^'")]+)\1\s*\)""", lambda m: f'url("{x}")' if (x := donnees(m[2], base)) else m[0], css).replace("</style", "<\\/style")

    def module(f):
        """Un programme découpé en modules : chacun reçoit un nom, et la page dit où les trouver."""
        if f not in modules:
            modules[f] = ""
            base = Path(f).parent
            code = re.sub(r"""((?:from|import)\s*\(?\s*)(["'])(\.{0,2}/[^"']+)\2""", lambda m: f"{m[1]}{m[2]}{module(x)}{m[2]}" if (x := fichier(m[3], base)) else m[0], a.lire(f)[0])
            modules[f] = "data:text/javascript;charset=utf-8," + urllib.parse.quote(code, safe="/()=;:,!*'$&+@~")  # le code reste lisible dans la page
        return "fdr/" + f

    ici = Path(page).parent
    for e in a.elements(page):
        x = {n: t[d:f] for n, (d, f, _) in e.attributs.items()}
        if e.balise == "link" and re.search(r"stylesheet", x.get("rel", ""), re.I) and (f := fichier(x.get("href", ""), ici)):
            autres.append((e.debut, e.ouvre, f"<style{' media=' + chr(34) + x['media'] + chr(34) if x.get('media') else ''}>{style(f)}</style>"))
        elif e.balise == "link" and re.search(r"icon|manifest|preload|prefetch", x.get("rel", ""), re.I):
            autres.append((e.debut, e.ouvre, ""))
        elif e.balise == "script" and (f := fichier(x.get("src", ""), ici)) and (r := a.lire(f)):
            if x.get("type") == "module":
                autres.append((e.debut, e.fin, f'<script type="module">import "{module(f)}"</script>'))
            else:
                programme = "<script>" + re.sub(r"</(?=script)", r"<\\/", r[0], flags=re.I).replace("<!--", "<\\!--") + "</script>"
                autres.append((e.debut, e.fin, "" if "defer" in x else programme))
                if "defer" in x:
                    fin.append(programme)  # il attendait la fin de la page : il y va
        elif e.balise == "script" and x.get("type") == "module" and e.textes:
            d, f = e.textes[0]
            autres.append((d, f, re.sub(r"""((?:from|import)\s*\(?\s*)(["'])(\.{0,2}/[^"']+)\2""", lambda m: f"{m[1]}{m[2]}{module(y)}{m[2]}" if (y := fichier(m[3], ici)) else m[0], t[d:f])))
        elif e.balise in ("img", "source", "input", "image") or e.balise == "video" and "poster" in x:
            nom = "poster" if e.balise == "video" else "href" if e.balise == "image" else "src"
            if nom in x and e.attributs[nom][2] and (y := donnees(x[nom], ici)):
                autres.append((*e.attributs[nom][:2], y))
            if "srcset" in x and e.attributs["srcset"][2]:
                y = donnees(x["srcset"].split(",")[0].split()[0], ici) if x["srcset"].strip() and e.balise == "source" else None
                autres.append((*e.attributs["srcset"][:2], y or ""))
        elif e.balise == "style" and e.textes:
            d, f = e.textes[0]
            autres.append((d, f, re.sub(r"""url\(\s*(['"]?)([^'")]+)\1\s*\)""", lambda m: f'url("{y}")' if (y := donnees(m[2], ici)) else m[0], t[d:f])))
        elif "style" in x and "url(" in x["style"]:
            autres.append((*e.attributs["style"][:2], re.sub(r"""url\(\s*(?:['"]|&quot;)?([^'")&]+)(?:['"]|&quot;)?\s*\)""", lambda m: f"url({y})" if (y := donnees(m[1], ici)) else m[0], x["style"])))
    contenu = a.numeros(page, autres)
    if fin:
        k = contenu.lower().rfind("</body")
        contenu = contenu[:k] + "".join(fin) + contenu[k:] if k >= 0 else contenu + "".join(fin)
    memoire, couche = ((ICI / "retouche" / f).read_text(encoding="utf-8").replace("__ORIGINE__", "*") for f in ("memoire.js", "couche.js"))
    carte = f'<script type="importmap">{json.dumps({"imports": {"fdr/" + f: u for f, u in modules.items()}})}</script>' if modules else ""
    return a.ajouter_couche(contenu, f'<script>{memoire}</script><script data-structure="{a.structure(page)}">{couche}</script>{carte}')


def appliquer_renvoi(o):
    """Écrit dans le code ce que la personne a choisi dans la page à emporter."""
    texte = sys.stdin.read() if o.renvoi == "-" else Path(o.renvoi).read_text(encoding="utf-8", errors="replace")
    a = Atelier(Path(o.projet))
    renvois = []
    for m in re.finditer(r"fondateur-retouches\s+([0-9a-f]{10})\s+(?=\{)", texte):  # le dernier message compte seul : il contient tous les changements
        choix = None
        for t in (texte[m.end():], re.sub(r"\s*\n[\s>]*", " ", texte[m.end():])):  # une messagerie coupe une ligne là où il y avait une espace, et met « > » devant une citation
            try:
                choix = json.JSONDecoder().raw_decode(t)[0]
                break
            except ValueError:
                pass
        renvois.append((m[1], choix))
    if not renvois:
        raise Refus("Ce message ne contient pas de retouches : il manque la ligne « fondateur-retouches ».")
    numero, choix = renvois[-1]
    if choix is None:
        raise Refus("La ligne « fondateur-retouches » a été abîmée en route : écrire les changements à la main, d'après la liste du message.")
    noms, partout = [k for k in choix if re.fullmatch(r"nom\d*", k)], choix.pop("aussi", [])
    for k, v in [*choix.items(), *((x, "") for x in (partout if isinstance(partout, list) else [None]))]:
        if not isinstance(k, str) or not (isinstance(v, str) or isinstance(v, dict) and isinstance(v.get("image"), str) or v is None and "#" in k or k in noms and isinstance(v, list) and len(v) == 2 and all(isinstance(x, str) for x in v)) or k in noms and not isinstance(v, list):
            raise Refus("La ligne « fondateur-retouches » a été abîmée en route : écrire les changements à la main, d'après la liste du message.")
    garde = a.dossier / "seule" / f"{numero}.json"
    if not garde.is_file():
        raise Refus("La page {f} n'a pas été faite depuis ce projet : écrire les changements à la main, d'après la liste du message.", f=numero)
    garde, reste, faits, deja = json.loads(garde.read_text(encoding="utf-8")), [], [], 0
    f = a.dossier / "seule" / f"{numero}.photos.json"
    photos = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}  # l'adresse reçue par chaque photo déjà rangée

    def ecrit_deja(f, d, g, contexte, valeur, nom=""):
        """Le même message appliqué deux fois : la nouvelle valeur est déjà entourée de ce qui entourait l'ancienne."""
        ancien, actuel = garde["textes"][f], norme((a.lire(f) or ("",))[0])
        if isinstance(valeur, dict):
            if (f, valeur.get("image")) != tuple(photos.get(f"{f}:{d}", ("", ""))[:2]):
                return False
            valeur = photos[f"{f}:{d}"][2]
        try:
            neuf = "" if contexte == "bloc" else a.redite(Place(f, d, g, contexte, "", nom), ancien, valeur) or ancien[d:g] if contexte == "coordonnee" else ecrire_nombre(contexte, valeur, ancien[d:g]) if contexte in ("nombre", "centimes") else ecrire_couleur(valeur, ancien[d:g]) if contexte == "css couleur" else valeur if contexte.startswith("css") else ecrit(contexte, valeur, Path(f).suffix.lower() in BALISES)
        except (Refus, AttributeError):
            return False
        return any(unique(actuel, norme(ancien[max(0, d - m):d] + neuf + ancien[g:g + m])) for m in (60, 30, 15, 6))
    for cle, valeur in choix.items():  # tout est repéré avant le premier changement : les repères suivent ensuite
        if cle in noms:
            continue
        page, _, n = cle.partition("#")
        f, d, g, contexte, nom = garde["places"].get(cle) or [page, *garde["blocs"].get(page, {}).get(n, [0, 0]), "bloc", n]
        ou = a.retrouver(f, garde["textes"][f], d, g) if f in garde["textes"] else None
        if not ou and f in garde["textes"] and ecrit_deja(f, d, g, contexte, valeur):
            deja += 1
        elif not ou:
            passage = norme(html.unescape(re.sub(r"<[^>]*>", " ", garde["textes"].get(f, "")[d:g])))[:120]
            reste.append(f"NON ÉCRIT : {f} a changé à cet endroit ; à faire à la main : " + (f"supprimer « {passage} »" if contexte == "bloc" else f"« {passage} » → « {valeur.get('image') if isinstance(valeur, dict) else valeur} »"))
        else:
            autres = []
            for k in garde.get("communs", {}).get(cle, []) if cle in partout else ():
                f2, d2, g2, contexte2, nom2 = garde["places"][k]
                if k in choix:
                    continue  # changée à part, après
                if la := a.retrouver(f2, garde["textes"][f2], d2, g2):
                    autres.append({"cle": a.poser(f2, *la, contexte2, nom2), "de": (f2, d2)})
                elif not ecrit_deja(f2, d2, g2, contexte2, valeur, nom2):
                    reste.append(f"NON ÉCRIT : {f2} a changé à cet endroit ; à faire à la main, comme dans {f}")
            faits.append((a.poser(f, *ou, contexte, nom), contexte, valeur, f, autres, d))
    a.page = next(iter(garde["blocs"]), a.page)
    for cle, contexte, valeur, f, autres, d in sorted(faits, key=lambda x: (x[1] == "bloc", isinstance(x[2], dict))):
        try:
            if contexte == "bloc":
                a.bloc({"cle": cle, "geste": "supprimer"})
            elif isinstance(valeur, dict):
                nom = Path(str(valeur.get("image", ""))).name
                photo = Path(o.images) / nom if o.images else None
                if not photo or not photo.is_file():
                    raise Refus("image « {f} » à joindre au message, puis : appliquer … --images <dossier>", f=nom)
                _, url = a.image({"cle": cle, "nom": nom, "jumeaux": autres}, photo.read_bytes())
                photos.update({f"{x}:{y}": (x, valeur["image"], depuis(x, f, url)) for x, y in [(f, d), *(z["de"] for z in autres)]})
                (a.dossier / "seule" / f"{numero}.photos.json").write_text(json.dumps(photos, ensure_ascii=False), encoding="utf-8")
            else:
                a.ecrire_champ({"cle": cle, "valeur": valeur, "jumeaux": autres})
        except Refus as e:
            reste.append(f"NON ÉCRIT : {f} : {e}")
    for ancien, neuf in (choix[k] for k in noms):
        r = a.renommer(ancien, neuf, False)
        if not r.get("fait") and a.renommer(neuf, neuf + " ", True).get("nombre"):
            deja += 1
        elif not r.get("fait"):
            reste.append(f"NON ÉCRIT : le nom « {ancien} » n'a pas été trouvé")
        reste += [nom_coupe(ancien, *x) for x in r["coupes"]]
    print("\n".join([ligne_bilan(g) for g in a.journal] + ([f"DÉJÀ ÉCRIT : {deja} changement(s)"] if deja else []) + reste + a.noms_a_confirmer()) or "Rien à changer.")
    return 1 if reste else 0


def ouvrir(url):
    """Ouvre le navigateur de la personne. Faux s'il n'y a pas d'écran ici : connexion à distance, machine sans bureau."""
    if sys.platform.startswith("linux") and not any(os.environ.get(x) for x in ("DISPLAY", "WAYLAND_DISPLAY", "BROWSER", "WSL_DISTRO_NAME")) or os.environ.get("SSH_CONNECTION") and not os.environ.get("BROWSER"):
        return False
    reponse = []

    def essayer():
        try:
            reponse.append(webbrowser.open(url))
        except (webbrowser.Error, OSError):
            reponse.append(False)
    t = threading.Thread(target=essayer, daemon=True)
    t.start()
    t.join(8)  # certains navigateurs gardent la main : la fenêtre n'attend pas
    return reponse[0] if reponse else True


def lancer(o):
    if os.environ.get("CLAUDE_CODE_REMOTE") == "true" and not o.sans_ouvrir:
        print("Session dans le cloud : une fenêtre ouverte ici n'arrive pas chez la personne. Faire plutôt : retoucher.py seule <projet>", file=sys.stderr)
        return 2
    if o.adresse:
        u = urllib.parse.urlsplit(o.adresse)
        if u.scheme != "http" or u.hostname not in ("127.0.0.1", "localhost", "::1"):
            print("--adresse : seulement un serveur de cette machine, par exemple http://127.0.0.1:5173", file=sys.stderr)
            return 2
        try:
            socket.create_connection((u.hostname, u.port or 80), timeout=5).close()
        except OSError:
            print(f"Rien ne répond sur {o.adresse} : lancer d'abord le serveur du projet.", file=sys.stderr)
            return 2
    a = Atelier(Path(o.projet), o.page, o.adresse and f"http://{u.netloc}")
    if not a.adresse:
        if not a.page or not a.lire(a.page):
            print(str(a.illisible(a.page)) if a.page else "Aucune page HTML à montrer dans ce projet. S'il a son propre serveur, le lancer puis donner --adresse.", file=sys.stderr)
            return 2
        if m := a_construire(a):
            print(f"{a.page} charge {m}, qu'un navigateur ne sait pas lire seul : lancer le serveur du projet (npm run dev), puis --adresse http://127.0.0.1:<port>.", file=sys.stderr)
            return 2
    d = dossier_seance(a.racine)
    for _ in range(25):  # une fenêtre qui se ferme à cet instant finit d'abord son bilan
        if not (d / "vivante").is_file() or (d / "vivante").stat().st_size:
            break
        time.sleep(0.2)
    if deja := ouverte_ici(d):
        if not o.sans_ouvrir:
            (d / "rouvrir").touch()
        print(f"FENÊTRE {deja}\nElle était déjà ouverte sur ce projet" + ("." if o.sans_ouvrir else " : elle repasse devant."))
        return 0
    s = Seance(a, o.langue)
    bureau, vitrine = Serveur(Bureau, s, 0), Serveur(Vitrine, s, 1)
    s.origine_page = f"http://127.0.0.1:{vitrine.server_address[1]}"
    s.depart = (urllib.parse.quote(urllib.parse.urlsplit(o.adresse).path, safe="/%") or "/") if a.adresse else "/" + urllib.parse.quote(a.page)
    s.origine = f"http://127.0.0.1:{bureau.server_address[1]}"
    s.adresse = f"{s.origine}/?cle={s.cle}"
    for x in (bureau.serve_forever, vitrine.serve_forever, s.surveiller):
        threading.Thread(target=x, daemon=True).start()
    for x in (signal.SIGTERM, signal.SIGINT, *([signal.SIGHUP] if hasattr(signal, "SIGHUP") else [])):  # Windows n'a pas le troisième
        signal.signal(x, lambda *_: s.fin.set())
    (s.dossier / "vivante").write_text(s.adresse, encoding="utf-8")  # dossier privé : lui seul lit cette adresse
    print(f"FENÊTRE {s.adresse}", flush=True)
    if not o.sans_ouvrir and not ouvrir(s.adresse):
        print("Le navigateur ne s'est pas ouvert seul. Elle est là (outil de questions, ou une réponse d'elle) et la session tourne sur son ordinateur : lui donner cette adresse entière, « elle ne s'ouvre que sur cet ordinateur »" + (" ; à distance, il faut relayer les ports " + " et ".join(str(x.server_address[1]) for x in (bureau, vitrine)) if os.environ.get("SSH_CONNECTION") else "") + ". Cowork ou conversation simple : arrêter cette commande, puis retoucher.py seule <projet>. Personne ne te lit (claude -p, tâche programmée) : arrêter cette commande, et dire en une ligne dans le compte rendu que la fenêtre de retouche n'a pas été ouverte.", flush=True)
    while not s.fin.wait(1):
        pass
    s.se_ferme()
    s.dire(genre="fin")
    lignes = [ligne_bilan(g) for g in a.journal]
    s.raconter(f"FENÊTRE FERMÉE : {len(lignes)} changement(s)" + "".join("\n" + l for l in lignes[-60:] + a.noms_restes() + a.noms_a_confirmer()) if s.vue or lignes else "FENÊTRE FERMÉE : personne ne l'a ouverte")
    (s.dossier / "vivante").unlink(missing_ok=True)
    time.sleep(0.4)  # le temps que la fenêtre reçoive la nouvelle
    return 0


def ouverte_ici(d):
    """L'adresse de la fenêtre ouverte sur ce projet, si elle répond : un arrêt brutal laisse son fichier derrière lui."""
    try:
        u = urllib.parse.urlsplit(adresse := (d / "vivante").read_text(encoding="utf-8"))
        c = http.client.HTTPConnection("127.0.0.1", u.port or 0, timeout=3)
        c.request("GET", f"/?{u.query}")
        return adresse if u.query and c.getresponse().status == 200 else ""
    except (OSError, ValueError, http.client.HTTPException):
        return ""


def attendre(projet):
    d = dossier_seance(projet)
    lu_, nouvelles = d / "lu", d / "nouvelles.jsonl"
    for _ in range(20):  # la fenêtre part peut-être au même instant ; ce que l'ancienne a laissé ne compte pas
        if ouverte_ici(d):
            break
        time.sleep(0.4)
    while True:
        try:  # regardé avant de lire : fermée, elle a déjà tout écrit
            fermee = time.time() - (d / "vivante").stat().st_mtime > 15
        except OSError:
            fermee = True
        rang = int(lu_.read_text() or 0) if lu_.exists() else 0
        lignes = [json.loads(l) for l in nouvelles.read_text(encoding="utf-8").split("\n")[:-1]] if nouvelles.exists() else []
        if len(lignes) > rang:
            lu_.write_text(str(len(lignes)))
            print("\n".join(lignes[rang:]))
            fermee = fermee or lignes[-1].startswith("FENÊTRE FERMÉE")
        elif fermee:
            print("FENÊTRE FERMÉE")
        else:
            time.sleep(0.4)
            continue
        if fermee:  # tout est lu : ce qu'elle a demandé ne traîne pas hors du projet
            nouvelles.unlink(missing_ok=True)
            lu_.unlink(missing_ok=True)
        return 0


def bilan(projet):
    f = Path(projet) / ".fondateur" / "retouches" / "bilan.md"
    print(f.read_text(encoding="utf-8").rstrip() if f.is_file() else "Aucune retouche dans ce projet.")
    return 0


def main():
    gestes = {"attendre": lambda o: attendre(o.projet), "bilan": lambda o: bilan(o.projet), "seule": seule, "appliquer": appliquer_renvoi}
    geste = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in gestes else None
    p = argparse.ArgumentParser(prog="retoucher.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("projet")
    if geste == "appliquer":
        p.add_argument("renvoi")
        p.add_argument("--images")
    if geste in (None, "seule"):
        p.add_argument("--page")
        p.add_argument("--langue", choices=("fr", "en"), default="fr")
    if geste == "seule":
        p.add_argument("--sortie")
    if geste is None:
        p.add_argument("--adresse")
        p.add_argument("--sans-ouvrir", action="store_true")
    o = p.parse_args(sys.argv[2:] if geste else None)
    if Path(o.projet).is_file():  # une seule page donnée, par exemple une maquette : son dossier est le projet
        o.projet, o.page = str(Path(o.projet).parent), getattr(o, "page", None) or Path(o.projet).name
    if not Path(o.projet).is_dir():
        print(f"{o.projet} : dossier introuvable", file=sys.stderr)
        return 2
    return gestes[geste](o) if geste else lancer(o)


if __name__ == "__main__":
    for flux in (sys.stdin, sys.stdout, sys.stderr):
        flux.reconfigure(encoding="utf-8", errors="replace")
    try:
        sys.exit(main())
    except Refus as e:
        print(f"REFUSÉ : {e}", file=sys.stderr)
        sys.exit(1)
