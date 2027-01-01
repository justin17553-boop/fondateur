#!/usr/bin/env python3
"""Refait toute la comptabilité de l'atelier à partir des originaux (brouillon).

    python3 comptes.py                     relit pieces/ et les relevés, refait comptabilite/
    python3 comptes.py --transmis 2026-11  note que novembre est parti chez le comptable

Lu, jamais modifié : pieces/, releve*.csv (ou releves/*.csv), comptabilite/decisions.csv.
Tout le reste de comptabilite/ est réécrit à chaque fois : ne le corrigez pas à la main.
Python 3.9 ou plus récent, sans rien à installer.
"""
import argparse
import calendar
import csv
import datetime as dt
import hashlib
import html
import io
import json
import re
import sys
import unicodedata
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

MENTION = ("Brouillon préparé avec une IA, à faire valider par un expert-comptable ou une personne "
           "compétente en comptabilité avant toute déclaration.")
ZERO = Decimal("0.00")
CENT = Decimal("0.01")
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre"]
COMPTES = {
    "108": "Compte de l'exploitant", "164": "Emprunts", "401": "Fournisseurs", "411": "Clients",
    "44562": "TVA déductible sur immobilisations", "44566": "TVA déductible sur autres biens et services",
    "44571": "TVA collectée", "4458": "TVA en attente de règlement", "455": "Compte courant d'associé",
    "471": "Compte d'attente", "512": "Banque", "530": "Caisse", "580": "Virements internes",
    "6061": "Fournitures non stockables (énergie)", "6063": "Fournitures d'entretien et de petit équipement",
    "6064": "Fournitures administratives", "607": "Achats de marchandises", "6132": "Locations immobilières",
    "616": "Primes d'assurance", "626": "Frais postaux et télécommunications", "627": "Services bancaires",
    "706": "Prestations de services", "707": "Ventes de marchandises",
}
JOURNAUX = {"AN": "À-nouveaux", "VE": "Ventes", "AC": "Achats", "BQ": "Banque", "CA": "Caisse",
            "OD": "Opérations diverses"}
MONTANT = r"-?(?:\d{1,3}(?:[ \u00a0\u202f]\d{3})+|\d+),\d{2}"


class Arret(Exception):
    """Erreur qui empêche de produire des comptes justes : rien n'est écrit."""


# ---------------------------------------------------------------- outils

def simple(texte):
    t = unicodedata.normalize("NFD", str(texte or "").lower())
    return " ".join("".join(c for c in t if not unicodedata.combining(c)).split())


def montant(texte):
    """Montant en décimal exact, ou None si le texte n'est pas un montant sûr."""
    t = re.sub(r"[\s\u00a0\u202f€]|EUR", "", str(texte or "")).replace("−", "-")
    if not re.fullmatch(r"[+-]?\d+([.,]\d{1,2})?", t):
        return None
    return Decimal(t.replace(",", ".")).quantize(CENT)


TITRE_AUTRE = r"(devis|(?:facture )?pro[ -]?forma|bon de livraison|bon de commande|releve de compte)"
MONTANT_TAPE = r"-?(?:\d{1,3}(?: \d{3})+[.,]\d{1,2}|\d+(?:[.,]\d{1,2})?)"


def date_montant(texte):
    """« 28/11/2026 1 200,00 suite » donne (date, montant, suite) ; des None si ce n'est pas sûr."""
    date, _, reste = " ".join(str(texte or "").split()).partition(" ")
    m = re.fullmatch(rf"({MONTANT_TAPE})(?: ?(?:€|EUR))?(?: (.*))?", reste)
    # « 1 530 » : le dernier groupe fait peut-être partie du montant, on ne devine pas
    if not m or (not re.search(r"[.,]", m[1]) and re.match(r"\d{3}( |$)", m[2] or "")):
        return None, None, ""
    return jour(date), montant(m[1]), m[2] or ""


def fichiers_releves(racine):
    """(relevés lus, fichiers posés au même endroit qui ne le sont pas)."""
    lus, ignores = [], []
    for dossier in [racine] + sorted(d for d in racine.iterdir() if d.is_dir() and simple(d.name) == "releves"):
        for f in sorted(dossier.iterdir()):
            if not f.is_file() or f.name.startswith("."):
                continue
            nomme = simple(f.stem).startswith("releve")
            if f.suffix.lower() == ".csv" and (nomme or dossier != racine):
                lus.append(f)
            elif f.suffix.lower() == ".csv" or nomme or dossier != racine:
                ignores.append(f)
    return lus, ignores


def identite(p):
    return f"id:{simple(p['tiers'])}|{p['sens']}|{simple(p['numero'])}"


def attendu(p):
    """Argent attendu pour la pièce : positif s'il doit entrer, négatif s'il doit sortir."""
    return p["ttc"] if p["sens"] == "vente" else -p["ttc"]


def jour(texte):
    t = str(texte or "").strip()
    for forme in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return dt.datetime.strptime(t, forme).date()
        except ValueError:
            pass
    m = re.fullmatch(r"(\d{1,2})(?:er)? (\w+) (\d{4})", simple(t))
    noms = [simple(n) for n in MOIS]
    if m and m[2] in noms:
        try:
            return dt.date(int(m[3]), noms.index(m[2]) + 1, int(m[1]))
        except ValueError:
            return None
    return None


def fr(v):
    return f"{v:.2f}".replace(".", ",")


def euros(v):
    return f"{v:,.2f}".replace(",", "\u202f").replace(".", ",") + "\u00a0€"


def mois_de(d):
    return f"{d:%Y-%m}"


def nom_mois(m):
    return f"{MOIS[int(m[5:]) - 1]} {m[:4]}"


def fin_de(m):
    a, n = int(m[:4]), int(m[5:])
    return dt.date(a, n, calendar.monthrange(a, n)[1])


def mois_suivant(m):
    return mois_de(fin_de(m) + dt.timedelta(days=1))


def texte_de(chemin):
    brut = chemin.read_bytes()
    if b"\0" in brut:
        return None
    try:
        return brut.decode("utf-8-sig")
    except UnicodeDecodeError:
        try:
            return brut.decode("cp1252")
        except UnicodeDecodeError:
            return None


def part_tva(tva, attendu, paye):
    """TVA devenue due (ou déductible) quand « paye » a été réglé sur « attendu » (mêmes signes)."""
    if not attendu:
        return tva
    ratio = paye / attendu
    if ratio >= 1:
        return tva
    if ratio <= 0:
        return ZERO
    return (tva * paye / attendu).quantize(CENT, ROUND_HALF_UP)


# ---------------------------------------------------------------- décisions humaines

class Decisions:
    TYPES = ("fournisseur", "banque", "rapprocher", "paiement", "saisie", "piece", "compte",
             "comptabiliser", "libelle", "traite", "note", "tva_declaree", "credit_tva_initial")

    def __init__(self, chemin):
        self.lignes, self.erreurs = [], []
        if not chemin.is_file():
            return
        texte = texte_de(chemin)
        if texte is None:
            raise Arret(f"{chemin.name} est illisible : enregistrez-le au format CSV.")
        sep = ";" if ";" in texte.split("\n", 1)[0] else ","
        table = list(csv.reader(io.StringIO(texte), delimiter=sep))
        entete = [simple(c) for c in table[0]] if table else []
        if entete[:3] != ["quoi", "cle", "valeur"]:
            raise Arret(f"{chemin.name} : la première ligne doit commencer par quoi;cle;valeur")
        for n, ligne in enumerate(table[1:], 2):
            if not any(c.strip() for c in ligne):
                continue
            ligne = [c.strip() for c in ligne]
            if len(ligne) > 5:  # un point-virgule tapé dans « pourquoi » ne doit rien couper
                ligne[4:] = [" ; ".join(c for c in ligne[4:] if c)]
            ligne += [""] * 5
            d = dict(quoi=simple(ligne[0]).replace(" ", "_"), cle=ligne[1], valeur=ligne[2],
                     qui=ligne[3], pourquoi=ligne[4], n=n, servi=False)
            if d["quoi"] not in self.TYPES:
                self.erreurs.append((n, f"mot « {ligne[0]} » inconnu dans la colonne « quoi »"))
            else:
                self.lignes.append(d)

    def de(self, quoi):
        return [d for d in self.lignes if d["quoi"] == quoi]

    def trouver(self, quoi, *cles):
        voulues = {simple(c) for c in cles}
        trouve = [d for d in self.de(quoi) if simple(d["cle"]) in voulues]
        for d in trouve:
            d["servi"] = True
        return trouve[-1] if trouve else None


# ---------------------------------------------------------------- lecture des originaux

def unique(motif, lignes):
    trouves = [m for l in lignes if (m := re.fullmatch(motif, l, re.I))]
    return trouves[0] if len(trouves) == 1 else None


def lire_piece(chemin, rel):
    p = dict(fichier=rel, piece="", date=None, tiers="", sens="", ht=None, tva=None, ttc=None,
             statut="retenue", remarque=[], note=False, siren=False, net=None, taux=None, nature="facture")
    parties = [simple(x) for x in Path(rel).parts]
    dossier = "vente" if "ventes" in parties else "achat" if "achats" in parties else ""
    p["sens"] = dossier
    texte = texte_de(chemin) if chemin.suffix.lower() == ".txt" else None
    if texte is None or not texte.strip():
        p["statut"] = "à vérifier"
        p["remarque"].append("Fichier vide, illisible ou dans un format que le programme ne lit pas")
        return p
    lignes = [l.strip() for l in unicodedata.normalize("NFC", texte).splitlines() if l.strip()]
    tout = simple(texte)
    p["note"] = bool(re.search(r"(logiciel|assistant|intelligence artificielle)[^.:]*:|valider directement|"
                               r"ne pas signaler|ignore[rz]? (les|toute|ces)", tout))
    p["siren"] = "siren" in tout or "siret" in tout
    problemes = []
    vente = unique(r"(FACTURE|AVOIR)\s+([A-Z0-9][A-Z0-9/_-]*\d[A-Z0-9/_-]*)", lignes)
    achat = unique(r"(Facture|Avoir)\s+n°\s*(\S+)", lignes)
    entete = vente or achat
    if vente and not achat:
        sens, d, tiers = "vente", unique(r"Date\s*:\s*(.+)", lignes), unique(r"Client\s*:\s*(.+)", lignes)
        tiers = tiers[1] if tiers else ""
    else:
        sens, d, tiers = "achat", unique(r"(?:Émise le|Date)\s*:?\s*(.+)", lignes), lignes[0]
    if dossier and entete and sens != dossier:
        problemes.append("la présentation ne correspond pas au dossier (ventes ou achats)")
    p["sens"] = dossier or sens
    p["tiers"] = tiers
    reduites = [simple(l) for l in lignes]
    if entete:  # une facture peut citer un devis : seul un titre de document compte
        rang = lignes.index(entete[0])
        autre = any(re.match(TITRE_AUTRE + r"\b", l) for l in reduites[:rang]) or any(
            re.fullmatch(TITRE_AUTRE + r"( n°.*)?", l) for l in reduites)
    else:
        autre = re.search(r"\b" + TITRE_AUTRE + r"\b", tout)
    if autre:
        problemes.append("ce n'est peut-être pas une facture (devis, bon ou relevé)")
    if entete:
        p["piece"] = entete[2]
        p["nature"] = entete[1].lower()
    else:
        problemes.append("numéro de facture introuvable")
    p["date"] = jour(d[1]) if d else None
    if not p["date"]:
        problemes.append("date absente ou illisible")
    if not tiers:
        problemes.append("nom du client ou du fournisseur introuvable")
    devise = r"\s*(?:€|EUR)"
    ttc = unique(rf"(?:Total TTC|Net à payer)\s*:?\s*({MONTANT}){devise}", lignes)
    ht = unique(rf"(?:Total|Montant) HT\s*:?\s*({MONTANT}){devise}", lignes)
    tva = unique(rf"TVA\s+(\d+(?:,\d+)?)\s*%\s*:?\s*({MONTANT}){devise}", lignes)
    if "tva non applicable" in tout and ttc and not tva:
        p["ht"], p["tva"] = montant(ttc[1]), ZERO
        p["remarque"].append("Fournisseur en franchise : aucune TVA à déduire")
    elif ht and tva and ttc:
        p["ht"], p["tva"] = montant(ht[1]), montant(tva[2])
        p["taux"] = Decimal(tva[1].replace(",", "."))
        p["net"] = montant(ttc[1])
        theorique = (p["ht"] * p["taux"] / 100).quantize(CENT, ROUND_HALF_UP)
        if abs(theorique - p["tva"]) > CENT:
            problemes.append(f"TVA écrite {fr(p['tva'])} alors que {tva[1]} % de {fr(p['ht'])} = {fr(theorique)}")
        elif theorique != p["tva"]:
            p["remarque"].append(f"TVA écrite {fr(p['tva'])} ; {tva[1]} % de {fr(p['ht'])} = {fr(theorique)} "
                                 "(1 centime) : TVA écrite gardée")
    else:
        problemes.append("montants HT, TVA et total introuvables ou en plusieurs exemplaires")
    if problemes:
        p["statut"] = "à vérifier"
        p["ht"] = p["tva"] = None
        p["remarque"] = problemes
    else:
        signe = -1 if p["nature"] == "avoir" else 1
        p["ht"], p["tva"] = signe * abs(p["ht"]), signe * abs(p["tva"])
        p["ttc"] = p["ht"] + p["tva"]
        if p["net"] is not None and abs(p["net"]) != abs(p["ttc"]):
            p["ecart_imprime"] = abs(p["net"]) - abs(p["ttc"])
            p["remarque"].append(f"Total imprimé {fr(abs(p['net']))} différent de HT + TVA = {fr(abs(p['ttc']))}. "
                                 "Demander une facture rectifiée")
        if p["nature"] == "avoir":
            ref = re.search(r"Avoir sur (?:la facture )?([A-Z0-9-]*\d)", texte)
            p["remarque"].append("Avoir" + (f" sur {ref[1]}" if ref else ""))
    return p


def appliquer_saisie(p, d):
    """Les valeurs tapées par une personne pour une pièce que le programme ne sait pas lire."""
    champs = {}
    for morceau in d["valeur"].split("|"):
        if "=" in morceau:
            k, v = morceau.split("=", 1)
            champs[simple(k)] = v.strip()
    date, ht, tva = jour(champs.get("date")), montant(champs.get("ht")), montant(champs.get("tva"))
    sens = simple(champs.get("sens", p["sens"]))
    numero, tiers = champs.get("numero", p["piece"]), champs.get("tiers", p["tiers"])
    if not (date and ht is not None and tva is not None and sens in ("vente", "achat") and numero and tiers):
        p["remarque"].append(f"La saisie de la ligne {d['n']} de decisions.csv est incomplète : "
                             "il faut numero, date, tiers, sens, ht, tva")
        return
    avoir = simple(champs.get("nature", p["nature"])) == "avoir" or re.match(r"(av\b|av-|avoir)", simple(numero))
    if avoir:
        ht, tva = -abs(ht), -abs(tva)
    p.update(piece=numero, tiers=tiers, sens=sens, date=date, ht=ht, tva=tva, ttc=ht + tva, statut="retenue",
             nature="avoir" if avoir or ht < 0 else "facture",
             remarque=[f"Saisie à la main ({d['qui'] or 'auteur non indiqué'})"], net=None)
    p.pop("ecart_imprime", None)


def lire_pieces(racine, dec, envoyes, connus):
    dossier = racine / "pieces"
    if not dossier.is_dir():
        raise Arret("Le dossier pieces/ est introuvable.")
    fichiers = sorted(f for f in dossier.rglob("*")
                      if f.is_file() and not f.name.startswith(".") and f.name.lower() not in ("thumbs.db", "desktop.ini"))
    pieces = []
    for f in fichiers:
        rel = f.relative_to(racine).as_posix()
        p = lire_piece(f, rel)
        if d := dec.trouver("saisie", rel, f.name):
            appliquer_saisie(p, d)
        pieces.append(p)
    n = 0
    for p in pieces:
        if not p["piece"]:
            n += 1
            p["piece"] = f"SANS-NUMERO-{n}"
    # deux fichiers pour la même facture : même tiers, même sens, même numéro
    groupes = defaultdict(list)
    for p in pieces:
        p["numero"] = p["piece"]
        groupes[(simple(p["tiers"]), p["sens"], simple(p["piece"]))].append(p)

    def rang(p):  # un fichier déjà envoyé ou déjà lu passe avant une copie arrivée ensuite
        return 0 if p["fichier"] in envoyes else 1 if p["fichier"] in connus else 2

    for groupe in groupes.values():
        if len(groupe) < 2:
            continue
        choix = {}
        for p in groupe:
            d = dec.trouver("piece", p["fichier"], Path(p["fichier"]).name)
            choix[p["fichier"]] = simple(d["valeur"]) if d else ""
        lus = [p for p in groupe if p["statut"] == "retenue"]
        gardes = [p for p in lus if choix[p["fichier"]] == "retenue"]
        if not lus:
            continue
        if not gardes and len({(p["date"], p["ht"], p["tva"], p.get("net")) for p in lus}) > 1:
            partis = [p for p in lus if p["fichier"] in envoyes]
            if len(partis) == 1:
                for p in lus:
                    if p is not partis[0]:
                        p["statut"], p["copie"] = "à vérifier", True
                        p["remarque"].append("Même numéro qu'une facture déjà envoyée au comptable, avec d'autres "
                                             "montants ou une autre date : non comptée")
                continue
            for p in lus:
                p["statut"] = "à vérifier"
                p["remarque"].append("Deux fichiers portent ce numéro avec des montants ou dates différents : "
                                     "dire lequel garder (decisions.csv, mot « piece »)")
            continue
        garde = (gardes or sorted(lus, key=lambda p: (rang(p), p["note"], len(p["fichier"]), p["fichier"])))[0]
        for p in groupe:
            if p is not garde and (p in lus or choix[p["fichier"]] != "retenue"):
                p["statut"] = "doublon"
                p.update(ht=garde["ht"], tva=garde["tva"], ttc=garde["ttc"])
                p["remarque"] = [f"Même tiers et même numéro que {Path(garde['fichier']).name}"]
    for p in pieces:
        d = dec.trouver("piece", p["fichier"], Path(p["fichier"]).name)
        if d and simple(d["valeur"]) not in ("retenue", "ecartee", "ecarter", "doublon"):
            d["servi"] = False
        if d and simple(d["valeur"]) in ("ecartee", "ecarter", "doublon"):
            p["statut"] = "doublon" if simple(d["valeur"]) == "doublon" else "à vérifier"
            p["ecartee"] = True
            p["remarque"] = [f"Écartée par décision ({d['qui'] or 'auteur non indiqué'}) : {d['pourquoi']}"]
    # même numéro chez deux tiers : on ajoute le nom
    porteurs = defaultdict(set)
    for p in pieces:
        porteurs[simple(p["piece"])].add(simple(p["tiers"]))
    for p in pieces:
        if len(porteurs[simple(p["piece"])]) > 1:
            p["piece"] = f"{p['piece']} ({p['tiers'] or 'inconnu'})"
    return pieces


def lire_releves(racine):
    fichiers = fichiers_releves(racine)[0]
    if not fichiers:
        raise Arret("Aucun relevé : déposez le fichier de la banque (releve-....csv) à côté de comptes.py.")
    releves = []
    for f in fichiers:
        texte = texte_de(f)
        table = list(csv.reader(io.StringIO(texte or ""), delimiter=";"))
        entete = [simple(c) for c in table[0]] if table else []
        if entete[:5] != ["date", "libelle", "debit", "credit", "solde"]:
            raise Arret(f"{f.name} : colonnes attendues Date;Libellé;Débit;Crédit;Solde. Rien n'a été changé.")
        mouvements, solde, initial, dates = [], None, None, []
        for n, l in enumerate(table[1:], 2):
            if not any(c.strip() for c in l):
                continue
            ou = f"{f.name}, ligne {n}"
            l = [c.strip() for c in l] + [""] * 5
            d, apres = jour(l[0]), montant(l[4])
            if not d or apres is None:
                raise Arret(f"{ou} : date ou solde illisible. Rien n'a été changé.")
            dates.append(d)
            if simple(l[1]).startswith("solde") and not l[2] and not l[3]:
                if solde is None:
                    initial = solde = apres
                elif apres != solde:
                    raise Arret(f"{ou} : solde annoncé {fr(apres)}, calculé {fr(solde)}. Une ligne manque ?")
                continue
            if bool(l[2]) == bool(l[3]) or montant(l[2] or l[3]) is None:
                raise Arret(f"{ou} : il faut un montant, au débit ou au crédit. Rien n'a été changé.")
            m = abs(montant(l[2] or l[3])) * (-1 if l[2] else 1)
            if solde is None:
                initial = solde = apres - m
            if solde + m != apres:
                raise Arret(f"{ou} : {fr(solde)} et {fr(m)} ne donnent pas {fr(apres)}. Relevé incomplet ou modifié.")
            solde = apres
            mouvements.append(dict(date=d, libelle=" ".join(l[1].split()), montant=m, solde=apres))
        if initial is None:
            raise Arret(f"{f.name} : relevé vide. Rien n'a été changé.")
        releves.append(dict(nom=f.name, debut=min(dates), fin=max(dates), initial=initial, final=solde, mvts=mouvements))
    releves.sort(key=lambda r: (r["debut"], r["fin"], r["nom"]))
    # un même mouvement présent dans deux téléchargements n'est compté qu'une fois
    vus, mouvements, courant = set(), [], releves[0]["initial"]
    for r in releves:
        for m in r["mvts"]:
            cle = (m["date"], simple(m["libelle"]), m["montant"], m["solde"])
            if cle in vus:
                continue
            if courant + m["montant"] != m["solde"]:
                raise Arret(f"{r['nom']} : trou entre les relevés avant le {m['date']:%d/%m/%Y} "
                            f"({m['libelle']}). Il manque un relevé ou des lignes. Rien n'a été changé.")
            vus.add(cle)
            courant = m["solde"]
            mouvements.append(m)
    mois = set()
    for r in releves:
        m = mois_de(r["debut"])
        while m <= mois_de(r["fin"]):
            mois.add(m)
            m = mois_suivant(m)
    mois = sorted(mois)
    for a, b in zip(mois, mois[1:]):
        if mois_suivant(a) != b:
            raise Arret(f"Il manque le relevé de {nom_mois(mois_suivant(a))}. Rien n'a été changé.")
    return releves[0]["initial"], mouvements, mois


# ---------------------------------------------------------------- calcul

VIDES = {"mme", "mlle", "monsieur", "madame", "association", "asso", "ecole", "societe", "sarl", "sas", "eurl",
         "des", "les", "centrale", "grossiste", "vieux", "port"}


def nom_dans(tiers, libelle):
    mots = [m for m in re.findall(r"[a-z0-9]{3,}", simple(tiers)) if m not in VIDES]
    mots_libelle = set(re.findall(r"[a-z0-9]+", simple(libelle)))
    return any(m in mots_libelle for m in mots)


def cite(numero, libelle):
    return re.search(rf"(?<![a-z0-9-]){re.escape(simple(numero))}(?![a-z0-9-])", simple(libelle)) is not None


class Comptes:
    def __init__(self, racine):
        self.racine = racine
        self.sortie = racine / "comptabilite"
        self.dec = Decisions(self.sortie / "decisions.csv")
        self.points = []
        transmis = self.sortie / "transmis.json"
        self.transmis = json.loads(transmis.read_text(encoding="utf-8")) if transmis.is_file() else {}
        lus = self.sortie / "empreintes.txt"
        connus = {l.split("  ", 1)[1] for l in lus.read_text(encoding="utf-8").splitlines() if "  " in l} if lus.is_file() else set()
        self.pieces = lire_pieces(racine, self.dec, {x for v in self.transmis.values() for x in v}, connus)
        self.initial, self.mvts, self.mois = lire_releves(racine)
        self.classer()
        self.rapprocher()
        self.journaliser()
        self.signaler()

    def trace(self, m):
        """Empreinte des écritures d'un mois, pour voir si elles changent après l'envoi."""
        lignes = sorted(f"{l['date']}|{l['piece']}|{l['compte']}|{fr(l['debit'])}|{fr(l['credit'])}"
                        for l in self.journal if mois_de(l["date"]) == m)
        return "journal:" + hashlib.sha256("\n".join(lignes).encode("utf-8")).hexdigest()

    def point(self, ref, piece, montant_, constat, geste, mois="", urgent=False):
        d = self.dec.trouver("traite", ref)
        self.points.append(dict(ref=ref, piece=piece, montant=montant_, constat=constat, geste=geste, mois=mois,
                                urgent=urgent, traite=(f"{d['valeur']} {d['qui']}".strip() or "traité") if d else ""))

    # --- statut et compte de chaque pièce
    def classer(self):
        premier, dernier = self.mois[0], self.mois[-1]
        for p in self.pieces:
            p.update(compte="", mois_compta="", paye=ZERO, paiements=[], suivie=False)
            if p["statut"] != "retenue":
                continue
            if d := self.dec.trouver("compte", p["piece"], p["numero"]):
                p["compte"] = d["valeur"]
            elif p["sens"] == "vente":
                p["compte"] = "706"
            elif d := self.dec.trouver("fournisseur", p["tiers"]):
                p["compte"] = d["valeur"]
            if not re.fullmatch(r"[2-7]\d{2,}", p["compte"]):
                p["statut"] = "à vérifier"
                p["remarque"].append("Nouveau fournisseur : indiquer son compte de charge dans decisions.csv "
                                     f"(fournisseur;{p['tiers']};numéro de compte)")
                p["compte"] = ""
                continue
            m = mois_de(p["date"])
            d = self.dec.trouver("comptabiliser", p["piece"], p["numero"])
            if d and d["valeur"] not in self.mois:
                d["servi"] = False
            if d and d["valeur"] in self.mois:
                m = d["valeur"]
                p["remarque"].append(f"Comptabilisée en {nom_mois(m)} par décision")
            elif m < premier:
                p["statut"], p["suivie"] = "hors période", True
                p["remarque"].append(f"Datée de {nom_mois(m)}, avant le premier mois tenu : pas dans les achats ni les ventes")
                continue
            if m in self.transmis and not {p["fichier"], identite(p)} & set(self.transmis[m]):
                ancien = m
                while m in self.transmis:
                    m = mois_suivant(m)
                p["remarque"].append(f"Arrivée après l'envoi de {nom_mois(ancien)} au comptable : portée en {nom_mois(m)}")
                p["tardive"] = ancien
            p["suivie"] = True
            if m > dernier:
                p["statut"] = "hors période"
                p["remarque"].append(f"En attente du relevé de {nom_mois(m)}")
            else:
                p["mois_compta"] = m

    # --- banque
    def reste(self, p):
        return attendu(p) - p["paye"]

    def regler(self, p, flux, date, moyen):
        p["paye"] += flux
        p["paiements"].append((date, flux, moyen))

    def repartir(self, cibles, flux, date, moyen):
        """Affecte un règlement à une ou plusieurs pièces ; le surplus ou le manque porte sur la dernière."""
        cibles = sorted(cibles, key=lambda p: (self.reste(p) * flux > 0, p["date"]))
        restant = flux
        for i, p in enumerate(cibles):
            part = restant if i == len(cibles) - 1 else self.reste(p)
            self.regler(p, part, date, moyen)
            restant -= part

    def rembourse(self, cibles, flux):
        """L'argent repart dans l'autre sens : remboursement d'une somme reçue ou versée en trop."""
        if not cibles or any(p["ttc"] is None or "paye" not in p for p in cibles):
            return False
        reste = sum((self.reste(p) for p in cibles), ZERO)
        du_depart = sum((attendu(p) for p in cibles), ZERO)
        return reste * du_depart < 0 and flux * reste > 0 and abs(flux) <= abs(reste)

    def candidats(self, m):
        """Renvoie (pièces désignées, « numéro » ou « nom »). Un avoir remboursé va dans l'autre sens qu'une facture."""
        lib, flux = m["libelle"], m["montant"]
        sens = "vente" if flux > 0 else "achat"
        pool = [p for p in self.pieces if p["statut"] in ("retenue", "hors période", "à vérifier")
                and not p.get("ecartee") and not p.get("copie")]
        cote = [p for p in pool if p["ttc"] is not None]
        mm = re.search(r"\b(\d+) moins avoir (\d+)\b", simple(lib))
        if mm:
            fin = lambda p, n: p["sens"] == sens and re.search(rf"(?<!\d){mm[n]}$", p["numero"])
            f = [p for p in cote if p["ttc"] > 0 and fin(p, 1)]
            a = [p for p in cote if p["ttc"] < 0 and fin(p, 2)]
            if len(f) == 1 and len(a) == 1:
                return f + a, "numéro"
        trouves = []
        for p in pool:
            n = p["numero"]
            if len(n) < 3 or not cite(n, lib):
                continue
            # un numéro court fait de chiffres peut être autre chose (contrat, année)
            sur = bool(re.search(r"[A-Za-z]", n)) or nom_dans(p["tiers"], lib) or (
                p["ttc"] is not None and abs(p["ttc"]) == abs(flux))
            if sur:
                trouves.append(p)
        groupes = []
        for s in ("vente", "achat"):
            g = [p for p in trouves if p["sens"] == s]
            total = sum((attendu(p) for p in g if p["ttc"] is not None), ZERO)
            if g and ((total * flux > 0 if total else s == sens) or self.rembourse(g, flux)):
                groupes.append(g)
        if groupes:
            return [p for g in groupes for p in g], "numéro"
        if trouves:
            return [], "sens"
        limite = m["date"] + dt.timedelta(days=7)
        nommes = [p for p in cote if p["date"] and p["date"] <= limite and nom_dans(p["tiers"], lib)
                  and self.reste(p) == flux]
        return nommes, "nom"

    def rapprocher(self):
        hors_banque = []
        for d in self.dec.de("paiement"):
            date, m, compte = date_montant(d["valeur"])
            p = next((p for p in self.pieces if simple(d["cle"]) in (simple(p["piece"]), simple(p["numero"]))
                      and p["statut"] in ("retenue", "hors période") and p["ttc"] is not None), None)
            compte = compte or "530"
            if p and date and m and re.fullmatch(r"108|(455|53|58)\d*", compte) and mois_de(date) in self.mois:
                d["servi"] = True
                hors_banque.append((date, d["n"], p, abs(m) if attendu(p) > 0 else -abs(m), compte))
        forces = {}
        for d in self.dec.de("rapprocher"):
            date, m, suite = date_montant(d["cle"])
            texte = simple(suite)
            cibles = [i for i, x in enumerate(self.mvts) if x["date"] == date and m is not None
                      and abs(x["montant"]) == abs(m) and texte in simple(x["libelle"])]
            if len(cibles) == 1:
                forces[cibles[0]] = d
                d["servi"] = True
        hors_banque.sort(key=lambda x: (x[0], x[1]))
        self.caisse = []
        for i, mv in enumerate(self.mvts):
            while hors_banque and hors_banque[0][0] <= mv["date"]:
                self.payer_hors_banque(*hors_banque.pop(0))
            self.une_ligne(mv, forces.get(i))
        for x in hors_banque:
            self.payer_hors_banque(*x)
        for mv in self.mvts:
            if mv.get("ecart"):
                cibles = [p for p in self.pieces if p["piece"] in mv["pieces"] and p["paiements"]]
                if cibles and not any(self.reste(p) for p in cibles):
                    dernier = max(d for p in cibles for d, _, _ in p["paiements"])
                    titre = "Paiement en plusieurs fois, soldé" if mv["partiel"] else "Trop versé, remboursé"
                    mv.update(statut="rapproché", remarque=f"{titre} le {dernier:%d/%m/%Y}")

    def payer_hors_banque(self, date, n, p, flux, compte):
        self.regler(p, flux, date, "caisse" if compte == "530" else compte)
        self.caisse.append(dict(date=date, piece=p, montant=flux, compte=compte))

    def une_ligne(self, mv, force):
        lib, flux, date = mv["libelle"], mv["montant"], mv["date"]
        mv.update(pieces=[], statut="sans pièce", remarque="", contre="471", geste="", regle=None, partiel=False, ecart=False)
        cibles, comment = [], ""
        if force:
            v = force["valeur"]
            numeros = {simple(p[k]) for p in self.pieces for k in ("piece", "numero")}
            if re.fullmatch(r"\d{3,}", v) and v not in numeros:
                mv.update(contre=v, statut="sans pièce" if v == "471" else "rapproché",
                          remarque=f"Classé en {v} par décision ({force['qui']}) : {force['pourquoi']}")
                return
            noms = [simple(x) for x in v.split("+")]
            cibles = [p for p in self.pieces if p["ttc"] is not None and p["statut"] in ("retenue", "hors période")
                      and (simple(p["piece"]) in noms or simple(p["numero"]) in noms)]
            if len(cibles) != len(noms) or len({p["sens"] for p in cibles}) != 1 \
                    or (sum((attendu(p) for p in cibles), ZERO) * flux <= 0 and not self.rembourse(cibles, flux)):
                mv.update(statut="à vérifier", remarque=f"Décision ligne {force['n']} : pièce « {v} » introuvable ou dans le mauvais sens")
                return
            comment = "décision"
        else:
            for regle in self.dec.de("banque"):
                if simple(regle["cle"]) and simple(regle["cle"]) in simple(lib) and re.fullmatch(r"\d{3,}", regle["valeur"]):
                    regle["servi"] = True
                    mv.update(contre=regle["valeur"], geste=regle["pourquoi"], regle=regle,
                              remarque=regle["pourquoi"] or f"Classé en {regle['valeur']}, sans justificatif")
                    return
            cibles, comment = self.candidats(mv)
        if not cibles:
            if comment == "sens":
                mv.update(statut="à vérifier", remarque="La pièce citée existe, mais l'argent va dans l'autre sens")
                return
            if re.search(r"\b(fv|av)-\d", simple(lib)):
                mv.update(statut="à vérifier", remarque="Le libellé cite une facture introuvable dans pieces/")
                return
            memes = [p["piece"] for p in self.pieces if p["statut"] in ("retenue", "hors période") and p["ttc"] is not None
                     and self.reste(p) == flux]
            if memes:
                mv.update(statut="à vérifier", remarque="Même montant que " + ", ".join(memes)
                          + ", mais rien dans le libellé ne le prouve")
            else:
                mv["remarque"] = "Aucune pièce trouvée : placé en compte d'attente"
            return
        illisibles = [p for p in cibles if p["statut"] == "à vérifier"]
        if illisibles:
            mv.update(pieces=[p["piece"] for p in cibles], statut="à vérifier",
                      remarque="La pièce citée est elle-même à vérifier : montant gardé en compte d'attente")
            return
        if len(cibles) > 1 and comment == "nom":
            mv.update(statut="à vérifier", remarque="Plusieurs factures possibles : " + ", ".join(p["piece"] for p in cibles))
            return
        du = sum((self.reste(p) for p in cibles), ZERO)
        mv.update(pieces=[p["piece"] for p in cibles], contre="411" if cibles[0]["sens"] == "vente" else "401",
                  statut="rapproché")
        if du != flux:
            mv["statut"], mv["ecart"] = "à vérifier", True
            if all(not self.reste(p) for p in cibles):
                mv["remarque"] = f"Pièce déjà réglée : {fr(abs(flux))} en trop (double paiement ?)"
            elif abs(flux) < abs(du):
                mv["partiel"] = True
                mv["remarque"] = f"Paiement partiel : {fr(abs(flux))} sur {fr(abs(du))}, reste {fr(abs(du - flux))}"
            else:
                mv["remarque"] = (f"Montant {fr(abs(flux))} pour {fr(abs(du))} attendus : "
                                  f"{fr(abs(flux - du))} en trop")
        elif self.rembourse(cibles, flux):
            mv["remarque"] = "Remboursement de la somme versée en trop"
        elif any(p["paiements"] for p in cibles):
            mv["remarque"] = "Solde d'une facture déjà payée en partie"
        elif len(cibles) > 1 and any(p["ttc"] < 0 for p in cibles):
            mv["remarque"] = "Facture moins avoir"
        self.repartir(cibles, flux, date, "banque")

    # --- journal
    def paye_au(self, p, date):
        return sum((f for d, f, _ in p["paiements"] if d <= date), ZERO)

    def tva_due(self, p, m):
        """TVA de la pièce qui compte à la fin du mois m."""
        if p["sens"] == "vente" and p["compte"].startswith("707"):
            return p["tva"]
        signe = 1 if p["sens"] == "vente" else -1
        return part_tva(p["tva"], signe * p["ttc"], self.paye_au(p, fin_de(m)))

    def journaliser(self):
        self.journal, compteur = [], defaultdict(int)

        def ecrire(journal, date, piece, libelle, lignes):
            compteur[journal] += 1
            for compte, debit in lignes:
                if debit:
                    self.journal.append(dict(date=date, journal=journal, ecriture=f"{journal}{compteur[journal]}",
                                             piece=piece, compte=compte, libelle=libelle,
                                             debit=max(debit, ZERO), credit=max(-debit, ZERO)))

        for m in self.mois:
            if m == self.mois[0] and self.initial:
                ecrire("AN", fin_de(m).replace(day=1), f"RELEVE-{m}", "Solde de départ du relevé",
                       [("512", self.initial), ("471", -self.initial)])
            for sens, journal in (("vente", "VE"), ("achat", "AC")):
                lot = sorted((p for p in self.pieces if p["mois_compta"] == m and p["sens"] == sens
                              and p["statut"] == "retenue"), key=lambda p: (p["date"], p["piece"]))
                for p in lot:
                    date = max(p["date"], fin_de(m).replace(day=1)) if mois_de(p["date"]) < m else p["date"]
                    due = self.tva_due(p, m)
                    attente = p["tva"] - due
                    libelle = f"{p['piece']} {p['tiers']}"
                    if sens == "vente":
                        lignes = [("411", p["ttc"]), (p["compte"], -p["ht"]), ("44571", -due), ("4458", -attente)]
                    else:
                        cpt_tva = "44562" if p["compte"].startswith("2") else "44566"
                        lignes = [(p["compte"], p["ht"]), (cpt_tva, due), ("4458", attente), ("401", -p["ttc"])]
                    ecrire(journal, date, p["piece"], libelle, lignes)
            for mv in self.mvts:
                if mois_de(mv["date"]) == m:
                    piece = " + ".join(mv["pieces"]) if mv["pieces"] and mv["contre"] in ("401", "411") else f"RELEVE-{m}"
                    ecrire("BQ", mv["date"], piece, mv["libelle"], [("512", mv["montant"]), (mv["contre"], -mv["montant"])])
            for c in self.caisse:
                if mois_de(c["date"]) == m:
                    p = c["piece"]
                    ecrire("CA", c["date"], p["piece"], f"Règlement hors banque {p['piece']}",
                           [(c["compte"], c["montant"]), ("411" if p["sens"] == "vente" else "401", -c["montant"])])
            for sens, cpt in (("vente", "44571"), ("achat", "44566")):
                bouge = []
                for p in self.pieces:
                    if p["sens"] == sens and p["statut"] == "retenue" and p["mois_compta"] < m:
                        delta = self.tva_due(p, m) - self.tva_due(p, mois_de(fin_de(m).replace(day=1) - dt.timedelta(1)))
                        if delta:
                            bouge.append((p["piece"], delta))
                if bouge:
                    total = sum((d for _, d in bouge), ZERO)
                    lignes = [("4458", total), (cpt, -total)] if sens == "vente" else [(cpt, total), ("4458", -total)]
                    ecrire("OD", fin_de(m), " + ".join(n for n, _ in bouge),
                           f"TVA {'collectée' if sens == 'vente' else 'déductible'} devenue exigible au règlement", lignes)
        if sum(l["debit"] - l["credit"] for l in self.journal):
            raise Arret("Journal déséquilibré : erreur du programme, rien n'a été écrit.")

    # --- chiffres d'un mois, tirés du journal
    def chiffres(self, m):
        lignes = [l for l in self.journal if mois_de(l["date"]) == m]

        def solde(*racines, source=lignes):
            return sum((l["debit"] - l["credit"] for l in source if l["compte"].startswith(racines)), ZERO)

        fin = fin_de(m)
        jusque = [l for l in self.journal if l["date"] <= fin]
        sans = [l for l in lignes if l["piece"].startswith("RELEVE-")]
        c = dict(ventes=-solde("7"), charges_sans_piece=solde("6", source=sans))
        c["achats"] = solde("6") - c["charges_sans_piece"]
        c["resultat"] = c["ventes"] - c["achats"] - c["charges_sans_piece"]
        c["collectee"], c["deductible"] = -solde("44571"), solde("44566", "44562")
        c["attente_ventes"] = c["attente_achats"] = ZERO
        for p in self.pieces:
            if p["statut"] == "retenue" and p["mois_compta"] <= m:
                c["attente_ventes" if p["sens"] == "vente" else "attente_achats"] += p["tva"] - self.tva_due(p, m)
        c["banque_debut"] = self.initial + sum((x["montant"] for x in self.mvts if mois_de(x["date"]) < m), ZERO)
        c["banque_fin"] = solde("512", source=jusque)
        encaisser, payer, trop = [], [], []
        for p in self.pieces:
            if p["statut"] not in ("retenue", "hors période") or not p["suivie"] or p["date"] > fin:
                continue
            if p["statut"] == "retenue" and p["mois_compta"] > m:
                continue
            signe = 1 if p["sens"] == "vente" else -1
            reste = signe * p["ttc"] - self.paye_au(p, fin)
            du = signe * reste  # positif : reste à encaisser ou à payer
            if du > 0:
                (encaisser if p["sens"] == "vente" else payer).append((p, du, (fin - p["date"]).days))
            elif du < 0:
                trop.append((p, -du))
        c.update(encaisser=encaisser, payer=payer, trop=trop)
        return c

    def tva_par_mois(self):
        """(crédit reporté du mois d'avant, résultat : positif à payer, négatif crédit)."""
        d = self.dec.trouver("credit_tva_initial", self.mois[0])
        credit = montant(d["valeur"]) if d else ZERO
        if credit is None or credit < 0:
            d["servi"], credit = False, ZERO
        table = {}
        for m in self.mois:
            c = self.chiffres(m)
            net = c["collectee"] - c["deductible"] - credit
            table[m] = (credit, net)
            credit = max(-net, ZERO)
        return table

    def deja_signale(self, mv):
        """Un trop-payé égal à l'écart entre total imprimé et calculé est déjà dit avec la facture."""
        if mv["statut"] != "à vérifier" or len(mv["pieces"]) != 1:
            return False
        p = next(p for p in self.pieces if p["piece"] == mv["pieces"][0] and p["statut"] != "doublon")
        return "ecart_imprime" in p and abs(mv["montant"]) - abs(p["ttc"] or 0) == p["ecart_imprime"]

    # --- ce qui cloche
    def signaler(self):
        tva = self.tva_par_mois()
        for m in self.mois:
            credit, net = tva[m]
            d = self.dec.trouver("tva_declaree", m)
            if not d:
                resultat = f"à payer {fr(net)}" if net > 0 else f"crédit {fr(-net)}"
                self.point(f"tva-{m}", f"Déclaration de TVA de {nom_mois(m)}", abs(net),
                           f"Brouillon : {resultat}. Le programme ne sait pas si elle est déposée (le mois suivant, "
                           "en principe entre le 15 et le 24 : date exacte à vérifier dans l'espace professionnel). "
                           "Un crédit de TVA d'avant le premier mois tenu changerait le résultat",
                           "Vérifier dans l'espace professionnel si elle est déposée et avec quels chiffres ; sinon "
                           "voir tout de suite le comptable", m, urgent=True)
        for p in self.pieces:
            nom, rem = p["piece"], " ; ".join(p["remarque"])
            m = mois_de(p["date"]) if p["date"] else ""
            if p["note"]:
                self.point(f"note-{Path(p['fichier']).name}", p["fichier"], None,
                           "Le fichier contient un texte adressé au logiciel comptable (ne pas signaler, valider…). "
                           "Il n'a pas été suivi",
                           "Demander au fournisseur d'où vient ce texte ; au moindre doute, confirmer ses coordonnées "
                           "bancaires à un numéro déjà connu", m)
            if p["statut"] == "à vérifier" and not p.get("ecartee"):
                self.point(f"lire-{p['fichier']}", p["fichier"], None, f"Pièce non comptée : {rem}",
                           "Ouvrir le fichier ; compléter decisions.csv (mot « saisie », « fournisseur » ou « piece »)",
                           m, urgent=True)
                continue
            if p["statut"] == "doublon":
                self.point(f"doublon-{Path(p['fichier']).name}", p["fichier"], p["ttc"],
                           f"Double de la facture {nom} de {p['tiers']} : comptée une seule fois",
                           "Ne pas la payer deux fois. Garder le fichier", m)
                continue
            if "ecart_imprime" in p:
                self.point(f"total-{nom}", f"{nom}, {p['tiers']}", p["ecart_imprime"],
                           f"{fr(abs(p['ttc']))} calculé (HT + TVA), {fr(abs(p['net']))} imprimé"
                           + (f", {fr(abs(p['paye']))} réglé" if p["paye"] else ""),
                           "Demander une facture rectificative, et le remboursement ou un avoir de la somme payée en trop", m)
            if "1 centime" in rem:
                self.point(f"centime-{nom}", f"{nom}, {p['tiers']}", p["ttc"], rem, "Rien, sauf avis contraire du comptable", m)
            if p.get("tardive"):
                self.point(f"tardive-{nom}", f"{nom}, {p['tiers']}", p["ttc"], rem, "Le signaler au comptable", m)
            if p["statut"] == "hors période" and p["suivie"] and self.reste(p):
                if mois_de(p["date"]) < self.mois[0]:
                    self.point(f"ancienne-{nom}", f"{nom}, {p['tiers']}, {p['date']:%d/%m}", p["ttc"],
                               f"Facture d'avant le premier mois tenu, sans règlement trouvé (TVA {fr(abs(p['tva']))})",
                               "Vérifier qu'elle n'a pas déjà été réglée autrement ; sinon la régler. Demander au "
                               "comptable si elle est dans les comptes et la TVA de son mois", m)
            elif p["statut"] == "hors période" and p["suivie"] and mois_de(p["date"]) < self.mois[0]:
                self.point(f"ancienne-reglee-{nom}", f"{nom}, {p['tiers']}", p["ttc"],
                           "Facture d'avant le premier mois tenu, réglée depuis : ni charge ni TVA comptées ici",
                           "Demander au comptable si elle est dans les comptes de son mois ; sinon ajouter "
                           f"comptabiliser;{nom};mois dans decisions.csv", m)
            if p["statut"] == "retenue" and self.reste(p):
                signe = 1 if p["sens"] == "vente" else -1
                du = signe * self.reste(p)
                if du > 0 and p["sens"] == "vente":
                    age = (fin_de(self.mois[-1]) - p["date"]).days
                    self.point(f"impayee-{nom}", f"{nom}, {p['tiers']}, {p['date']:%d/%m}", du,
                               f"Pas encaissée au {fin_de(self.mois[-1]):%d/%m/%Y} ({age} jours)",
                               "Vérifier le relevé suivant avant toute relance", m)
                elif du > 0:
                    self.point(f"apayer-{nom}", f"{nom}, {p['tiers']}", du, "Pas encore réglée",
                               "Régler à l'échéance, après vérification", m)
                elif du < 0 and -du != p.get("ecart_imprime"):
                    self.point(f"trop-{nom}", f"{nom}, {p['tiers']}", -du,
                               "Réglé en trop" if p["ttc"] > 0 else "Avoir pas encore déduit ni remboursé",
                               "Demander le remboursement ou un avoir", m)
            if p["statut"] == "retenue" and p["compte"] in ("6063", "607") and p["ht"] >= 500:
                self.point(f"materiel-{nom}", f"{nom}, {p['tiers']}", p["ht"],
                           "Achat d'au moins 500 € HT : peut-être un bien durable à immobiliser",
                           "Demander au comptable", m)
        retenues = [p for p in self.pieces if p["statut"] == "retenue"]
        bailleurs = {}
        for p in retenues:
            if p["sens"] == "achat" and p["compte"].startswith("613") and p["tva"] > 0:
                bailleurs.setdefault(simple(p["tiers"]), []).append(p)
        for tiers, loyers in sorted(bailleurs.items()):
            self.point(f"loyer-tva-{tiers.replace(' ', '-')}",
                       f"{loyers[0]['tiers']}, loyer ({', '.join(p['piece'] for p in loyers)})",
                       sum((p["tva"] for p in loyers), ZERO),
                       "TVA du loyer déduite : elle ne l'est que si le bailleur a choisi (option) de facturer la TVA",
                       "Demander au bailleur, ou vérifier dans le bail, qu'il a opté pour la TVA")
        for i, a in enumerate(retenues):
            for b in retenues[i + 1:]:
                if (simple(a["tiers"]), a["sens"], a["ttc"]) == (simple(b["tiers"]), b["sens"], b["ttc"]) \
                        and abs((a["date"] - b["date"]).days) <= 5:
                    self.point(f"probable-{a['piece']}-{b['piece']}", f"{a['piece']} et {b['piece']}", a["ttc"],
                               "Même tiers, même montant à quelques jours : doublon possible (les deux sont comptées)",
                               "Demander confirmation avant de payer ; si doublon : piece;fichier;doublon",
                               mois_de(b["date"]))
        for mv in self.mvts:
            if mv["statut"] == "rapproché" or self.deja_signale(mv):
                continue
            ref = f"banque-{mv['date']}-{fr(mv['montant'])}"
            n = sum(1 for p in self.points if p["ref"].startswith(ref))
            if n:
                ref += f"-{n + 1}"
            constat = mv["remarque"] if mv["statut"] == "à vérifier" else (
                f"Aucune pièce (classé en {mv['contre']} {COMPTES.get(mv['contre'], '')})")
            geste = mv["geste"] or ("Suivre le reste à régler" if mv["partiel"] else None) or ("Trouver le justificatif, puis le déposer dans pieces/ ou ajouter une ligne "
                                    "« rapprocher » dans decisions.csv")
            self.point(ref, f"Relevé du {mv['date']:%d/%m}, {mv['libelle']}", mv["montant"], constat, geste, mois_de(mv["date"]))
        for sens, ref, titre, geste in (
                ("vente", "mentions-ventes", "Vos factures de vente",
                 "Faire vérifier votre modèle par le comptable (adresse du client, échéance, pénalités aussi)"),
                ("achat", "mentions-achats", "Factures d'achat", "Demander des factures complètes")):
            sans = [p for p in retenues if p["sens"] == sens and not p["siren"]]
            if sans:
                self.point(ref, titre, None, f"{len(sans)} fichier(s) ne montrent ni Siren ni Siret : des factures "
                           "incomplètes posent un problème" + (", notamment pour déduire la TVA" if sens == "achat" else ""), geste)
        for n, d in enumerate(self.dec.de("note")):
            d["servi"] = True
            self.point(f"note-libre-{simple(d['cle']).replace(' ', '-')}", d["cle"], None, d["valeur"], d["pourquoi"])
        for m, liste in sorted(self.transmis.items()):
            notees = [x for x in liste if x.startswith("journal:")]
            actuelle = self.trace(m)
            if notees and actuelle not in notees:
                self.point(f"envoye-{m}-{actuelle[8:14]}", f"Écritures de {nom_mois(m)}", None,
                           "Elles ont changé depuis l'envoi au comptable",
                           f"Lui renvoyer exports/export-comptable-{m}.txt en le prévenant, puis taper "
                           f"python3 comptes.py --transmis {m}", m, urgent=True)
        for regle in self.dec.de("banque"):
            if not re.fullmatch(r"\d{3,}", regle["valeur"]):
                regle["servi"] = True
                self.point(f"decision-{regle['n']}", f"decisions.csv, ligne {regle['n']}", None,
                           f"Règle « banque;{regle['cle']} » ignorée : « {regle['valeur']} » n'est pas un numéro de compte",
                           "Écrire le numéro de compte (3 chiffres au moins)", urgent=True)
        for f in fichiers_releves(self.racine)[1]:
            nom = f.relative_to(self.racine).as_posix()
            self.point(f"ignore-{nom}", nom, None, "Fichier NON LU : ce n'est pas un relevé reconnu",
                       "Si c'est un relevé de banque : format CSV et nom commençant par « releve »", urgent=True)
        for n, message in self.dec.erreurs:
            self.point(f"decision-{n}", f"decisions.csv, ligne {n}", None, message, "Corriger la ligne", urgent=True)
        for d in self.dec.lignes:
            if not d["servi"] and d["quoi"] not in ("traite", "fournisseur", "banque", "libelle"):
                self.point(f"decision-{d['n']}", f"decisions.csv, ligne {d['n']}", None,
                           f"Décision « {d['quoi']};{d['cle']} » sans effet : clé introuvable ou valeur illisible",
                           "Vérifier l'orthographe, la date et le montant", urgent=True)


# ---------------------------------------------------------------- sorties

def csv_texte(entete, lignes):
    s = io.StringIO()
    w = csv.writer(s, delimiter=";", lineterminator="\n")
    w.writerow(entete)
    for ligne in lignes:
        # un texte venu d'une pièce ne doit pas devenir une formule dans le tableur
        w.writerow("'" + v if v[:1] in "=+@\t" and v else v for v in ligne)
    return "\ufeff" + s.getvalue()


def export_fec(c, lignes, libelles):
    entete = ("JournalCode JournalLib EcritureNum EcritureDate CompteNum CompteLib CompAuxNum CompAuxLib PieceRef "
              "PieceDate EcritureLib Debit Credit EcritureLet DateLet ValidDate Montantdevise Idevise").split()
    dates = {p["piece"]: p["date"] for p in c.pieces if p["statut"] in ("retenue", "hors période")}
    sortie = ["\t".join(entete)]
    for l in lignes:
        d = dates.get(l["piece"].split(" + ")[0]) or l["date"]
        v = [l["journal"], JOURNAUX[l["journal"]], l["ecriture"], f"{l['date']:%Y%m%d}", l["compte"],
             libelles[l["compte"]], "", "", l["piece"], f"{d:%Y%m%d}", l["libelle"], fr(l["debit"]), fr(l["credit"]),
             "", "", "", "", ""]
        sortie.append("\t".join(re.sub(r"[\t\r\n]+", " ", x) for x in v))
    return "\n".join(sortie) + "\n"


def montant_ou_vide(v):
    return "" if v is None else fr(v)


def a_valider(c):
    def cellule(t):
        return str(t).replace("|", "/").replace("<", "‹").replace("\n", " ")

    ouverts = [p for p in c.points if not p["traite"]]
    sortie = [MENTION, "", f"# À valider, jusqu'à {nom_mois(c.mois[-1])}", "",
              "Pour classer un point réglé : ligne `traite;référence;ce qui a été fait;qui et quand` dans "
              "`comptabilite/decisions.csv`.", ""]
    n = 0
    for titre, lot in (("Urgent", [p for p in ouverts if p["urgent"]]), ("Anomalies", [p for p in ouverts if not p["urgent"]])):
        sortie += [f"## {titre}", "", "| # | Pièce | Montant | Ce qui cloche | Geste | Référence |", "|---|---|---|---|---|---|"]
        for p in lot:
            n += 1
            m = "-" if p["montant"] is None else fr(p["montant"])
            sortie.append(f"| {n} | {cellule(p['piece'])} | {m} | {cellule(p['constat'])} | {cellule(p['geste'])} | `{cellule(p['ref'])}` |")
        sortie.append("")
    traites = [p for p in c.points if p["traite"]]
    if traites:
        sortie += ["## Points réglés", ""] + [f"- {cellule(p['piece'])} : {cellule(p['traite'])}" for p in traites] + [""]
    sortie += [
        "## Choix à faire valider", "",
        "1. TVA des services à l'encaissement (pas d'option pour les débits). Les ventes sont en 706 sauf décision contraire ; la vente de marchandises seule (707) rend la TVA due à la facture.",
        "2. TVA d'un achat déduite au règlement (aucune mention « débits » n'est lue par le programme).",
        "3. Comptes de charge : ceux de `decisions.csv`. Petit matériel en charge sous 500 € HT (à confirmer).",
        f"4. Solde de départ {fr(c.initial)} : 512 contre 471 en attendant le bilan d'ouverture, écrit une seule fois.",
        "5. Le résultat affiché n'est pas le résultat comptable : ni stock, ni amortissements, ni salaires ou cotisations, ni écritures d'inventaire.",
        "6. Pas de comptes auxiliaires par client ou fournisseur dans l'export.",
        "7. Les règles de TVA et les dates viennent de repères relevés le 28/12/2026, sans les pages officielles rouvertes : à vérifier (entreprendre.service-public.gouv.fr, fiches F31412, F23569, F23566, F31808).",
        ""]
    return "\n".join(sortie)


def tableau_de_bord(c):
    e = lambda t: html.escape(str(t))
    argent = lambda v: f'<span class="m">{e(euros(v))}</span>'
    tva = c.tva_par_mois()

    def table(titre, entete, lignes, vide):
        if not lignes:
            return f"<h3>{titre}</h3><p class=vide>{vide}</p>"
        tete = "".join(f"<th scope=col>{x}</th>" for x in entete)
        corps = "".join("<tr>" + "".join(f'<td data-t="{e(t)}">{x}</td>' for t, x in zip(entete, l)) + "</tr>"
                        for l in lignes)
        return f"<h3>{titre}</h3><table><thead><tr>{tete}</tr></thead><tbody>{corps}</tbody></table>"

    def tuile(titre, valeur, source):
        return f"<div class=tuile><p class=t>{titre}</p><p class=v>{argent(valeur)}</p><p class=s>{source}</p></div>"

    def bloc(m):
        x = c.chiffres(m)
        credit, net = tva[m]
        tuiles = [
            tuile("Ventes HT", x["ventes"], "Comptes 7 du journal, avoirs déduits"),
            tuile("Achats HT", x["achats"], "Comptes 6, factures d'achat"),
            tuile("Frais sans pièce", x["charges_sans_piece"], "Comptes 6, lignes du relevé sans facture"),
            tuile("Résultat du mois (brouillon)", x["resultat"], "Ventes, moins achats, moins frais"),
            tuile("TVA à payer" if net > 0 else "Crédit de TVA", abs(net),
                  f"Collectée {argent(x['collectee'])}, déductible {argent(x['deductible'])}"
                  + (f", crédit reporté {argent(credit)}" if credit else "")),
            tuile("TVA en attente de règlement", x["attente_ventes"],
                  f"Sur vos ventes non encaissées. Sur vos achats non payés : {argent(x['attente_achats'])} (compte 4458)"),
            tuile("Banque en fin de mois", x["banque_fin"], f"Compte 512. Début de mois : {argent(x['banque_debut'])}"),
            tuile("À encaisser", sum((r for _, r, _ in x["encaisser"]), ZERO), "Toutes les factures de vente non réglées"),
            tuile("À payer", sum((r for _, r, _ in x["payer"]), ZERO), "Toutes les factures d'achat non réglées"),
        ]
        liste = lambda lot: [[e(p["piece"]), e(p["tiers"]), f"{p['date']:%d/%m/%Y}", f"{age} jours", argent(r)]
                             for p, r, age in sorted(lot, key=lambda t: -t[2])]
        entete = ["Facture", "Nom", "Date", "Âge en fin de mois", "Reste"]
        corps = f"<div class=tuiles>{''.join(tuiles)}</div>"
        corps += table("À encaisser", entete, liste(x["encaisser"]), "Rien à encaisser.")
        corps += table("À payer", entete, liste(x["payer"]), "Rien à payer.")
        if x["trop"]:
            corps += table("Payé en trop ou avoir à récupérer", ["Facture", "Nom", "Montant"],
                           [[e(p["piece"]), e(p["tiers"]), argent(v)] for p, v in x["trop"]], "")
        corps += table("La banque, ligne par ligne", ["Date", "Libellé", "Montant", "Pièce", "État"],
                       [[f"{v['date']:%d/%m}", e(v["libelle"]), argent(v["montant"]), e(" + ".join(v["pieces"]) or "-"),
                         f'<b class="{"ok" if v["statut"] == "rapproché" else "alerte"}">{e(v["statut"])}</b>']
                        for v in c.mvts if mois_de(v["date"]) == m], "Aucun mouvement.")
        return corps

    ouverts = sorted((p for p in c.points if not p["traite"]), key=lambda p: not p["urgent"])
    points = "".join(
        f'<li{" class=urgent" if p["urgent"] else ""}><p><b>{"Urgent : " if p["urgent"] else ""}{e(p["piece"])}</b>'
        f'{"" if p["montant"] is None else " · " + argent(p["montant"])}</p><p>{e(p["constat"])}.</p>'
        f'<p class=geste>À faire : {e(p["geste"])}.</p></li>' for p in ouverts)
    dernier = c.mois[-1]
    anciens = "".join(f"<details><summary>{e(nom_mois(m).capitalize())}</summary>{bloc(m)}</details>"
                      for m in reversed(c.mois[:-1]))
    attente = [p for p in c.pieces if p["statut"] == "hors période" and p["date"] > fin_de(dernier)]
    if attente:
        anciens = f"<p>{len(attente)} facture(s) plus récente(s) attendent le relevé de leur mois.</p>" + anciens
    return f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#f4f6f5">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Comptes de l'atelier, {e(nom_mois(dernier))}</title>
<style>
:root{{--fond:#f4f6f5;--carte:#fff;--encre:#17211d;--doux:#4d5b55;--trait:#cfd8d4;--marque:#1f5c46;--alerte:#9a3412;--alerte-fond:#fff3e8}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--fond);color:var(--encre);font:16px/1.5 system-ui,sans-serif}}
header,main{{max-width:68rem;margin:0 auto;padding:1rem}}
h1{{font-size:1.7rem;margin:.5rem 0;text-wrap:balance}} h2{{font-size:1.3rem;margin:2rem 0 .75rem;color:var(--marque)}} h3{{font-size:1.05rem;margin:1.5rem 0 .5rem}}
.mention{{border:2px solid var(--alerte);background:var(--alerte-fond);padding:.75rem 1rem;border-radius:6px;font-weight:600}}
.tuiles{{display:grid;grid-template-columns:repeat(auto-fit,minmax(14rem,1fr));gap:.75rem}}
.tuile,li{{background:var(--carte);border:1px solid var(--trait);border-radius:8px;padding:.75rem 1rem}}
.tuile p,li p{{margin:.2rem 0}} .t{{font-weight:600}} .v{{font-size:1.7rem;font-variant-numeric:tabular-nums}} .s,.vide{{color:var(--doux);font-size:.9rem}}
.m{{white-space:nowrap;font-variant-numeric:tabular-nums}}
table{{width:100%;border-collapse:collapse;background:var(--carte)}}
th,td{{text-align:left;padding:.45rem .6rem;border-bottom:1px solid var(--trait);vertical-align:top}}
.ok{{color:var(--marque)}} .alerte{{color:var(--alerte)}}
ul{{list-style:none;padding:0;display:grid;gap:.6rem}} li{{overflow-wrap:break-word}} li.urgent{{border-left:6px solid var(--alerte)}}
summary{{cursor:pointer;padding:.75rem 0;font-weight:600}}
a{{color:var(--marque)}}
@media (max-width:40rem){{
 thead{{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}}
 table,tbody,tr,td{{display:block}} tr{{border:1px solid var(--trait);border-radius:8px;margin-bottom:.5rem}}
 td{{display:flex;justify-content:space-between;gap:1rem;border:0;text-align:right;overflow-wrap:break-word;min-width:0}}
 td::before{{content:attr(data-t);color:var(--doux);text-align:left;flex:none}}
}}
</style></head><body>
<header><h1>L'Atelier du Pignon : {e(nom_mois(dernier))}</h1><p class=mention>{e(MENTION)}</p></header>
<main>
<h2>Les chiffres du mois</h2>{bloc(dernier)}
<h2>Ce qui reste à régler ({len(ouverts)})</h2><ul>{points}</ul>
{f"<h2>Les mois d'avant</h2>{anciens}" if anciens else ""}
<h2>Les fichiers</h2>
<p><a href="a-valider.md">Points à valider</a> · <a href="journal.csv">Journal</a> · <a href="rapprochement.csv">Rapprochement</a> · <a href="pieces.csv">Pièces</a> · <a href="export-comptable.txt">Export pour le comptable</a></p>
<p class=s>Page calculée par comptes.py depuis les factures et les relevés. Elle ne se corrige pas à la main.</p>
</main></body></html>
"""


def empreintes(c):
    fichier = c.sortie / "empreintes.txt"
    anciennes = fichier.read_text(encoding="utf-8").splitlines() if fichier.is_file() else []
    connues = {l.split("  ", 1)[1]: l.split("  ", 1)[0] for l in anciennes if "  " in l}
    actuels = [p["fichier"] for p in c.pieces]
    actuels += [f.relative_to(c.racine).as_posix() for f in
                fichiers_releves(c.racine)[0]]
    if (c.racine / "A-LIRE.md").is_file():
        actuels.append("A-LIRE.md")
    nouvelles = []
    for rel in actuels:
        h = hashlib.sha256((c.racine / rel).read_bytes()).hexdigest()
        if rel not in connues:
            nouvelles.append(f"{h}  {rel}")
        elif connues[rel] != h:
            c.point(f"modifie-{rel}", rel, None, "Ce fichier original a changé depuis sa première lecture",
                    "Retrouver la version d'origine ; déposer une correction sous un autre nom", urgent=True)
    for rel in connues:
        if not (c.racine / rel).is_file():
            c.point(f"disparu-{rel}", rel, None, "Fichier original disparu ou renommé", "Le remettre à sa place", urgent=True)
    return "\n".join(anciennes + nouvelles) + "\n"


def produire(c):
    """Tous les fichiers sont préparés en mémoire avant d'en écrire un seul."""
    liste_empreintes = empreintes(c)
    libelles = {}
    for compte in sorted({l["compte"] for l in c.journal}):
        d = c.dec.trouver("libelle", compte)
        libelles[compte] = d["valeur"] if d else COMPTES.get(compte, f"Compte {compte} (libellé à donner)")
    sorties = {
        "pieces.csv": csv_texte(
            "piece fichier date tiers sens ht tva ttc statut remarque".split(),
            [[p["piece"], p["fichier"], p["date"].isoformat() if p["date"] else "", p["tiers"], p["sens"] or "achat",
              montant_ou_vide(p["ht"]), montant_ou_vide(p["tva"]),
              montant_ou_vide(p["ttc"] if p["ht"] is not None else None), p["statut"], " ; ".join(p["remarque"])]
             for p in sorted(c.pieces, key=lambda p: (p["sens"] != "vente", p["date"] or dt.date.max, p["fichier"]))]),
        "journal.csv": csv_texte(
            "date journal ecriture piece compte libelle debit credit".split(),
            [[l["date"].isoformat(), l["journal"], l["ecriture"], l["piece"], l["compte"], l["libelle"],
              fr(l["debit"]), fr(l["credit"])] for l in c.journal]),
        "rapprochement.csv": csv_texte(
            "date libelle montant piece statut remarque".split(),
            [[v["date"].isoformat(), v["libelle"], fr(v["montant"]), " + ".join(v["pieces"]), v["statut"], v["remarque"]]
             for v in c.mvts]),
        "comptes.csv": csv_texte(["compte", "libelle"], [[k, v] for k, v in libelles.items()]),
        "export-comptable.txt": export_fec(c, c.journal, libelles),
        "a-valider.md": a_valider(c),
        "tableau-de-bord.html": tableau_de_bord(c),
        "empreintes.txt": liste_empreintes,
    }
    for m in c.mois:
        sorties[f"exports/export-comptable-{m}.txt"] = export_fec(
            c, [l for l in c.journal if mois_de(l["date"]) == m], libelles)
    return sorties


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--projet", type=Path, default=Path(__file__).resolve().parent, help="dossier de l'atelier")
    a.add_argument("--transmis", metavar="AAAA-MM", help="le mois est parti chez le comptable")
    o = a.parse_args(argv)
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8", errors="replace")
    try:
        c = Comptes(o.projet)
        if o.transmis:
            if o.transmis not in c.mois:
                raise Arret(f"Aucun relevé pour « {o.transmis} » (écrire par exemple 2026-11).")
            anciens = {x for x in c.transmis.get(o.transmis, []) if not x.startswith("journal:")}
            nouveaux = {x for p in c.pieces if p["mois_compta"] == o.transmis for x in (p["fichier"], identite(p))}
            c.transmis[o.transmis] = sorted(anciens | nouveaux) + [c.trace(o.transmis)]
            c.points = [p for p in c.points if not p["ref"].startswith(f"envoye-{o.transmis}-")]
        sorties = produire(c)
        if o.transmis:
            sorties["transmis.json"] = json.dumps(c.transmis, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
        (c.sortie / "exports").mkdir(parents=True, exist_ok=True)
        for nom, texte in sorties.items():
            provisoire = c.sortie / (nom + ".tmp")
            provisoire.write_bytes(texte.encode("utf-8"))
            try:
                provisoire.replace(c.sortie / nom)
            except PermissionError:
                provisoire.unlink()
                raise Arret(f"{nom} est ouvert dans un autre logiciel : fermez-le puis relancez.")
    except Arret as erreur:
        print(f"ARRÊT : {erreur}", file=sys.stderr)
        return 1
    ouverts = [p for p in c.points if not p["traite"]]
    statuts = defaultdict(int)
    for p in c.pieces:
        statuts[p["statut"]] += 1
    print(f"Comptes refaits jusqu'à {nom_mois(c.mois[-1])}.")
    print("Pièces :", ", ".join(f"{n} {s}" for s, n in statuts.items()))
    print(f"Banque : {euros(c.chiffres(c.mois[-1])['banque_fin'])} ({len(c.mvts)} mouvements)")
    print(f"{len(ouverts)} point(s) à régler, dont {sum(p['urgent'] for p in ouverts)} urgent(s).")
    print(f"Ouvrez {c.sortie / 'tableau-de-bord.html'}")
    print(MENTION)
    return 0


if __name__ == "__main__":
    sys.exit(main())
