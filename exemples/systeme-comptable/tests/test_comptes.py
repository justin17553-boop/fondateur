"""Essais : python3 -m unittest discover -s tests  (travaillent sur des copies, jamais sur vos fichiers)."""
import contextlib, csv, io, shutil, sys, tempfile, unittest
from decimal import Decimal as D
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))
import comptes  # noqa: E402

PIECES_NOVEMBRE = [
    "AV-2026-009", *(f"FV-2026-11{n}" for n in range(1, 8))]
ACHATS = ["Scan du 13-11 (2)", "cyclopieces-88197", "cyclopieces-88410", "electricite-novembre",
          "gommerie-2207", "loyer-novembre", "outilpro-F7719", "papeterie-ticket"]
DECEMBRE = """Date;Libellé;Débit;Crédit;Solde
01/12/2026;SOLDE INITIAL;;;3 180,53
02/12/2026;PRLV SCI DES FORGES LOYER 12;744,00;;2 436,53
03/12/2026;VIR MAIRIE DE BELORME;;547,20;2 983,73
04/12/2026;VIR ECOLE DES TILLEULS FV-2026-117;;100,00;3 083,73
05/12/2026;CB CYCLOPIECES 88197;171,60;;2 912,13
06/12/2026;VIR INCONNU;;12,00;2 924,13
31/12/2026;SOLDE FINAL;;;2 924,13
"""


class Atelier(unittest.TestCase):
    def setUp(self):
        self.t = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.t)
        (self.t / "pieces/ventes").mkdir(parents=True)
        (self.t / "pieces/achats").mkdir()
        (self.t / "comptabilite").mkdir()
        # seuls les originaux de novembre, pour que les essais restent vrais les mois suivants
        for n in PIECES_NOVEMBRE:
            shutil.copy(RACINE / f"pieces/ventes/{n}.txt", self.t / "pieces/ventes")
        for n in ACHATS:
            shutil.copy(RACINE / f"pieces/achats/{n}.txt", self.t / "pieces/achats")
        shutil.copy(RACINE / "releve-novembre.csv", self.t)
        lignes = (RACINE / "comptabilite/decisions.csv").read_text(encoding="utf-8-sig").splitlines()
        garder = [l for l in lignes if l.split(";")[0] in ("quoi", "fournisseur", "banque", "note")]
        (self.t / "comptabilite/decisions.csv").write_text("\n".join(garder) + "\n", encoding="utf-8")

    def lancer(self, *options):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return comptes.main(["--projet", str(self.t), *options])

    def etat(self):
        return {p.name: p.read_bytes() for p in (self.t / "comptabilite").rglob("*") if p.is_file()}

    def decembre(self):
        (self.t / "releve-decembre.csv").write_text(DECEMBRE, encoding="cp1252")

    def facture(self, nom, texte):
        (self.t / "pieces/achats" / nom).write_text(texte, encoding="utf-8")

    def lire(self, nom):
        return list(csv.DictReader(io.StringIO((self.t / "comptabilite" / nom).read_text("utf-8-sig")), delimiter=";"))

    def solde(self, compte, mois=None):
        return sum((D(l["debit"].replace(",", ".")) - D(l["credit"].replace(",", "."))
                    for l in self.lire("journal.csv")
                    if l["compte"] == compte and (not mois or l["date"].startswith(mois))), D(0))

    def test_novembre(self):
        self.assertEqual(self.lancer(), 0)
        c = comptes.Comptes(self.t).chiffres("2026-11")
        self.assertEqual((c["ventes"], c["achats"], c["charges_sans_piece"], c["resultat"]),
                         (D("1406.03"), D("1471.56"), D("76.20"), D("-141.73")))
        self.assertEqual((c["collectee"], c["deductible"], c["attente_ventes"]), (D("142.01"), D("294.30"), D("139.20")))
        self.assertEqual(c["banque_fin"], D("3180.53"))
        self.assertEqual(sum(r for _, r, _ in c["encaisser"]), D("835.20"))
        self.assertEqual(sum(r for _, r, _ in c["payer"]), D("171.60"))
        j = self.lire("journal.csv")
        self.assertEqual((len(j), len({l["ecriture"] for l in j})), (72, 29))
        self.assertEqual(sum(D(l["debit"].replace(",", ".")) for l in j), D("10368.95"))
        self.assertIn(comptes.MENTION, (self.t / "comptabilite/tableau-de-bord.html").read_text("utf-8"))

    def test_relancer_ne_change_rien(self):
        self.lancer()
        avant = self.etat()
        self.lancer()
        self.assertEqual(avant, self.etat())

    def test_mois_suivant(self):
        self.lancer()
        novembre = self.lire("journal.csv")
        self.decembre()
        self.assertEqual(self.lancer(), 0)
        j = self.lire("journal.csv")
        self.assertEqual([l for l in j if l["date"] < "2026-12"], novembre)
        self.assertEqual([l["journal"] for l in j].count("AN"), 2)
        self.assertEqual(self.solde("512"), D("2924.13"))
        self.assertEqual(self.solde("44571", "2026-12"), D("-107.87"))  # 91,20 de la mairie + 48 x 100/288
        etats = {l["libelle"]: l["statut"] for l in self.lire("rapprochement.csv")}
        self.assertEqual(etats["VIR MAIRIE DE BELORME"], "rapproché")
        self.assertEqual(etats["VIR ECOLE DES TILLEULS FV-2026-117"], "à vérifier")
        self.assertEqual(etats["VIR INCONNU"], "sans pièce")
        self.assertEqual(etats["PRLV SCI DES FORGES LOYER 12"], "sans pièce")  # facture de décembre pas déposée
        c = comptes.Comptes(self.t).chiffres("2026-12")
        self.assertEqual([(p["piece"], r) for p, r, _ in c["encaisser"]], [("FV-2026-117", D("188.00"))])

    def test_releve_en_double_ou_manquant(self):
        shutil.copy(self.t / "releve-novembre.csv", self.t / "releve-novembre (1).csv")
        self.lancer()
        self.assertEqual(len(self.lire("rapprochement.csv")), 14)
        self.decembre()
        (self.t / "releve-novembre.csv").unlink()
        (self.t / "releve-novembre (1).csv").write_text("Date;Libellé;Débit;Crédit;Solde\n01/10/2026;X;;1,00;5,00\n", "utf-8")
        avant = self.etat()
        self.assertEqual(self.lancer(), 1)
        self.assertEqual(avant, self.etat())

    def test_piece_illisible_fournisseur_inconnu_puis_decision(self):
        self.facture("photo.jpg", "x")
        self.facture("neuf.txt", "Nouveau SARL\nFacture n° Z-1\nÉmise le 12/11/2026\nMontant HT : 10,00 EUR\n"
                                 "TVA 20 % : 2,00 EUR\nNet à payer : 12,00 EUR\n")
        self.lancer()
        statuts = {l["fichier"]: l["statut"] for l in self.lire("pieces.csv")}
        self.assertEqual(statuts["pieces/achats/photo.jpg"], "à vérifier")
        self.assertEqual(statuts["pieces/achats/neuf.txt"], "à vérifier")
        with (self.t / "comptabilite/decisions.csv").open("a", encoding="utf-8") as f:
            f.write("fournisseur;Nouveau SARL;607;moi;\n"
                    "saisie;photo.jpg;numero=P1 | date=12/11/2026 | tiers=Nouveau SARL | sens=achat | ht=5,00 | tva=1,00;moi;\n")
        self.lancer()
        self.assertEqual(self.solde("607"), D("518.90"))

    def test_arrivee_apres_envoi(self):
        self.lancer("--transmis", "2026-11")
        novembre = self.lire("journal.csv")
        self.facture("tard.txt", "OutilPro\nFacture n° F8000\nÉmise le 29/11/2026\nMontant HT : 10,00 EUR\n"
                                 "TVA 20 % : 2,00 EUR\nNet à payer : 12,00 EUR\n")
        self.decembre()
        self.lancer()
        j = self.lire("journal.csv")
        self.assertEqual([l for l in j if l["date"] < "2026-12"], novembre)
        self.assertEqual({l["date"] for l in j if l["piece"] == "F8000"}, {"2026-12-01"})


class Calcul(unittest.TestCase):
    def test_tva_au_prorata(self):
        self.assertEqual(comptes.part_tva(D("48.00"), D("288.00"), D("100.00")), D("16.67"))
        self.assertEqual(comptes.part_tva(D("48.00"), D("288.00"), D("300.00")), D("48.00"))
        self.assertEqual(comptes.part_tva(D("-2.60"), D("-15.60"), D("-15.60")), D("-2.60"))
        self.assertEqual(comptes.part_tva(D("48.00"), D("288.00"), D("0.00")), D("0.00"))

    def test_montants(self):
        self.assertEqual(comptes.montant("4 120,55"), D("4120.55"))
        for faux in ("1.234,56", "12,345", "douze", ""):
            self.assertIsNone(comptes.montant(faux))


if __name__ == "__main__":
    unittest.main()


class Corrections(unittest.TestCase):
    """Défauts D1 à D9 relevés par le contrôle."""

    setUp, lancer, facture, lire, solde, etat = Atelier.setUp, Atelier.lancer, Atelier.facture, Atelier.lire, Atelier.solde, Atelier.etat

    def decider(self, *lignes):
        with (self.t / "comptabilite/decisions.csv").open("a", encoding="utf-8") as f:
            f.write("".join(x + "\n" for x in lignes))

    def releve(self, lignes, nom="releve-decembre.csv"):
        solde, texte = D("3180.53"), "Date;Libellé;Débit;Crédit;Solde\n01/12/2026;SOLDE INITIAL;;;3180,53\n"
        for jour, libelle, m in lignes:
            solde += D(m)
            debit, credit = (str(-D(m)), "") if D(m) < 0 else ("", m)
            texte += f"{jour}/12/2026;{libelle};{debit.replace('.', ',')};{credit.replace('.', ',')};{str(solde).replace('.', ',')}\n"
        (self.t / nom).write_text(texte, encoding="utf-8")

    def vente(self, numero, ht, tva, ttc, genre="FACTURE", corps="Travaux", date="20 novembre 2026"):
        (self.t / f"pieces/ventes/{numero}.txt").write_text(
            f"ATELIER\n{genre} {numero}\nDate : {date}\nClient : Club Cyclo\n{corps}\n"
            f"Total HT {ht} €\nTVA 20 % {tva} €\nTotal TTC {ttc} €\n", encoding="utf-8")

    def points(self):
        return (self.t / "comptabilite/a-valider.md").read_text("utf-8")

    def test_d1_montant_avec_espace(self):
        self.vente("FV-2026-118", "1 000,00", "200,00", "1 200,00")
        self.decider("paiement;FV-2026-118;28/11/2026 1 200,00;moi;")
        self.lancer()
        self.assertEqual(self.solde("530"), D("1200.00"))
        self.decider("paiement;FV-2026-117;29/11/2026 1 200;moi;")
        self.lancer()
        self.assertEqual(self.solde("530"), D("1200.00"))
        self.assertIn("paiement;FV-2026-117 » sans effet", self.points())

    def test_d2_noms_de_releve(self):
        for nom in ("relevé-decembre.csv", "Releve-decembre.csv", "releve-decembre.CSV"):
            self.releve([("03", "X", "-1.00")], nom)
            self.lancer()
            self.assertEqual(len(self.lire("rapprochement.csv")), 15, nom)
            (self.t / nom).unlink()
        self.releve([("03", "X", "-1.00")], "banque.csv")
        self.lancer()
        self.assertIn("banque.csv", self.points())

    def test_d3_copie_apres_envoi(self):
        self.lancer("--transmis", "2026-11")
        avant = self.lire("journal.csv")
        shutil.copy(self.t / "pieces/achats/cyclopieces-88410.txt", self.t / "pieces/achats/88410.txt")
        self.releve([("03", "X", "-1.00")])
        self.lancer()
        self.assertEqual([l for l in self.lire("journal.csv") if l["date"] < "2026-12"], avant)
        (self.t / "pieces/achats/cyclopieces-88410.txt").unlink()  # renommée : toujours pas comptée deux fois
        self.lancer()
        self.assertEqual([l for l in self.lire("journal.csv") if l["date"] < "2026-12"], avant)

    def test_d4_avoir_rembourse(self):
        self.vente("AV-2026-010", "50,00", "10,00", "60,00", "AVOIR", date="2 décembre 2026")
        self.facture("av.txt", "Cyclopièces Grossiste\nAvoir n° A-77\nÉmise le 02/12/2026\nMontant HT : 40,00 EUR\n"
                               "TVA 20 % : 8,00 EUR\nNet à payer : 48,00 EUR\n")
        self.releve([("08", "VIR REMBOURSEMENT AV-2026-010", "-60.00"), ("09", "VIR AVOIR A-77", "48.00")])
        self.lancer()
        self.assertEqual([l["statut"] for l in self.lire("rapprochement.csv")][-2:], ["rapproché", "rapproché"])
        self.assertEqual(self.solde("471", "2026-12"), D(0))
        c = comptes.Comptes(self.t).chiffres("2026-12")
        self.assertFalse([p for p, _ in c["trop"] if p["piece"] in ("AV-2026-010", "A-77")])
        self.releve([("08", "VIR REMBOURSEMENT", "-60.00")])
        self.decider("rapprocher;08/12/2026 60,00;AV-2026-010;moi;")
        self.lancer()
        self.assertEqual(self.lire("rapprochement.csv")[-1]["statut"], "rapproché")

    def test_d5_d6_valeurs_illisibles(self):
        self.decider("banque;SCI DES FORGES;loyer;moi;", "credit_tva_initial;2026-11;1.200,00;moi;")
        self.lancer()
        self.assertFalse([l for l in self.lire("journal.csv") if l["compte"] == "loyer"])
        self.assertIn("n'est pas un numéro de compte", self.points())
        self.assertIn("credit_tva_initial;2026-11 » sans effet", self.points())

    def test_d7_avoir_saisi_en_positif(self):
        (self.t / "pieces/ventes/avoir.pdf").write_text("x")
        self.decider("saisie;avoir.pdf;numero=AV-2026-011 | date=20/11/2026 | tiers=Mairie | sens=vente | ht=100,00 | tva=20,00;moi;")
        self.lancer()
        self.assertEqual(self.solde("706"), D("-1306.03"))

    def test_d8_solde_en_deux_fois(self):
        self.releve([("08", "VIR FV-2026-113", "300.00"), ("20", "VIR FV-2026-113", "247.20")])
        self.lancer()
        self.assertNotIn("Paiement partiel", self.points())
        self.assertEqual([l["statut"] for l in self.lire("rapprochement.csv")][-2:], ["rapproché", "rapproché"])

    def test_d9_facture_qui_cite_un_devis(self):
        self.vente("FV-2026-118", "100,00", "20,00", "120,00", corps="Travaux selon devis du 2 novembre")
        self.vente("FV-2026-119", "10,00", "2,00", "12,00", corps="DEVIS")
        self.lancer()
        statuts = {l["piece"]: l["statut"] for l in self.lire("pieces.csv")}
        self.assertEqual((statuts["FV-2026-118"], statuts["FV-2026-119"]), ("retenue", "à vérifier"))

    def test_d1_montant_sans_centimes_suivi_de_trois_chiffres(self):
        self.vente("FV-2026-118", "1 500,00", "300,00", "1 800,00")
        self.decider("paiement;FV-2026-118;28/11/2026 1 530;moi;")
        self.lancer()
        self.assertEqual(self.solde("530"), D(0))
        self.assertIn("paiement;FV-2026-118 » sans effet", self.points())

    def test_d10_facture_pro_forma(self):
        self.vente("FV-2026-118", "100,00", "20,00", "120,00")
        f = self.t / "pieces/ventes/FV-2026-118.txt"
        f.write_text(f.read_text("utf-8").replace("ATELIER", "ATELIER\nFacture pro forma"), "utf-8")
        self.lancer()
        self.assertEqual({l["piece"]: l["statut"] for l in self.lire("pieces.csv")}["FV-2026-118"], "à vérifier")

    def test_d11_mois_envoye_modifie(self):
        self.lancer("--transmis", "2026-11")
        self.assertNotIn("depuis l'envoi", self.points())
        self.facture("corrigee.txt", "Cyclopièces Grossiste\nFacture n° 88410\nÉmise le 02/11/2026\n"
                                     "Montant HT : 300,00 EUR\nTVA 20 % : 60,00 EUR\nNet à payer : 360,00 EUR\n")
        self.decider("piece;corrigee.txt;retenue;moi;")
        self.lancer()
        self.assertIn("depuis l'envoi", self.points())
        self.lancer("--transmis", "2026-11")
        avant = self.etat()
        self.assertNotIn("depuis l'envoi", self.points())
        self.lancer()
        self.assertEqual(avant, self.etat())

    def test_d12_trop_percu_rembourse(self):
        self.releve([("08", "VIR FV-2026-113", "547.20"), ("09", "VIR FV-2026-113", "547.20"),
                     ("12", "VIR REMBOURSEMENT FV-2026-113", "-547.20")])
        self.lancer()
        self.assertEqual([l["statut"] for l in self.lire("rapprochement.csv")][-3:], ["rapproché"] * 3)
        self.assertNotIn("trop-FV-2026-113", self.points())

    def test_d13_d14_reserves_visibles(self):
        self.lancer()
        for nom in ("a-valider.md", "tableau-de-bord.html"):
            texte = (self.t / "comptabilite" / nom).read_text("utf-8")
            self.assertIn("sous-estimées", texte)
            self.assertIn("livre de caisse", texte)
            self.assertIn("opté pour la TVA", texte)

    def test_point_virgule_dans_pourquoi(self):
        self.decider("banque;INCONNU;108;moi;apport ; à confirmer")
        self.assertEqual(comptes.Decisions(self.t / "comptabilite/decisions.csv").de("banque")[-1]["pourquoi"],
                         "apport ; à confirmer")
