#!/usr/bin/env python3
"""Profil et agrégats d'un CSV ou TSV, sans dépendance.

  tableau.py profil fichier.csv
  tableau.py agrege fichier.csv --valeur ca [--groupe region] [--fonction somme|moyenne|min|max|nombre]

Options : --separateur ';'   --decimale ',' ou '.'
Codes de retour : 0 correct, 1 donnée ambiguë ou illisible, 2 mauvais usage.
"""
import argparse
import csv
import io
import re
import sys
from collections import Counter
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 60
DEVISES = "€$£¥₣"
VIDES = {"", "na", "n/a", "null", "none", "-", "nan"}


def lire(chemin, separateur):
    brut = Path(chemin).read_bytes()
    utf16 = brut[:2] in (b"\xff\xfe", b"\xfe\xff")
    for enc in ("utf-16",) if utf16 else ("utf-8-sig", "cp1252"):
        try:
            texte = brut.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ValueError("encodage non reconnu, exporter en UTF-8")
    debut = re.match(r"sep=(.)\r?\n", texte)  # première ligne ajoutée par certains tableurs
    if debut:
        separateur, texte = separateur or debut[1], texte[debut.end():]
    premiere = texte.split("\n", 1)[0]
    separateur = separateur or max(";\t,|", key=premiere.count)
    lignes = [l for l in csv.reader(io.StringIO(texte, newline=""), delimiter=separateur, strict=True) if any(c.strip() for c in l)]
    if not lignes:
        raise ValueError("fichier vide")
    while len(lignes[0]) > 1 and not lignes[0][-1].strip() and all(len(l) < len(lignes[0]) or not l[-1].strip() for l in lignes):
        n = len(lignes[0])
        lignes = [l[:-1] if len(l) == n else l for l in lignes]
    tetes = [t.strip() for t in lignes[0]]
    tetes = [t or f"colonne {i}" for i, t in enumerate(tetes, 1)]
    multi = sum("\n" in c for l in lignes for c in l)
    if multi:
        print(f"ATTENTION : {multi} cellule(s) sur plusieurs lignes, vérifier les guillemets et le nombre de lignes", file=sys.stderr)
    doubles = [t for t, n in Counter(tetes).items() if n > 1]
    if doubles:
        raise ValueError(f"colonnes en double : {doubles}")
    irregulieres = [i for i, l in enumerate(lignes[1:], 2) if len(l) != len(tetes)]
    if irregulieres:
        raise ValueError(f"nombre de cellules inattendu, enregistrements {irregulieres[:5]}")
    return tetes, [dict(zip(tetes, (c.strip() for c in l))) for l in lignes[1:]], separateur, enc


def nettoyer(v):
    """Retire la devise et les espaces de milliers bien placés. Laisse intact ce qui n'est pas un nombre."""
    v = re.sub(rf"^([-+]?)\s*[{DEVISES}]\s*|\s*[{DEVISES}]$", r"\1", v.replace("\u2212", "-").strip())
    return re.sub(r"[\s'’]", "", v) if re.fullmatch(r"[-+]?\d{1,3}([\s'’]\d{3})+([.,]\d+)?", v) else v


def devises(valeurs):
    return {c for v in valeurs for c in v if c in DEVISES}


def convention(valeurs):
    """Séparateur décimal d'une colonne, ou None si rien ne permet de trancher."""
    votes = set()
    douteux = False
    for v in valeurs:
        if nombre(v, ".") is None and nombre(v, ",") is None:
            continue  # « n.d. » ou « Rés. A » ne dit rien du format des nombres
        v = nettoyer(v)
        p, c = v.rfind("."), v.rfind(",")
        if p >= 0 and c >= 0:
            votes.add("." if p > c else ",")
        elif p >= 0 or c >= 0:
            s = "." if p >= 0 else ","
            if v.count(s) > 1:
                votes.add("," if s == "." else ".")
            elif len(v) - v.rfind(s) - 1 == 3 and not v.lstrip("-+").startswith("0"):
                douteux = True
            else:
                votes.add(s)
    if len(votes) == 1:
        return votes.pop()
    return None if votes or douteux else "."


def nombre(v, dec):
    v = nettoyer(v)
    mille = "," if dec == "." else "."
    m, e = re.escape(mille), re.escape(dec)
    if not re.fullmatch(rf"[-+]?(\d+|\d{{1,3}}({m}\d{{3}})+)?({e}\d+)?", v) or not re.search(r"\d", v):
        return None
    return Decimal(v.replace(mille, "").replace(dec, "."))


def pleines(rows, col):
    return [r[col] for r in rows if r[col].lower() not in VIDES]


def joli(d, exact=True):
    """Valeur exacte. Un quotient garde six décimales, ou six chiffres significatifs s'il est plus petit."""
    if not exact and d:
        d = round(d, max(6, 5 - d.adjusted()))
    return format(d.normalize(), "f")


def court(v):
    """Début d'une valeur longue : un commentaire entier n'a pas sa place dans un profil."""
    return v if len(v) <= 80 else v[:79] + "…"


def profil(tetes, rows, sep, enc, dec):
    print(f"lignes : {len(rows)} | colonnes : {len(tetes)} | séparateur : {sep!r} | encodage : {enc}")
    n = sum(c - 1 for c in Counter(tuple(r.values()) for r in rows).values())
    print(f"lignes strictement identiques en trop : {n}")
    for t in tetes:
        vals = pleines(rows, t)
        info = f"- {t} : {len(rows) - len(vals)} vide(s), {len(set(vals))} valeur(s) distincte(s)"
        d = dec or convention(vals)
        essais = [nombre(v, d) if d else (nombre(v, ",") if nombre(v, ".") is None else nombre(v, ".")) for v in vals]
        nums = [x for x in essais if x is not None]
        autres = [v for v, x in zip(vals, essais) if x is None]
        if len(devises(vals)) > 1:
            info += f" ; DEVISES MÉLANGÉES : {' '.join(sorted(devises(vals)))}, pas de somme"
        elif vals and len(nums) >= 0.6 * len(vals):
            if d is None:
                info += " ; nombres au format AMBIGU, préciser --decimale"
            else:
                info += f" ; nombre, min {joli(min(nums))}, max {joli(max(nums))}, somme {joli(sum(nums))}"
                if autres:
                    info += f" ; NON NUMÉRIQUES, exclus : {len(autres)} sur {len(vals)}, par exemple {[court(v) for v in autres[:5]]}"
        else:
            if nums:
                info += f" ; MIXTE : {len(nums)} nombre(s) sur {len(vals)} valeurs, le reste par exemple {[court(v) for v in autres[:5]]}"
            if len(set(vals)) <= 8:
                info += " ; " + ", ".join(f"{court(v)} ({c})" for v, c in Counter(vals).most_common())
        print(info)
    return 0


def agrege(rows, a):
    for c in filter(None, (a.valeur, a.groupe)):
        if c not in rows[0]:
            raise ValueError(f"colonne inconnue : {c}")
    vals = pleines(rows, a.valeur)
    compter = a.fonction == "nombre"  # compter ne demande pas de lire les valeurs comme des nombres
    if len(devises(vals)) > 1 and not compter:
        raise ValueError(f"devises mélangées : {' '.join(sorted(devises(vals)))}, convertir ou filtrer d'abord")
    d = a.decimale or convention(vals)
    if d is None and not compter:
        raise ValueError("format de nombre ambigu, préciser --decimale")
    groupes, vides = {}, 0
    for i, r in enumerate(rows, 2):
        if r[a.valeur].lower() in VIDES:
            vides += 1
            continue
        x = Decimal(0) if compter else nombre(r[a.valeur], d)
        if x is None:
            raise ValueError(f"enregistrement {i} : {court(r[a.valeur])!r} n'est pas un nombre")
        groupes.setdefault(r[a.groupe] if a.groupe else "total", []).append(x)
    f = {"somme": sum, "moyenne": lambda v: sum(v) / len(v), "min": min, "max": max,
         "nombre": lambda v: Decimal(len(v))}[a.fonction]
    exact = a.fonction != "moyenne"
    for g, v in sorted(groupes.items()):
        print(f"{g or '(vide)'}\t{joli(f(v), exact)}\tn={len(v)}")
    if a.groupe and groupes:
        tous = [x for v in groupes.values() for x in v]
        print(f"ENSEMBLE\t{joli(f(tous), exact)}\tn={len(tous)}")
    if vides:
        print(f"valeurs vides exclues : {vides}")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("action", choices=["profil", "agrege"])
    p.add_argument("fichier")
    p.add_argument("--valeur")
    p.add_argument("--groupe")
    p.add_argument("--fonction", default="somme", choices=["somme", "moyenne", "min", "max", "nombre"])
    p.add_argument("--separateur")
    p.add_argument("--decimale", choices=[",", "."])
    a = p.parse_args()
    if a.action == "agrege" and not a.valeur:
        p.error("agrege demande --valeur")
    a.separateur = "\t" if a.separateur == "\\t" else a.separateur
    if a.separateur is not None and len(a.separateur) != 1:
        p.error("--separateur demande un seul caractère")
    try:
        tetes, rows, sep, enc = lire(a.fichier, a.separateur)
        if not rows:
            raise ValueError("aucune ligne de données")
        return profil(tetes, rows, sep, enc, a.decimale) if a.action == "profil" else agrege(rows, a)
    except (OSError, ValueError, csv.Error, ArithmeticError) as e:
        print(f"ERREUR {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    for flux in (sys.stdout, sys.stderr):  # sous Windows, une sortie redirigée serait en cp1252
        flux.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
