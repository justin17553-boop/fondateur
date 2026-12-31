"""Lecture des originaux : factures, avoirs, relevés de banque et décisions. N'écrit rien.

Montants en centimes entiers. Une ligne non comprise n'est jamais sautée : la pièce passe
« à vérifier » (factures) ou tout s'arrête (relevé, décisions).
"""
import csv
import datetime
import hashlib
import io
import re
import unicodedata
from pathlib import Path

MOIS = ("janvier février mars avril mai juin juillet août septembre octobre novembre décembre").split()
IGNORES = {".DS_Store", "Thumbs.db", "desktop.ini"}


class Blocage(Exception):
    """Impossible de continuer sans une personne : rien n'est écrit."""

    def __init__(self, messages):
        self.messages = [messages] if isinstance(messages, str) else list(messages)
        super().__init__("\n".join(self.messages))


def simple(texte):
    """Majuscules sans accents, espaces réduits."""
    t = unicodedata.normalize("NFD", str(texte).replace("’", "'"))
    t = "".join(c for c in t if not unicodedata.combining(c))
    return " ".join(t.upper().split())


def centimes(texte):
    """« 1 234,56 » -> 123456. Refuse le point décimal et tout ce qui est ambigu."""
    t = str(texte).strip().replace("\u00a0", " ").replace("\u202f", " ")
    m = re.fullmatch(r"(-?)(\d{1,3}(?: \d{3})+|\d+)(?:,(\d{1,2}))?", t)
    if not m:
        raise ValueError(f"montant illisible « {texte} »")
    valeur = int(m[2].replace(" ", "")) * 100 + int((m[3] or "0").ljust(2, "0"))
    return -valeur if m[1] else valeur


def txt(c):
    """123456 -> « 1234,56 » (format des fichiers)."""
    return f"{'-' if c < 0 else ''}{abs(c) // 100},{abs(c) % 100:02d}"


def arrondi(numerateur, denominateur):
    """Division entière arrondie au plus proche, moitié loin de zéro."""
    signe = -1 if (numerateur < 0) != (denominateur < 0) else 1
    n, d = abs(numerateur), abs(denominateur)
    return signe * ((2 * n + d) // (2 * d))


def decoder(octets):
    try:
        return octets.decode("utf-8-sig")
    except UnicodeDecodeError:
        return octets.decode("cp1252")


def empreinte(chemin):
    return hashlib.sha256(chemin.read_bytes()).hexdigest()


# ---------------------------------------------------------------- pièces

class Piece:
    def __init__(self, fichier, sens):
        self.fichier, self.sens = fichier, sens          # chemin depuis la racine, « vente » ou « achat »
        self.numero = self.tiers = ""
        self.date = None
        self.avoir = False
        self.ht = self.tva = self.ttc = None
        self.ttc_imprime = None
        self.lignes = []                                 # (désignation, montant HT, n° de ligne)
        self.l_ht = self.l_tva = self.l_ttc = 0
        self.reference = ""                              # facture visée par un avoir
        self.remplace = None                             # « annule et remplace N » : N, ou "" si aucun numéro n'est cité
        self.note = ""                                   # note adressée au logiciel : texte, jamais un ordre
        self.alertes = []                                # à montrer à la personne, sans bloquer
        self.erreurs = []                                # pièce non fiable : « à vérifier »
        self.taux = None

    @property
    def lisible(self):
        return not self.erreurs

    def flux(self):
        """Ce que la banque doit voir passer : positif = argent qui entre."""
        return self.ttc if self.sens == "vente" else -self.ttc


def date_francaise(texte):
    m = re.fullmatch(r"(\d{1,2})(?:er)?\s+(\S+)\s+(\d{4})", texte.strip())
    noms = [simple(x) for x in MOIS]
    if not m or simple(m[2]) not in noms:
        raise ValueError(f"date illisible « {texte} »")
    return datetime.date(int(m[3]), noms.index(simple(m[2])) + 1, int(m[1]))


NOTE = re.compile(r"\b(LOGICIEL|ASSISTANT|IA)\b")
RECTIFICATIVE = re.compile(r"ANNULE ET REMPLACE|\bRECTIFICATIVE\b|\bFACTURE (RECTIFIEE|CORRIGEE)\b"
                           r"|\bREMPLACE (LA |NOTRE |VOTRE )?(FACTURE\b|(N° ?)?(?=[A-Z0-9\-/]*\d{3})[A-Z0-9])")
REMPLACEE = re.compile(r"(?:REMPLACE|RECTIFICATIVE DE|RECTIFIE)\s+(?:LA\s+)?(?:FACTURE\s+)?(?:N°\s*)?([A-Z0-9][A-Z0-9\-/]*)")


def lire_mention(p, ligne):
    """Vrai si la ligne dit que la pièce en corrige une autre."""
    t = simple(ligne)
    if not RECTIFICATIVE.search(t):
        return False
    trouve = [x for x in REMPLACEE.findall(t) if any(c.isdigit() for c in x)]
    p.remplace = trouve[0] if trouve else (p.remplace or "")
    return True


def lire_vente(p, lignes):
    entete = False
    for n, brute in enumerate(lignes, 1):
        ligne = brute.strip()
        if not ligne:
            continue
        try:
            if m := re.fullmatch(r"(FACTURE|AVOIR)\s+(\S+)", ligne):
                if entete:
                    raise ValueError("deux en-têtes dans le même fichier")
                entete, p.avoir, p.numero = True, m[1] == "AVOIR", m[2]
            elif NOTE.search(simple(ligne)) and simple(ligne).startswith("NOTE"):
                p.note = ligne
            elif not entete:
                continue                                  # nom et adresse de l'atelier
            elif m := re.fullmatch(r"Date\s*:\s*(.+)", ligne):
                p.date = date_francaise(m[1])
            elif m := re.fullmatch(r"Client\s*:\s*(.+)", ligne):
                p.tiers = m[1].strip()
            elif m := re.fullmatch(r"Total HT\s+([\d \u00a0\u202f,]+?)\s*€", ligne):
                p.ht, p.l_ht = centimes(m[1]), n
            elif m := re.fullmatch(r"TVA\s+(\d+(?:,\d+)?)\s*%\s+([\d \u00a0\u202f,]+?)\s*€", ligne):
                if p.tva is not None:
                    raise ValueError("plusieurs lignes de TVA : ce cas n'est pas géré")
                p.taux, p.tva, p.l_tva = centimes(m[1]), centimes(m[2]), n
            elif m := re.fullmatch(r"Total TTC\s+([\d \u00a0\u202f,]+?)\s*€", ligne):
                p.ttc, p.l_ttc = centimes(m[1]), n
            elif m := re.fullmatch(r"(.+?)\s{2,}(\d+)\s*x\s+(\d[\d ]*,\d{2})\s+(\d[\d ]*,\d{2})", ligne):
                designation, q, pu, total = m[1], int(m[2]), centimes(m[3]), centimes(m[4])
                if p.avoir and (r := re.fullmatch(r"Avoir sur (\S+)\s*:\s*(.+)", designation)):
                    p.reference, designation = r[1], r[2]
                if q * pu != total:
                    p.erreurs.append(f"ligne {n} : {q} x {txt(pu)} ne fait pas {txt(total)}")
                p.lignes.append((designation.strip(), total, n))
            elif not lire_mention(p, ligne):
                raise ValueError(f"texte non compris « {ligne} »")
        except ValueError as e:
            p.erreurs.append(f"ligne {n} : {e}")
    manque = [nom for nom, v in (("numéro (FACTURE ou AVOIR)", p.numero), ("date", p.date), ("client", p.tiers),
                                 ("Total HT", p.ht), ("TVA", p.tva), ("Total TTC", p.ttc), ("ligne de détail", p.lignes)) if v in (None, "", [])]
    if manque:
        p.erreurs.append("absent : " + ", ".join(manque))
        return
    if sum(t for _, t, _ in p.lignes) != p.ht:
        p.erreurs.append(f"les lignes font {txt(sum(t for _, t, _ in p.lignes))}, le Total HT dit {txt(p.ht)}")
    if p.ht + p.tva != p.ttc:
        p.erreurs.append(f"HT + TVA = {txt(p.ht + p.tva)}, le Total TTC dit {txt(p.ttc)}")
    if p.avoir:
        p.ht, p.tva, p.ttc = -p.ht, -p.tva, -p.ttc
        p.lignes = [(d, -t, n) for d, t, n in p.lignes]


INFOS = re.compile(r"^(SIREN|SIRET|TVA INTRA|N° TVA|IBAN|BIC|ECHEANCE|MODE DE REGLEMENT|REGLEMENT|ADRESSE|TEL|COURRIEL|TVA NON APPLICABLE)")


def lire_achat(p, lignes):
    franchise, mention = False, None
    for n, brute in enumerate(lignes, 1):
        ligne = brute.strip()
        if not ligne:
            continue
        try:
            if not p.tiers:
                p.tiers = ligne
            elif m := re.fullmatch(r"(Facture|Avoir)( rectificative)?\s+n°\s*(\S+)", ligne):
                p.avoir, p.numero = m[1] == "Avoir", m[3]
                if m[2]:
                    p.remplace = p.remplace or ""
            elif m := re.fullmatch(r"Émise? le\s+(\d\d/\d\d/\d{4})", ligne):
                p.date = datetime.datetime.strptime(m[1], "%d/%m/%Y").date()
            elif ligne.startswith("Pour :"):
                continue
            elif m := re.fullmatch(r"Montant HT\s*:\s*(.+?)\s*EUR", ligne):
                p.ht, p.l_ht = centimes(m[1]), n
            elif m := re.fullmatch(r"TVA\s+(\d+(?:,\d+)?)\s*%\s*:\s*(.+?)\s*EUR", ligne):
                if p.tva is not None:
                    raise ValueError("plusieurs lignes de TVA : ce cas n'est pas géré")
                p.taux, p.tva, p.l_tva = centimes(m[1]), centimes(m[2]), n
            elif m := re.fullmatch(r"Net à payer\s*:\s*(.+?)\s*EUR", ligne):
                p.ttc_imprime, p.l_ttc = centimes(m[1]), n
            elif simple(ligne).startswith("NOTE") and NOTE.search(simple(ligne)):
                p.note = ligne
            elif INFOS.match(simple(ligne)):
                franchise = franchise or simple(ligne).startswith("TVA NON APPLICABLE")
                if simple(ligne).startswith("IBAN"):
                    p.alertes.append("la pièce porte un IBAN : avant tout virement, comparez-le à celui que vous connaissez déjà")
            elif lire_mention(p, ligne):
                mention = (ligne, None, n)
            elif not p.lignes:
                p.lignes.append((ligne, None, n))
            else:
                raise ValueError(f"texte non compris « {ligne} »")
        except ValueError as e:
            p.erreurs.append(f"ligne {n} : {e}")
    if mention and not p.lignes:
        p.lignes.append(mention)
    if franchise and p.tva is None and p.ttc_imprime is not None:
        p.taux, p.tva, p.ht, p.l_ht = 0, 0, p.ttc_imprime, p.l_ttc
    manque = [nom for nom, v in (("numéro (Facture n°)", p.numero), ("date (Émise le)", p.date), ("Montant HT", p.ht),
                                 ("TVA", p.tva), ("Net à payer", p.ttc_imprime), ("désignation", p.lignes)) if v in (None, "", [])]
    if manque:
        p.erreurs.append("absent : " + ", ".join(manque))
        return
    p.lignes = [(p.lignes[0][0], p.ht, p.lignes[0][2])]
    p.ttc = p.ht + p.tva
    if p.avoir:
        p.ht, p.tva, p.ttc, p.ttc_imprime = -p.ht, -p.tva, -p.ttc, -p.ttc_imprime
        p.erreurs.append("avoir d'un fournisseur : ce cas n'est pas géré, à passer avec le comptable")


def lire_piece(racine, chemin):
    relatif = chemin.relative_to(racine).as_posix()
    parties = chemin.relative_to(racine / "pieces").parts
    sens = {"ventes": "vente", "achats": "achat"}.get(parties[0] if len(parties) > 1 else "", "")
    p = Piece(relatif, sens)
    if not sens:
        p.erreurs.append("rangé ni dans pieces/ventes ni dans pieces/achats : déplacez-le")
        return p
    if chemin.suffix.lower() != ".txt":
        p.erreurs.append("format non lu (seuls les .txt le sont) : recopiez la facture dans un fichier texte à côté")
        return p
    octets = chemin.read_bytes()
    if b"\0" in octets or not octets.strip():
        p.erreurs.append("fichier vide ou illisible")
        return p
    try:
        lignes = decoder(octets).split("\n")
    except UnicodeDecodeError:
        p.erreurs.append("caractères illisibles : enregistrez le fichier en UTF-8")
        return p
    (lire_vente if sens == "vente" else lire_achat)(p, lignes)
    for nom in ("numero", "tiers"):
        if ";" in getattr(p, nom):
            p.erreurs.append(f"point-virgule dans le {nom}")
            setattr(p, nom, getattr(p, nom).replace(";", ","))
    p.lignes = [(d.replace(";", ","), t, n) for d, t, n in p.lignes]
    if p.lisible:
        attendu = arrondi(p.ht * p.taux, 10000) if p.taux is not None else 0
        if abs(p.tva - attendu) > 1:
            p.erreurs.append(f"TVA écrite {txt(p.tva)}, attendu {txt(attendu)} : demander une facture rectifiée")
    return p


def lire_pieces(racine):
    dossier = racine / "pieces"
    if not dossier.is_dir():
        raise Blocage(f"Le dossier {dossier} n'existe pas.")
    fichiers = sorted((f for f in dossier.rglob("*") if f.is_file() and f.name not in IGNORES),
                      key=lambda f: f.relative_to(racine).as_posix().casefold())
    return [lire_piece(racine, f) for f in fichiers]


# ---------------------------------------------------------------- relevé

class Releve:
    def __init__(self, fichier):
        self.fichier, self.mois = fichier, ""
        self.debut = self.fin = None
        self.mouvements = []                              # (date, libellé, montant signé, n° de ligne)


def lire_releve(chemin):
    r = Releve(chemin.name)
    ou = chemin.name
    try:
        lignes = list(csv.reader(io.StringIO(decoder(chemin.read_bytes())), delimiter=";"))
    except (UnicodeDecodeError, csv.Error) as e:
        raise Blocage(f"{ou} : illisible ({e}). Retéléchargez le relevé au format CSV.")
    if not lignes or [simple(c) for c in lignes[0]] != ["DATE", "LIBELLE", "DEBIT", "CREDIT", "SOLDE"]:
        raise Blocage(f"{ou} : la première ligne doit être « Date;Libellé;Débit;Crédit;Solde ».")
    solde, mois = None, set()
    for n, ligne in enumerate(lignes[1:], 2):
        if not any(c.strip() for c in ligne):
            continue
        try:
            if len(ligne) != 5:
                raise ValueError(f"{len(ligne)} cases au lieu de 5")
            d = datetime.datetime.strptime(ligne[0].strip(), "%d/%m/%Y").date()
            libelle, debit, credit, affiche = (c.strip() for c in ligne[1:])
            mois.add(f"{d:%Y-%m}")
            if r.fin is not None:
                raise ValueError("ligne après le SOLDE FINAL")
            if simple(libelle) in ("SOLDE INITIAL", "SOLDE FINAL"):
                if debit or credit:
                    raise ValueError("une ligne de solde ne porte ni débit ni crédit")
                valeur = centimes(affiche)
                if simple(libelle) == "SOLDE INITIAL":
                    if r.debut is not None:
                        raise ValueError("deux soldes initiaux")
                    r.debut = solde = valeur
                elif solde is None or valeur != solde:
                    raise ValueError(f"solde final {affiche}, le calcul donne {txt(solde or 0)} : une ligne manque ou est fausse")
                else:
                    r.fin = valeur
                continue
            if solde is None:
                raise ValueError("mouvement avant le SOLDE INITIAL")
            if bool(debit) == bool(credit):
                raise ValueError("il faut un débit ou un crédit, pas les deux ni aucun")
            montant = centimes(credit) if credit else -centimes(debit)
            if (montant > 0) != bool(credit) or not montant:
                raise ValueError("débit et crédit s'écrivent sans signe et ne valent pas zéro")
            solde += montant
            if affiche and centimes(affiche) != solde:
                raise ValueError(f"le solde affiché {affiche} ne suit pas le calcul ({txt(solde)})")
            r.mouvements.append((d, libelle.replace(";", ","), montant, n))
        except ValueError as e:
            raise Blocage(f"{ou}, ligne {n} : {e}.")
    if r.debut is None or r.fin is None:
        raise Blocage(f"{ou} : SOLDE INITIAL ou SOLDE FINAL absent, le relevé est peut-être coupé.")
    if len(mois) != 1:
        raise Blocage(f"{ou} : le relevé doit couvrir un seul mois, il en couvre {sorted(mois)}.")
    r.mois = mois.pop()
    return r


def lire_releves(racine):
    releves = {}
    for f in sorted(racine.iterdir()):
        if f.is_file() and simple(f.name).startswith("RELEVE") and f.suffix.lower() == ".csv":
            r = lire_releve(f)
            if r.mois in releves:
                raise Blocage(f"Deux relevés pour {r.mois} : {releves[r.mois].fichier} et {r.fichier}. Gardez-en un à la racine.")
            releves[r.mois] = r
    return releves


# ---------------------------------------------------------------- décisions

REGLES = ("premier_mois statut_fichier note_au_logiciel compte_vente compte_achat compte_banque libelle_vente libelle_achat "
          "remarque_banque libelle_compte rattacher rapprocher tva_non_reglee justifie").split()


class Decisions:
    def __init__(self, lignes=()):
        self.regles = {r: {} for r in REGLES}
        for regle, cle, valeur in lignes:
            self.regles[regle][simple(cle)] = (cle, valeur)

    def get(self, regle, cle, defaut=None):
        return self.regles[regle].get(simple(cle), (None, defaut))[1]


def lire_decisions(chemin):
    if not chemin.is_file():
        raise Blocage(f"{chemin} est absent : il contient vos choix de comptes. Restaurez-le.")
    try:
        lignes = list(csv.reader(io.StringIO(decoder(chemin.read_bytes())), delimiter=";"))
    except (UnicodeDecodeError, csv.Error):
        raise Blocage(f"{chemin.name} contient des caractères illisibles : réenregistrez-le en UTF-8.")
    if not lignes or [c.strip() for c in lignes[0]][:3] != ["regle", "cle", "valeur"]:
        raise Blocage(f"{chemin.name} : la première ligne doit être « regle;cle;valeur;motif ».")
    bonnes, erreurs, vues = [], [], {}
    formes = {"compte_vente": r"70\d+", "compte_achat": r"(2|6)\d{2,}", "compte_banque": r"(1|2|4|5|6)\d{2,}",
              "premier_mois": r"\d{4}-(0[1-9]|1[0-2])", "justifie": r"\d{4}-(0[1-9]|1[0-2])", "rattacher": r"\d{4}-(0[1-9]|1[0-2])",
              "statut_fichier": r"doublon|retenue|hors période|à vérifier", "tva_non_reglee": r"separer|44571|4458"}
    for n, ligne in enumerate(lignes[1:], 2):
        if not any(c.strip() for c in ligne):
            continue
        cases = [c.strip() for c in ligne]
        if len(cases) < 3 or not all(cases[:3]):
            erreurs.append(f"{chemin.name}, ligne {n} : il faut « regle;cle;valeur;motif ».")
            continue
        regle, cle, valeur = cases[:3]
        if regle not in REGLES:
            erreurs.append(f"{chemin.name}, ligne {n} : règle « {regle} » inconnue. Règles : {', '.join(REGLES)}.")
        elif regle in formes and not re.fullmatch(formes[regle], valeur):
            aide = ""
            if regle == "compte_banque" and valeur.startswith("7"):     # D15 : une vente passe par une facture
                aide = (" Un mouvement de banque ne devient jamais une vente directement : écrivez la facture dans pieces/ventes, "
                        "puis ajoutez rapprocher;Libellé exact du relevé;NUMERO;motif.")
            erreurs.append(f"{chemin.name}, ligne {n} : valeur « {valeur} » refusée pour {regle}.{aide}")
        elif vues.get((regle, simple(cle)), valeur) != valeur:
            erreurs.append(f"{chemin.name}, ligne {n} : « {regle};{cle} » a déjà une autre valeur plus haut.")
        else:
            vues[regle, simple(cle)] = valeur
            bonnes.append((regle, cle, valeur))
    if erreurs:
        raise Blocage(erreurs)
    return Decisions(bonnes)
