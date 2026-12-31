"""Tests : python3 -m unittest discover -s outils

Chaque essai travaille sur une copie temporaire. Règles tirées au hasard à graine fixe (GRAINE).
"""
import contextlib
import csv
import io
import random
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))

import compta_atelier                                             # noqa: E402
from lecture import Blocage, arrondi, centimes, lire_releve, txt  # noqa: E402

PROJET = ICI.parent
GRAINE = 20261231


def lire(chemin):
    with open(chemin, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def c(texte):
    return centimes(texte) if texte else 0


def vente(racine, numero, date, client, lignes):
    """lignes : (désignation, quantité, prix unitaire en centimes)."""
    ht = sum(q * pu for _, q, pu in lignes)
    tva = arrondi(ht, 5)
    corps = "".join(f"{d:<45}  {q} x  {txt(pu):>9}  {txt(q * pu):>10}\n" for d, q, pu in lignes)
    (racine / "pieces/ventes" / f"{numero}.txt").write_text(
        f"ATELIER\n\nFACTURE {numero}\nDate : {date}\nClient : {client}\n\n{corps}\n"
        f"Total HT  {txt(ht)} €\nTVA 20 %  {txt(tva)} €\nTotal TTC  {txt(ht + tva)} €\n", encoding="utf-8")
    return ht + tva


def achat(racine, fichier, tiers, numero, date, ht, tva=None, ttc=None):
    tva = arrondi(ht, 5) if tva is None else tva
    ttc = ht + tva if ttc is None else ttc
    (racine / "pieces/achats" / fichier).write_text(
        f"{tiers}\n\nFacture n° {numero}\nÉmise le {date}\nPour : Atelier\n\nFourniture\n\n"
        f"Montant HT : {txt(ht)} EUR\nTVA 20 % : {txt(tva)} EUR\nNet à payer : {txt(ttc)} EUR\n", encoding="utf-8")


def releve(racine, nom, mois, debut, mouvements):
    a, m = mois.split("-")
    solde, lignes = debut, ["Date;Libellé;Débit;Crédit;Solde", f"01/{m}/{a};SOLDE INITIAL;;;{txt(debut)}"]
    for jour, libelle, montant in mouvements:
        solde += montant
        debit, credit = ("", txt(montant)) if montant > 0 else (txt(-montant), "")
        lignes.append(f"{jour:02d}/{m}/{a};{libelle};{debit};{credit};{txt(solde)}")
    lignes.append(f"28/{m}/{a};SOLDE FINAL;;;{txt(solde)}")
    (racine / nom).write_bytes(("\r\n".join(lignes) + "\r\n").encode("cp1252"))
    return solde


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.r = Path(self._tmp.name)
        for d in ("pieces/ventes", "pieces/achats", "comptabilite"):
            (self.r / d).mkdir(parents=True)

    def lancer(self, mois):
        sortie = io.StringIO()
        with contextlib.redirect_stdout(sortie):
            code = compta_atelier.main(["--mois", mois, "--dossier", str(self.r)])
        return code, sortie.getvalue()

    def etat(self):
        return {f.relative_to(self.r).as_posix(): f.read_bytes() for f in self.r.rglob("*") if f.is_file()}


class Atelier(Base):
    """Copie des originaux de novembre."""

    def setUp(self):
        super().setUp()
        for p in lire(PROJET / "comptabilite/pieces.csv"):
            shutil.copy(PROJET / p["fichier"], self.r / p["fichier"])
        for f in ("releve-novembre.csv", "comptabilite/decisions.csv"):
            shutil.copy(PROJET / f, self.r / f)

    def decembre(self, mouvements, debut=318053):
        releve(self.r, "releve-decembre.csv", "2026-12", debut, mouvements)



class Novembre(Atelier):
    """Les totaux donnés par le comptable et les mois suivants."""

    def test_totaux_attendus(self):
        avant = self.etat()
        code, message = self.lancer("2026-11")
        self.assertEqual(code, 0, message)
        d = self.r / "comptabilite"
        pieces, journal, banque = (lire(d / f"{n}.csv") for n in ("pieces", "journal", "rapprochement"))
        self.assertEqual([len([p for p in pieces if p["statut"] == s]) for s in ("retenue", "doublon", "hors période")], [14, 1, 1])
        self.assertEqual((len(journal), len({l["ecriture"] for l in journal}), len(banque)), (73, 28, 14))
        self.assertEqual(sum(c(l["debit"]) for l in journal), 624840)
        self.assertEqual(sum(c(l["credit"]) for l in journal), 624840)
        soldes = {}
        for l in journal:
            soldes[l["compte"]] = soldes.get(l["compte"], 0) + c(l["debit"]) - c(l["credit"])
        for compte, attendu in {"401": 1000, "411": 83520, "44566": 29430, "44571": -14201, "4458": -13920,
                                "471": -6000, "512": -94002}.items():
            self.assertEqual(soldes[compte], attendu, compte)
        page = (d / "tableau-de-bord.html").read_text(encoding="utf-8")
        for morceau in ("À régler (9)", "1\u202f406,03", "−141,73", "152,29", "139,20", "3\u202f180,53", "835,20", "BROUILLON"):
            self.assertIn(morceau, page)
        self.assertNotIn("http://", page)
        for chemin, contenu in avant.items():
            if chemin != "comptabilite/decisions.csv":
                self.assertEqual((self.r / chemin).read_bytes(), contenu, chemin)
        fec = (d / "export-comptable.txt").read_text(encoding="utf-8").splitlines()
        self.assertEqual((len(fec), {len(l.split("\t")) for l in fec}), (74, {18}))
        self.assertEqual({l.split("\t")[15] for l in fec[1:]}, {""})

    def test_relancer_ne_change_rien_et_garde_a_valider(self):
        (self.r / "comptabilite/a-valider.md").write_text("texte écrit à la main\n", encoding="utf-8")
        self.lancer("2026-11")
        premier = self.etat()
        _, message = self.lancer("2026-11")
        self.assertEqual(self.etat(), premier)
        self.assertNotIn("MODIFIÉ", message)

    def test_fichier_retouche_a_la_main_est_garde(self):
        self.lancer("2026-11")
        j = self.r / "comptabilite/journal.csv"
        j.write_text(j.read_text(encoding="utf-8") + "retouche\n", encoding="utf-8")
        _, message = self.lancer("2026-11")
        self.assertIn("MODIFIÉ journal.csv", message)
        gardes = list((self.r / "comptabilite/anciennes-versions").iterdir())
        self.assertIn("retouche", gardes[0].read_text(encoding="utf-8"))

    def test_factures_de_novembre_encaissees_en_decembre(self):
        self.lancer("2026-11")
        novembre = self.etat()
        self.decembre([(8, "VIR MAIRIE DE BELORME FV-2026-113", 54720), (10, "VIR ECOLE DES TILLEULS", 28800)])
        code, message = self.lancer("2026-12")
        self.assertEqual(code, 0, message)
        d = self.r / "comptabilite/2026-12"
        journal = lire(d / "journal.csv")
        od = [(l["compte"], c(l["debit"]), c(l["credit"])) for l in journal if l["journal"] == "OD"]
        self.assertEqual(od, [("4458", 9120, 0), ("44571", 0, 9120), ("4458", 4800, 0), ("44571", 0, 4800)])
        self.assertEqual({l["journal"] for l in journal}, {"BQ", "OD"})         # rien n'est recompté
        self.assertEqual({p["statut"] for p in lire(d / "pieces.csv")}, {"hors période"})
        for chemin, contenu in novembre.items():
            self.assertEqual((self.r / chemin).read_bytes(), contenu, chemin)

    def test_facture_non_comptee_payee_puis_rattachee(self):
        self.decembre([(5, "CB CYCLOPIECES 88197", -17160)])
        _, message = self.lancer("2026-12")
        self.assertIn("rattacher;pieces/achats/cyclopieces-88197.txt;2026-12", message)
        d = self.r / "comptabilite/2026-12"
        ligne = lire(d / "rapprochement.csv")[0]
        self.assertEqual((ligne["piece"], ligne["statut"]), ("88197", "à vérifier"))
        with open(self.r / "comptabilite/decisions.csv", "a", encoding="utf-8") as f:
            f.write("rattacher;pieces/achats/cyclopieces-88197.txt;2026-12;essai\n")
        _, message = self.lancer("2026-12")
        self.assertEqual(lire(d / "rapprochement.csv")[0]["statut"], "rapproché", message)
        self.assertEqual(len([l for l in lire(d / "journal.csv") if l["piece"] == "88197" and l["journal"] == "AC"]), 3)

    def test_paiement_en_double(self):
        self.decembre([(5, "CB GOMMERIE DU PORT 2207", -22728)])
        self.lancer("2026-12")
        ligne = lire(self.r / "comptabilite/2026-12/rapprochement.csv")[0]
        self.assertEqual(ligne["statut"], "à vérifier")
        self.assertIn("double paiement", ligne["remarque"])

    def test_facture_renvoyee_le_mois_suivant_n_est_pas_recomptee(self):
        shutil.copy(self.r / "pieces/achats/loyer-novembre.txt", self.r / "pieces/achats/loyer-renvoye.txt")
        self.lancer("2026-11")
        self.decembre([])
        self.lancer("2026-12")
        self.assertEqual(lire(self.r / "comptabilite/2026-12/journal.csv"), [])

    def test_piece_en_retard_ne_change_pas_novembre_en_silence(self):
        self.lancer("2026-11")
        achat(self.r, "retard.txt", "OutilPro", "R-1", "25/11/2026", 1000)
        self.decembre([])
        code, message = self.lancer("2026-12")
        self.assertEqual(code, 2)
        self.assertIn("rattacher", message)
        self.assertFalse((self.r / "comptabilite/2026-12").exists())
        with open(self.r / "comptabilite/decisions.csv", "a", encoding="utf-8") as f:
            f.write("rattacher;pieces/achats/retard.txt;2026-12;essai\n")
        code, message = self.lancer("2026-12")
        self.assertEqual(code, 0, message)
        self.assertEqual({l["piece"] for l in lire(self.r / "comptabilite/2026-12/journal.csv")}, {"R-1"})

    def test_pieces_illisibles_sont_montrees(self):
        (self.r / "pieces/achats/vide.txt").write_bytes(b"")
        (self.r / "pieces/achats/scan.pdf").write_bytes(b"%PDF")
        (self.r / "pieces/en-vrac.txt").write_text("x", encoding="utf-8")
        achat(self.r, "point.txt", "OutilPro", "P-1", "10/11/2026", 1000)
        p = self.r / "pieces/achats/point.txt"
        p.write_text(p.read_text(encoding="utf-8").replace("10,00 EUR", "10.00 EUR"), encoding="utf-8")
        achat(self.r, "tva.txt", "OutilPro", "P-2", "10/11/2026", 1000, tva=250)
        code, message = self.lancer("2026-11")
        self.assertEqual(code, 1)
        pieces = lire(self.r / "comptabilite/pieces.csv")
        self.assertEqual(len(pieces), 21)
        for nom in ("vide.txt", "scan.pdf", "en-vrac.txt", "point.txt", "tva.txt"):
            self.assertIn(nom, message)
            self.assertEqual([p["statut"] for p in pieces if p["fichier"].endswith(nom)], ["à vérifier"], nom)
        self.assertEqual(sum(c(l["debit"]) for l in lire(self.r / "comptabilite/journal.csv")), 624840)

    def test_inconnu_ou_releve_faux_n_ecrit_rien(self):
        cas = {
            "fournisseur inconnu": lambda: achat(self.r, "n.txt", "Nouveau Tiers", "N-1", "10/11/2026", 1000),
            "désignation inconnue": lambda: vente(self.r, "FV-2026-200", "10 novembre 2026", "X", [("Soudure", 1, 1000)]),
            "solde": lambda: (self.r / "releve-novembre.csv").write_bytes(
                (self.r / "releve-novembre.csv").read_bytes().replace(b";744,00;", b";700,00;")),
            "SOLDE FINAL absent": lambda: (self.r / "releve-novembre.csv").write_bytes(
                b"".join((self.r / "releve-novembre.csv").read_bytes().splitlines(True)[:-1])),
            "règle": lambda: (self.r / "comptabilite/decisions.csv").write_text("regle;cle;valeur;motif\nfaute;a;b;c\n", encoding="utf-8"),
        }
        originaux = self.etat()
        for attendu, abimer in cas.items():
            with self.subTest(attendu):
                abimer()
                avant = self.etat()
                code, message = self.lancer("2026-11")
                self.assertEqual(code, 2, message)
                self.assertIn(attendu, message)
                self.assertEqual(self.etat(), avant)
                for chemin in set(avant) - set(originaux):
                    (self.r / chemin).unlink()
                for chemin, contenu in originaux.items():
                    (self.r / chemin).write_bytes(contenu)

    def test_mois_sans_releve(self):
        code, message = self.lancer("2027-01")
        self.assertEqual(code, 2)
        self.assertIn("releve-decembre.csv", message)

    def test_marchandise_non_encaissee_demande_un_choix(self):
        vente(self.r, "FV-2026-200", "29 novembre 2026", "X", [("Pose", 1, 1000), ("Pneu route", 1, 3000)])
        code, message = self.lancer("2026-11")
        self.assertEqual(code, 2)
        self.assertIn("tva_non_reglee;FV-2026-200", message)
        with open(self.r / "comptabilite/decisions.csv", "a", encoding="utf-8") as f:
            f.write("tva_non_reglee;FV-2026-200;separer;essai\n")
        self.assertEqual(self.lancer("2026-11")[0], 0)
        tva = {l["compte"]: c(l["credit"]) for l in lire(self.r / "comptabilite/journal.csv")
               if l["piece"] == "FV-2026-200" and l["compte"].startswith("445")}
        self.assertEqual(tva, {"44571": 600, "4458": 200})


class Attaques(Atelier):
    """Cas trouvés par le casseur (D1 à D9)."""

    def ajouter_decision(self, ligne):
        with open(self.r / "comptabilite/decisions.csv", "a", encoding="utf-8") as f:
            f.write(ligne + "\n")

    def copier(self, source, cible, avant="", apres=""):
        t = (self.r / source).read_text(encoding="utf-8")
        (self.r / cible).write_text(t.replace(avant, apres) if avant else t, encoding="utf-8")

    def total(self):
        return sum(c(l["debit"]) for l in lire(self.r / "comptabilite/journal.csv"))

    def test_d1_fournisseur_en_franchise(self):
        (self.r / "pieces/achats/f.txt").write_text(
            "Papeterie Centrale\n\nFacture n° 12\nÉmise le 10/11/2026\n\nAffiches\n\nMontant HT : 30,00 EUR\n"
            "TVA non applicable, art. 293 B du CGI\nNet à payer : 30,00 EUR\n", encoding="utf-8")
        code, message = self.lancer("2026-11")
        self.assertEqual((code, self.total()), (0, 627840), message)

    def test_d2_numero_de_vente_unique(self):
        self.copier("pieces/ventes/FV-2026-113.txt", "pieces/ventes/copie.txt", "Mairie de Belorme", "Mairie Belorme")
        _, message = self.lancer("2026-11")
        self.assertIn("copie.txt", message)
        self.assertEqual(self.total(), 624840)
        original = self.r / "pieces/ventes/FV-2026-112.txt"
        garde = original.read_bytes()
        vente(self.r, "FV-2026-112", "10 novembre 2026", "Mairie de Belorme", [("Pose", 1, 800)])
        original.rename(self.r / "pieces/ventes/autre.txt")
        original.write_bytes(garde)
        code, message = self.lancer("2026-11")
        self.assertEqual((code, self.total()), (1, 624840), message)

    def test_d3_d4_arrivees_tardives_nommees(self):
        self.lancer("2026-11")
        achat(self.r, "oct.txt", "OutilPro", "F100", "15/10/2026", 90000)
        self.copier("pieces/achats/gommerie-2207.txt", "pieces/achats/gommerie (copie).txt")
        self.copier("pieces/achats/loyer-novembre.txt", "pieces/achats/zz-loyer.txt")
        self.decembre([])
        code, message = self.lancer("2026-12")
        self.assertEqual(code, 0, message)
        statuts = {p["fichier"].rsplit("/", 1)[-1]: p["statut"] for p in lire(self.r / "comptabilite/2026-12/pieces.csv")}
        self.assertEqual(statuts, {"oct.txt": "hors période", "gommerie (copie).txt": "doublon", "zz-loyer.txt": "doublon"})
        for nom in statuts:
            self.assertIn(nom, message)

    def test_d5_facture_payee_arrivee_en_retard(self):
        loyer = self.r / "pieces/achats/loyer-novembre.txt"
        garde = loyer.read_bytes()
        loyer.unlink()
        self.lancer("2026-11")
        loyer.write_bytes(garde)
        self.decembre([])
        code, message = self.lancer("2026-12")
        self.assertEqual(code, 2)
        ligne = "rattacher;pieces/achats/loyer-novembre.txt;2026-12"
        self.assertIn(ligne, message)
        self.ajouter_decision(ligne + ";essai")
        code, message = self.lancer("2026-12")
        self.assertEqual(code, 0, message)
        journal = lire(self.r / "comptabilite/2026-12/journal.csv")
        self.assertEqual(sum(c(l["debit"]) - c(l["credit"]) for l in journal if l["compte"] == "401"), 0)
        self.assertEqual(sum(c(l["debit"]) - c(l["credit"]) for l in journal if l["compte"] == "471"), -74400)

    def test_d10_paiement_sans_nom_signale_puis_solde(self):
        r = self.r / "releve-novembre.csv"
        r.write_bytes(r.read_bytes().replace(b"PRLV SCI DES FORGES LOYER 11", b"PRLV 884512"))
        loyer = self.r / "pieces/achats/loyer-novembre.txt"
        garde = loyer.read_bytes()
        loyer.unlink()
        self.lancer("2026-11")
        loyer.write_bytes(garde)
        self.decembre([])
        self.ajouter_decision("rattacher;pieces/achats/loyer-novembre.txt;2026-12;essai")
        code, message = self.lancer("2026-12")
        self.assertIn("rapprocher;PRLV 884512;L-2026-11", message)
        self.ajouter_decision("rapprocher;PRLV 884512;L-2026-11;essai")
        code, message = self.lancer("2026-12")
        self.assertEqual(code, 0, message)
        journal = lire(self.r / "comptabilite/2026-12/journal.csv")
        solde = {k: sum(c(l["debit"]) - c(l["credit"]) for l in journal if l["compte"] == k) for k in ("401", "4458", "471")}
        self.assertEqual(solde, {"401": 0, "4458": 0, "471": -74400})

    def test_d11_une_ville_ne_suffit_pas(self):
        self.decembre([(5, "VIR CLUB CYCLO DE BELORME", 54720)])
        _, message = self.lancer("2026-12")
        self.assertEqual({l["compte"] for l in lire(self.r / "comptabilite/2026-12/journal.csv")}, {"512", "471"})
        self.assertIn("rapprocher;VIR CLUB CYCLO DE BELORME", message)

    def rectificative(self, fichier, date, ht=24900, mention="Facture rectificative, annule et remplace F7719"):
        achat(self.r, fichier, "OutilPro", "F7802", date, ht)
        p = self.r / "pieces/achats" / fichier
        p.write_text(p.read_text(encoding="utf-8").replace("Fourniture", mention), encoding="utf-8")

    def test_d12_rectificative_non_comptee_deux_fois(self):
        self.rectificative("rectif.txt", "17/11/2026")
        code, message = self.lancer("2026-11")
        self.assertEqual((code, self.total()), (0, 624840), message)
        self.assertIn("annule et remplace F7719", message)
        self.rectificative("rectif.txt", "17/11/2026", ht=20000)
        code, message = self.lancer("2026-11")
        self.assertEqual((code, self.total()), (1, 624840), message)
        self.rectificative("rectif.txt", "17/11/2026", mention="Outillage")
        _, message = self.lancer("2026-11")
        self.assertIn("statut_fichier;pieces/achats/rectif.txt;doublon", message)

    def test_d12_rectificative_le_mois_suivant_et_loyer_mensuel(self):
        self.lancer("2026-11")
        self.rectificative("rectif.txt", "02/12/2026")
        achat(self.r, "loyer-dec.txt", "SCI des Forges", "L-2026-12", "01/12/2026", 62000)
        self.decembre([])
        code, message = self.lancer("2026-12")
        self.assertEqual(code, 0, message)
        self.assertEqual({l["piece"] for l in lire(self.r / "comptabilite/2026-12/journal.csv")}, {"L-2026-12"})
        self.assertNotIn("quelques jours", message)

    def test_d13_d14_decembre_rappelle_novembre(self):
        self.lancer("2026-11")
        self.decembre([])
        self.lancer("2026-12")
        page = (self.r / "comptabilite/2026-12/tableau-de-bord.html").read_text(encoding="utf-8")
        for morceau in ("VIR REMISE ESPECES", "FRAIS DE TENUE DE COMPTE", "ASSURANCES MUTIO", "entre le 15 et le 25 janvier 2027"):
            self.assertIn(morceau, page)

    def test_d15_especes_vendues(self):
        self.ajouter_decision("compte_banque;VIR REMISE;706;x")
        code, message = self.lancer("2026-11")
        self.assertEqual(code, 2)
        self.assertIn("rapprocher;", message)
        d = self.r / "comptabilite/decisions.csv"
        d.write_text(d.read_text(encoding="utf-8").replace("compte_banque;VIR REMISE;706;x", "rapprocher;VIR REMISE ESPECES;FV-2026-118;x"), encoding="utf-8")
        vente(self.r, "FV-2026-118", "27 novembre 2026", "Comptoir", [("Pose", 1, 5000)])
        code, message = self.lancer("2026-11")
        self.assertIn("TVA du mois : crédit 142,29", message)

    def test_d16_rectificatives(self):
        original = (self.r / "pieces/ventes/FV-2026-113.txt").read_text(encoding="utf-8")
        (self.r / "pieces/ventes/corrigee.txt").write_text(
            original.replace("FV-2026-113", "FV-2026-118").replace("Mairie de Belorme", "Commune de Belorme")
            + "Annule et remplace FV-2026-113\n", encoding="utf-8")
        self.rectificative("rectif.txt", "28/11/2026", mention="Facture corrigée, remplace F7719")
        code, message = self.lancer("2026-11")
        self.assertEqual((code, self.total()), (0, 624840), message)
        for morceau in ("annule et remplace FV-2026-113", "annule et remplace F7719"):
            self.assertIn(morceau, message)
        self.assertIn("Facture rectifiée reçue : FV-2026-118", (self.r / "comptabilite/tableau-de-bord.html").read_text(encoding="utf-8"))

    def test_d17_justifie_sans_cible(self):
        self.ajouter_decision("justifie;LIBELLE FAUX;2026-11;x")
        _, message = self.lancer("2026-11")
        self.assertIn("LIBELLE FAUX", message)

    def test_d6_rien_n_est_muet(self):
        achat(self.r, "tard.txt", "OutilPro", "F10", "16/11/2027", 1000)
        achat(self.r, "faux.txt", "OutilPro", "F11", "16/11/2027", 1000)
        p = self.r / "pieces/achats/faux.txt"
        p.write_text(p.read_text(encoding="utf-8").replace("10,00 EUR", "10.00 EUR"), encoding="utf-8")
        (self.r / "factures novembre").mkdir()
        _, message = self.lancer("2026-11")
        for nom in ("tard.txt", "faux.txt", "factures novembre/"):
            self.assertIn(nom, message)

    def test_d7_decision_sans_effet(self):
        self.ajouter_decision("statut_fichier;papeterie-tiket.txt;doublon;x")
        _, message = self.lancer("2026-11")
        self.assertIn("papeterie-tiket.txt", message)
        self.ajouter_decision("rattacher;cyclopieces-88197.txt;2026-11;x")
        self.lancer("2026-11")
        self.assertEqual(len([p for p in lire(self.r / "comptabilite/pieces.csv") if p["statut"] == "retenue"]), 15)

    def test_d8_un_nom_seul_n_impute_pas_un_autre_montant(self):
        self.decembre([(5, "VIR CLUB CYCLO DE BELORME", 10000)])
        self.lancer("2026-12")
        self.assertEqual({l["compte"] for l in lire(self.r / "comptabilite/2026-12/journal.csv")}, {"512", "471"})

    def test_d9_pas_de_formule_dans_les_csv(self):
        achat(self.r, "f.txt", "OutilPro", "F12", "10/11/2026", 1000)
        p = self.r / "pieces/achats/f.txt"
        p.write_text(p.read_text(encoding="utf-8").replace("Fourniture", "=1+1"), encoding="utf-8")
        self.lancer("2026-11")
        libelles = [l["libelle"] for l in lire(self.r / "comptabilite/journal.csv")]
        self.assertIn("'=1+1", libelles)


class Regles(Base):
    """Propriétés rejouées sur des cas tirés au hasard."""

    def test_montants_aller_retour(self):
        h = random.Random(GRAINE)
        for v in [0, 1, -1, 99, 100, 10**11] + [h.randint(-10**10, 10**10) for _ in range(1000)]:
            self.assertEqual(centimes(txt(v)), v)
        for faux in ("1.5", "12,345", "1,234.00", "", "abc", "1 23,00", "--2", "1e3"):
            with self.assertRaises(ValueError, msg=faux):
                centimes(faux)

    def test_releve_quelconque_reussit_ou_bloque(self):
        h = random.Random(GRAINE)
        chemin = self.r / "releve-x.csv"
        releve(self.r, "releve-x.csv", "2026-11", 1000, [(3, "A", -100), (4, "B", 200)])
        base = chemin.read_bytes()
        for _ in range(500):
            o = bytearray(base)
            for _ in range(h.randint(1, 4)):
                i = h.randrange(len(o))
                o[i:i + h.randint(0, 3)] = bytes(h.choice(b';,0123456789 /-\r\n"A\x00\x81') for _ in range(h.randint(0, 3)))
            chemin.write_bytes(bytes(o))
            try:
                r = lire_releve(chemin)
            except Blocage:
                continue
            self.assertEqual(r.debut + sum(m[2] for m in r.mouvements), r.fin)

    def test_deux_mois_tires_au_hasard(self):
        h = random.Random(GRAINE)
        base = "regle;cle;valeur;motif\npremier_mois;mois;2026-11;x\ncompte_vente;Pose;706;x\ncompte_achat;Fournix;607;x\n"
        for essai in range(60):
            with self.subTest(essai=essai, graine=GRAINE):
                for f in sorted(self.r.rglob("*"), reverse=True):
                    f.unlink() if f.is_file() else None
                shutil.rmtree(self.r / "comptabilite", ignore_errors=True)
                (self.r / "comptabilite").mkdir()
                (self.r / "comptabilite/decisions.csv").write_text(base, encoding="utf-8")
                nov, dec, tva_ventes, ttc_total = [], [], 0, 0
                for i in range(h.randint(1, 6)):
                    pu = h.randint(1, 200000)
                    ttc = vente(self.r, f"FV-2026-{500 + i}", f"{h.randint(1, 28)} novembre 2026", f"Client{i}zed", [("Pose", 1, pu)])
                    tva_ventes += arrondi(pu, 5)
                    ttc_total += ttc
                    libelle = f"VIR FV-2026-{500 + i}"
                    if h.random() < 0.5:
                        nov.append((h.randint(1, 28), libelle, ttc))
                    else:                           # payée en décembre, parfois en deux fois
                        part = h.randint(1, ttc - 1) if h.random() < 0.5 else ttc
                        dec.append((5, libelle, part))
                        if part < ttc:
                            dec.append((20, libelle, ttc - part))
                for i in range(h.randint(0, 4)):
                    ht = h.randint(1, 100000)
                    achat(self.r, f"a{i}.txt", "Fournix", f"A{9000 + i}", "15/11/2026", ht)
                    if h.random() < 0.7:
                        nov.append((h.randint(15, 28), f"CB FOURNIX A{9000 + i}", -(ht + arrondi(ht, 5))))
                fin = releve(self.r, "releve-novembre.csv", "2026-11", 10**6, sorted(nov))
                releve(self.r, "releve-decembre.csv", "2026-12", fin, sorted(dec))
                for mois in ("2026-11", "2026-12"):
                    code, message = self.lancer(mois)
                    self.assertEqual(code, 0, message)
                dossiers = (self.r / "comptabilite", self.r / "comptabilite/2026-12")
                journaux = [lire(d / "journal.csv") for d in dossiers]
                for journal, mouvements, d in zip(journaux, (nov, dec), dossiers):
                    ecritures = {}
                    for l in journal:
                        ecritures[l["ecriture"]] = ecritures.get(l["ecriture"], 0) + c(l["debit"]) - c(l["credit"])
                    self.assertEqual(set(ecritures.values()) - {0}, set())
                    self.assertEqual(sum(c(l["debit"]) - c(l["credit"]) for l in journal if l["compte"] == "512"),
                                     sum(m[2] for m in mouvements))
                    self.assertEqual(len(lire(d / "rapprochement.csv")), len(mouvements))
                tout = journaux[0] + journaux[1]
                solde = lambda compte: sum(c(l["credit"]) - c(l["debit"]) for l in tout if l["compte"] == compte)
                # tout est encaissé à fin décembre : toute la TVA est passée en 44571, sans un centime perdu
                self.assertEqual((solde("4458"), solde("44571"), solde("411")), (0, tva_ventes, 0))
                self.assertEqual(len([l for l in tout if l["journal"] == "VE" and l["compte"] == "411"]),
                                 len(list((self.r / "pieces/ventes").iterdir())))
                premier = self.etat()
                self.lancer("2026-12")
                self.assertEqual(self.etat(), premier)


if __name__ == "__main__":
    unittest.main()
