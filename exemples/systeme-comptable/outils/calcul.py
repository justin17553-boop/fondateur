"""Calcul d'un mois : pièces retenues, journal, rapprochement, TVA. N'écrit rien.

Les mois précédents sont recalculés depuis les originaux pour savoir ce qui est déjà compté
et ce qui reste à encaisser ou à payer. Rien n'est repris des fichiers produits.
"""
import calendar
import datetime
import re

from lecture import Blocage, MOIS, arrondi, simple, txt

PLAN = {
    "401": "Fournisseurs", "411": "Clients", "4458": "TVA en attente de régularisation",
    "44566": "TVA déductible sur biens et services", "44571": "TVA collectée", "471": "Compte d'attente", "512": "Banque",
    "6061": "Fournitures non stockables (eau, énergie)", "6063": "Fournitures d'entretien et de petit équipement",
    "6064": "Fournitures administratives", "607": "Achats de marchandises", "6132": "Locations immobilières",
    "616": "Primes d'assurances", "627": "Services bancaires et assimilés", "706": "Prestations de services",
    "707": "Ventes de marchandises",
    # comptes courants qu'un mois suivant peut demander
    "108": "Compte de l'exploitant", "164": "Emprunts", "2154": "Matériel industriel", "2183": "Matériel informatique",
    "2184": "Mobilier", "431": "Sécurité sociale", "44551": "TVA à décaisser", "455": "Associés, comptes courants",
    "580": "Virements internes", "6068": "Autres matières et fournitures", "615": "Entretien et réparations",
    "622": "Honoraires", "623": "Publicité", "625": "Déplacements et réceptions", "626": "Frais postaux et télécommunications",
    "635": "Impôts et taxes", "646": "Cotisations sociales de l'exploitant",
}
SERVICES_ACHAT = ("611", "613", "614", "615", "616", "62")      # TVA déductible au paiement
MOTS_VIDES = {"M", "MME", "MR", "SCI", "SARL", "SAS", "EURL", "DE", "DES", "DU", "LA", "LE", "LES", "ET", "D", "L", "AU", "AUX"}
NATURES = ("ASSOCIATION", "HOTEL", "MAIRIE", "ECOLE", "ATELIER")   # ce qu'est le tiers, au-delà de son lieu ou de son nom
MOTS_BANALS = {"ASSOCIATION", "HOTEL", "MAIRIE", "ECOLE", "CENTRALE", "ENERGIE", "GROSSISTE", "ATELIER"}


def nom_mois(cle, annee=True):
    a, m = cle.split("-")
    return f"{MOIS[int(m) - 1]} {a}" if annee else MOIS[int(m) - 1]


def de_mois(cle, annee=False):
    n = nom_mois(cle, annee)
    return f"d'{n}" if n[0] in "ao" else f"de {n}"


def suivant(cle):
    a, m = map(int, cle.split("-"))
    return f"{a + m // 12}-{m % 12 + 1:02d}"


def mois_de(d):
    return f"{d:%Y-%m}"


def fin_de_mois(cle):
    a, m = map(int, cle.split("-"))
    return datetime.date(a, m, calendar.monthrange(a, m)[1])


def mots(texte):
    return re.findall(r"[A-Z0-9]+", simple(texte))


def cle_tiers(nom):
    """« M. Aubin Lestrade » et « M Aubin Lestrade » sont le même tiers."""
    return " ".join(t for t in mots(nom) if t not in MOTS_VIDES)


def score(s, lus):
    """Force de la ressemblance entre le nom du tiers et les mots d'un libellé."""
    noms = [t for t in mots(s.p.tiers) if t not in MOTS_VIDES]
    communs = [t for t in noms if len(t) >= 3 and t in lus]
    fort = [t for t in communs if t not in MOTS_BANALS and len(t) >= 4]
    return len(communs) if fort or len(communs) >= 2 else 0


def nature_absente(s, lus):
    """« VIR CLUB CYCLO DE BELORME » n'est pas la Mairie de Belorme. « ASSO » vaut « ASSOCIATION »."""
    return any(t in NATURES and not any(len(x) >= 4 and t.startswith(x) for x in lus) for t in mots(s.p.tiers))


def decision_fichier(decisions, regle, p):
    """Une décision vise un fichier par son chemin ou par son seul nom."""
    return decisions.get(regle, p.fichier) or decisions.get(regle, p.fichier.rsplit("/", 1)[-1])


class Suivi:
    """Une pièce connue et ce qui en a été réglé."""

    def __init__(self, piece, numero, mois, comptee):
        self.p, self.numero, self.mois, self.comptee = piece, numero, mois, comptee
        self.regle = 0                  # cumul des mouvements de banque, dans le sens de flux()
        self.dernier = None             # date du dernier règlement
        self.attente = 0                # TVA mise en 4458
        self.bascule = 0                # TVA déjà sortie de 4458
        self.doublons = []
        self.autres_numeros = []        # numéros des rectificatives qui le remplacent

    @property
    def reste(self):
        return self.p.flux() - self.regle


class Mois:
    def __init__(self, cle, releve):
        self.cle, self.releve = cle, releve
        self.pieces = []                # lignes de pieces.csv
        self.journal = []               # lignes de journal.csv
        self.banque = []                # lignes de rapprochement.csv
        self.points = []                # (priorité, titre, explication, geste, montant en centimes ou None)
        self.avertissements = []        # à dire à l'écran
        self.non_classes = []           # originaux non comptés faute de pouvoir les lire
        self.ouverts = []               # Suivi avec un reste, à la fin du mois
        self.fichiers = []              # originaux utilisés


class Livre:
    def __init__(self, pieces, releves, decisions, publies=None):
        self.pieces, self.releves, self.d = pieces, releves, decisions
        # {mois: {fichier: statut}} des pieces.csv déjà produits : sert à reconnaître ce qui est arrivé depuis
        self.publies = publies or {}
        self.sans_piece = []            # mouvements restés sans pièce, qu'une facture tardive pourra solder
        self.suivis = []                # toutes les pièces connues, mois après mois
        self.vus = set()                # fichiers déjà portés dans un mois précédent
        self.numeros = {}               # (année, journal) -> dernier numéro d'écriture

    # ------------------------------------------------------------ enchaînement

    def jusqua(self, cible, apres):
        """Calcule chaque mois du premier à la cible ; apres(mois) est appelé avant de passer au suivant."""
        premier = self.d.get("premier_mois", "mois")
        if not premier:
            raise Blocage("decisions.csv doit dire le premier mois tenu : « premier_mois;mois;2026-11;début du système ».")
        if cible < premier:
            raise Blocage(f"La comptabilité commence en {nom_mois(premier)} : {nom_mois(cible)} n'est pas tenu ici.")
        cle = premier
        while cle <= cible:
            if cle not in self.releves:
                raise Blocage(f"Pas de relevé de banque pour {nom_mois(cle)}. Posez-le à la racine du dossier, "
                              f"sous le nom releve-{simple(MOIS[int(cle[5:]) - 1]).lower()}.csv (ou releve-{cle}.csv).")
            apres(self.mois(cle, cle == cible))
            cle = suivant(cle)

    def mois(self, cle, cible):
        m = Mois(cle, self.releves[cle])
        avant = [c for c in self.releves if c < cle and self.releves[c].fin is not None]
        if avant and suivant(max(avant)) == cle and self.releves[max(avant)].fin != m.releve.debut:
            raise Blocage(f"{m.releve.fichier} : solde initial {txt(m.releve.debut)}, mais le mois précédent finit à "
                          f"{txt(self.releves[max(avant)].fin)}. Il manque des opérations entre les deux.")
        retenues = self.choisir_pieces(m, cible)
        self.apurer(m, retenues)
        self.rapprocher(m)
        self.ecrire_journal(m, retenues)
        self.tableau_pieces(m)
        m.ouverts = [s for s in self.suivis if s.reste]
        self.points(m)
        m.fichiers = sorted({r["fichier"] for r in m.pieces} | {m.releve.fichier})
        return m

    # ------------------------------------------------------------ pièces du mois

    def choisir_pieces(self, m, cible):
        d, cle = self.d, m.cle
        retenues, inconnus = [], []
        m.futures = []
        m.statuts = []                  # (pièce, numéro affiché, statut, remarque fixe ou None, Suivi ou None)
        candidates = []
        for p in self.pieces:
            rattache = decision_fichier(d, "rattacher", p)
            if p.date is None or not p.lisible:
                # sans lecture sûre, la pièce est nommée dans le mois demandé, quelle que soit sa date
                if cible:
                    self.a_verifier(m, p, "; ".join(p.erreurs))
                continue
            if mois_de(p.date) > cle:
                m.futures.append(p)
                continue
            if p.fichier in self.vus and rattache != cle:
                continue
            if rattache and rattache > cle and self.tardive(p, cle):
                continue                    # arrivée après la production de ce mois et rattachée plus tard : il reste tel quel
            candidates.append(p)

        # l'original avant ses doublons : un choix écrit dans decisions.csv l'emporte
        deja_retenues = {f for fichiers in self.publies.values() for f, statut in fichiers.items() if statut == "retenue"}
        candidates.sort(key=lambda p: (self.decision_statut(p) == "doublon", p.remplace is not None, p.fichier not in deja_retenues, p.date, p.numero,
                                       p.fichier.rsplit("/", 1)[-1] != f"{p.numero}.txt", p.fichier.casefold()))
        for p in candidates:
            choix = self.decision_statut(p)
            rattache = decision_fichier(d, "rattacher", p)
            memes = [s for s in self.suivis if simple(s.p.numero) == simple(p.numero) and s.p.fichier != p.fichier]
            identiques = [s for s in memes if cle_tiers(s.p.tiers) == cle_tiers(p.tiers)]
            if p.sens == "vente" and not identiques:
                # un numéro de vente est unique, quel que soit le nom écrit pour le client
                ventes = [s for s in memes if s.p.sens == "vente"]
                if ventes:
                    autre = ventes[0].p
                    if (autre.date, autre.ht, autre.tva, autre.ttc) == (p.date, p.ht, p.tva, p.ttc):
                        identiques = ventes
                        m.avertissements.append(f"{p.fichier} : même numéro, date et montants que {autre.fichier}, mais client écrit "
                                                f"« {p.tiers} » et « {autre.tiers} » : compté une fois, à vérifier.")
                    elif choix != "doublon":
                        self.a_verifier(m, p, f"le numéro de vente {p.numero} est déjà pris par {autre.fichier} : "
                                              "un numéro ne sert qu'une fois, corriger l'une des deux factures")
                        continue
            numero = p.numero
            if identiques:
                s = identiques[0]
                if (s.p.ht, s.p.tva, s.p.ttc) == (p.ht, p.tva, p.ttc) and choix != "retenue":
                    if not self.tardive(p, cle):
                        s.doublons.append(p)
                    if not choix:
                        m.avertissements.append(f"{p.fichier} : doublon de {s.p.fichier} (même tiers, numéro et montants), compté une fois.")
                    m.statuts.append((p, numero, "doublon", None, s))
                    self.vus.add(p.fichier)
                    continue
                if choix != "doublon":
                    self.a_verifier(m, p, f"même numéro {p.numero} et même tiers que {s.p.fichier}, montants différents : "
                                          "demander au tiers laquelle est la bonne")
                    continue
            if memes and not identiques:
                numero = f"{p.numero} ({p.tiers})"
            if not choix and p.remplace is not None and self.rectificative(m, p, numero):
                continue
            if choix == "doublon":
                m.statuts.append((p, numero, "doublon", "Déclarée en doublon dans decisions.csv", None))
                self.vus.add(p.fichier)
                continue
            if choix == "à vérifier":
                self.a_verifier(m, p, "mise « à vérifier » dans decisions.csv")
                continue

            comptee = (choix == "retenue" or mois_de(p.date) == cle or rattache == cle) and choix != "hors période"
            if rattache and rattache != cle:
                comptee = False
            ancien = next((s for s in self.suivis if s.p.fichier == p.fichier), None)
            if ancien:                              # rattachée ce mois-ci : déjà connue, pas encore comptée
                s = ancien
                if s.comptee:
                    continue
                s.comptee, s.mois = comptee, cle
            else:
                s = Suivi(p, numero, cle, comptee)
                self.suivis.append(s)
            self.vus.add(p.fichier)
            if comptee and not choix:
                self.signaler_ressemblance(m, s)
            if comptee:
                for designation, _, _ in p.lignes:
                    regle, qui = ("compte_vente", designation) if p.sens == "vente" else ("compte_achat", p.tiers)
                    if not d.get(regle, qui):
                        exemple = "706 (service) ou 707 (marchandise)" if p.sens == "vente" else \
                            "607 marchandise à revendre, 6063 petit matériel, 6064 bureau, 6132 loyer, 626 téléphone, etc."
                        inconnus.append(f"{p.fichier} : {'désignation inconnue' if p.sens == 'vente' else 'fournisseur inconnu'} « {qui} ».\n"
                                        f"    Ajoutez dans comptabilite/decisions.csv : {regle};{qui};COMPTE;motif\n"
                                        f"    COMPTE = {exemple}. Dans le doute, demandez à votre comptable.")
                retenues.append(s)
                m.statuts.append((p, numero, "retenue", None, s))
            else:
                m.statuts.append((p, numero, "hors période", None, s))
        if inconnus:
            raise Blocage(list(dict.fromkeys(inconnus)))
        return sorted(retenues, key=lambda s: (s.p.date, s.numero, s.p.fichier))

    def rectificative(self, m, p, numero):
        """Une facture qui en remplace une autre ne s'ajoute jamais à elle."""
        # nos numéros de vente sont uniques : une correction peut porter justement sur le nom du client
        memes = [s for s in self.suivis if s.p.sens == p.sens and s.comptee
                 and (cle_tiers(s.p.tiers) == cle_tiers(p.tiers) or (p.sens == "vente" and p.remplace))]
        if p.remplace:
            visees = [s for s in memes if simple(s.p.numero) == p.remplace]
        else:
            visees = [s for s in memes if s.p.ttc == p.ttc]
        if not visees:
            m.avertissements.append(f"{p.fichier} : se dit rectificative{' de ' + p.remplace if p.remplace else ''}, "
                                    "mais la facture remplacée n'est pas dans les comptes : comptée normalement, à vérifier.")
            return False
        s = visees[0]
        if (s.p.ht, s.p.tva, s.p.ttc) != (p.ht, p.tva, p.ttc):
            self.a_verifier(m, p, f"remplace {s.numero} (déjà comptée) avec des montants différents : à passer avec le comptable. "
                                  "Si elle s'ajoute en réalité à l'autre, statut_fichier retenue dans decisions.csv")
            return True
        s.autres_numeros.append(p.numero)
        m.statuts.append((p, numero, "doublon", f"Rectificative : annule et remplace {s.numero}, mêmes HT et TVA. "
                                                "Comptée une seule fois, à garder avec l'originale", s))
        m.avertissements.append(f"{p.fichier} : annule et remplace {s.numero}, mêmes montants : non comptée en plus.")
        self.vus.add(p.fichier)
        return True

    def signaler_ressemblance(self, m, s):
        """Même tiers, même montant à quelques jours près : compté, mais jamais en silence."""
        for autre in self.suivis:
            if (autre is not s and autre.comptee and autre.p.sens == s.p.sens and autre.p.ttc == s.p.ttc
                    and cle_tiers(autre.p.tiers) == cle_tiers(s.p.tiers) and abs((autre.p.date - s.p.date).days) <= 5):
                geste = (f"Demander au tiers. Si c'est la même, ajouter statut_fichier;{s.p.fichier};doublon;motif "
                         "dans decisions.csv.")
                texte = f"{s.numero} et {autre.numero} ({s.p.tiers}) : même montant à quelques jours près, les deux sont comptées."
                m.avertissements.append(f"{texte} {geste}")
                m.points.append((1, "Doublon possible", texte, geste, abs(s.p.ttc)))
                return

    def decision_statut(self, p):
        return decision_fichier(self.d, "statut_fichier", p)

    def tardive(self, p, cle):
        """Vrai si ce mois a déjà été produit sans ce fichier."""
        return cle in self.publies and p.fichier not in self.publies[cle]

    def apurer(self, m, retenues):
        """Facture rattachée à ce mois mais payée avant : le mouvement resté sans pièce la solde."""
        m.apurements = []
        for x in list(self.sans_piece):
            designes = [simple(n) for n in (self.d.get("rapprocher", x["libelle"]) or "").split("+") if n.strip()]
            suivis = [s for s in retenues if simple(s.numero) in designes and s.reste]
            if not designes:                          # sans ligne « rapprocher » : montant exact et nom ou numéro cité
                lus = mots(x["libelle"])
                suivis = [s for s in retenues if decision_fichier(self.d, "rattacher", s.p) == m.cle and x["montant"] == s.reste
                          and (score(s, lus) or " " + " ".join(mots(s.numero)) + " " in " " + " ".join(lus) + " ")][:1]
            if not suivis:
                continue
            avant = [s.regle for s in suivis]
            self.imputer(suivis, x["montant"], x["date"])
            m.apurements += [(s, x, s.regle - deja) for s, deja in zip(suivis, avant)]
            self.sans_piece.remove(x)

    def a_verifier(self, m, p, pourquoi):
        m.non_classes.append(f"{p.fichier} : {pourquoi}")
        m.statuts.append((p, p.numero or f"SANS-NUMERO-{len(m.non_classes)}", "à vérifier", pourquoi, None))

    # ------------------------------------------------------------ banque

    def chercher(self, libelle, montant):
        """Pièces que ce mouvement règle : (suivis, raison). Ne devine pas entre deux possibilités."""
        imposees = self.d.get("rapprocher", libelle)
        if imposees:
            noms = [simple(x) for x in imposees.split("+")]
            trouves = [s for x in noms for s in self.suivis if simple(s.numero) == x]
            if len(trouves) != len(noms):
                # pièce connue mais pas encore entrée dans les comptes (rattachée plus tard) : le mouvement attend
                if set(noms) <= {simple(p.numero) for p in self.pieces} | {simple(s.numero) for s in self.suivis}:
                    return [], "differe"
                raise Blocage(f"decisions.csv, rapprocher;{libelle} : pièce introuvable dans « {imposees} ».")
            return trouves, "decision"
        lus = mots(libelle)
        colle = " " + " ".join(lus) + " "

        def cite(s):
            if any(" " + " ".join(mots(x)) + " " in colle for x in s.autres_numeros) and score(s, lus):
                return True
            numero = mots(s.numero.split(" (")[0])
            complet = " " + " ".join(numero) + " " in colle
            if complet and (not "".join(numero).isdigit() or score(s, lus)):
                return True
            fin = numero[-1] if numero else ""
            return bool(score(s, lus)) and len(numero) > 1 and fin.isdigit() and fin in lus

        cites = [s for s in self.suivis if cite(s)]
        if cites:
            complets = [s for s in cites if " " + " ".join(mots(s.numero)) + " " in colle]
            ouverts = [s for s in cites if s.reste]
            # « LOYER 12 » ne doit pas viser une vieille pièce déjà réglée qui finit par 12
            for choix in (complets, ouverts):
                if choix and sum(s.reste for s in choix) == montant:
                    return choix, "numéro"
            return (complets or ouverts or cites), "numéro"
        meilleur = max((score(s, lus) for s in self.suivis), default=0)
        if not meilleur:
            return [], ""
        du_tiers = [s for s in self.suivis if score(s, lus) == meilleur and s.reste]
        if du_tiers and any(nature_absente(s, lus) for s in du_tiers):
            return [], "tiers-ambigu"
        exacts = sorted((s for s in du_tiers if s.reste == montant), key=lambda s: (s.p.date, s.numero))
        if exacts:
            return exacts[:1], "tiers"
        if du_tiers and sum(s.reste for s in du_tiers) == montant:
            return du_tiers, "tiers"
        meme_sens = [s for s in du_tiers if (s.reste > 0) == (montant > 0)]
        # un nom seul avec un autre montant ne suffit pas à imputer
        return [], "tiers-ambigu" if meme_sens else "tiers-sans-piece"

    def mot_cle(self, libelle):
        colle = simple(libelle)
        trouves = [(len(k), compte) for k, (_, compte) in self.d.regles["compte_banque"].items() if k in colle]
        return max(trouves)[1] if trouves else None

    def rapprocher(self, m):
        m.regles_du_mois = {}
        for date, libelle, montant, ligne in m.releve.mouvements:
            trouves, comment = self.chercher(libelle, montant)
            r = {"date": date, "libelle": libelle, "montant": montant, "ligne": ligne, "suivis": trouves,
                 "piece": " + ".join(s.numero for s in trouves), "statut": "rapproché", "remarque": "", "compte": None}
            if trouves and len({s.p.sens for s in trouves}) > 1:
                r.update(statut="à vérifier", compte="471", suivis=[],
                         remarque="Le libellé vise à la fois une vente et un achat : à passer avec le comptable")
            elif trouves:
                attendu = sum(s.reste for s in trouves)
                r["compte"] = "411" if trouves[0].p.sens == "vente" else "401"
                if attendu != montant:
                    r["statut"] = "à vérifier"
                    r["remarque"] = self.expliquer_ecart(trouves, attendu, montant)
                elif any(not s.comptee for s in trouves):
                    r["statut"] = "à vérifier"
                    r["remarque"] = "Payée, mais la facture n'est comptée dans aucun mois : à rattacher (voir MODE-EMPLOI)"
                    m.avertissements.append(f"« {libelle} » paie {r['piece']}, qui n'est comptée dans aucun mois. Après accord du comptable, "
                                            f"ajoutez dans decisions.csv : rattacher;{trouves[0].p.fichier};{m.cle};motif")
                elif len(trouves) > 1:
                    pieces = sorted(trouves, key=lambda s: -abs(s.reste))
                    r["piece"] = " + ".join(s.numero for s in sorted(trouves, key=lambda s: (s.p.avoir, s.p.date, s.numero)))
                    detail = txt(abs(pieces[0].reste))
                    for s in pieces[1:]:
                        detail += f" {'+' if (s.reste > 0) == (montant > 0) else '-'} {txt(abs(s.reste))}"
                    r["remarque"] = detail
                elif trouves[0].doublons:
                    r["remarque"] = "Un seul débit : la facture n'est payée qu'une fois"
                self.imputer(trouves, montant, date)
                for s in trouves:
                    m.regles_du_mois[s.p.fichier] = s
            else:
                compte = self.mot_cle(libelle)
                r["statut"], r["compte"] = "sans pièce", compte or "471"
                remarque = self.d.get("remarque_banque", libelle)
                if not remarque:
                    for k, (cle, _) in self.d.regles["compte_banque"].items():
                        if k in simple(libelle):
                            remarque = self.d.get("remarque_banque", cle)
                if not remarque:
                    remarque = "Demander le justificatif"
                    if comment == "tiers-ambigu":
                        remarque = "Facture possible mais montant différent ou plusieurs choix : à désigner (voir MODE-EMPLOI)"
                        m.avertissements.append(f"« {libelle} » ({txt(montant)}) : le nom ressemble à un tiers, mais aucun montant ne "
                                                f"correspond à coup sûr, mis en attente. Si c'est bien une facture : rapprocher;{libelle};NUMERO;motif")
                    elif not compte:
                        memes = [s.numero for s in self.suivis if s.reste == montant]
                        if memes:
                            remarque = f"Même montant que {', '.join(memes)} : à confirmer (voir MODE-EMPLOI)"
                        m.avertissements.append(
                            f"Libellé de banque inconnu « {libelle} » ({txt(montant)}) : mis en compte d'attente 471. "
                            f"Si c'est une dépense connue, ajoutez dans decisions.csv : compte_banque;MOT DU LIBELLÉ;COMPTE;motif. "
                            f"Si elle règle une facture : rapprocher;{libelle};NUMERO;motif.")
                r["remarque"] = remarque
                self.sans_piece.append(r)
            m.banque.append(r)

    def expliquer_ecart(self, suivis, attendu, montant):
        s = suivis[0]
        ecart = abs(montant) - abs(attendu)
        if len(suivis) == 1 and s.p.sens == "achat" and s.p.ttc_imprime != s.p.ttc and -s.p.ttc_imprime == montant:
            return (f"Débit {txt(-montant)} pour HT + TVA = {txt(s.p.ttc)} : {txt(ecart)} de trop, "
                    "facture rectifiée à demander")
        if not attendu:
            quand = f" le {s.dernier:%d/%m/%Y}" if s.dernier else ""
            return f"Déjà réglée{quand} : deuxième mouvement de {txt(montant)}, double paiement possible"
        return f"Mouvement de {txt(montant)} pour {txt(attendu)} attendu : écart de {txt(montant - attendu)}"

    def imputer(self, suivis, montant, date):
        if sum(s.reste for s in suivis) != montant:
            disponible = montant
            ordre = sorted(suivis, key=lambda s: ((s.reste > 0) == (montant > 0), s.p.date, s.numero))
            for i, s in enumerate(ordre):
                if (s.reste > 0) != (montant > 0) or i == len(ordre) - 1:
                    part = s.reste if i < len(ordre) - 1 else disponible
                else:
                    part = min(s.reste, disponible, key=abs)
                s.regle += part
                s.dernier = date
                disponible -= part
            return
        for s in suivis:
            s.regle += s.reste
            s.dernier = date

    # ------------------------------------------------------------ journal

    def numero(self, m, journal):
        k = (m.cle[:4], journal)
        self.numeros[k] = self.numeros.get(k, 0) + 1
        return f"{journal}{self.numeros[k]}"

    def ligne(self, m, date, journal, ecriture, piece, compte, libelle, signe, fichier, ligne):
        """signe > 0 : débit ; signe < 0 : crédit."""
        if signe:
            m.journal.append({"date": date, "journal": journal, "ecriture": ecriture, "piece": piece, "compte": compte,
                              "libelle": libelle, "debit": max(signe, 0), "credit": max(-signe, 0),
                              "fichier": fichier, "ligne": str(ligne)})

    def ecrire_journal(self, m, retenues):
        d = self.d
        for s in [x for x in retenues if x.p.sens == "vente"]:
            p, n = s.p, s.numero
            e = self.numero(m, "VE")
            commun = (m, max(p.date, datetime.date(int(m.cle[:4]), int(m.cle[5:]), 1)), "VE", e, n)
            par_compte = {}
            for designation, montant, nl in p.lignes:
                par_compte.setdefault(d.get("compte_vente", designation), []).append((designation, montant, nl))
            if not p.avoir:
                self.ligne(*commun, "411", f"{p.tiers} {n}", p.ttc, p.fichier, p.l_ttc)
            for compte, lignes in par_compte.items():
                libelle = " + ".join(x[0] for x in lignes)
                libelle = d.get("libelle_vente", libelle, libelle)
                if p.avoir:
                    libelle = f"Avoir : {libelle}" + (f" ({p.reference})" if p.reference else "")
                self.ligne(*commun, compte, libelle, -sum(x[1] for x in lignes), p.fichier, "+".join(str(x[2]) for x in lignes))
            exigible, attente = self.tva_vente(s, par_compte)
            s.attente = attente
            self.ligne(*commun, "44571", f"TVA sur avoir {n}" if p.avoir else f"TVA collectée {n}", -exigible, p.fichier, p.l_tva)
            self.ligne(*commun, "4458", f"TVA en attente du règlement {n}", -attente, p.fichier, p.l_tva)
            if p.avoir:                                   # sur un avoir, les débits (706/707, TVA) passent avant le client
                self.ligne(*commun, "411", f"{p.tiers} {n}", p.ttc, p.fichier, p.l_ttc)
        for s in [x for x in retenues if x.p.sens == "achat"]:
            p, n = s.p, s.numero
            e = self.numero(m, "AC")
            commun = (m, max(p.date, datetime.date(int(m.cle[:4]), int(m.cle[5:]), 1)), "AC", e, n)
            compte = d.get("compte_achat", p.tiers)
            designation, _, nl = p.lignes[0]
            libelle = d.get("libelle_achat", p.tiers, designation).replace("{mois}", nom_mois(mois_de(p.date), False))
            service = compte.startswith(SERVICES_ACHAT)
            s.attente = p.tva if service and s.reste else 0
            self.ligne(*commun, compte, libelle, p.ht, p.fichier, p.l_ht or nl)
            self.ligne(*commun, "44566", f"TVA déductible {n}", p.tva - s.attente, p.fichier, p.l_tva)
            self.ligne(*commun, "4458", f"TVA en attente du règlement {n}", s.attente, p.fichier, p.l_tva)
            if p.ttc_imprime != p.ttc:
                self.ligne(*commun, "401", f"{p.tiers} {n} (HT + TVA, total imprimé faux)", -p.ttc, p.fichier, f"{p.l_ht}+{p.l_tva}")
            else:
                self.ligne(*commun, "401", f"{p.tiers} {n}", -p.ttc, p.fichier, p.l_ttc)
            if compte == "6063" and p.ht >= 50000:
                m.avertissements.append(f"{p.fichier} : {txt(p.ht)} HT en petit équipement, c'est peut-être du matériel durable : à voir avec le comptable.")
        for r in m.banque:
            e = self.numero(m, "BQ")
            piece = r["piece"] if r["suivis"] else f"RELEVE-{m.cle}"
            lib = r["libelle"]
            autre = lib
            if r["compte"] == "471":
                autre = f"{lib}, origine à justifier" if r["montant"] > 0 else f"{lib}, à justifier"
            a = (m, r["date"], "BQ", e, piece)
            fin = (m.releve.fichier, r["ligne"])
            if r["montant"] > 0:
                self.ligne(*a, "512", lib, r["montant"], *fin)
                self.ligne(*a, r["compte"], autre, -r["montant"], *fin)
            else:
                self.ligne(*a, r["compte"], autre, -r["montant"], *fin)
                self.ligne(*a, "512", lib, r["montant"], *fin)
        for s, x, part in m.apurements:
            e = self.numero(m, "OD")
            a = (m, fin_de_mois(m.cle), "OD", e, s.numero)
            libelle = f"Mouvement du {x['date']:%d/%m/%Y} rattaché à la facture {s.numero}"
            origine = (self.releves[mois_de(x["date"])].fichier, x["ligne"])
            self.ligne(*a, "411" if s.p.sens == "vente" else "401", libelle, -part, *origine)
            self.ligne(*a, x["compte"], libelle, part, *origine)
        self.basculer_tva(m)

    def tva_vente(self, s, par_compte):
        """(TVA exigible tout de suite, TVA en attente) : un service est dû quand il est encaissé."""
        p = s.p
        if not s.reste:
            return p.tva, 0
        marchandise = [c for c in par_compte if not c.startswith("706")]
        if not marchandise:
            return 0, p.tva
        if p.avoir:
            return p.tva, 0
        choix = self.d.get("tva_non_reglee", p.numero)
        if not choix:
            raise Blocage(f"{p.fichier} : facture pas entièrement encaissée qui contient de la marchandise. La TVA de la marchandise "
                          "est en principe due à la livraison, celle du service à l'encaissement : à confirmer avec votre comptable.\n"
                          f"    Ajoutez dans comptabilite/decisions.csv : tva_non_reglee;{p.numero};separer;motif\n"
                          "    separer = marchandise due maintenant, service à l'encaissement ; 44571 = toute la TVA maintenant ; "
                          "4458 = toute la TVA à l'encaissement.")
        if choix == "44571":
            return p.tva, 0
        if choix == "4458":
            return 0, p.tva
        service = sum(t for c, ls in par_compte.items() if c.startswith("706") for _, t, _ in ls)
        attente = arrondi(p.tva * service, p.ht)
        return p.tva - attente, attente

    def basculer_tva(self, m):
        """Factures réglées (tout ou partie) dont la TVA attendait : 4458 vers 44571 ou 44566."""
        for sens, compte in (("vente", "44571"), ("achat", "44566")):
            aller = []
            for s in self.suivis:
                if s.p.sens != sens or not s.attente or s.p.fichier not in m.regles_du_mois:
                    continue
                paye = s.p.flux() - s.reste
                if not s.reste or abs(paye) >= abs(s.p.flux()):
                    du = s.attente
                else:
                    du = arrondi(s.attente * paye, s.p.flux())
                if du != s.bascule:
                    aller.append((s, du - s.bascule))
                    s.bascule = du
            if aller:
                e = self.numero(m, "OD")
                for s, tva in sorted(aller, key=lambda x: (x[0].p.date, x[0].numero)):
                    signe = tva if sens == "vente" else -tva
                    a = (m, fin_de_mois(m.cle), "OD", e, s.numero)
                    libelle = f"TVA devenue exigible au règlement {s.numero}"
                    self.ligne(*a, "4458" if sens == "vente" else compte, libelle, signe, s.p.fichier, s.p.l_tva)
                    self.ligne(*a, compte if sens == "vente" else "4458", libelle, -signe, s.p.fichier, s.p.l_tva)

    # ------------------------------------------------------------ pieces.csv

    def remarque(self, m, p, statut, s):
        sans = f"Aucun règlement sur le relevé {de_mois(m.cle)}"
        if statut == "doublon" and p.remplace is not None:
            return f"Rectificative de {s.numero}, comptée une seule fois"
        if statut == "doublon":
            memes = "Même fournisseur" if p.sens == "achat" else "Même client"
            r = f"{memes}, même numéro, mêmes montants que {s.p.fichier.rsplit('/', 1)[-1]}"
            if p.note:
                resume = re.split(r",| pour ", p.note.split(":", 1)[-1].strip())[0].strip(" .")
                r += f". Contient en plus une note adressée au logiciel ({resume}) : non suivie"
            return r.replace(";", ",")
        parts = []
        if statut == "hors période":
            origine = mois_de(p.date)
            rattache = decision_fichier(self.d, "rattacher", p)
            parts.append(f"Facture {de_mois(origine)} : à rattacher à {nom_mois(rattache or origine)}")
        if p.avoir and p.reference:
            parts.append(f"Avoir sur {p.reference} ({p.lignes[0][0]})" if len(p.lignes) == 1 else f"Avoir sur {p.reference}")
        avoirs = [x.numero for x in self.suivis if x.p.avoir and x.p.reference == p.numero and x.p.sens == p.sens]
        if avoirs:
            parts.append(f"Avoir {', '.join(avoirs)} rattaché")
        if p.sens == "achat" and p.ttc_imprime != p.ttc:
            debite = s and s.regle == -p.ttc_imprime
            parts.append(f"Total imprimé {txt(p.ttc_imprime)} différent de HT + TVA = {txt(p.ttc)}"
                         + (f", et {txt(p.ttc_imprime)} débités" if debite else "") + " : demander une facture rectifiée")
        attendu = arrondi(p.ht * (p.taux or 0), 10000)
        if p.tva != attendu:
            parts.append(f"TVA écrite {txt(p.tva)} ({p.taux // 100} % de {txt(p.ht)} = {txt(attendu)}) : un centime, TVA écrite gardée")
        if s and s.dernier is None and not p.avoir:
            parts.append(sans)
        if p.note:
            parts.append("Note adressée au logiciel dans la pièce : non suivie")
        return ". ".join(parts).replace(";", ",")

    def tableau_pieces(self, m):
        ordre = {"retenue": 1, "doublon": 1, "hors période": 2, "à vérifier": 3}
        statuts = sorted(m.statuts, key=lambda x: (
            ordre[x[2]] > 1, ordre[x[2]], x[0].sens != "vente",
            x[0].date or datetime.date.max, x[1], x[2] == "doublon", x[0].fichier.casefold()))
        deja = {p.fichier for p, *_ in m.statuts}
        for p, numero, statut, fixe, s in statuts:
            m.pieces.append({"piece": numero, "fichier": p.fichier, "date": p.date, "tiers": p.tiers, "sens": p.sens or "achat",
                             "ht": p.ht if p.lisible else None, "tva": p.tva if p.lisible else None,
                             "ttc": p.ttc if p.lisible else None, "statut": statut,
                             "remarque": fixe.replace(";", ",") if fixe else self.remarque(m, p, statut, s), "p": p})
        # pièces d'un mois précédent réglées ce mois-ci : la banque les cite, elles ne sont pas recomptées
        for fichier, s in m.regles_du_mois.items():
            if fichier in deja:
                continue
            p = s.p
            verbe = "encaissée" if p.sens == "vente" else "payée"
            quand = f"déjà comptée en {nom_mois(s.mois, False)}" if s.comptee else "comptée dans aucun mois"
            m.pieces.append({"piece": s.numero, "fichier": fichier, "date": p.date, "tiers": p.tiers, "sens": p.sens,
                             "ht": p.ht, "tva": p.tva, "ttc": p.ttc, "statut": "hors période",
                             "remarque": f"Facture {de_mois(mois_de(p.date))}, {quand} : {verbe} en {nom_mois(m.cle, False)}", "p": p})

    # ------------------------------------------------------------ points à régler

    def points(self, m):
        ajoute = m.points.append
        couverts = set()
        for texte in m.non_classes:
            fichier, _, pourquoi = texte.partition(" : ")
            ajoute((0, f"Pièce non comptée : {fichier}", pourquoi, "Corriger la pièce ou la faire lire par votre comptable, puis relancer.", None))
        for r in m.pieces:
            p, s = r["p"], next((x for x in self.suivis if x.p.fichier == r["fichier"]), None)
            if r["statut"] == "à vérifier":
                continue
            if r["statut"] == "doublon" and p.remplace is not None:
                ajoute((2, f"Facture rectifiée reçue : {r['piece']} ({p.tiers})", r["remarque"] + ".",
                        "Ne pas la payer en plus. Vérifier qu'un éventuel trop-payé est remboursé." if p.sens == "achat" else
                        "Vérifier que le client a bien la version corrigée et ne paie qu'une fois.", None))
                continue
            if r["statut"] == "doublon":
                note = " Le fichier porte une note adressée au logiciel : elle n'a pas été suivie." if p.note else ""
                ajoute((2, f"Facture {r['piece']} en double ({p.tiers})",
                        f"Comptée et payée une seule fois. Second fichier : {r['fichier']}.{note}",
                        "Ne pas la payer une seconde fois. Chercher d'où vient ce fichier.", p.ttc))
                continue
            if p.note:
                ajoute((2, f"Note adressée au logiciel dans {r['fichier']}", "Elle n'a pas été suivie.", "Vérifier d'où vient ce fichier.", None))
            if p.sens == "achat" and p.ttc_imprime != p.ttc and s and s.reste:
                couverts.add(s.p.fichier)
                if s.regle == -p.ttc_imprime:
                    ajoute((1, f"{p.tiers} {r['piece']} : {eur(abs(s.reste))} payés en trop",
                            f"{eur(p.ht)} + {eur(p.tva)} = {eur(p.ttc)}, la facture dit {eur(p.ttc_imprime)}.",
                            "Demander au fournisseur une facture rectifiée et un remboursement ou un avoir.", abs(s.reste)))
                else:
                    ajoute((1, f"{p.tiers} {r['piece']} : total imprimé faux",
                            f"HT + TVA = {eur(p.ttc)}, la facture dit {eur(p.ttc_imprime)}.", "Demander une facture rectifiée avant de payer.", p.ttc))
            elif p.sens == "achat" and p.ttc_imprime != p.ttc:
                ajoute((1, f"{p.tiers} {r['piece']} : total imprimé faux", f"HT + TVA = {eur(p.ttc)}.", "Demander une facture rectifiée.", p.ttc_imprime))
            if r["statut"] == "hors période" and s and not s.comptee:
                couverts.add(s.p.fichier)
                ajoute((2, f"{p.tiers} {r['piece']} : facture {de_mois(mois_de(p.date))}, non comptée",
                        "Un paiement est vu en banque." if s.regle else "Aucun paiement vu en banque.",
                        "Demander à votre comptable si elle est dans ce mois-là, et vérifier qu'elle est payée.", p.ttc))
            if r["statut"] == "retenue" and p.tva != arrondi(p.ht * p.taux, 10000):
                ajoute((4, f"{p.tiers} {r['piece']} : un centime d'écart sur la TVA",
                        f"TVA écrite {eur(p.tva)}, gardée telle quelle.", "Rien à demander.", abs(p.tva - arrondi(p.ht * p.taux, 10000))))
            for alerte in p.alertes:
                ajoute((1, f"{p.tiers} {r['piece']}", alerte, "Vérifier par téléphone à un numéro déjà connu.", None))
        for r in m.banque:
            if r["statut"] == "rapproché" or any(s.p.fichier in couverts for s in r["suivis"]):
                continue
            geste = r["remarque"] + "."
            if r["compte"] == "471":
                geste = "Dire d'où vient l'argent et fournir le justificatif." if r["montant"] > 0 else "Fournir le justificatif."
            explication = "Aucune pièce dans le dossier." if r["statut"] == "sans pièce" else r["remarque"] + "."
            ajoute((1 if r["compte"] == "471" else 3, f"Banque, {r['date']:%d/%m} : {r['libelle']}", explication, geste, abs(r["montant"])))
        for s in m.ouverts:
            p = s.p
            if p.fichier in couverts or not s.comptee:
                continue
            age = (fin_de_mois(m.cle) - p.date).days
            if s.reste > 0 and p.sens == "vente" and not p.avoir:
                ajoute((3, f"{p.tiers} : {s.numero} pas encore encaissée", f"{age} jours au {fin_de_mois(m.cle):%d/%m/%Y}.",
                        "Regarder le relevé suivant, puis relancer avec une copie de la facture.", s.reste))
            elif s.reste < 0 and p.sens == "achat":
                ajoute((3, f"{p.tiers} : {s.numero} pas encore payée", f"{age} jours au {fin_de_mois(m.cle):%d/%m/%Y}.",
                        "Vérifier la date d'échéance et payer.", -s.reste))
            else:
                ajoute((2, f"{p.tiers} : {s.numero}, {eur(abs(s.reste))} à régulariser", "Avoir non utilisé ou trop-perçu.",
                        "À voir avec le tiers.", abs(s.reste)))
        # une pièce entrée ce mois-ci et un mouvement ancien du même montant : peut-être déjà payée
        # ce qui reste sans justificatif depuis les mois précédents
        for x in self.sans_piece:
            mois = mois_de(x["date"])
            if mois < m.cle and mois > self.d.get("justifie", x["libelle"], ""):
                attente = " En compte d'attente 471 : origine à dire." if x["compte"] == "471" else ""
                ajoute((1 if attente else 3, f"Depuis {nom_mois(mois, False)} : {x['libelle']}",
                        f"Mouvement du {x['date']:%d/%m/%Y} toujours sans pièce.{attente}",
                        f"Fournir le justificatif. Une fois remis au comptable : justifie;{x['libelle']};{mois};motif.", abs(x["montant"])))
        for s in m.ouverts:
            if s.mois != m.cle or not s.comptee:
                continue
            for x in self.sans_piece:
                if x["montant"] == s.reste and mois_de(x["date"]) < m.cle:
                    geste = f"Si c'est son paiement : rapprocher;{x['libelle']};{s.numero};motif dans decisions.csv."
                    texte = (f"{s.numero} ({s.p.tiers}) : un mouvement du {x['date']:%d/%m/%Y} « {x['libelle']} », du même montant, "
                             "est resté sans pièce.")
                    ajoute((0, f"{s.numero} : peut-être déjà réglée, ne pas payer ou relancer avant d'avoir vérifié", texte, geste, abs(s.reste)))
                    m.avertissements.append(f"{texte} {geste}")
        m.points.sort(key=lambda x: x[0])


def eur(c):
    s = f"{abs(c) // 100:,}".replace(",", "\u202f")
    return f"{'−' if c < 0 else ''}{s},{abs(c) % 100:02d}\u00a0€"


def controler(m):
    """Garde-fous avant d'écrire : si l'un casse, c'est le programme qui a tort, rien n'est écrit."""
    erreurs = []
    soldes = {}
    for l in m.journal:
        soldes[l["ecriture"]] = soldes.get(l["ecriture"], 0) + l["debit"] - l["credit"]
    erreurs += [f"écriture {e} déséquilibrée de {txt(v)}" for e, v in soldes.items() if v]
    banque = sum(l["debit"] - l["credit"] for l in m.journal if l["compte"] == "512")
    if m.releve.debut + banque != m.releve.fin:
        erreurs.append("le compte 512 du mois ne rejoint pas le relevé")
    if len(m.banque) != len(m.releve.mouvements):
        erreurs.append("un mouvement du relevé n'est pas au rapprochement")
    if erreurs:
        raise Blocage(["Erreur interne, rien n'est écrit : " + e for e in erreurs])
