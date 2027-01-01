#!/usr/bin/env python3
"""Contrôle une comptabilité préparée en brouillon et l'exporte. Bibliothèque standard seulement.

  compta.py controle <dossier> [--periode 2026-11] [--soldes 1200,00 950,40] [--pieces <dossier des originaux>]
  compta.py export   <dossier> [--sortie <fichier>]

Fichiers attendus dans <dossier>, une ligne d'en-tête, séparés par « ; », montants à la virgule ou au point :
  pieces.csv         piece;fichier;date;tiers;sens;ht;tva;ttc;statut;remarque
                     sens : vente ou achat. statut : retenue, doublon, hors période ou à vérifier. Un avoir a des montants négatifs.
  journal.csv        date;journal;ecriture;piece;compte;libelle;debit;credit
  rapprochement.csv  date;libelle;montant;piece;statut;remarque
                     statut : rapproché, sans pièce ou à vérifier. Une ligne qui paie plusieurs pièces les sépare par « + ».
  comptes.csv        compte;libelle (facultatif, pour l'export)

controle n'écrit rien. DÉFAUT : le brouillon est faux ou incomplet. À REVOIR : une personne doit trancher, par exemple
deux pièces du même tiers et du même montant à cinq jours près, un numéro d'écriture sauté ou un compte supprimé du plan depuis 2025.
Les totaux par comptes supposent le plan comptable français (6 et 2 achats, 7 ventes, 4456 et 4457 TVA).
export écrit les dix-huit colonnes du fichier des écritures comptables français, sans date de validation : c'est un brouillon.
Il refuse d'écrire si une écriture est déséquilibrée.
Codes de sortie : 0 sans défaut, 1 au moins un défaut, 2 fichier ou option illisible."""
import argparse, csv, datetime, io, re, sys, unicodedata
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

COLONNES = {
    "pieces": ("piece", "date", "tiers", "sens", "ht", "tva", "ttc", "statut"),
    "journal": ("date", "journal", "ecriture", "piece", "compte", "libelle", "debit", "credit"),
    "rapprochement": ("date", "libelle", "montant", "piece", "statut"),
}
ZERO = Decimal(0)
SUPPRIMES = ("671", "675", "771", "775", "777", "79")


def arret(message):
    print(f"ERREUR {message}")
    sys.exit(2)


def simple(texte):
    """Minuscules sans accents, pour comparer des en-têtes et des statuts."""
    t = unicodedata.normalize("NFD", str(texte or "").strip().lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def montant(texte, ou):
    t = re.sub(r"[\s\u00a0\u202f€]", "", str(texte or "")).replace("−", "-")
    if not t:
        return ZERO
    if "," in t and "." in t:  # le dernier signe rencontré est celui des décimales
        t = t.replace(".", "") if t.rfind(",") > t.rfind(".") else t.replace(",", "")
    try:
        valeur = Decimal(t.replace(",", "."))
        assert valeur.is_finite()
        return valeur
    except (InvalidOperation, AssertionError):
        arret(f"{ou} : montant illisible « {texte} »")


def jour(texte):
    t = str(texte or "").strip()
    for forme in ("%Y-%m-%d", "%d/%m/%Y", "%Y%m%d"):
        try:
            return datetime.datetime.strptime(t, forme).date()
        except ValueError:
            pass
    return None


def lire(dossier, nom, obligatoire=True):
    f = dossier / f"{nom}.csv"
    if not f.is_file():
        return arret(f"{f} absent") if obligatoire else []
    brut = f.read_bytes()
    try:
        texte = brut.decode("utf-8-sig")
    except UnicodeDecodeError:
        texte = brut.decode("cp1252")
    premiere = texte.split("\n", 1)[0]
    separateur = max(";\t,", key=premiere.count)
    lignes = list(csv.reader(io.StringIO(texte), delimiter=separateur))
    entete = [simple(c) for c in lignes[0]] if lignes else []
    manque = [c for c in COLONNES.get(nom, ("compte", "libelle")) if c not in entete]
    if manque:
        arret(f"{f.name} : colonne absente : {', '.join(manque)}")
    resultat = []
    for numero, ligne in enumerate(lignes[1:], 2):
        if any(c.strip() for c in ligne):
            if len(ligne) > len(entete):
                arret(f"{f.name}, ligne {numero} : {len(ligne)} cases pour {len(entete)} colonnes")
            resultat.append({**dict.fromkeys(entete, ""), **{c: v.strip() for c, v in zip(entete, ligne)}, "_l": numero})  # une dernière case omise est une case vide
    return resultat


def eur(v):
    return f"{v:,.2f}".replace(",", " ").replace(".", ",")


def pieces_citees(texte):
    return [p.strip() for p in re.split(r"\s*\+\s*", texte or "") if p.strip()]


class Bilan:
    def __init__(self):
        self.defauts = self.revoir = 0

    def defaut(self, m):
        self.defauts += 1
        print("DÉFAUT", m)

    def a_revoir(self, m):
        self.revoir += 1
        print("À REVOIR", m)


def controler_pieces(b, pieces, originaux):
    connues, vues = {}, defaultdict(list)
    for p in pieces:
        ou = f"pieces.csv, ligne {p['_l']}"
        nom = p["piece"] or f"ligne {p['_l']}"
        p["statut"], p["sens"] = simple(p["statut"]), simple(p["sens"])
        for c in ("ht", "tva", "ttc"):
            p[c] = montant(p[c], ou)
        if not p["piece"]:
            b.defaut(f"{ou} : pièce sans numéro")
        elif nom in connues and "doublon" not in (p["statut"], connues[nom]["statut"]):
            b.defaut(f"{ou} : le numéro {nom} figure deux fois (déjà ligne {connues[nom]['_l']})")
        if nom not in connues or connues[nom]["statut"] != "retenue":
            connues[nom] = p
        if p["sens"] not in ("vente", "achat"):
            b.defaut(f"{ou} : sens « {p['sens']} », attendu vente ou achat")
        if p["statut"] not in ("retenue", "doublon", "hors periode", "a verifier"):
            b.defaut(f"{ou} : statut « {p['statut']} » inconnu")
        if p["ht"] + p["tva"] != p["ttc"]:
            b.defaut(f"{nom} : {eur(p['ht'])} + {eur(p['tva'])} = {eur(p['ht'] + p['tva'])}, pas {eur(p['ttc'])}")
        if p["statut"] == "retenue":
            if not jour(p["date"]):
                b.defaut(f"{nom} : date illisible « {p['date']} »")
            cle, d = (simple(p["tiers"]), p["ttc"], p["sens"]), jour(p["date"])
            for autre, avant in vues[cle]:
                if d and avant and abs((d - avant).days) <= 5:  # une facture envoyée deux fois change souvent de numéro ou de date ; règle adaptée et modifiée de knowledge-work-plugins (Anthropic, Apache-2.0), voir THIRD_PARTY_NOTICES.md
                    b.a_revoir(f"{nom} et {autre} : même tiers, même montant ({eur(p['ttc'])}), {abs((d - avant).days) or 'aucun'} jour(s) d'écart. Doublon ?")
            vues[cle].append((nom, d))
        elif not p.get("remarque"):
            b.a_revoir(f"{nom} : écartée ({p['statut']}) sans remarque qui dise pourquoi")
        elif p["statut"] == "a verifier":
            b.a_revoir(f"{nom} ({p['tiers'] or 'tiers inconnu'}) : pièce à vérifier, {p['remarque']}")
    if originaux:
        cites = Counter(Path(p.get("fichier") or "").name for p in pieces)
        reels = {f.name for f in originaux.rglob("*") if f.is_file() and not f.name.startswith(".")}
        for f in sorted(reels - set(cites)):
            b.defaut(f"{f} : original absent de pieces.csv")
        for f in sorted(set(cites) - reels - {""}):
            b.defaut(f"{f} : cité dans pieces.csv, introuvable dans {originaux.name}")
        if cites[""]:
            b.defaut(f"{cites['']} pièce(s) sans fichier d'origine")
    return connues


def est_facture(ecriture):
    """Vrai si l'écriture enregistre une pièce : elle touche une charge, une vente ou un bien, ou une TVA seule (importation).
    Le règlement ne touche que la banque et le tiers ; le passage d'une TVA en attente (4458) vers 44571 ou 44566 n'est pas une seconde écriture."""
    comptes = [l["compte"] for l in ecriture]
    return any(c[:1] in ("2", "6", "7") for c in comptes) or any(c.startswith("445") for c in comptes) and not any(c.startswith("4458") for c in comptes)


def controler_journal(b, journal, connues, periode):
    ecritures, par_piece = defaultdict(list), defaultdict(list)
    for l in journal:
        ou = f"journal.csv, ligne {l['_l']}"
        l["debit"], l["credit"] = montant(l["debit"], ou), montant(l["credit"], ou)
        if min(l["debit"], l["credit"]) < 0:
            b.defaut(f"{ou} : montant négatif, passer l'écriture de l'autre côté")
        elif bool(l["debit"]) == bool(l["credit"]):
            b.defaut(f"{ou} : une ligne porte un débit ou un crédit, jamais les deux ni aucun")
        if not re.fullmatch(r"\d{3,}\w*", l["compte"]):
            b.defaut(f"{ou} : compte « {l['compte']} » invalide")
        elif l["compte"].startswith(SUPPRIMES):
            b.a_revoir(f"{ou} : le compte {l['compte']} n'existe plus dans le plan français des exercices ouverts depuis 2025")
        d = jour(l["date"])
        if not d:
            b.defaut(f"{ou} : date illisible « {l['date']} »")
        elif periode and d.strftime("%Y-%m") != periode:
            b.a_revoir(f"{ou} : écriture du {d}, hors de {periode}")
        if not l["ecriture"]:
            b.defaut(f"{ou} : numéro d'écriture absent")
        ecritures[l["ecriture"]].append(l)
        if not l["piece"]:
            b.defaut(f"{ou} : aucune pièce citée")
    for n, lignes in ecritures.items():
        ecart = sum(l["debit"] for l in lignes) - sum(l["credit"] for l in lignes)
        if ecart:
            b.defaut(f"écriture {n} : déséquilibre de {eur(ecart)}")
        if len({(l["date"], l["journal"]) for l in lignes}) > 1:
            b.defaut(f"écriture {n} : plusieurs dates ou plusieurs journaux")
        for nom in {q for l in lignes for q in pieces_citees(l["piece"])}:
            par_piece[nom].append(lignes)
    suites = defaultdict(set)
    for n in ecritures:
        if m := re.fullmatch(r"(.*?)(\d{1,9})", n):
            suites[m[1]].add(int(m[2]))
    for racine, numeros in suites.items():
        sautes = sorted(set(range(min(numeros), max(numeros))) - numeros) if max(numeros) - min(numeros) < 100000 else []
        if sautes:
            b.a_revoir(f"numéros d'écriture sautés : {', '.join(racine + str(x) for x in sautes[:8])}{'…' if len(sautes) > 8 else ''}")
    for nom, lies in par_piece.items():
        if nom not in connues:
            for e in lies:
                if est_facture(e) and any(l["compte"].startswith(("40", "41")) for l in e):
                    b.a_revoir(f"écriture {e[0]['ecriture']} : cite « {nom} », absente de pieces.csv")
    for nom, p in connues.items():
        propres = [e for e in par_piece.get(nom, []) if est_facture(e)]
        if p["statut"] == "retenue":
            if not propres:
                b.defaut(f"{nom} : retenue, mais aucune écriture d'achat ou de vente")
            elif len(propres) > 1:
                b.defaut(f"{nom} : comptabilisée {len(propres)} fois")
            elif sum(l["debit"] for l in propres[0]) != abs(p["ttc"]) and len(pieces_citees(propres[0][0]["piece"])) == 1:
                b.a_revoir(f"{nom} : écriture de {eur(sum(l['debit'] for l in propres[0]))} pour une pièce de {eur(abs(p['ttc']))}")
        elif propres:
            b.defaut(f"{nom} : {p['statut']}, mais comptabilisée")
    return ecritures


def controler_banque(b, banque, connues, soldes):
    regle = defaultdict(lambda: ZERO)
    for l in banque:
        ou = f"rapprochement.csv, ligne {l['_l']}"
        l["montant"], l["statut"] = montant(l["montant"], ou), simple(l["statut"])
        citees = pieces_citees(l["piece"])
        if l["statut"] == "rapproche":
            inconnues = [p for p in citees if p not in connues]
            if not citees:
                b.defaut(f"{ou} : rapprochée sans pièce")
            elif inconnues:
                b.defaut(f"{ou} : pièce inconnue : {', '.join(inconnues)}")
            else:
                attendu = sum((1 if connues[p]["sens"] == "vente" else -1) * connues[p]["ttc"] for p in citees)
                for p in citees:
                    regle[p] += l["montant"] if len(citees) == 1 else (1 if connues[p]["sens"] == "vente" else -1) * connues[p]["ttc"]
                if len(citees) > 1 and attendu != l["montant"]:
                    b.a_revoir(f"{ou} : {eur(l['montant'])} pour des pièces de {eur(attendu)}")
        elif l["statut"] in ("sans piece", "a verifier"):
            b.a_revoir(f"banque, {l['date']}, {l['libelle']} : {eur(l['montant'])}, {'sans pièce' if l['statut'] == 'sans piece' else 'à vérifier'}")
        else:
            b.defaut(f"{ou} : statut « {l['statut']} » inconnu")
    for nom, p in connues.items():
        attendu = (1 if p["sens"] == "vente" else -1) * p["ttc"]
        if p["statut"] == "retenue" and nom not in regle:
            b.a_revoir(f"{nom} ({p['tiers']}, {eur(p['ttc'])}) : aucun règlement trouvé")
        elif p["statut"] == "hors periode" and nom not in regle:
            b.a_revoir(f"{nom} ({p['tiers']}, {eur(p['ttc'])}) : hors période et sans règlement trouvé. Encore à {'encaisser' if p['sens'] == 'vente' else 'payer'}, ou réglée un autre mois ?")
        elif p["statut"] in ("retenue", "hors periode") and nom in regle and regle[nom] != attendu:
            b.a_revoir(f"{nom} : réglée {eur(regle[nom])} pour {eur(attendu)}, écart de {eur(regle[nom] - attendu)}")
    if soldes:
        debut, fin = (montant(s, "--soldes") for s in soldes)
        total = sum((l["montant"] for l in banque), ZERO)
        if debut + total != fin:
            b.defaut(f"banque : {eur(debut)} + mouvements {eur(total)} = {eur(debut + total)}, le relevé dit {eur(fin)}")
        else:
            print(f"OK banque : {eur(debut)} + mouvements {eur(total)} = {eur(fin)}, {len(banque)} lignes")


def banque_au_journal(b, journal, soldes):
    """Le compte 512 finit au solde du relevé. Le solde de départ n'y entre que par une écriture d'ouverture."""
    debut, fin = (montant(s, "--soldes") for s in soldes)
    livre = sum((l["debit"] - l["credit"] for l in journal if l["compte"].startswith("512")), ZERO)
    if livre == fin:
        print(f"OK compte 512 : {eur(livre)} au journal, comme le relevé")
    elif livre + debut == fin:
        b.a_revoir(f"compte 512 : {eur(livre)} au journal, {eur(fin)} au relevé. Il manque le solde de départ, {eur(debut)} : écriture du premier jour (journal AN), sauf si un fichier d'avant la contient")
    else:
        b.a_revoir(f"compte 512 : {eur(livre)} au journal, {eur(fin)} au relevé, écart de {eur(livre - fin)} à expliquer par des mouvements datés")


def tva_en_attente(journal):
    """Solde du compte 4458 par sens : la TVA d'un service attend là jusqu'au règlement."""
    par_ecriture, attente = defaultdict(list), {"vente": ZERO, "achat": ZERO}
    for l in journal:
        par_ecriture[l["ecriture"]].append(l)
    for lignes in par_ecriture.values():
        sens = "vente" if any(l["compte"].startswith(("41", "7", "4457")) for l in lignes) else "achat"
        attente[sens] += sum((l["credit"] - l["debit"] for l in lignes if l["compte"].startswith("4458")), ZERO)
    return attente


def totaux(b, pieces, journal):
    attente = tva_en_attente(journal)
    retenues = [p for p in pieces if p["statut"] == "retenue"]
    somme = lambda sens, c: sum((p[c] for p in retenues if p["sens"] == sens), ZERO)
    compte = lambda *racines: sum((l["credit"] - l["debit"] for l in journal if l["compte"].startswith(racines)), ZERO)
    paires = (("ventes HT", somme("vente", "ht"), compte("7"), ZERO), ("TVA collectée", somme("vente", "tva"), compte("4457"), attente["vente"]),
              ("achats HT", somme("achat", "ht"), None, ZERO), ("TVA déductible", somme("achat", "tva"), -compte("4456"), -attente["achat"]))
    for nom, registre, livre, en_attente in paires:
        if livre is None:  # une charge sans pièce, comme des frais bancaires, passe aussi par la classe 6
            livre = -sum((l["credit"] - l["debit"] for l in journal if l["compte"][:1] in ("2", "6") and any(q in {p["piece"] for p in retenues} for q in pieces_citees(l["piece"]))), ZERO)
        precision = f", dont {eur(en_attente)} en attente du règlement (4458)" if en_attente else ""
        if registre == livre + en_attente:
            print(f"OK {nom} : {eur(registre)}, pièces et journal d'accord{precision}")
        else:
            b.a_revoir(f"{nom} : {eur(registre)} d'après les pièces, {eur(livre + en_attente)} d'après le journal{precision}")
    factures, net = somme("vente", "tva") - somme("achat", "tva"), compte("44571", "44566", "44562", "4452")  # 4452 : TVA due par l'acheteur sur un service étranger
    print(f"INFO TVA du mois, d'après le journal : {eur(net)} ({'à payer' if net > 0 else 'crédit' if net < 0 else 'rien à payer'}, avant validation)"
          + ("" if net == factures else f" ; {eur(factures)} si l'on comptait toutes les factures, réglées ou non"))
    print("INFO pièces :", ", ".join(f"{n} {s}" for s, n in Counter(p["statut"].replace("periode", "période").replace("a verifier", "à vérifier") for p in pieces).items()))


def controle(o):
    pieces, journal, banque = (lire(o.dossier, n) for n in ("pieces", "journal", "rapprochement"))
    if o.periode and not re.fullmatch(r"\d{4}-\d{2}", o.periode):
        arret("--periode s'écrit 2026-11")
    if o.pieces and not o.pieces.is_dir():
        arret(f"{o.pieces} n'est pas un dossier")
    b = Bilan()
    connues = controler_pieces(b, pieces, o.pieces)
    ecritures = controler_journal(b, journal, connues, o.periode)
    controler_banque(b, banque, connues, o.soldes)
    if o.soldes:
        banque_au_journal(b, journal, o.soldes)
    debit, credit = (sum((l[c] for l in journal), ZERO) for c in ("debit", "credit"))
    print(f"{'OK' if debit == credit else 'INFO'} journal : {len(ecritures)} écritures, débit {eur(debit)}, crédit {eur(credit)}")
    attente = sum((l["debit"] - l["credit"] for l in journal if l["compte"].startswith("47")), ZERO)
    if attente or any(l["compte"].startswith("47") for l in journal):
        b.a_revoir(f"comptes d'attente (47) : solde de {eur(attente)}, à justifier")
    totaux(b, pieces, journal)
    print(f"{b.defauts} défaut(s), {b.revoir} point(s) à revoir. Brouillon préparé avec une IA, à faire valider par un expert-comptable ou une personne compétente en comptabilité avant toute déclaration.")
    return 1 if b.defauts else 0


FEC = ("JournalCode JournalLib EcritureNum EcritureDate CompteNum CompteLib CompAuxNum CompAuxLib PieceRef PieceDate EcritureLib "
       "Debit Credit EcritureLet DateLet ValidDate Montantdevise Idevise").split()
JOURNAUX = {"VE": "Ventes", "AC": "Achats", "BQ": "Banque", "OD": "Opérations diverses", "CA": "Caisse", "AN": "À-nouveaux"}


def export(o):
    journal = lire(o.dossier, "journal")
    libelles = {l["compte"]: l["libelle"] for l in lire(o.dossier, "comptes", False)}
    dates = {p["piece"]: jour(p["date"]) for p in lire(o.dossier, "pieces", False)}
    ecarts = defaultdict(lambda: ZERO)
    for l in journal:
        ecarts[l["ecriture"]] += montant(l["debit"], "journal.csv") - montant(l["credit"], "journal.csv")
    if faux := [f"{n} ({eur(e)})" for n, e in ecarts.items() if e]:
        print(f"DÉFAUT rien n'est exporté, écritures déséquilibrées : {', '.join(faux[:8])}")
        return 1
    lignes, inconnus = [], set()
    for l in journal:
        d = jour(l["date"]) or arret(f"journal.csv, ligne {l['_l']} : date illisible")
        if l["compte"] not in libelles:
            inconnus.add(l["compte"])
        p = dates.get(pieces_citees(l["piece"])[0] if l["piece"] else "") or d
        v = [l["journal"], JOURNAUX.get(l["journal"], l["journal"]), l["ecriture"], f"{d:%Y%m%d}", l["compte"], libelles.get(l["compte"], ""), "", "", l["piece"], f"{p:%Y%m%d}", l["libelle"],
             *(f"{montant(l[c], 'journal.csv'):.2f}".replace(".", ",") for c in ("debit", "credit")), "", "", "", "", ""]
        lignes.append("\t".join(re.sub(r"[\t\r\n]+", " ", x) for x in v))
    sortie = o.sortie or o.dossier / "export-comptable.txt"
    sortie.write_text("\n".join(["\t".join(FEC), *lignes]) + "\n", encoding="utf-8")
    print(f"{sortie} : {len(lignes)} lignes, 18 colonnes séparées par des tabulations, sans date de validation. Brouillon préparé avec une IA, à faire valider par un expert-comptable ou une personne compétente en comptabilité avant toute déclaration. Ce n'est pas le fichier à déposer. Seul l'équilibre des écritures a été contrôlé ici : lancer aussi « controle ».")
    if inconnus:
        print("À REVOIR comptes sans libellé, à ajouter dans comptes.csv :", ", ".join(sorted(inconnus)))
    return 0


if __name__ == "__main__":
    for flux in (sys.stdout, sys.stderr):  # sous Windows, une sortie redirigée serait en cp1252
        flux.reconfigure(encoding="utf-8", errors="replace")
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = a.add_subparsers(dest="commande", required=True)
    c = s.add_parser("controle")
    c.add_argument("dossier", type=Path)
    c.add_argument("--periode")
    c.add_argument("--soldes", nargs=2, metavar=("DEBUT", "FIN"))
    c.add_argument("--pieces", type=Path)
    e = s.add_parser("export")
    e.add_argument("dossier", type=Path)
    e.add_argument("--sortie", type=Path)
    # avant Python 3.13, « -120,50 » passe pour une option et non pour un montant
    o = a.parse_args([re.sub(r"^(-\d+),(\d+)$", r"\1.\2", x) for x in sys.argv[1:]])
    if not o.dossier.is_dir():
        arret(f"{o.dossier} n'est pas un dossier")
    sys.exit({"controle": controle, "export": export}[o.commande](o))
