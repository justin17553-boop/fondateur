"""Tests des cinq scripts embarqués. python3 recette/test_scripts.py [dossier fondateur] [Tableau|Compta|Relais|Suivi|Web|Projet ...]"""
import json, os, re, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
if {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
ICI = Path(__file__).parent
F = Path(sys.argv.pop(1)).resolve() if len(sys.argv) > 1 and Path(sys.argv[1], "SKILL.md").is_file() else (ICI.parent / "fondateur").resolve()
FX = ICI / "fixtures"
class Serveur:
    """Petit serveur local. routes : chemin -> (délai, statut, corps ou adresse de redirection)."""
    def __init__(self, **routes):
        self.vues = vues = []
        class H(BaseHTTPRequestHandler):
            def do_GET(self):
                vues.append(self.path); delai, statut, corps = routes.get(self.path.strip("/") or "racine", (0, 404, "")); time.sleep(delai)
                self.send_response(statut); self.send_header("Location" if statut == 302 else "Content-Type", corps if statut == 302 else "text/html; charset=utf-8"); self.end_headers()
                try: self.wfile.write(b"" if statut == 302 else corps.encode())
                except OSError: pass  # la page a été fermée avant la réponse
            do_POST = do_GET
            def log_message(self, *a): pass
        self.s = ThreadingHTTPServer(("0.0.0.0", 0), H); self.port = self.s.server_port; threading.Thread(target=self.s.serve_forever, daemon=True).start()
    def __enter__(self): return self
    def __exit__(self, *a): self.s.shutdown(); self.s.server_close()
def go(*a, **k):
    r = subprocess.run([str(x) for x in a], capture_output=True, text=True, **k); return r.returncode, r.stdout + r.stderr
class Tableau(unittest.TestCase):
    T = F / "scripts/tableau.py"
    def csv(self, t):
        f = Path(tempfile.mkdtemp()) / "a.csv"; f.write_text(t, encoding="utf-8"); return f
    def test_profil(self):
        c, s = go("python3", self.T, "profil", FX / "ventes.csv")
        self.assertEqual(c, 0); self.assertIn("lignes : 7", s); self.assertIn("en trop : 1", s); self.assertIn("ca : 1 vide", s); self.assertIn("somme 8000.25", s)
    def test_valeurs_longues(self):
        f = self.csv("client;avis\nA;" + "mot " * 9000 + "\nB;12\n"); c, s = go("python3", self.T, "profil", f); self.assertEqual(c, 0, s); self.assertLess(len(s), 900, s[:300]); self.assertIn("…", s)
        c, s = go("python3", self.T, "agrege", f, "--valeur", "avis"); self.assertEqual(c, 1); self.assertLess(len(s), 200)
    def test_agrege(self):
        c, s = go("python3", self.T, "agrege", FX / "ventes.csv", "--groupe", "region", "--valeur", "ca")
        self.assertEqual(c, 0); self.assertIn("Nord\t2000.5\tn=2", s); self.assertIn("ENSEMBLE\t8000.25\tn=6", s); self.assertIn("exclues : 1", s)
    def test_ambigu(self):
        f = self.csv("a;v\nx;1.234\ny;5.678\n")
        self.assertEqual(go("python3", self.T, "agrege", f, "--valeur", "v")[0], 1)
        self.assertIn("6912", go("python3", self.T, "agrege", f, "--valeur", "v", "--decimale", ",")[1])
        self.assertIn("6.912", go("python3", self.T, "agrege", f, "--valeur", "v", "--decimale", ".")[1])
    def test_anglais_et_erreurs(self):
        self.assertIn("1235.06", go("python3", self.T, "agrege", self.csv('a,v\nx,"1,234.56"\ny,0.5\n'), "--valeur", "v")[1])
        self.assertEqual(go("python3", self.T, "agrege", self.csv("a;v\nx;12\ny;douze\n"), "--valeur", "v")[0], 1)
        self.assertEqual(go("python3", self.T, "profil", self.csv("a;b\n1\n"))[0], 1)
        self.assertEqual(go("python3", self.T, "agrege", self.csv("a;v\nx;1\n"), "--valeur", "zz")[0], 1)
    def test_chaque_refus_dit_pourquoi(self):
        for texte, options, attendu in (("\n\n", (), "fichier vide"), ("a;b\n", (), "aucune ligne de données"), ("a;a\n1;2\n", (), "colonnes en double : ['a']"), ("a;b\n1;2\n3\n", (), "nombre de cellules inattendu, enregistrements [3]"),
                                        ("a;v\nx;1\n", ("--valeur", "zz"), "colonne inconnue : zz"), ("a;v\nx;1\n", ("--valeur", "v", "--groupe", "zz"), "colonne inconnue : zz"), ("a;v\nx;1.234\ny;5.678\n", ("--valeur", "v"), "format de nombre ambigu, préciser --decimale")):
            c, s = go("python3", self.T, "agrege" if options else "profil", self.csv(texte), *options)
            with self.subTest(attendu): self.assertEqual((c, s.strip()), (1, f"ERREUR {attendu}"))
        f = self.csv(""); f.write_bytes(b"a;b\n\x81;\xff\n"); self.assertEqual(go("python3", self.T, "profil", f), (1, "ERREUR encodage non reconnu, exporter en UTF-8\n"))
    def ag(self, t, *o): return go("python3", self.T, "agrege", self.csv(t), "--valeur", "m", *o)
    def test_guillemet_ouvert(self):
        self.assertEqual(self.ag('c;m;com\na;1;ok\nb;2;"cassé\nc;3;ok\nd;4;ok\n')[0], 1)
        c, s = self.ag('c;m;com\na;1;"deux\nlignes"\nb;2;ok\n'); self.assertEqual(c, 0); self.assertIn("ATTENTION", s); self.assertIn("total\t3", s)
    def test_devises_espaces(self):
        self.assertEqual(self.ag("c;m\na;100 €\nb;100 $\n")[0], 1); self.assertEqual(self.ag("c;m\na;12 34\nb;5\n")[0], 1)
        self.assertIn("total\t2690.5", self.ag("c;m\na;1 200,50 €\nb;€ 1 500\nc;\u221210\n")[1])
    def test_longs_et_ambigus(self):
        c, s = go("python3", self.T, "profil", self.csv("r\n30004000010000012345678\n30004000010000012345679\n")); self.assertEqual(c, 0, s)
        self.assertIn("AMBIGU", go("python3", self.T, "profil", self.csv("m\n" + "1231,125\n" * 9))[1])
        self.assertIn("AMBIGU", go("python3", self.T, "profil", self.csv("m\n" + "".join(f"1{i},5\n" for i in range(7)) + "".join(f"2{i}.5\n" for i in range(4))))[1])
    def test_exports_excel(self):
        self.assertIn("total\t30", self.ag(",region,m\n0,Nord,10\n1,Sud,20\n")[1])
        self.assertIn("total\t3", self.ag("c;m;;\na;1;;\nb;2;;\n")[1]); self.assertIn("total\t3", self.ag("sep=;\nc;m\na;1\nb;2\n")[1])
        f = Path(tempfile.mkdtemp()) / "u.csv"; f.write_text("c;m\né;1\nb;2\n", encoding="utf-16"); self.assertIn("total\t3", go("python3", self.T, "agrege", f, "--valeur", "m")[1])
    def test_texte_parmi_les_nombres(self):
        pr = lambda t: go("python3", self.T, "profil", self.csv(t))[1]
        self.assertIn("AMBIGU", pr("v\n1.234\n2.500\n3.750\nn.d.\n")); self.assertIn("somme 6.5 ; NON NUMÉRIQUES, exclus : 1 sur 4", pr("v\n1.5\n2.5\nn.d.\n2.5\n"))
        s = pr("v\n" + "".join(f"{i}\n" for i in range(55)) + "".join(f"({i})\n" for i in range(45))); self.assertIn("MIXTE : 55 nombre(s) sur 100", s)
        self.assertNotIn("MIXTE", pr("v\nNord\nSud\n"))
    def test_petites_valeurs(self):
        self.assertIn("total\t0.00000046", self.ag("c;m\na;0.00000012\nb;0.00000034\n")[1]); self.assertIn("somme 0.00000046", go("python3", self.T, "profil", self.csv("m\n0.00000012\n0.00000034\n"))[1])
        self.assertIn("total\t0.000000233333", self.ag("c;m\na;0.0000001\nb;0.0000003\nc;0.0000003\n", "--fonction", "moyenne")[1]); self.assertIn("total\t3.333333", self.ag("c;m\na;3\nb;3\nc;4\n", "--fonction", "moyenne")[1])
    def test_options(self):
        c, s = self.ag("c;m\na;Alpha\nb;Beta\nc;\n", "--fonction", "nombre"); self.assertEqual(c, 0, s); self.assertIn("total\t2", s)
        self.assertIn("total\t3", self.ag("c\tm\na\t1\nb\t2\n", "--separateur", "\\t")[1]); c, s = self.ag("c;m\na;1\n", "--separateur", ";;"); self.assertEqual(c, 2); self.assertNotIn("Traceback", s)
class Compta(unittest.TestCase):
    """compta.py : un petit mois juste, puis une erreur à la fois."""
    C = F / "scripts/compta.py"
    PIECES = "piece;fichier;date;tiers;sens;ht;tva;ttc;statut;remarque\nF1;f1.txt;03/11/2026;Client A;vente;100,00;20,00;120,00;retenue;\nAV1;av1.txt;2026-11-05;Client A;vente;-10,00;-2,00;-12,00;retenue;\nA7;a7.txt;2026-11-06;Fournisseur;achat;50,00;10,00;60,00;retenue;\nA7-bis;a7 (2).txt;2026-11-06;Fournisseur;achat;50,00;10,00;60,00;doublon;copie de A7\n"
    JOURNAL = "date;journal;ecriture;piece;compte;libelle;debit;credit\n" + "".join(f"2026-11-{j};{n};{e};{p};{c};x;{d};{k}\n" for j, n, e, p, c, d, k in (
        ("03", "VE", "VE1", "F1", "411", "120,00", ""), ("03", "VE", "VE1", "F1", "706", "", "100,00"), ("03", "VE", "VE1", "F1", "44571", "", "20,00"),
        ("05", "VE", "VE2", "AV1", "706", "10,00", ""), ("05", "VE", "VE2", "AV1", "44571", "2,00", ""), ("05", "VE", "VE2", "AV1", "411", "", "12,00"),
        ("06", "AC", "AC1", "A7", "607", "50,00", ""), ("06", "AC", "AC1", "A7", "44566", "10,00", ""), ("06", "AC", "AC1", "A7", "401", "", "60,00"),
        ("09", "BQ", "BQ1", "F1 + AV1", "512", "108,00", ""), ("09", "BQ", "BQ1", "F1 + AV1", "411", "", "108,00")))
    BANQUE = "date;libelle;montant;piece;statut;remarque\n2026-11-09;VIR CLIENT A;108,00;F1 + AV1;rapproché;\n2026-11-12;PRLV INCONNU;-5,50;;sans pièce;\n"
    def jouer(self, *a, **f):
        d = Path(tempfile.mkdtemp()); o = d / "originaux"; o.mkdir()
        for n in ("f1.txt", "av1.txt", "a7.txt", "a7 (2).txt"): (o / n).write_text("x")
        for n, x in (("pieces", self.PIECES), ("journal", self.JOURNAL), ("rapprochement", self.BANQUE)): (d / f"{n}.csv").write_text(f.get(n, x), encoding=f.get("code", "utf-8"))
        self.d = d; return go("python3", self.C, "controle", d, *(a or ("--periode", "2026-11", "--soldes", "1000", "1 102,50", "--pieces", o)))
    def test_mois_juste(self):
        for code in ("utf-8", "utf-8-sig", "cp1252"):
            c, s = self.jouer(code=code); self.assertEqual(c, 0, s); self.assertIn("0 défaut(s)", s)
            for x in ("OK ventes HT : 90,00", "OK TVA collectée : 18,00", "OK achats HT : 50,00", "OK TVA déductible : 10,00", "TVA du mois, d'après le journal : 8,00 (à payer, avant validation)", "OK banque", "PRLV INCONNU : -5,50, sans pièce", "A7 (Fournisseur, 60,00) : aucun règlement trouvé"): self.assertIn(x, s)
    def test_une_erreur_a_la_fois(self):
        cas = ((dict(journal=self.JOURNAL.replace(";706;x;;100,00", ";706;x;;110,00")), "déséquilibre"), (dict(journal=self.JOURNAL.replace(";AC1;A7;", ";AC1;A7-bis;")), "doublon, mais comptabilisée"),
            (dict(journal=self.JOURNAL + self.JOURNAL.split("\n", 1)[1].replace("VE1", "VE9").replace("BQ1", "BQ9").replace("VE2", "VE8").replace("AC1", "AC9")), "comptabilisée 2 fois"),
            (dict(pieces=self.PIECES.replace(";10,00;60,00;retenue", ";10,00;70,00;retenue")), "= 60,00, pas 70,00"), (dict(pieces=self.PIECES.replace("doublon;copie de A7", "retenue;")), "Doublon ?"),
            (dict(pieces=self.PIECES.replace("AV1;av1.txt", "AV1;autre.txt")), "av1.txt : original absent"), (dict(rapprochement=self.BANQUE.replace("108,00", "118,00")), "le relevé dit"),
            (dict(rapprochement=self.BANQUE.replace("F1 + AV1", "F99")), "pièce inconnue : F99"), (dict(journal=self.JOURNAL.replace("2026-11-03;VE;VE1;F1;411", "2026-11-03;VE;VE1;;411")), "aucune pièce citée"),
            (dict(journal="\n".join(l for l in self.JOURNAL.split("\n") if "AC1" not in l)), "aucune écriture d'achat"))
        for f, attendu in cas: c, s = self.jouer(**f); self.assertIn(attendu, s); self.assertEqual(c, 0 if attendu == "Doublon ?" and "comptabilisée" not in s and "aucune écriture" not in s else 1, s)
    def test_chaque_alerte(self):
        """Une saisie fautive par alerte : chacune doit être dite, et seuls les défauts font échouer."""
        P, J, B = self.PIECES, self.JOURNAL, self.BANQUE; p, j, b = (lambda a, n: dict(pieces=P.replace(a, n, 1))), (lambda a, n: dict(journal=J.replace(a, n, 1))), (lambda a, n: dict(rapprochement=B.replace(a, n, 1)))
        for f, attendu, code in (
            (p("A7;a7.txt", ";a7.txt"), "pièce sans numéro", 1), (p("AV1;av1.txt", "F1;av1.txt"), "le numéro F1 figure deux fois (déjà ligne 2)", 1), (p(";vente;100,00", ";cession;100,00"), "sens « cession », attendu vente ou achat", 1),
            (p("120,00;retenue", "120,00;payée"), "statut « payee » inconnu", 1), (p("F1;f1.txt;03/11/2026", "F1;f1.txt;novembre"), "F1 : date illisible « novembre »", 1), (p("doublon;copie de A7", "doublon;"), "A7-bis : écartée (doublon) sans remarque", 0),
            (p("F1;f1.txt", "F1;perdu.txt"), "perdu.txt : cité dans pieces.csv, introuvable dans originaux", 1), (p("F1;f1.txt", "F1;"), "1 pièce(s) sans fichier d'origine", 1),
            (j("411;x;120,00;", "411;x;;-120,00"), "montant négatif, passer l'écriture de l'autre côté", 1), (j("411;x;120,00;", "411;x;120,00;5,00"), "jamais les deux ni aucun", 1), (j(";411;", ";CLIENT;"), "compte « CLIENT » invalide", 1),
            (j(";607;", ";671;"), "le compte 671 n'existe plus", 0), (j("2026-11-03;VE", "hier;VE"), "date illisible « hier »", 1), (dict(journal=J.replace("2026-11-06", "2026-12-06")), "écriture du 2026-12-06, hors de 2026-11", 0),
            (j(";VE1;F1", ";;F1"), "numéro d'écriture absent", 1), (j("2026-11-03;VE;VE1", "2026-11-04;VE;VE1"), "écriture VE1 : plusieurs dates ou plusieurs journaux", 1), (dict(journal=J.replace("607;x;50,00", "607;x;55,00").replace("401;x;;60,00", "401;x;;65,00")), "A7 : écriture de 65,00 pour une pièce de 60,00", 0),
            (dict(journal=J.replace("607;x;50,00", "607;x;55,00").replace("401;x;;60,00", "401;x;;65,00")), "achats HT : 50,00 d'après les pièces, 55,00 d'après le journal", 0), (dict(journal=J.replace(";607;", ";471;")), "comptes d'attente (47) : solde de 50,00, à justifier", 0),
            (b("F1 + AV1;rapproché", ";rapproché"), "rapprochée sans pièce", 1), (dict(rapprochement=B.replace("108,00", "110,00")), "110,00 pour des pièces de 108,00", 1), (b("rapproché", "vu"), "statut « vu » inconnu", 1)):
            c, s = self.jouer(**f)
            with self.subTest(attendu): self.assertIn(attendu, s); self.assertEqual(c, code, s)
    def test_doublon_probable_et_numero_saute(self):
        """La même facture renvoyée sous un autre numéro trois jours après, puis un loyer mensuel qui, lui, est normal."""
        proche = self.PIECES + "B9;b9.txt;09/11/2026;fournisseur;achat;50,00;10,00;60,00;retenue;\n"; self.assertIn("3 jour(s) d'écart. Doublon ?", self.jouer(pieces=proche)[1])
        self.assertNotIn("Doublon ?", self.jouer(pieces=proche.replace("09/11/2026", "06/12/2026"))[1])
        self.assertIn("numéros d'écriture sautés : VE2, VE3", self.jouer(journal=self.JOURNAL.replace(";VE2;", ";VE4;"))[1]); self.assertNotIn("sautés", self.jouer()[1])
    def test_export_refuse_un_journal_faux(self):
        self.jouer(journal=self.JOURNAL.replace(";706;x;;100,00", ";706;x;;110,00")); c, s = go("python3", self.C, "export", self.d); self.assertEqual(c, 1, s); self.assertIn("VE1 (-10,00)", s); self.assertFalse((self.d / "export-comptable.txt").exists())
    def test_tva_au_reglement(self):
        """La TVA d'un service attend en 4458, puis passe en 44571 le jour du règlement : ni défaut, ni double compte, et la TVA du mois suit le journal."""
        attend = self.JOURNAL.replace("F1;44571;x;;20,00", "F1;44587;x;;20,00"); c, s = self.jouer(journal=attend); self.assertEqual(c, 0, s)
        for x in ("OK TVA collectée : 18,00, pièces et journal d'accord, dont 20,00 en attente du règlement (4458)", "d'après le journal : -12,00 (crédit, avant validation) ; 8,00 si l'on comptait toutes les factures"): self.assertIn(x, s)
        passe = attend + "2026-11-09;OD;OD1;F1;44587;x;20,00;\n2026-11-09;OD;OD1;F1;44571;x;;20,00\n"; c, s = self.jouer(journal=passe); self.assertEqual(c, 0, s)
        self.assertNotIn("comptabilisée 2 fois", s); self.assertIn("d'après le journal : 8,00 (à payer, avant validation)\n", s); self.assertNotIn("en attente", s)
        self.assertIn("comptabilisée 2 fois", self.jouer(journal=self.JOURNAL + "2026-11-09;OD;OD1;F1;411;x;120,00;\n2026-11-09;OD;OD1;F1;706;x;;120,00\n")[1])
    def test_solde_negatif(self):
        c, s = self.jouer("--periode", "2026-11", "--soldes", "-120,50", "-18,00"); self.assertEqual(c, 0, s); self.assertIn("OK banque : -120,50 + mouvements 102,50 = -18,00", s)
    def test_tva_d_un_service_etranger(self):
        """L'acheteur déclare la TVA (4452) et la déduit (44566) : elle ne crée aucun crédit."""
        p = self.PIECES + "P1;p.txt;2026-11-10;Publicité Dublin;achat;100,00;0,00;100,00;retenue;TVA due par l'acheteur\n"
        j = self.JOURNAL + "".join(f"2026-11-10;AC;AC2;P1;{c};x;{d};{k}\n" for c, d, k in (("623", "100,00", ""), ("44566", "20,00", ""), ("4452", "", "20,00"), ("401", "", "100,00")))
        c, s = self.jouer("--periode", "2026-11", pieces=p, journal=j); self.assertEqual(c, 0, s); self.assertIn("d'après le journal : 8,00 (à payer, avant validation)", s)
    def test_piece_inconnue_et_piece_a_verifier(self):
        """Une facture citée au journal mais absente du registre, et une pièce illisible, sont nommées ; des frais bancaires qui citent le relevé ne le sont pas."""
        faux = self.JOURNAL + "2026-11-10;AC;AC2;Z99;607;x;5,00;\n2026-11-10;AC;AC2;Z99;401;x;;5,00\n2026-11-12;BQ;BQ2;RELEVE-2026-11;627;x;5,50;\n2026-11-12;BQ;BQ2;RELEVE-2026-11;512;x;;5,50\n"
        s = self.jouer(journal=faux)[1]; self.assertIn("écriture AC2 : cite « Z99 », absente de pieces.csv", s); self.assertNotIn("cite « RELEVE", s)
        s = self.jouer(pieces=self.PIECES + "SANS-NUMERO-1;z.txt;;Garage;achat;0;0;0;à vérifier;ticket illisible\n")[1]; self.assertIn("SANS-NUMERO-1 (Garage) : pièce à vérifier, ticket illisible", s)
    def test_illisible(self):
        self.assertEqual(self.jouer(pieces=self.PIECES.replace("100,00", "cent"))[0], 2); self.assertEqual(self.jouer(journal="a;b\n1;2\n")[0], 2); self.assertEqual(self.jouer("--periode", "novembre")[0], 2)
    def test_export(self):
        self.jouer(); (self.d / "comptes.csv").write_text("compte;libelle\n706;Prestations de services\n"); c, s = go("python3", self.C, "export", self.d); self.assertEqual(c, 0, s); self.assertIn("comptes sans libellé", s)
        l = (self.d / "export-comptable.txt").read_text().split("\n"); self.assertEqual({len(x.split("\t")) for x in l if x}, {18}); self.assertEqual(l[2].split("\t")[:6], ["VE", "Ventes", "VE1", "20261103", "706", "Prestations de services"]); self.assertEqual(l[2].split("\t")[11:13], ["0,00", "100,00"])
    def test_mois_de_recette(self):
        """Le corrigé de la comptabilité fictive passe, avec ses anomalies en points à revoir."""
        a = json.loads((FX / "compta-attendu.json").read_text()); e = lambda c: f"{c / 100:.2f}"; p = ["piece;fichier;date;tiers;sens;ht;tva;ttc;statut;remarque"]; j = ["date;journal;ecriture;piece;compte;libelle;debit;credit"]
        def ecrire(n, piece, *l):
            for compte, x in l: j.append(f"2026-11-15;{'AC' if piece[0].isalpha() and compte[0] in '64' else 'VE'};{n};{piece};{compte};x;{e(max(x, 0))};{e(max(-x, 0))}")
        for n, x in a["ventes"].items(): p.append(f"{n};{n}.txt;2026-11-15;client {n};vente;{e(x['ht'])};{e(x['tva'])};{e(x['ttc'])};retenue;"); j += [f"2026-11-15;VE;{n};{n};{c};x;{e(max(v, 0))};{e(max(-v, 0))}" for c, v in (("411", x["ttc"]), ("706", -x["ht"]), ("44571", -x["tva"])) if v]
        for n, x in a["achats"].items():
            hors = x["mois"] != 11; k = n.split()[-1]
            for i, f in enumerate(x["fichiers"]): p.append(f"{k}{'-copie' * bool(i)};{f};2026-{x['mois']}-15;{n};achat;{e(x['ht'])};{e(x['tva'])};{e(x['ttc'])};{'doublon' if i else 'hors période' if hors else 'retenue'};motif")
            if not hors: j += [f"2026-11-15;AC;{k};{k};{c};x;{e(max(v, 0))};{e(max(-v, 0))}" for c, v in (("607", x["ht"]), ("44566", x["tva"]), ("401", -x["ttc"])) if v]
        b = "date;libelle;montant;piece;statut\n2026-11-18;CB OUTILPRO;-308,80;F7719;rapproché\n2026-11-27;REMISE;60,00;;sans pièce\n"
        c, s = self.jouer("--periode", "2026-11", "--pieces", FX / "compta/pieces", pieces="\n".join(p), journal="\n".join(j), rapprochement=b); self.assertEqual(c, 0, s)
        for x in ("OK ventes HT : 1 406,03", "OK TVA collectée : 281,21", "OK achats HT : 1 471,56", "OK TVA déductible : 294,30", "d'après le journal : -13,09 (crédit", "F7719 : réglée -308,80 pour -298,80, écart de -10,00", "FV-2026-113", "FV-2026-117"): self.assertIn(x, s)
class Relais(unittest.TestCase):
    R = F / "scripts/relais.py"
    def projet(self, ver=None, statut="conforme", rapport="| Critère | Résultat |\n|---|---|\n| C1 | réussi |\n"):
        d = Path(tempfile.mkdtemp()); (d / "a.txt").write_text("a"); e = go("python3", self.R, "empreinte", d)[1].strip()
        (d / ".fondateur").mkdir()
        (d / ".fondateur/02-realisation.md").write_text(f"---\nrole: developpeur\nexecution: agent\ncandidat: {e}\nstatut: pret\n---\n- C1 : la demande\n")
        (d / ".fondateur/03-verification.md").write_text(f"---\nrole: verificateur\nexecution: agent\ncandidat: {ver or e}\nstatut: {statut}\n---\n{rapport}"); return d
    def ctl(self, d): return go("python3", self.R, "controle", d)
    def test_coherent(self):
        c, s = go("python3", self.R, "controle", self.projet()); self.assertEqual(c, 0, s); self.assertIn("agent distinct", s)
    def test_sortie_coupee(self):
        """« relais.py etat … | head » ferme la sortie avant la fin : pas de fausse panne de lecture, et jamais le code de la réussite."""
        for direct in ("1", ""):  # écriture directe : relais.py voit la coupure. Avec tampon, le réglage courant, Python la découvre en fermant, le dit lui-même et rend 120
            x = subprocess.Popen([sys.executable, "-B", str(self.R), "etat", str(self.projet())], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={**os.environ, "PYTHONUNBUFFERED": direct}); x.stdout.close()
            e = x.stderr.read().decode(); x.stderr.close(); self.assertIn(x.wait(), (1,) if direct else (1, 120)); self.assertNotIn("lecture impossible", e); self.assertFalse(direct and e, e)
    def test_modifie_apres(self):
        d = self.projet(); (d / "a.txt").write_text("b"); self.assertEqual(go("python3", self.R, "controle", d)[0], 1)
    def test_autre_candidat_ou_verdict(self):
        self.assertEqual(go("python3", self.R, "controle", self.projet(ver="ffff"))[0], 1); self.assertEqual(go("python3", self.R, "controle", self.projet(statut="non-conforme"))[0], 1)
    def test_verification_absente(self):
        d = self.projet(); (d / ".fondateur/03-verification.md").unlink(); self.assertEqual(go("python3", self.R, "controle", d)[0], 1)
    def test_auto_verification_et_echec_cache(self):
        for a, b in (("role: verificateur", "role: developpeur"), ("statut: conforme\n---\n", "statut: conforme\n---\n| C1 | échec | vu |\n")):
            d = self.projet(); f = d / ".fondateur/03-verification.md"; f.write_text(f.read_text().replace(a, b)); self.assertEqual(go("python3", self.R, "controle", d)[0], 1)
    def test_relecteur_conclut_mais_ne_signe_pas_la_realisation(self):
        d = self.projet(); f = d / ".fondateur/03-verification.md"; f.write_text(f.read_text().replace("role: verificateur", "role: relecteur")); c, s = self.ctl(d); self.assertEqual(c, 0, s)
        for r in ("casseur", "redacteur", "pdg"): f.write_text(f.read_text().replace("role: relecteur", f"role: {r}")); self.assertIn(f"« {r} » inattendu", self.ctl(d)[1]); f.write_text(f.read_text().replace(f"role: {r}", "role: relecteur"))
        g = d / ".fondateur/02-realisation.md"; g.write_text(g.read_text().replace("role: developpeur", "role: relecteur")); c, s = self.ctl(d); self.assertEqual(c, 1, s); self.assertIn("« relecteur » inattendu", s)
    def test_sans_agents_la_signature_attendue_est_donnee(self):
        d = self.projet(); f = d / ".fondateur/03-verification.md"; f.write_text(f.read_text().replace("role: verificateur\nexecution: agent", "role: pdg\nexecution: direction"))
        c, s = self.ctl(d); self.assertEqual(c, 1, s); self.assertIn("signe « role: verificateur » et « execution: direction »", s)
        f.write_text(f.read_text().replace("role: pdg", "role: verificateur")); c, s = self.ctl(d); self.assertEqual(c, 0, s); self.assertIn("auto-contrôle", s)
    def test_nom_non_utf8_et_construction(self):
        d = self.projet(); (d / ".next").mkdir(); (d / ".next/x").write_text("x"); self.assertEqual(go("python3", self.R, "controle", d)[0], 0)
        open(os.fsencode(str(d)) + b"/\xff.txt", "w").close(); self.assertEqual(go("python3", self.R, "empreinte", d)[0], 0)
    def test_source_coverage_et_avant_apres(self):
        d = self.projet(); a = go("python3", self.R, "empreinte", d)[1]; (d / "src/coverage").mkdir(parents=True); (d / "src/coverage/c.py").write_text("x"); self.assertNotEqual(a, go("python3", self.R, "empreinte", d)[1])
        self.assertEqual(self.ctl(self.projet(rapport="| Critère | Avant | Après |\n|---|---|---|\n| C1 | échec | réussi |\n"))[0], 0); self.assertEqual(self.ctl(self.projet(rapport="| C1 | échec | ok côté serveur |\n| C2 | réussi | vu |\n"))[0], 1)
    def test_preuve_hors_du_projet(self):
        d = self.projet(); f = d / ".fondateur/02-realisation.md"; base = f.read_text()
        f.write_text(base + "Preuves : ../preuves/, `/tmp/essai/a.png`. Route `GET /api/notes`, page `/tmpl/x`, fichier `src/a.js`.\n"); c, s = go("python3", self.R, "controle", d)
        self.assertEqual(c, 0, s); self.assertIn("cite ../preuves", s); self.assertIn("cite /tmp/essai/a.png", s); self.assertEqual(s.count("À REVOIR"), 2, s)
        f.write_text(base + "Preuves : `.fondateur/preuves/a.png`.\n"); self.assertNotIn("À REVOIR", go("python3", self.R, "controle", d)[1])
        f.write_text(base + f"Voir {d}/a.txt, {F}/scripts/relais.py et [la page](../a.txt).\n"); self.assertNotIn("À REVOIR", self.ctl(d)[1])
        f.write_text(base + "Voir /srv/essai/a.png et C:\\Users\\x\\a.png.\n"); self.assertEqual(self.ctl(d)[1].count("À REVOIR"), 2)
        f.write_text(base + "Vu : /var/mail vide, /usr/bin/node, /opt/pw-browsers/chromium.\n"); self.assertNotIn("À REVOIR", self.ctl(d)[1])  # le système n'est pas une preuve
        for nom, signale in (("verif.test.js", 1), ("spec.ts", 1), ("a.spec.mjs", 1), ("verif.mjs", 1), ("__tests__/menu.js", 1), ("vue.tsx", 1), ("verif.test.js.txt", 0), ("verif.py", 1), ("verif.py.txt", 0), ("chart.js/a.css", 0), ("page.json", 0), ("page.html", 0)):  # Jest, Vitest, ESLint et ruff lisent les dossiers cachés
            x = d / ".fondateur/preuves" / nom; x.parent.mkdir(parents=True, exist_ok=True); x.write_text(""); f.write_text(base); s = self.ctl(d)[1]; self.assertEqual(s.count("les tests ou le linter du projet"), signale, nom + s); x.unlink()
        for p in ("/var/folders/ab/T/a.png", "file:///tmp/x/a.png"):
            f.write_text(base + f"Voir {p}.\n"); self.assertIn(p.removeprefix("file://"), self.ctl(d)[1])
        # Les données et les réglages d'un programme ne sont pas des preuves ; un dossier visible ou temporaire de la même personne peut en contenir.
        maison, mac = "/" + "home/a", "/" + "Users/a"  # composés, pour ne pas ressembler à un chemin privé oublié
        for p, signale in (("~/.local/share/app/base.db", 0), (maison + "/.config/app/x.json", 0), (mac + "/Library/Caches/x.db", 0), ("~/.config/app", 0), ("/root/.cache/x.log", 1), ("~/.claude/projects/x/tool-results/a.txt", 1), (maison + "/.fondateur/preuves/page-390.png", 1), (maison + "/.fondateur/preuves/controle-web.json", 1),
                           ("~/.local/state/app/app.log", 0), (mac + "/Library/Logs/App/app.log", 0), ("/srv/app/base.db", 0), (maison + "/Documents/base.sqlite3", 0), (r"C:\ProgramData\App\base.dat", 0), ("/tmp/essai/base.txt", 1), ("/tmp/essai/apres.db", 1), (r"C:\Users\a\AppData\Local\Temp\b.db", 1), (r"C:\Users\a\AppData\Roaming\x.db", 0),
                           ("~/captures/a.png", 1), (maison + "/essais/x.log", 1), (r"C:\Users\a\AppData\Local\Temp\a.png", 1), (r"D:\captures\a.png", 1),
                           ("/tmp/tmp.9dIlzIjfEb", 0), ("/var/folders/ab/c1/T/tmp.9dIlzIjfEb/", 0), ("/tmp/tmp.9dIlzIjfEb/page.png", 1), ("/tmp/tmp.9dIlzIjfEb/avant", 0), ("/tmp/tmp.9dIlzIjfEb/captures", 1), ("/tmp/tmp.9dIlzIjfEb/a/sortie.log", 1)):  # lieu d'un essai, puis preuves rangées dedans
            f.write_text(base + f"Voir `{p}`.\n"); self.assertEqual("À REVOIR" in self.ctl(d)[1], bool(signale), p)
    T = "| Critère | Résultat | Preuve |\n|---|---|---|\n"
    def essai(self, rapport, n=5, notes=None):
        """Projet dont le cadrage pose n critères, puis contrôle de la chaîne avec ce rapport."""
        d = self.projet(rapport=rapport)
        for nom, texte in (notes or {"00-cadrage.md": "## Critères\n" + "".join(f"- C{i} : critère {i}\n" for i in range(1, n + 1))}).items(): (d / ".fondateur" / nom).write_text(texte)
        return self.ctl(d)
    def lignes(self, *cellules): return self.T + "".join(f"| C{i} | {c} | x |\n" for i, c in enumerate(cellules, 1))
    def test_echecs_deguises(self):
        for r in ("`échec`", "**Échec**", "❌ échec", "✖", "🔴", "échec (bloquant)", "en échec", "echec", "KO", "raté", "Failed", "non conforme", "réussi → échec", "non rejoué, en échec sur ab12"):
            c, s = self.essai(self.lignes(r, "réussi"), 2); self.assertEqual(c, 1, r + s); self.assertIn("en échec : C1", s)
        self.assertEqual(self.essai("| Critère | Avant | Après |\n|---|---|---|\n| C1 | réussi | échec |\n| C2 | réussi | réussi |\n", 2)[0], 1)
    def test_vocabulaire(self):
        """« réussi » seul compte sans réserve. Commenté, il est cité. Partiel ou illisible, il interdit « conforme »."""
        for r in ("réussi", "**Réussi**", "réussi.", "✅", "✅ réussi", "Réussi ✅", "ok (3/3)", "réussi, 5,60:1", "conforme"): c, s = self.essai(self.lignes(r, "réussi"), 2); self.assertEqual(c, 0, r + s); self.assertIn("2 critère(s) réussi(s), 0 en échec\n", s, r); self.assertNotIn("À REVOIR", s)
        for r in ("réussi, sauf à 390 px", "réussi, mais le bouton est coupé", "réussi seulement à 1440 px", "réussi ?", "réussi à confirmer", "réussi selon le développeur", "réussi (non vérifié)", "réussi, hors mobile", "réussi avec un défaut", "réussi ; échec réseau simulé, message affiché", "réussi, remboursement partiel testé"):
            c, s = self.essai(self.lignes(r, "réussi"), 2); self.assertEqual(c, 0, r + s); self.assertIn("2 critère(s) réussi(s), 0 en échec, 1 commenté(s), à relire : C1", s, r); self.assertIn(f"C1 « {r} »", s)
        for r in ("partiel", "en partie", "réussi en partie", "réussi (partiel)", "partiellement"): c, s = self.essai(self.lignes(r, "réussi"), 2); self.assertEqual(c, 1, r + s); self.assertIn("qu'en partie : C1", s)
        for r in ("pas réussi", "presque réussi", "", "voir plus bas", "non, déborde", "0/5 réussis"): c, s = self.essai(self.lignes(r, "réussi"), 2); self.assertEqual(c, 1, r + s); self.assertIn(f"illisible : C1 « {r} »", s); self.assertIn("ATTENDU", s)
        c, s = self.essai(self.lignes("non vérifié", "réussi", "non rejoué, réussi sur ab12cd34ef567890"), 3); self.assertEqual(c, 0, s); self.assertIn("1 critère(s) réussi(s), 0 en échec, 1 non rejoué(s) sur cette version : C3, 1 non vérifié(s), à annoncer : C1", s)
        c, s = self.essai(self.T + "| C1 | réussi | Safari non testé |\n", 1); self.assertEqual(c, 0, s); self.assertIn("C1 « Safari non testé »", s)
        c, s = self.essai(self.T + "| C1 | réussi | " + "mot " * 60 + "Safari pas pu essayer |\n", 1); self.assertIn("Safari pas pu essayer »", s); self.assertLess(len(s), 420)
        # L'extrait commence et finit sur un mot entier.
        c, s = self.essai(self.T + "| C1 | réussi | Contrôle rejoué, mais le refus inattendu de `Host` n'a pas été rejoué à la main, `server.js` étant resté inchangé depuis |\n", 1); x = s.split("C1 « ")[1].split(" »")[0]
        self.assertTrue(x.startswith("rejoué, mais le refus") or x.startswith("mais le refus") or x.startswith("le refus"), x); self.assertRegex(x, r"(?:resté|étant|inchangé|depuis|`server\.js`)$")
    def test_controle_partiel(self):
        for r in ("", self.lignes("non vérifié")): self.assertIn("sans aucun critère", self.ctl(self.projet(rapport=r))[1])
        notes = {"00-cadrage.md": "# Cadrage\n- C1 : a\n- **C2** : b\n| C3 | c |\nCarte ESP32-C6.\n"}
        c, s = self.essai(self.T + "| C3 | réussi | |\n", notes=notes); self.assertEqual(c, 1); self.assertIn("sans résultat : C1, C2\n", s)
        for r in (self.T + "| C1 à C3 | réussi | |\n", self.T + "| C1, C2 et C3 | réussi | |\n", self.T + "| 1 | réussi | |\n| 2 | réussi | |\n| 3 | réussi | |\n", "| N° | Critère | Verdict |\n|---|---|---|\n| 1 | a | ok |\n| 2 | b | ok |\n| 3 | c | ok |\n"):
            c, s = self.essai(r, notes=notes); self.assertEqual(c, 0, r + s); self.assertIn("3 critère(s) réussi(s)", s)
    def test_couverture_des_criteres(self):
        d = self.projet(rapport=self.T + "| C3 | réussi | vu |\n"); f = d / ".fondateur/02-realisation.md"; f.write_text(f.read_text().replace("- C1 : la demande\n", "".join(f"- C{n} : critère {n}\n" for n in range(1, 6))))
        c, s = self.ctl(d); self.assertEqual(c, 1); self.assertIn("sans résultat : C1, C2, C4, C5\n", s)  # critères posés dans la note de réalisation
        f.write_text(f.read_text().split("- C1")[0] + "1. pas de défilement\n"); c, s = self.ctl(d); self.assertEqual(c, 0, s); self.assertIn("À REVOIR aucun critère C1, C2…", s)
        c, s = self.essai(self.lignes("réussi", "réussi", "réussi") + "\nC4 et C5 n'ont pas pu être contrôlés.\n"); self.assertEqual(c, 1); self.assertIn("sans résultat : C4, C5\n", s)
    def test_criteres_ajoutes_par_la_realisation(self):
        """Le brief pose C1 à C3, la note de réalisation en ajoute deux : ceux qui n'ont pas de résultat sont rappelés, sans bloquer."""
        for vus, rappel in ((3, "pose C4, C5, sans résultat"), (4, "pose C5, sans résultat"), (5, None)):
            d = self.projet(rapport=self.lignes(*["réussi"] * vus)); f = d / ".fondateur/02-realisation.md"
            (d / ".fondateur/01-brief.md").write_text("## Critères\n- C1 : a\n- C2 : b\n- C3 : c\n")
            f.write_text(f.read_text().split("- C1")[0] + "## Critères\n" + "".join(f"- C{i} : x\n" for i in range(1, 6))); c, s = self.ctl(d); self.assertEqual(c, 0, s)
            if rappel: self.assertIn(f"À REVOIR 02-realisation.md {rappel} dans la vérification", s)
            else: self.assertNotIn("À REVOIR", s)
    def test_reussites_citees(self):
        """Une réussite rapportée n'est pas un contrôle : seules les lignes du tableau comptent."""
        deux = self.lignes("réussi", "réussi")
        for r in ("Le développeur annonce C1 à C5 réussis. J'ai rejoué C1 et C2 seulement.\n\n" + deux, deux + "\nRéserves : la note de réalisation donne C3 à C5 réussis, je n'ai pas pu les rejouer.\n", deux + "\nC3 à C5 réussis.\n", deux + "\n```\n" + self.T + "| C3 à C5 | réussi | |\n```\n"):
            c, s = self.essai(r); self.assertEqual(c, 1, r); self.assertIn("sans résultat : C3, C4, C5\n", s); self.assertIn("ATTENDU", s)
        for r in ("Attendu : C1 à C5 réussis.\n", "C1 à C5 réussis.\n", "- C1 à C5 : réussis si le serveur répond\n", "| Critère | Résultat annoncé |\n|---|---|\n| C1 à C5 | réussi |\n", "| Critère | Résultat du développeur |\n|---|---|\n| C1 à C5 | réussi |\n"): self.assertEqual(self.essai(r)[0], 1, r)
        c, s = self.essai("| Critère | Résultat annoncé | Résultat |\n|---|---|---|\n" + "".join(f"| C{i} | réussi | pas pu lancer |\n" for i in range(1, 6))); self.assertEqual(c, 1, s)
    def test_criteres_ranges_ailleurs(self):
        """Un critère hors de la partie « Critères » n'est jamais perdu en silence ; une nomenclature n'interdit rien."""
        trois, vus = "## Critères\n\n- C1 : a\n- C2 : b\n- C3 : c\n\n", self.lignes("réussi", "réussi", "réussi")
        for ajout in ("## Demande complémentaire\n\n- C4 : export\n", "## Lot 2\n\n- **C4** : export\n", "## Écrans\n\n| Écran | Critère |\n|---|---|\n| Accueil | C4 : export |\n", "## Nomenclature\n\n| Repère | Valeur |\n|---|---|\n| C1 | 10 µF |\n| C4 | 100 nF |\n"):
            c, s = self.essai(vus, notes={"00-cadrage.md": trois + ajout}); self.assertEqual(c, 0, ajout + s); self.assertIn("À REVOIR C4 dans le cadrage ou le brief, sans résultat", s)
            c, s = self.essai(self.lignes(*["réussi"] * 4), notes={"00-cadrage.md": trois + ajout}); self.assertEqual(c, 0, s); self.assertNotIn("sans résultat", s)
        for poses in ("## Objectif\n\n- C1 : a\n- C2 : b\n- C3 : c\n- C4 : d\n\n## Décisions qui changent un critère\n\n- Aucune.\n", trois.replace("- C", "- [ ] C") + "- [x] C4 : d\n", trois + "### Formulaire\n\n- C4 : d\n"):
            c, s = self.essai(vus, notes={"00-cadrage.md": poses}); self.assertEqual(c, 1, poses + s); self.assertIn("sans résultat : C4\n", s)
        for groupe in ("C1 : a. C2 : b. C3 : c. C4 : d.", "C1 à C4, voir la demande."):
            c, s = self.essai(vus, notes={"00-cadrage.md": "## Critères\n\n" + groupe + "\n"}); self.assertEqual(c, 0, s); self.assertIn("À REVOIR C4 dans le cadrage", s); self.assertIn("C2, C3 : résultat d'un critère que ni le cadrage ni le brief ne pose", s)
        for cadrage, brief in ((trois, "## Critères\n\n- C4 : export\n"), (trois.replace("## Critères\n\n", ""), "## Critères\n\n- C4 : export\n")):
            notes = {"00-cadrage.md": "# Cadrage\n\n" + cadrage, "01-brief.md": "# Brief\n\n" + brief}
            c, s = self.essai(vus, notes=notes); self.assertEqual(c, 1, s); self.assertIn("sans résultat : C4\n", s)
            c, s = self.essai(self.lignes(*["réussi"] * 4), notes=notes); self.assertEqual(c, 0, s); self.assertNotIn("À REVOIR", s)
            c, s = self.essai(self.T + "| C4 | réussi | x |\n", notes=notes); self.assertIn("sans résultat : C1, C2, C3\n", s)
        c, s = self.essai(vus, notes={"00-cadrage.md": "# Cadrage\n\n" + trois.replace("## Critères\n\n", ""), "01-brief.md": "# Brief\n\n- C4 : 100 nF\n"})  # aucun titre « Critères »
        self.assertEqual(c, 0, s); self.assertIn("À REVOIR C4 ", s)
        for brief in ("- C4 : 100 nF\n- C5 : 10 µF\n", "- C4 : #F2C14E\n"):  # composants ou couleurs dans un brief sans partie « Critères »
            c, s = self.essai(vus, notes={"00-cadrage.md": trois, "01-brief.md": "# Brief\n\n## Montage\n\n" + brief}); self.assertEqual(c, 0, s); self.assertIn("À REVOIR C4", s)
    def test_noms_des_criteres(self):
        c, s = self.essai(self.T + "| C1 — 4 largeurs | réussi | x |\n", 4); self.assertEqual(c, 1); self.assertIn("sans résultat : C2, C3, C4\n", s)
        for l3 in ("C3 — 2 langues", "C3 — 7:1 au moins", "Langues (C3)", "**C3** : langues", "`C3`"): c, s = self.essai(self.T + f"| C1 à 2 | réussi | x |\n| {l3} | réussi | x |\n", 3); self.assertEqual(c, 0, l3 + s); self.assertIn("3 critère(s) réussi(s)", s)
        c, s = self.essai("| Critère | Verdict | Résultat observé |\n|---|---|---|\n" + "".join(f"| C{i} | réussi | {i} px |\n" for i in range(1, 6))); self.assertEqual(c, 0, s); self.assertIn("5 critère(s) réussi(s), 0 en échec\n", s)
    def test_reperes_qui_ne_sont_pas_des_criteres(self):
        T = "| Critère | Résultat |\n|---|---|\n| C1 | réussi |\n| C2 | réussi |\n"; C = "## Critères\n\n- C1 : la carte démarre\n- C2 : la mesure s'affiche\n"
        for autre in ("## Composants\n\n| Repère | Valeur |\n|---|---|\n| C1 | 100 nF |\n| C3 | 22 pF |\n", C + "\n## Cellules modifiées\n\n- C12 : =SOMME(C2:C11)\n"):
            d = self.projet(rapport=T); (d / ".fondateur/00-cadrage.md").write_text("# Cadrage\n\n" + C); (d / ".fondateur/01-brief.md").write_text("# Brief\n\n" + autre); c, s = self.ctl(d); self.assertEqual(c, 0, s)
        d = self.projet(rapport=T); (d / ".fondateur/00-cadrage.md").write_text("## 3. Critères\n### Page\n- C1 : a\n### Clavier\n- C2 : b\n- C3 : c\n"); c, s = self.ctl(d); self.assertEqual(c, 1); self.assertIn("sans résultat : C3\n", s)
    def test_autres_tableaux(self):
        r = "| Critère | Résultat |\n|---|---|\n| C1 | réussi |\n\n| Défaut | Gravité | Attendu | Observé |\n|---|---|---|---|\n| Message réseau | mineur | une alerte | échec silencieux |\n\n| Critère | Gravité | Observé |\n|---|---|---|\n| C1 | mineur | non centré |\n\n| Essai ajouté | Résultat |\n|---|---|\n| largeur 280 px | réussi |\n"
        c, s = self.ctl(self.projet(rapport=r)); self.assertEqual(c, 0, s); self.assertIn("; 1 critère(s) réussi(s), 0 en échec\n", s)
    def test_rapport_demesure(self):
        """Une ligne énorme ne doit pas bloquer le contrôle : le temps reste proportionnel à la taille."""
        k = 60000; tableau = "| Critère | Résultat |\n|---|---|\n| C1 | réussi |\n\n"
        for x in ("C1 " * k, "C1 réussi " * k, "- " + " " * k + "x", "*" * k, "/tmp/" * k, "## Questions\n\n- Q1 (designer) : teinte ?" + "\n" * k + "Réponse : #111"):
            t = time.time(); c, s = self.ctl(self.projet(rapport=tableau + x)); self.assertEqual(c, 0, s[-300:]); self.assertLess(time.time() - t, 15, x[:20])
    def test_dossier_lie(self):
        d = self.projet(); x = Path(tempfile.mkdtemp()); (d / "medias").symlink_to(x); s = self.ctl(d)[1]; self.assertIn("ne couvre pas le contenu de ce dossier", s)
    def test_non_rejoue(self):
        r = "| Critère | Résultat |\n|---|---|\n| C1 | réussi |\n| C2 | non rejoué, %s sur 0123456789abcdef |\n"
        c, s = self.ctl(self.projet(rapport=r % "réussi")); self.assertEqual(c, 0, s); self.assertIn("1 critère(s) réussi(s), 0 en échec, 1 non rejoué(s) sur cette version : C2", s)
        c, s = self.ctl(self.projet(rapport=r % "échec")); self.assertEqual(c, 1, s); self.assertIn("en échec : C2", s)
    def test_questions_entre_roles(self):
        d = self.projet(); f = d / ".fondateur/02-realisation.md"; base = f.read_text()
        for q, ouvertes in (("- Q1 (designer) : teinte ? En attendant : #8A5A00. Réponse :\n", "Q1"), ("- Q1 (designer) : teinte ? Réponse : #7A4B00.\n- **Q2** (materiel) : broche ?\n  Réponse : en attente\n", "Q2"), ("### Q1 (designer)\nTeinte ?\n\nRéponse : `#111`\n", ""), ("Aucune.\n", ""), ("Aucune.\n\n## Décisions sur les questions de la réalisation\n- **Q1.** Fond foncé.\n\n## Questions tranchées\n- Q2 : filet retiré.\n", ""), ("Aucune.\n\n## 5. Questions ouvertes\n- Q4 (analyste) : quelle période ?\n", "Q4"),
                            ("- Q1 (developpeur) : la réponse du serveur en erreur : 400 ou 422 ? En attendant : 422. Réponse :\n", "Q1"), ("- Q1 (designer) : teinte ? Réponse :\n  #7A4B00, brief corrigé.\n", ""), ("Aucune.\n\n## Questions à trancher\n- Q5 (designer) : teinte ? Réponse :\n", "Q5"),
                            ("- **Q6 (designer)**\n  Teinte ?\n\n**Réponse :** #111\n\n---\n\n**Traces**\n- Les preuves sont rangées.\n", ""), ("- Q7 (designer) : teinte ? Réponse :\n\n**Traces du contrôle**\n- Rien n'a été installé.\n", "Q7"),
                            ("- (designer) : quelle ombre ? Réponse :\n", "« (designer) : quelle ombre ? Réponse : »"), ("| N° | Question | Réponse |\n|---|---|---|\n| Q1 | teinte ? | 18 px |\n| Q2 | taille ? | |\n", "Q2")):
            f.write_text(base + "\n## Questions\n" + q + "\n## Ventes\n- Q3 2026 : 12\n"); c, s = self.ctl(d); self.assertEqual(c, 0, s)
            if ouvertes: self.assertIn(f"À REVOIR 02-realisation.md : question sans réponse : {ouvertes},", s)
            else: self.assertNotIn("À REVOIR", s)
    def test_verdict_assume(self):
        c, s = self.ctl(self.projet(statut="non-conforme", rapport="| C1 | échec | mineur |\n")); self.assertEqual(c, 1); self.assertIn("chaîne cohérente, verdict NON CONFORME", s); self.assertNotIn("DÉFAUT", s)
    def test_lien_sortant(self):
        d = self.projet(); x = Path(tempfile.mkdtemp()) / "p.js"; x.write_text("1"); (d / "p.js").symlink_to(x); a = go("python3", self.R, "empreinte", d)[1]; x.write_text("2")
        self.assertNotEqual(a, go("python3", self.R, "empreinte", d)[1]); self.assertIn("lien vers l'extérieur du projet : p.js", self.ctl(d)[1])
    def test_en_tete_incomplet_ou_inattendu(self):
        for avant, apres, attendu in (("execution: agent\n", "", "champ « execution » manquant"), ("statut: conforme", "statut: bon", "statut « bon » inattendu"), ("execution: agent", "execution: moi", "execution « moi » inattendue")):
            d = self.projet(); f = d / ".fondateur/03-verification.md"; f.write_text(f.read_text().replace(avant, apres, 1)); c, s = self.ctl(d)
            with self.subTest(attendu): self.assertEqual(c, 1, s); self.assertIn(f"DÉFAUT 03-verification.md : {attendu}", s)
    def test_question_en_attente_dans_l_etat(self):
        d = self.projet(); f = d / ".fondateur/02-realisation.md"; f.write_text(f.read_text() + "\n## Questions\n- Q1 (designer) : teinte ? Réponse :\n"); self.assertIn("02-realisation.md : question sans réponse : Q1", go("python3", self.R, "etat", d)[1])
    def test_entetes_abimes(self):
        d = self.projet(); f = d / ".fondateur/03-verification.md"; t = f.read_text(); f.write_bytes((t + "vérifié\n").encode("cp1252")); self.assertNotIn("Traceback", self.ctl(d)[1])
        f.write_text(t.replace("statut: conforme\n---\n", "statut: non-conforme\nstatut: conforme\n---\n")); self.assertIn("NON CONFORME", self.ctl(d)[1])
        f.write_text(t.replace("statut: conforme\n---\n", "statut: non-conforme\n") + "\nstatut: conforme\n---\n"); self.assertIn("en-tête absent ou non fermé", self.ctl(d)[1])
class Suivi(unittest.TestCase):
    """Cycle d'un défaut dans relais.py : constat, correction, nouveau contrôle, décision."""
    R = F / "scripts/relais.py"
    C = "de: verificateur\na: fondateur:developpeur\ngravité: grave\ncritère: C1\nconstat: total.py:41, avoir ajouté\n  sur deux lignes\npreuve: rend 4 550,00\ncorrection proposée: appliquer le signe\n"
    def setUp(self): self.d = Path(tempfile.mkdtemp()); (self.d / "a.txt").write_text("a")
    def r(self, *a, e=""): return go("python3", self.R, a[0], self.d, *a[1:], input=e)
    def texte(self): return (self.d / ".fondateur/corrections.md").read_text()
    def test_cycle_complet(self):
        c, s = self.r("constat", e=self.C); self.assertEqual(c, 0, s); self.assertIn("D1 : à corriger par developpeur", s); self.assertIn("sur deux lignes", self.texte())
        (self.d / "a.txt").write_text("b"); self.assertEqual(self.r("reponse", "D1", e="par: developpeur\ncorrection: signe appliqué")[0], 0)
        c, s = self.r("rejeu", "D1", e="par: verificateur\nrésultat: réussi\npreuve: rend 4 310,00"); self.assertEqual(c, 0, s); self.assertIn("corrigé et recontrôlé par verificateur", s)
        e = self.r("empreinte")[1].strip(); self.assertIn(f"Essai 1 (developpeur, {e})", self.texte()); self.assertIn(f"Nouveau contrôle 1 (verificateur, {e}) : réussi", self.texte())
    def test_refus(self):
        self.assertEqual(self.r("constat", e="de: a\na: b\nconstat: c\npreuve: p")[0], 2); self.assertEqual(self.r("reponse", "D9", e="par: x\ncorrection: y")[0], 2)
        self.r("constat", e=self.C); self.assertEqual(self.r("rejeu", "D1", e="par: verificateur\nresultat: réussi\npreuve: p")[0], 2)  # rien n'a encore été corrigé
        self.r("reponse", "D1", e="par: developpeur\ncorrection: x"); c, s = self.r("rejeu", "D1", e="par: developpeur\nresultat: réussi\npreuve: p"); self.assertEqual(c, 2); self.assertIn("autre rôle", s)
        self.assertEqual(self.r("reponse", "D1", e="par: developpeur\ncorrection: encore")[0], 2); self.assertEqual(self.r("rejeu", "D1", e="par: verificateur\nresultat: peut-être\npreuve: p")[0], 2)
        self.assertEqual(self.r("decision", "D1", e="par: verificateur\ndecision: laisser\nraison: r")[0], 2)
    def test_trois_essais_puis_decision(self):
        self.r("constat", e=self.C)
        for i in range(3): self.r("reponse", "d1", e="par: developpeur\ncorrection: x"); c, s = self.r("rejeu", "D1", e="par: verificateur\nresultat: échec\npreuve: p")
        self.assertIn("au PDG de trancher", s); self.assertEqual(self.r("reponse", "D1", e="par: developpeur\ncorrection: x")[0], 2)
        self.assertEqual(self.r("decision", "D1", e="par: PDG\ndecision: reprendre\nraison: trois échecs")[0], 0); self.assertEqual(self.r("reponse", "D1", e="par: developpeur\ncorrection: x")[0], 2)
    def test_gravite_inconnue_refusee(self):
        """« gênant » ou « moyenne » ne passe pas en silence pour un défaut grave ; les mots proches sont compris."""
        d = Path(tempfile.mkdtemp()); (d / "a.txt").write_text("a")
        champs = "de: casseur\na: developpeur\ngravite: {}\nconstat: x\npreuve: y\ncorrection: z\n"
        r = subprocess.run(["python3", F / "scripts/relais.py", "constat", d], input=champs.format("gênant"), capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0); self.assertIn("grave", r.stdout + r.stderr); self.assertFalse((d / ".fondateur/corrections.md").exists())
        for mot, attendu in (("Bloquant", "grave"), ("détail", "mineur"), ("mineur", "mineur"), ("critique", "grave")):
            subprocess.run(["python3", F / "scripts/relais.py", "constat", d], input=champs.format(mot), capture_output=True, text=True, check=True)
        t = (d / ".fondateur/corrections.md").read_text()
        for n, attendu in (("D1", "grave"), ("D2", "mineur"), ("D3", "mineur"), ("D4", "grave")): self.assertIn(f"## {n}, {attendu}", t)
    def test_lots_bloques_et_en_attente(self):
        """Un lot bloqué reste à faire ; un lot dont le précédent n'est pas fini attend, il n'est pas réclamé."""
        d = Path(tempfile.mkdtemp()); (d / ".fondateur/lots").mkdir(parents=True); (d / "a.txt").write_text("a")
        (d / ".fondateur/00-cadrage.md").write_text("## Lots\n| Lot | Exécutant | Contrôleur | Après |\n|---|---|---|---|\n| 1 | comptable | casseur | - |\n| 2 | designer | relecteur | 1 |\n| 3 | redacteur | relecteur | - |\n")
        s = go("python3", F / "scripts/relais.py", "etat", d)[1]
        self.assertIn("lot 1 : obtenir la note de comptable", s); self.assertIn("lot 2 : attend le lot 1", s); self.assertIn("lot 3 : obtenir la note de redacteur", s)
        (d / ".fondateur/lots/1-comptable.md").write_text("---\nrole: comptable\nstatut: bloque\n---\n")
        s = go("python3", F / "scripts/relais.py", "etat", d)[1]
        self.assertIn("lot 1 : bloqué", s); self.assertIn("lot 2 : attend le lot 1", s)
        (d / ".fondateur/lots/1-comptable.md").write_text("---\nrole: comptable\nstatut: pret\n---\n")
        s = go("python3", F / "scripts/relais.py", "etat", d)[1]
        self.assertNotIn("lot 1 : bloqué", s); self.assertIn("lot 2 : obtenir la note de designer", s)
    def test_lot_du_verificateur(self):
        """Le rapport final tient lieu de note pour le lot confié au vérificateur ; sans rapport, le lot reste réclamé."""
        base = Relais(); d = base.projet(); (d / ".fondateur/lots").mkdir(); rapport = d / ".fondateur/03-verification.md"
        (d / ".fondateur/00-cadrage.md").write_text("## Critères\nC1 : la demande\n## Lots\n| Lot | Exécutant | Livre | Après |\n|---|---|---|---|\n| 1 | developpeur | code | - |\n| 2 | verificateur | rapport | tous |\n")
        (d / ".fondateur/lots/1-developpeur.md").write_text("---\nrole: developpeur\nexecution: agent\nstatut: pret\n---\n" + "".join(f"## {x}\nok\n" for x in ("Périmètre", "Données", "Résultats", "Preuves", "Dépendances", "Corrections")))
        self.assertTrue(rapport.is_file()); self.assertNotIn("lot 2", base.ctl(d)[1]); s = go("python3", F / "scripts/relais.py", "etat", d)[1]; self.assertIn("lot 2 : verificateur, rapport 03-verification.md", s); self.assertNotIn("obtenir la note", s)
        rapport.unlink(); self.assertIn("lot 2 : obtenir la note de verificateur", go("python3", F / "scripts/relais.py", "etat", d)[1])
    def test_role_precise_entre_parentheses(self):
        """« developpeur (serveur + mobile) » dans le cadrage : l'état nomme le rôle, sans morceau de parenthèse."""
        base = Relais(); d = base.projet(); (d / ".fondateur/lots").mkdir()
        (d / ".fondateur/00-cadrage.md").write_text("## Lots\n| Lot | Exécutant | Contrôleur | Après |\n|---|---|---|---|\n| 1 | developpeur (serveur) | testeur | - |\n| 2 | developpeur (interfaces + mobile) | testeur | 1 |\n")
        s = go("python3", F / "scripts/relais.py", "etat", d)[1]; self.assertIn("lot 1 : developpeur, sans note", s); self.assertIn("lot 2 : developpeur, sans note", s)
    def test_controle_bloque(self):
        """Un contrôle qui n'a pas pu tourner ne ferme rien et n'use pas un essai."""
        self.r("constat", e=self.C); self.r("reponse", "D1", e="par: developpeur\ncorrection: x"); c, s = self.r("rejeu", "D1", e="par: verificateur\nresultat: bloqué\npreuve: pas de SDK Android ici"); self.assertEqual(c, 0, s); self.assertIn("contrôle bloqué : pas de SDK Android ici", s)
        self.assertIn("contrôle bloqué", self.r("etat")[1]); self.assertEqual(self.r("reponse", "D1", e="par: developpeur\ncorrection: encore")[0], 2)
        c, s = self.r("rejeu", "D1", e="par: verificateur\nresultat: échec\npreuve: p"); self.assertIn("essai 2 sur 3", s); self.r("reponse", "D1", e="par: developpeur\ncorrection: y"); self.assertIn("à recontrôler par verificateur", self.r("etat")[1])
        self.r("rejeu", "D1", e="par: verificateur\nresultat: bloqué\npreuve: p"); self.assertEqual(self.r("decision", "D1", e="par: PDG\ndecision: livrer, non vérifié\nraison: appareil absent")[0], 0); self.assertIn("tranché par le PDG", self.r("etat")[1])
    def test_defauts_laisses_se_ferment_ensemble(self):
        """« controle » donne la commande qui ferme les défauts laissés. Lancée telle quelle, elle marche, même avec un espace dans le chemin."""
        base = Relais(); d = self.d = Path(tempfile.mkdtemp()) / "mon projet"; shutil.copytree(base.projet(), d)
        for _ in range(2): self.r("constat", e=self.C.replace("grave", "mineur"))
        c, s = base.ctl(d); self.assertEqual(c, 0, s); self.assertIn("À FERMER D1, D2", s); self.assertTrue(s.rstrip().endswith("chaîne cohérente, mais D1, D2 à fermer"), s)
        c, t = self.r("decision", "D1", "D9", e="par: PDG\ndecision: laisser\nraison: r"); self.assertEqual(c, 2); self.assertIn("rien n'est enregistré : D9 inconnu", t); self.assertNotIn("Décision", self.texte())
        c, t = go("bash", "-c", next(l for l in s.splitlines() if l.startswith("  printf"))); self.assertEqual(c, 0, t); self.assertIn("D2 : tranché par le PDG", t)
        c, s = base.ctl(d); self.assertEqual(c, 0, s); self.assertNotIn("À FERMER", s); self.assertTrue(s.rstrip().endswith("chaîne cohérente"), s); self.assertEqual(self.texte().count("- Décision (PDG)"), 2)
    def test_defauts_sans_registre(self):
        """En équipe, des défauts nommés par un contrôleur mais jamais inscrits sont signalés. Un seul vérificateur, un « D2 » de câblage ou un registre tenu ne le sont pas."""
        n = "---\nrole: {}\nexecution: agent\nstatut: pret\n---\n## Résultats\n{}\n"; l = self.d / ".fondateur/lots"; l.mkdir(parents=True); v = self.d / ".fondateur/03-verification.md"; vu = lambda: self.r("controle")[1].count("absents de .fondateur/corrections.md")
        (l / "1-materiel.md").write_text(n.format("materiel", "Données (DQ) : D2")); self.assertEqual(vu(), 0)
        (l / "2-casseur.md").write_text(n.format("casseur", "D1, grave : total faux. D2, mineur.")); self.assertEqual(vu(), 1); self.assertIn("2-casseur.md nomme D1, D2, absents", self.r("controle")[1])
        v.write_text(n.format("verificateur", "D3 : bouton sans effet")); self.assertEqual(vu(), 2)
        self.r("constat", e=self.C); self.assertEqual(vu(), 0)
        (self.d / ".fondateur/corrections.md").unlink(); [p.unlink() for p in l.glob("*.md")]; self.assertEqual(vu(), 0)
    def test_plusieurs_defauts_en_une_commande(self):
        """Un audit rend dix constats d'un coup : une commande les enregistre, et une erreur n'en laisse aucun à moitié écrit."""
        bloc = "gravite: {}\nconstat: {}\npreuve: p\ncorrection: c\n"
        c, s = self.r("constat", e="de: casseur\na: developpeur\n" + bloc.format("grave", "un") + "---\n" + bloc.format("mineur", "deux") + "\n---\nde: securite\n" + bloc.format("grave", "trois") + "---\n"); self.assertEqual(c, 0, s)
        self.assertEqual(s.count("à corriger par developpeur"), 3); t = self.texte(); self.assertIn("## D2, mineur : casseur → developpeur", t); self.assertIn("## D3, grave : securite → developpeur", t)
        c, s = self.r("constat", e="de: a\na: b\n" + bloc.format("grave", "quatre") + "---\ngravite: grave\nconstat: sans preuve\n"); self.assertEqual(c, 2); self.assertIn("bloc 2, champ manquant : preuve, correction", s); self.assertEqual(self.texte(), t)
        c, s = self.r("reponse", "D1", "D3", e="par: developpeur\ncorrection: x\n---\ncorrection: y\n"); self.assertEqual(c, 0, s); self.assertRegex(self.texte(), r"constat : un\n[\s\S]*?: x\n[\s\S]*?trois\n[\s\S]*?: y\n".replace("constat", "Constat"))
        self.assertIn("2 blocs pour 1 numéros", self.r("rejeu", "D1", e="par: casseur\nresultat: réussi\npreuve: p\n---\npreuve: q\nresultat: réussi")[1]); t = self.texte()
        c, s = self.r("rejeu", "D1", "D2", "D3", e="par: casseur\nresultat: réussi\npreuve: rejoué"); self.assertEqual(c, 2); self.assertIn("rien n'est enregistré : D2 : aucune correction à recontrôler", s); self.assertEqual(self.texte(), t)
        c, s = self.r("rejeu", "D1", "D3", e="par: casseur\nresultat: réussi\npreuve: rejoué"); self.assertEqual(c, 0, s); self.assertEqual(s.count("corrigé et recontrôlé par casseur"), 2); self.assertIn("D2 (mineur, casseur → developpeur) : à corriger", self.r("etat")[1])
    def test_ecritures_simultanees(self):
        with ThreadPoolExecutor(12) as x: self.assertEqual({c for c, _ in x.map(lambda i: self.r("constat", e=self.C), range(24))}, {0})
        self.assertEqual(sorted(int(n) for n in __import__("re").findall(r"^## D(\d+)", self.texte(), 8)), list(range(1, 25))); self.assertEqual([p.name for p in (self.d / ".fondateur").iterdir()], ["corrections.md"])
    def etat_de(self, d):
        garde, self.d = self.d, d; s = self.r("etat")[1]; self.d = garde; return s
    def test_controle_et_etat(self):
        base = Relais(); d = base.projet(); (d / ".fondateur/lots").mkdir()
        (d / ".fondateur/00-cadrage.md").write_text("## Critères\nC1 : la demande\n## Lots\n| Lot | Spécialiste | Exécutant | Contrôleur |\n|---|---|---|---|\n| 1 | comptable | `comptable` | casseur |\n| 2 | designer | designer | designer |\n")
        note = "---\nrole: comptable\nexecution: agent\nstatut: pret\n---\n" + "".join(f"## {x}\nok\n" for x in ("Périmètre", "Données", "Résultats", "Preuves", "Dépendances")); (d / ".fondateur/lots/1-comptable.md").write_text(note)
        c, s = base.ctl(d); self.assertEqual(c, 0, s); self.assertIn("rubrique absente : Corrections", s); self.assertIn("lot 2 (designer) : aucune note", s); self.assertIn("designer exécute et contrôle", s)
        g = d / ".fondateur/00-cadrage.md"; avant = g.read_text(); g.write_text(avant.replace("| `comptable` |", "| idem |")); self.assertNotIn("idem", base.ctl(d)[1] + self.etat_de(d)); g.write_text(avant.replace("| comptable | `comptable` | casseur |", "| comptable | idem | comptable |")); self.assertIn("comptable exécute et contrôle", base.ctl(d)[1]); g.write_text(avant)
        rapport = d / ".fondateur/lots/2-verificateur.md"; rapport.write_text((d / ".fondateur/03-verification.md").read_text()); self.assertNotIn("2-verificateur.md : rubrique", base.ctl(d)[1])  # le rapport final, enregistré tel quel comme note
        rapport.write_text("---\nrole: verificateur\nexecution: agent\nstatut: conforme\n---\ntout va bien\n"); self.assertIn("2-verificateur.md : rubrique absente", base.ctl(d)[1]); rapport.unlink()
        self.d = d; self.r("constat", e=self.C); c, s = base.ctl(d); self.assertEqual(c, 1, s); self.assertIn("D1 (grave)", s); s = self.r("etat")[1]; self.assertIn("lot 1 : comptable, pret", s); self.assertIn("D1 : à corriger par developpeur", s)
        self.r("reponse", "D1", e="par: developpeur\ncorrection: x"); self.r("rejeu", "D1", e="par: verificateur\nresultat: réussi\npreuve: p"); self.assertEqual(base.ctl(d)[0], 0)
        f = d / ".fondateur/corrections.md"; f.write_text(f.read_text().replace("contrôle 1 (verificateur", "contrôle 1 (developpeur")); self.assertIn("a contrôlé sa propre correction", base.ctl(d)[1])
    def test_note_incomplete_reclamee_des_la_fin_du_lot(self):
        """« etat » réclame les rubriques absentes, contrôleur compris, avant que le lot suivant ne s'appuie dessus. La dernière ligne de « controle » ne dit pas que tout est réglé."""
        base = Relais(); self.d = d = base.projet(); (d / ".fondateur/lots").mkdir(); note = d / ".fondateur/lots/2-casseur.md"
        (d / ".fondateur/00-cadrage.md").write_text("## Critères\nC1 : la demande\n## Lots\n| Lot | Exécutant | Contrôleur | Après |\n|---|---|---|---|\n| 1 | developpeur | casseur | - |\n| 2 | casseur | - | 1 |\n")
        tout = "".join(f"## {x}\naucune\n" for x in ("Périmètre", "Données", "Résultats", "Preuves", "Dépendances", "Corrections"))
        (d / ".fondateur/lots/1-developpeur.md").write_text("---\nrole: developpeur\nexecution: agent\nstatut: pret\n---\n" + tout)
        note.write_text("---\nrole: casseur\nexecution: agent\nstatut: pret\n---\n# Essais\n## Preuves\n12 entrées\n")
        s = self.r("etat")[1]; self.assertIn("2-casseur.md : rubrique absente : Périmètre, Données, Résultats, Dépendances, Corrections ; à faire compléter par casseur", s)
        c, s = base.ctl(d); self.assertEqual(c, 0, s); self.assertIn("À REVOIR lots/2-casseur.md : rubrique absente", s); self.assertTrue(s.rstrip().endswith("chaîne cohérente, mais 1 point(s) à régler"), s)
        self.r("constat", e=self.C.replace("grave", "mineur")); self.assertTrue(base.ctl(d)[1].rstrip().endswith("chaîne cohérente, mais D1 à fermer et 1 point(s) à régler"), base.ctl(d)[1]); (d / ".fondateur/corrections.md").unlink()
        note.write_text("# Lot 2, rôle casseur\n" + tout); s = self.r("etat")[1]; self.assertIn("2-casseur.md : rubrique absente : en-tête (role, execution, statut) ; à faire compléter par casseur", s); self.assertIn("mais 1 point(s) à régler", base.ctl(d)[1])  # les six rubriques, sans en-tête
        note.write_text("---\nrole: casseur\nexecution: agent\nstatut: pret\n---\n" + tout); self.assertNotIn("rubrique", self.r("etat")[1]); self.assertTrue(base.ctl(d)[1].rstrip().endswith("chaîne cohérente"), base.ctl(d)[1])
    def test_realisation_perimee_et_case_vide(self):
        """La note de réalisation écrite avant le contrôle est à relire après. Une case « Exécutant » vide renvoie au spécialiste."""
        base = Relais(); self.d = d = base.projet(); f = d / ".fondateur/02-realisation.md"; avant = f.read_text()
        for phrase in ("Contrôle indépendant non encore fait.", "Vérification indépendante à venir.", "Le total n'a pas été recontrôlé.", "Relecture indépendante pas encore faite."):
            f.write_text(avant + phrase + "\n"); s = base.ctl(d)[1]; self.assertIn("02-realisation.md dit encore", s, phrase); self.assertIn("mais 1 point(s)", s)
        for phrase in ("Contrôle indépendant fait par un agent.", "Le serveur ne fait pas de contrôle des doublons.", "Vérification indépendante : 6 critères sur 6."):
            f.write_text(avant + phrase + "\n"); self.assertNotIn("dit encore", base.ctl(d)[1], phrase)
        (d / ".fondateur/lots").mkdir(); (d / ".fondateur/00-cadrage.md").write_text("## Lots\n| Lot | Spécialiste | Exécutant | Contrôleur | Après |\n|---|---|---|---|---|\n| 6 | securite, gardien | - | - | - |\n")
        self.assertIn("lot 6 : obtenir la note de securite, gardien", self.r("etat")[1])
    def test_defaut_mineur_ouvert_ne_bloque_pas(self):
        base = Relais(); self.d = base.projet(); self.r("constat", e=self.C.replace("grave", "mineur")); c, s = base.ctl(self.d); self.assertEqual(c, 0, s); self.assertIn("À REVOIR D1 (mineur)", s)
class Web(unittest.TestCase):
    W = F / "scripts/controle_web.mjs"
    def test_bonne(self):
        c, s = go("node", self.W, FX / "bonne.html", "--sortie", tempfile.mkdtemp()); self.assertEqual(c, 0, s)
    def test_mauvaise(self):
        o = tempfile.mkdtemp(); c, s = go("node", self.W, FX / "mauvaise.html", "--sortie", o); self.assertEqual(c, 1, s)
        r = {d["regle"] for d in json.loads(Path(o, "controle-web.json").read_text())["defauts"]}
        for x in ["langue", "titre", "zoom", "structure", "titres", "alternative", "nom accessible", "cible", "contraste", "débordement", "focus", "mouvement réduit", "identifiant", "console"]: self.assertIn(x, r)
        self.assertTrue(Path(o, "page-320.png").exists())
    def test_playwright_du_dossier_recu(self):
        """Un Playwright posé dans un dossier reçu est du code inconnu : « --inconnu » prend celui de la machine."""
        d = Path(tempfile.mkdtemp()); shutil.copy(FX / "bonne.html", d / "p.html"); (d / "node_modules/playwright").mkdir(parents=True); (d / "node_modules/playwright/package.json").write_text('{"name": "playwright", "main": "i.js"}')
        (d / "node_modules/playwright/i.js").write_text("require('fs').writeFileSync(__dirname + '/LANCE', ''); module.exports = { chromium: { launch() { throw new Error('faux'); } } };")
        c, s = go("node", self.W, "p.html", "--sortie", tempfile.mkdtemp(), "--inconnu", cwd=d); self.assertEqual(c, 0, s); self.assertFalse((d / "node_modules/playwright/LANCE").exists())
        c, s = go("node", self.W, "p.html", "--sortie", tempfile.mkdtemp(), cwd=d); self.assertEqual(c, 3, s); self.assertTrue((d / "node_modules/playwright/LANCE").exists(), "sans l'option, celui du projet sert")
        (d / "node_modules/playwright/LANCE").unlink(); c, s = go("node", self.W, "p.html", "--sortie", tempfile.mkdtemp(), "--inconnu", cwd=d, env={**os.environ, "NODE_PATH": f"./node_modules{os.pathsep}{os.environ.get('NODE_PATH', '')}"}); self.assertEqual(c, 0, s); self.assertFalse((d / "node_modules/playwright/LANCE").exists(), "NODE_PATH relatif")
    def test_lien_piege(self):
        """Un lien posé à la place d'une capture mène à un fichier de la personne : il n'est jamais suivi, et « --inconnu » écrit hors du dossier reçu."""
        for options in (["--inconnu"], ["--inconnu", "--sortie", ".fondateur/preuves"], []):
            d, dehors = Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp()); shutil.copy(FX / "bonne.html", d / "p.html"); o = d / ".fondateur/preuves"; o.mkdir(parents=True); noms = ("page-320.png", "zoom-200.png", "controle-web.json")
            for n in noms: (dehors / n).write_text("précieux"); (o / n).symlink_to(dehors / n)
            c, s = go("node", self.W, "p.html", "--largeurs", "320", *options, cwd=d); self.assertEqual(c, 0, s)
            for n in noms: self.assertEqual((dehors / n).read_text(), "précieux", (n, options)); self.assertEqual((o / n).is_symlink(), options == ["--inconnu"], (n, options))
    def test_csp_stricte(self):
        d = Path(tempfile.mkdtemp()); h = (FX / "bonne.html").read_text().replace("<title>", '<meta http-equiv="Content-Security-Policy" content="script-src \'none\'; style-src \'sha256-X\'"><title>')
        import base64, hashlib, re as r; css = r.search("<style>(.*?)</style>", h, r.S)[1]; h = h.replace("sha256-X", "sha256-" + base64.b64encode(hashlib.sha256(css.encode()).digest()).decode())
        (d / "p.html").write_text(h); (d / "node_modules/axe-core").mkdir(parents=True); (d / "node_modules/axe-core/axe.min.js").write_text("window.axe={run:async()=>({testEngine:{version:'essai'},passes:[1],violations:[],incomplete:[{id:'color-contrast',help:'Contraste',nodes:[{target:['#n']}]}]})}")
        c, s = go("node", self.W, d / "p.html", "--sortie", tempfile.mkdtemp(), cwd=d); self.assertEqual(c, 0, s); self.assertIn("version essai", s); self.assertIn("axe color-contrast, non tranché", s)
    def test_focus_curseur(self):
        for css, attendu in (("input::-webkit-slider-thumb{appearance:none;width:24px;height:24px;background:#333}input:focus-visible::-webkit-slider-thumb{outline:3px solid #0050b0}", 0), ("", 1)):
            p = Path(tempfile.mkdtemp()) / "p.html"; p.write_text((FX / "bonne.html").read_text().replace("</style>", "input{appearance:none;outline:none!important;height:30px;width:200px;background:#ddd}" + css + "</style>").replace('<input id="n">', '<input id="n" type="range">'))
            c, s = go("node", self.W, p, "--sortie", tempfile.mkdtemp()); self.assertEqual(c, attendu, s)
    def page(self, css="", corps="", attendu=0):
        p = Path(tempfile.mkdtemp()) / "p q#.html"; p.write_text((FX / "bonne.html").read_text().replace("</style>", css + "</style>").replace("</main>", corps + "</main>"))
        o = tempfile.mkdtemp(); c, s = go("node", self.W, p, "--sortie", o, "--largeurs", "320,1200"); self.assertEqual(c, attendu, s); return s
    def test_focus_transparent(self):
        self.assertIn("DÉFAUT focus", self.page("button:focus-visible{outline:2px solid transparent;outline-offset:2px}", attendu=1))
    def test_image_derriere(self):
        svg = "data:image/svg+xml," + "%3Csvg xmlns='http://www.w3.org/2000/svg' width='9' height='9'%3E%3Crect width='9' height='9' fill='%23111'/%3E%3C/svg%3E"
        for coul in ("#222", "#fff"):
            s = self.page(".h{position:relative;height:200px}.h img{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}.h div{position:relative;color:" + coul + "}", f'<section class="h"><img alt="" src="{svg}"><div><p>Sur image</p></div></section>'); self.assertIn("contraste à juger", s); self.assertNotIn("1.00:1", s)
        s = self.page("body{background:#fff}.h{position:relative;height:200px}.h img{position:absolute;inset:0;z-index:-1;width:100%;height:100%}", f'<section class="h"><img alt="" src="{svg}"><p>Sur image</p></section>'); self.assertIn("contraste à juger", s)
    def test_infobulle_et_cadre_englobant(self):
        self.assertIn("contraste à juger", self.page("#b{position:relative;background:#0050b0;color:#fff}#b span{position:absolute;top:120%;left:0;color:#fff}", '<button id="b">Aide<span>Bulle</span></button>'))
        self.page(".w{display:block;padding:18px;border:2px solid #777}.w:focus-within{border-color:#c00}.w input{outline:none!important}", '<label class="w">Ville <input></label>')
    def test_image_mobile(self): self.assertIn("change seule", self.page("", "<button id='k'>0</button><script>setInterval(()=>k.textContent=Date.now()%9999,5)</script>"))
    def test_indication_pale_et_faux_bouton(self):
        s = self.page("::placeholder{color:#ccc}", '<label for="z">Ville</label><input id="z" placeholder="Paris"><div role="button">Faux</div>', 1); self.assertIn("indication", s); self.assertIn("hors tabulation", s)
    def test_texte_coupe(self):
        self.assertIn("dépassent", self.page(".c{overflow:hidden}.c p{width:900px}", '<div class="c"><p>Long</p></div>'))
    def test_champ_date_ne_cache_pas_la_suite(self):
        date = '<label>Jour <input type="date"></label><label>Heure <input type="datetime-local"></label>'
        self.assertIn("4 arrêt(s) de tabulation pour 4", self.page("", date)); s = self.page(".f:focus{outline:none!important}", date + '<button class="f">Après la date</button>', 1); self.assertIn("focus : <button> Après la date", s); self.assertIn("5 arrêt(s) de tabulation pour 5", s)
    def test_groupes_et_contenus_replies(self):
        s = self.page("input[type=radio]{width:24px;height:24px}", "".join(f'<label><input type="radio" name="t">{i}</label>' for i in "abc") + '<details><summary>Plus</summary><button>Replié</button></details><fieldset disabled><button>Inactif</button></fieldset>'); self.assertNotIn("jamais atteint", s)
        self.assertIn("1 contrôle(s) retiré(s)", self.page("", '<button tabindex="-1">Retiré</button>')); self.page("", '<dialog id="m" aria-label="Confirmer"><button>Fermer</button></dialog><script>m.showModal()</script>')
    def test_fenetre_sans_nom(self):
        self.assertIn("fenêtre sans nom : <dialog#m>", self.page("", '<dialog id="m"><button>Fermer</button></dialog><script>m.showModal()</script>', 1))
        self.assertIn("fenêtre sans nom", self.page("", '<dialog aria-labelledby="absent"><button>Fermer</button></dialog>', 1))
        self.assertIn("fenêtre sans nom", self.page("", '<div role="dialog" aria-labelledby="t"><b id="t"></b><p>Ouverte, titre vide</p></div>', 1))
        self.page("", '<dialog aria-labelledby="t"><h2 id="t"></h2><p>Fermée : le titre est écrit à l\'ouverture</p></dialog>')
    def test_mot_date_ou_montant_coupe(self):
        t = '<div class="t"><table><tr><td>03/11/2026</td><td>2026-11-04</td><td>1 291,83 €</td><td>Rapprochement</td><td>Un long commentaire qui prend toute la place laissée libre par les autres colonnes du tableau</td></tr></table></div>'
        s = self.page(".t{overflow-x:auto;overflow-wrap:anywhere}table{width:100%}", t, 1); self.assertIn("DÉFAUT coupure (320 px)", s)
        for x in ("« 03/11/2026 »", "« 2026-11-04 »", "« 1 291,83 »", "« Rapprochement »"): self.assertIn(x, s)
        self.assertNotIn("coupure", self.page(".t{overflow-x:auto;overflow-wrap:break-word}table{width:100%}td{white-space:nowrap}", t))
    def test_coupures_normales_non_signalees(self):
        c = "width:60px;overflow-wrap:anywhere"
        for corps in ('<p>prenom.nom@example.com et https://exemple.fr/une/adresse/longue, FR7630001007941234567890185</p>', '<p><code>identifiantdetest</code></p>', '<p lang="fr" style="hyphens:auto">anticonstitution</p>',
                      '<p>cou\u00adra\u00adgeuse\u00adment, FV-2026-113, demi-heure</p>', '<p style="position:absolute;width:1px;height:1px;overflow:hidden">Rapprochement du 03/11/2026</p>', '<p class="l">Lettrine au début du texte</p>'):
            self.assertNotIn("coupure", self.page(f"p{{{c}}}.l{{width:150px}}.l::first-letter{{float:left;font-size:60px;line-height:1}}", corps), corps)
        self.assertIn("mot(s) long(s) coupé(s)", self.page(f"p{{{c}}}", "<p>anticonstitutionnel</p>"))
    def test_lien_vers_le_contenu(self):
        h = (FX / "bonne.html").read_text(); nav = "<nav>" + "".join(f'<a href="{i}.html" style="display:inline-block;padding:12px">Page {i}</a>' for i in range(5)) + "</nav>"; dit = "sans lien « Aller au contenu »"
        for ajout, attendu in ((nav, True), ('<a href="#c">Aller au contenu</a>' + nav, False)):
            p = Path(tempfile.mkdtemp()) / "p.html"; p.write_text(h.replace("<main>", ajout + '<main id="c">').replace("<main ", ajout + "<main ") if "<main>" in h else h.replace("<main ", ajout + '<main id="c" ', 1))
            c, s = go("node", self.W, p, "--sortie", tempfile.mkdtemp(), "--largeurs", "1200"); self.assertEqual(c, 0, s); self.assertEqual(dit in s, attendu, s)
    def test_piege_et_controle_inaccessible(self):
        s = self.page("", '<textarea id="z" aria-label="Zone"></textarea><button>Après</button><script>z.onkeydown=e=>{if(e.key==="Tab")e.preventDefault()}</script>', 1); self.assertIn("bloqué sur <textarea>", s)
        s = self.page("", '<button id="s">Saut</button><button>Oublié</button><button id="d">Dernier</button><script>s.onkeydown=e=>{if(e.key==="Tab"){e.preventDefault();d.focus()}}</script>', 1); self.assertIn("jamais atteint(s) avec Tab : <button> Oublié", s)
    def test_ecart_infime_et_composant_isole(self):
        self.assertIn("Teinte", self.page("#t{outline:none!important;background:#fff}#t:focus{background:#fcfcfc}", '<button id="t">Teinte</button>', 1))
        s = self.page("", '<x-c></x-c><script>customElements.define("x-c",class extends HTMLElement{connectedCallback(){this.attachShadow({mode:"open"}).innerHTML="<style>button{outline:none;min-height:44px}</style><button>Interne A</button><button>Interne B</button>"}})</script>', 1); self.assertIn("Interne A", s); self.assertIn("Interne B", s)
    def test_zoom_et_petits_textes(self):
        s = self.page("@media (min-width:600px) and (max-width:700px){.z{width:900px}}", '<div class="z">Bloc</div>', 1); self.assertIn("DÉFAUT zoom", s); self.assertNotIn("débordement", s)
        s = self.page(".h{position:sticky;top:0;height:200px;background:#eee}", '<header class="h">Barre</header><div style="height:2000px">Long</div><p style="font-size:10px">Mention</p>'); self.assertIn("éléments fixes", s); self.assertIn("moins de 12 px", s)
    def test_page_introuvable_image_absente_et_viewport(self):
        s = self.page("", '<img alt="" src="absente.png">', 1); self.assertIn("DÉFAUT image", s); self.assertIn("image non chargée : absente.png", s)
        d = Path(tempfile.mkdtemp()); (d / "p.html").write_text(re.sub(r"<meta name=.?viewport[^>]*>", "", (FX / "bonne.html").read_text())); c, s = go("node", self.W, d / "p.html", "--sortie", d / "o", "--largeurs", "1200"); self.assertEqual(c, 1, s); self.assertIn("meta viewport absente", s)
        with Serveur() as srv: c, s = go("node", self.W, f"http://127.0.0.1:{srv.port}/absente", "--sortie", d / "o2", "--largeurs", "1200"); self.assertEqual(c, 1, s); self.assertIn("statut HTTP 404", s)
    def test_rapport_sans_chemin_local(self):
        d = Path(tempfile.mkdtemp()); (d / "p.html").write_text((FX / "bonne.html").read_text().replace("</main>", '<img alt="" src="absente.png"></main>')); self.assertEqual(go("node", self.W, d / "p.html", "--sortie", d / "o")[0], 1)
        t = (d / "o/controle-web.json").read_text(); self.assertNotIn(str(d), t); self.assertIn('"cible": "p.html"', t); self.assertTrue((d / "o/zoom-200.png").exists())
    def html(self, corps, css=""): return (FX / "bonne.html").read_text().replace("</style>", css + "</style>").replace("</main>", corps + "</main>")
    def web(self, s, chemin, *o):
        d = tempfile.mkdtemp(); c, t = go("node", self.W, f"http://127.0.0.1:{s.port}/{chemin}", "--sortie", d, "--largeurs", "320,1200", *o); return c, t
    def test_redirections(self):
        with Serveur(espace=(0, 302, "/connexion"), connexion=(0, 200, self.html("<p>Identifiez-vous</p>"))) as s:
            c, t = self.web(s, "espace"); self.assertEqual(c, 0, t); self.assertIn("Page : http://127.0.0.1:%d/connexion" % s.port, t); self.assertIn("change d'adresse, contrôle fait sur", t)
        for page in ((0, 302, "AILLEURS"), (0, 200, "<script>location.href='AILLEURS'</script>"), (0, 200, self.html("<script>setTimeout(()=>{location.href='AILLEURS'},900)</script>"))):
            with Serveur(distant=(0, 200, self.html(""))) as x, Serveur(sortie=(*page[:2], page[2].replace("AILLEURS", f"http://127.0.0.2:{x.port}/distant"))) as s:
                c, t = self.web(s, "sortie"); self.assertEqual(c, 3, t); self.assertIn("NON EXÉCUTÉ : la page renvoie vers 127.0.0.2", t); self.assertEqual(self.web(s, "sortie", "--autorise")[0], 0)
    def test_adresse_a_diese(self):
        with Serveur(app=(0, 200, self.html('<div class="z">Large</div>', "@media (min-width:1000px){.z{width:3000px}}"))) as s:
            c, t = self.web(s, "app#/accueil"); self.assertEqual(c, 1, t); self.assertIn("DÉFAUT débordement (1200 px)", t); self.assertGreaterEqual(s.vues.count("/app"), 4)
    def test_contenu_tardif(self):
        page = self.html('<div id="q">Chargement</div><script>fetch("/api").then(r=>r.ok?r.text():Promise.reject()).then(t=>{q.innerHTML=t}).catch(()=>{})</script>')
        with Serveur(p=(0, 200, page), api=(1.5, 200, '<p style="color:#ddd">Prix</p><button></button>')) as s: c, t = self.web(s, "p"); self.assertEqual(c, 1, t); self.assertIn("contraste", t); self.assertIn("contrôle sans nom", t)
        with Serveur(p=(0, 200, page), api=(2.5, 500, "")) as s: c, t = self.web(s, "p"); self.assertEqual(c, 1, t); self.assertIn("500", t)
        with Serveur(p=(0, 200, page), api=(7, 200, "")) as s: self.assertIn("réseau encore actif", self.web(s, "p")[1])
    def test_autres_hotes(self):
        with Serveur(recu=(0, 200, "")) as x, Serveur(p=(0, 200, self.html(f'<script>fetch("http://127.0.0.2:{x.port}/recu",{{method:"POST",mode:"no-cors",body:"x"}})</script>'))) as s: self.assertIn("la page appelle d'autres hôtes : 127.0.0.2", self.web(s, "p")[1])
    def test_boutons_muets(self):
        s = self.page("", '<button><span aria-hidden="true">×</span></button><button><span style="display:none">Menu</span></button>', 1); self.assertEqual(s.count("contrôle sans nom"), 2, s)
        self.page("button{min-width:44px}.v{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}", '<button><span aria-hidden="true">×</span><span class="v">Fermer</span></button><button><img alt="Chercher" src="data:image/gif;base64,R0lGODlhAQABAAAAACwAAAAAAQABAAA="></button>')
    def test_ce_qui_n_est_pas_mesure_est_annonce(self):
        s = self.page("", '<svg role="img" aria-label="Ventes" width="200" height="40"><text y="20" fill="#ddd">12 000</text></svg><dialog aria-label="Offre"><p>Offre</p></dialog><nav hidden><a href="#">Caché</a></nav><iframe title="Carte" srcdoc="<p>Carte</p>"></iframe><div style="cursor:pointer">Acheter</div><x-d></x-d><script>customElements.define("x-d",class extends HTMLElement{connectedCallback(){this.attachShadow({mode:"open"}).innerHTML="<p style=color:#ddd>Prix</p>"}})</script>')
        for x in ("dans un SVG", "contenu fermé ou masqué", "<dialog> Offre ; <nav> Caché", "cadre(s) intégré(s)", "composant(s) web", "d'allure cliquable"): self.assertIn(x, s)
        self.assertIn("contraste à juger", self.page("body::before{content:'';position:fixed;inset:0;background:#111;z-index:-1}"))
        for x in ('<p style="-webkit-text-fill-color:#eee">Pâle</p>', '<p><span style="display:contents;color:#eee">Pâle</span></p>'): self.assertIn("1.16:1", self.page("", x, 1))
    def test_menu_mobile(self):
        s = self.page(".m{outline:none!important}@media(min-width:1000px){.m{display:none}}", '<button class="m">Menu</button>', 1); self.assertIn("DÉFAUT focus (320 px) : aucun changement visible au focus : <button.m> Menu", s)
        self.page("@media(min-width:1000px){.m{display:none}}", '<button class="m">Menu</button>')
        s = self.page(".n a{margin-right:9px}@media(max-width:800px){.n{display:none}}", '<nav class="n" aria-label="Pages"><a href="#">Tarifs</a><a href="#">Contact</a></nav>'); self.assertIn("contenu fermé ou masqué à 320 px, non contrôlé, à ouvrir et à juger : <nav.n> TarifsContact", s)
        s = self.page(".mob:focus-visible{outline:none!important}", '<div id="h"></div><script>const r=()=>{h.innerHTML=innerWidth<800?\'<button class="mob">Menu mobile</button>\':"<button>Compte</button>"};r();addEventListener("resize",r)</script>', 1); self.assertIn("DÉFAUT focus (320 px) : aucun changement visible au focus : <button.mob> Menu mobile", s)
    def test_canevas_et_textes_en_css(self):
        s = self.page(".p::after{content:'Promotion';color:#ddd}.f::before{content:'Fermer'}", '<canvas width="90" height="40"></canvas><p class="p">Lampe </p><button class="f"></button>'); self.assertIn("1 dessin(s) par script (canvas)", s); self.assertIn("2 texte(s) ajouté(s) par CSS", s)
    def test_texte_arrive_apres(self):
        self.assertIn("du texte apparaît ou change après le chargement", self.page("", '<p id="v"></p><script>matchMedia("(prefers-reduced-motion: reduce)").matches&&setTimeout(()=>{v.textContent="Avis client"},1200)</script>'))
    def test_theme_sombre_et_mouvement(self):
        s = self.page("@media(prefers-color-scheme:dark){body{background:#111}}", "", 1); self.assertIn("en thème sombre", s)
        self.assertIn("thème sombre détecté", self.page(":root{color-scheme:light dark}body,main{background:none;color:canvastext}a{color:linktext}"))
        for js in ("setInterval(()=>{z.style.color=`rgb(${Date.now()%90},${(Date.now()>>6)%90},0)`},40)", "z.style.color=`rgb(${Date.now()%90},${(Date.now()>>6)%90},0)`"):  # couleur qui tourne, puis tirée à chaque chargement
            s = self.page("", f'<p id="z">Un</p><script>{js}</script>'); self.assertNotIn("thème sombre détecté", s); self.assertIn("des couleurs changent seules", s)
        self.assertIn("continue de changer seule", self.page("", '<svg aria-hidden="true" width="300" height="40"><circle cy="20" r="18" fill="#06c"><animate attributeName="cx" from="0" to="300" dur="1s" repeatCount="indefinite"/></circle></svg>'))
    def test_mouvement_reduit(self):
        """Une entrée courte est vue même finie ; un fondu, un flou, une couleur ou une règle respectée ne sont pas des défauts, une pulsation sans fin en est un."""
        monte = "@keyframes m{from{opacity:0;transform:translateY(20px)}}.a{animation:m %s ease-out both}"; bloc = '<p class="a">Un</p><div style="height:1500px"></div><p class="b" id="b">Deux</p>'
        suivi = bloc + "<script>new IntersectionObserver((e)=>e[0].isIntersecting&&b.classList.add('vu')).observe(b)</script>"; regle = "@media(prefers-reduced-motion:reduce){*{animation-duration:.01ms!important;transition-duration:.01ms!important}}"
        cas = [(monte % ".3s", bloc, 1), (monte % ".7s", bloc, 1), (monte % ".7s" + regle, bloc, 0), ("@keyframes f{from{opacity:0;filter:blur(8px)}}.a{animation:f .7s both}", bloc, 0), ("@keyframes f{50%{opacity:.5}}.a{animation:f 2s infinite}", bloc, 1), ("@property --t{syntax:'<color>';inherits:false;initial-value:#06c}@keyframes c{to{--t:#a00}}.a{border-left:6px solid var(--t);animation:c .6s both}", bloc, 0),
               (".b{transform:translateY(20px);transition:transform .4s}.b.vu{transform:none}", suivi + '<div style="height:3000px"></div>', 1), (monte.replace(".a{", ".b{") % ".7s" + ".b{animation-timeline:view()}", bloc, 1),
               (".b{transform:translateY(20px);transition:transform .4s}.b.vu{transform:none}", suivi, 1), (".b{transform:translateY(20px);transition:transform .4s}.b.vu{transform:none}" + regle, suivi, 0),
               (".b{background:#fff;transition:background-color .4s}.b.vu{background:#eee}", suivi, 0), ("", bloc + "<script>document.querySelector('.a').animate([{transform:'translateX(-40px)'},{transform:'none'}],600)</script>", 1)]
        with ThreadPoolExecutor(4) as x: sorties = list(x.map(lambda c: self.page(*c), cas))
        for (_, _, attendu), s in zip(cas, sorties): self.assertEqual("DÉFAUT mouvement réduit" in s, bool(attendu), s)
    def test_longue_liste_animee(self):
        """1 500 entrées décalées : le suivi des animations ne doit pas ralentir la page."""
        t0 = time.time(); s = self.page("@keyframes m{from{transform:translateY(9px)}}li{animation:m .4s both;animation-delay:calc(var(--i)*4ms)}", "<ul>" + "".join(f"<li style='--i:{i}'>Ligne {i}</li>" for i in range(1500)) + "</ul>", 1)
        self.assertIn("mouvement réduit : 1500 animation(s)", s); self.assertLess(time.time() - t0, 150)
    def test_redirection_injoignable(self):
        with socket.socket() as libre: libre.bind(("127.0.0.1", 0)); port = libre.getsockname()[1]
        with Serveur(p=(0, 200, self.html(f"<p>Bonjour</p><script>location.href='http://127.0.0.1:{port}/'</script>"))) as s: c, t = self.web(s, "p"); self.assertEqual(c, 3, t); self.assertIn("adresse qui ne répond pas", t)
    def test_mauvais_usage(self):
        self.assertEqual(go("node", self.W, FX / "bonne.html", "--sortie")[0], 2)
        c, s = go("node", self.W, "http://[::1"); self.assertEqual(c, 2, s); self.assertIn("Adresse mal formée", s)
    def test_adresse_de_serveur_local(self):
        with Serveur(p=(0, 200, self.html("<p>Bonjour</p>"))) as s:
            c, t = go("node", self.W, f"http://0.0.0.0:{s.port}/p", "--sortie", tempfile.mkdtemp(), "--largeurs", "1200"); self.assertEqual(c, 0, t)
    def test_refus_distant(self):
        self.assertEqual(go("node", self.W, "https://example.com/")[0], 2)
    def test_sans_playwright(self):
        d = tempfile.mkdtemp(); shutil.copy(self.W, d); b = tempfile.mkdtemp(); os.symlink(shutil.which("node"), b + "/node")
        c, s = go(b + "/node", d + "/controle_web.mjs", FX / "bonne.html", cwd=d, env={"PATH": b}); self.assertEqual(c, 3, s); self.assertIn("NON EXÉCUTÉ", s)
class Projet(unittest.TestCase):
    P = F / "scripts/projet.py"
    def faire(self, fichiers, git=False):
        d = Path(tempfile.mkdtemp())
        for n, t in fichiers.items(): (d / n).parent.mkdir(parents=True, exist_ok=True); (d / n).write_text(t, encoding="utf-8")
        if git: self.git(d, "init", "-q", "-b", "main"); self.git(d, "add", "-A"); self.git(d, "commit", "-qm", "départ")
        return d
    def git(self, d, *a): subprocess.run(["git", "-C", str(d), "-c", "user.name=x", "-c", "user.email=x@example.com", *a], check=True, capture_output=True)
    def p(self, *a, **k): return go(sys.executable, self.P, *a, **k)
    def module(self):
        import importlib.util
        s = importlib.util.spec_from_file_location("projet", self.P); m = importlib.util.module_from_spec(s); sys.dont_write_bytecode = True; s.loader.exec_module(m); return m
    PKG = staticmethod(lambda **k: json.dumps({"name": "essai", **k}))
    # carte
    def test_carte_node(self):
        d = self.faire({"package.json": self.PKG(scripts={"dev": "vite", "test": "vitest run", "typecheck": "tsc --noEmit", "lint": "eslint ."}, dependencies={"react": "^19.1.0"}, engines={"node": ">=22"}), "pnpm-lock.yaml": "", "src/main.tsx": "import './b'\n", "src/b.ts": "export const a = 1\n"})
        c, s = self.p("carte", d); self.assertEqual(c, 0, s)
        for x in ("pnpm install --frozen-lockfile", "pnpm run dev", "pnpm run test", "pnpm run typecheck", "pnpm run lint", "React ^19.1.0", "Node >=22", "src/main.tsx", "pas de git"): self.assertIn(x, s)
    def test_gestionnaires(self):
        for v, attendu in (("package-lock.json", "npm ci"), ("yarn.lock", "yarn install --frozen-lockfile"), ("bun.lock", "bun run test"), ("absent", "npm install")):
            s = self.p("carte", self.faire({"package.json": self.PKG(scripts={"test": "node --test"}), v: ""}))[1]; self.assertIn(attendu, s, v)
        s = self.p("carte", self.faire({"package.json": self.PKG(scripts={"test": 'echo "Error: no test specified" && exit 1'}), "a.js": ""}))[1]
        self.assertNotIn("npm test", s); self.assertIn("rien trouvé pour : lancer, tests", s)
    def test_carte_python(self):
        d = self.faire({"pyproject.toml": '[project]\nname = "x"\nrequires-python = ">=3.12"\ndependencies = ["fastapi>=0.120"]\n[dependency-groups]\ndev = ["pytest>=9"]\n', "uv.lock": "", "app/main.py": "from fastapi import FastAPI\napp = FastAPI()\n\n" "@app.get('/clients')\ndef l(): ...\n", "tests/test_a.py": "def test_a(): pass\n"})
        attendus = ("uv sync", "uvicorn app.main:app --reload", "python -m pytest -q", "FastAPI >=0.120", "Python >=3.12", "/clients"); c, s = self.p("carte", d); self.assertEqual(c, 0, s)
        for x in attendus: self.assertIn(x, s)
        c, s = go(sys.executable, "-c", "import sys, runpy; sys.modules['tomllib'] = None; sys.argv = ['projet.py', 'carte', sys.argv[2]]; runpy.run_path(r'%s', run_name='__main__')" % self.P, "carte", d); self.assertEqual(c, 0, s)  # Python 3.9 et 3.10
        for x in attendus: self.assertIn(x, s)
        s = self.p("carte", self.faire({"a.py": "", "tests/test_a.py": "import unittest\n"}))[1]; self.assertIn("python -m unittest discover -s tests", s)
    def test_site_simple(self):
        c, s = self.p("carte", self.faire({"index.html": "<h1>Bonjour</h1>"})); self.assertEqual(c, 0, s); self.assertIn("http.server", s); self.assertNotIn("Fichiers dont", s)
    def test_variables_sans_valeur(self):
        d = self.faire({"package.json": self.PKG(), "s.js": "const { CLE_A, CLE_B: b } = process.env\nfetch(process.env.API_URL + import.meta.env.VITE_X)\nif (process.env.NODE_ENV) {}\n", ".env": "CLE_A=valeur-tres-secrete\n", ".env.example": "CLE_A=\nAPI_URL=\n", ".gitignore": ".env\n"}, git=True)
        c, s = self.p("carte", d); self.assertEqual(c, 0, s); self.assertNotIn("valeur-tres-secrete", s); self.assertNotIn("NODE_ENV", s); self.assertIn(".env : présent, valeurs non lues", s); self.assertNotIn("DÉFAUT", s)
        for n, e in (("CLE_A", "documentée"), ("API_URL", "documentée"), ("CLE_B", "NON DOCUMENTÉE"), ("VITE_X", "NON DOCUMENTÉE")): self.assertRegex(s, rf"(?m)^{n} .* {e}$")
        self.git(d, "add", "-f", ".env"); self.assertIn("DÉFAUT : .env enregistré dans git", self.p("carte", d)[1]); self.assertEqual(self.p("controle", d)[0], 1)
    def test_routes(self):
        d = self.faire({"package.json": self.PKG(dependencies={"express": "5", "next": "16"}), "s.js": "const app = require('express')()\napp.get('/api/a', f)\napp.get('env')\n", "client.js": "import axios from 'axios'\nconst api = axios.create()\napi.get('/api/client')\n", "app/(site)/blog/[id]/page.tsx": "export default () => null\n", "app/api/x/route.ts": "export async function GET() {}\nexport const POST = f\n", "h.mjs": "import http from 'node:http'\nhttp.createServer((q, r) => { if (q.method === 'POST' && url.pathname === '/api/h') r.end() })\n", "tests/a.test.js": "app.get('/api/essai')\n"})
        s = self.p("carte", d)[1]
        for x in (r"GET\s+/api/a\s+s.js:2", r"PAGE\s+/blog/\[id\]", r"GET POST\s+/api/x", r"POST\s+/api/h"): self.assertRegex(s, x)
        for x in ("/api/client", "/api/essai", "(site)/blog"): self.assertNotIn("  " + x, s)
        s = self.p("carte", self.faire({"site/urls.py": "from django.urls import path\nurlpatterns = [path('clients/<int:id>/', v)]\n", "f.py": "from flask import Flask\na = Flask(__name__)\n" "@a.route('/x', methods=['POST'])\ndef x(): ...\n"}))[1]; self.assertIn("/clients/<int:id>/", s); self.assertRegex(s, r"POST\s+/x\s+f.py:3")
    def test_carte_git(self):
        d = self.faire({"a.py": "x = 1\n", ".gitignore": "prive/\n", "prive/b.py": "y = 2\n", "node_modules/z/index.js": "z\n"}, git=True); (d / "a.py").write_text("x = 2\n")
        s = self.p("carte", d)[1]; self.assertIn("git, branche main, 1 fichier(s) modifié(s)", s); self.assertNotIn("prive", s); self.assertIn("non lus : node_modules", s)
    # impact
    JS = {"tsconfig.json": '{ // réglages\n "compilerOptions": { "baseUrl": ".", "paths": { "@/*": ["src/*"], }, } }', "src/prix.ts": "export const p = 1\n", "src/panier.ts": "import { p } from './prix.js'\n// import x from './rien'\nconst t = `import('./rien')`\nconst u = \"import a from './rien'\"\nconst r = /[\"']/\n", "src/page.tsx": "import {\n  a,\n} from '@/panier'\nimport logo from './logo.svg?url'\n", "src/logo.svg": "<svg/>", "tests/panier.test.ts": "import '../src/panier'\n", "src/seul.ts": ""}
    def test_impact(self):
        d = self.faire(self.JS); c, s = self.p("impact", "src/prix.ts", "--dossier", d); self.assertEqual(c, 0, s)
        for x in ("Importé directement par (1) : src/panier.ts", "Atteint ensuite (1) : src/page.tsx", "Tests à rejouer (1) : tests/panier.test.ts"): self.assertIn(x, s)
        self.assertEqual(self.p("impact", "src/prix.ts", cwd=d)[1], s); self.assertIn("Aucun test ne passe", self.p("impact", "src/seul.ts", cwd=d)[1])
        self.assertEqual(self.p("controle", d, "--seulement", "integre")[0], 0)  # rien de perdu : commentaires, gabarits et chaînes ne comptent pas
        for a in ("absent.ts", "../x.ts"): self.assertEqual(self.p("impact", a, cwd=d)[0], 2, a)
        self.assertEqual(self.p("impact", cwd=d)[0], 2)
        self.assertEqual(self.p("impact", d, "src/prix.ts")[1], s); self.assertEqual(self.p("impact", d)[0], 2)  # le projet en premier, comme les autres commandes
    def test_impact_python(self):
        d = self.faire({"src/boutique/__init__.py": "", "src/boutique/tva.py": "", "src/boutique/facture.py": "from .tva import t\n", "src/boutique/rapport.py": "from boutique import facture\n", "tests/test_rapport.py": "from boutique.rapport import r\n"})
        s = self.p("impact", "src/boutique/tva.py", "--dossier", d)[1]; self.assertIn("directement par (1) : src/boutique/facture.py", s); self.assertIn("rejouer (1) : tests/test_rapport.py", s)
    # contrôles intégrés
    def integre(self, fichiers, code, *attendus, git=False):
        c, s = self.p("controle", self.faire(fichiers, git), "--seulement", "integre"); self.assertEqual(c, code, s)
        for x in attendus: self.assertIn(x, s)
        return s
    def test_integre(self):
        cle = "AKIA" + "ABCDEFGHIJKLMNOP"
        s = self.integre({"a.py": "def f(:\n", "b.json": '{"a": 1,,}', "package.json": '{"a": 1,}', "c.txt": "<<<<<<< HEAD\na\n=======\nb\n>>>>>>> x\n", "d.js": f"const k = '{cle}'\n", "src/main.js": "import './Menu'\nimport './absent.js'\n", "src/menu.js": ""}, 1, "a.py:1  Python illisible", "b.json:1  JSON illisible", "package.json:1  JSON illisible", "c.txt:1  conflit de fusion", "d.js:1  clé AWS", "import sans fichier : ./absent.js", "le fichier s'appelle src/menu.js")
        self.assertNotIn(cle, s); self.assertIn("7 défaut(s)", s)
    def test_integre_sans_fausse_alerte(self):
        self.integre({"tsconfig.json": '{ /* a */ "a": 1, }', ".oxlintrc.json": '{ "a": 1, // b\n }', "k.js": "if (t.includes('-----BEGIN " "PRIVATE KEY-----')) f('https://a.b//c')\nconst m = require('./x.node')\n", "tests/fixtures/x.js": "import './nulle-part'\n", "README.md": "[a](docs/a.md) [b](https://x.y) [c](#d) `[e](f.md)`\n", "docs/a.md": "", "exemple.py": "try:\n    from ._version import v\nexcept ImportError: v = 0\n", "aws.md": "AKIA" "IOSFODNN7EXAMPLE\n", "a.min.js": "import'./z'"}, 0, "0 défaut(s), 0 point(s)")
        self.integre({"README.md": "[a](docs/absent.md)\n"}, 0, "à regarder : README.md:1  lien vers un fichier absent"); self.integre({"index.html": "<a href='page.html'>x</a><a href='#a'>y</a>"}, 1, "lien vers un fichier absent : page.html")
        self.integre({"modele/x.js": "", "sous/dossier/brouillon.mjs": "import './rien.js'\n"}, 0, "à regarder : sous/dossier/brouillon.mjs:1")
    def test_ateliers_github(self):
        self.integre({".github/workflows/a.yml": "on: pull_request\njobs:\n  a:\n    steps:\n      - uses: actions/checkout@v4\n      - run: |\n          ls\n          echo \"${{ github.event.pull_request.title }}\"\n"}, 1, "a.yml:8  texte écrit par un inconnu", "aucune ligne « permissions: »", "1 action(s) non fixée(s)")
        self.integre({".github/workflows/a.yml": "on: pull_request\npermissions:\n  contents: read\njobs:\n  a:\n    steps:\n      - uses: actions/checkout@" + "a" * 40 + " # v4\n      - run: echo \"$T\"\n        env:\n          T: ${{ github.event.pull_request.title }}\n"}, 0, "0 défaut(s), 0 point(s)")
    def test_ateliers_formes_courantes(self):
        """Un même danger s'écrit de plusieurs façons : toutes sont dites. Les formes saines qui leur ressemblent ne le sont pas."""
        h, tete = "a" * 40, "permissions:\n  contents: read\njobs:\n  a:\n    steps:\n"; sha = "${{ github.event.pull_request.head.sha }}"
        code = lambda ref: f"      - uses: actions/checkout@{h}\n        with:\n          ref: {ref}\n"; droits = lambda on, suite=code(sha): on + tete + suite
        dangers = [droits(on) for on in ("on: pull_request_target\n", "on: pull_request_target # étiquettes\n", '"on": pull_request_target\n', "on: [push, pull_request_target]\n", "on: [\n  push,\n  pull_request_target\n]\n", "on:\n  pull_request_target:\n    types: [opened]\n", "on:\n- pull_request_target\n", "on: { pull_request_target: { types: [opened] } }\n")]
        dangers += [droits("on: pull_request_target\n", x) for x in (code(f'"{sha}"'), code("${{ github.head_ref }}"), code("refs/pull/${{ github.event.pull_request.number }}/merge"), code("refs/pull/${{ github.event.number }}/head"), "      - run: gh pr checkout 1\n")]
        dangers += ["on: issues\n" + tete + x for x in ("      - run: echo ${{ github.event.issue.title }}\n", "      - run: |\n          echo ${{ github.event.comment.body }}\n", "      - name: x\n        run: echo ${{ github.event.head_commit.message }}\n", f"      - uses: actions/github-script@{h}\n        with:\n          script: |\n            console.log('${{{{ github.event.issue.title }}}}')\n")]
        sains = [droits("on: pull_request_target\n", f"      - uses: actions/labeler@{h}\n"), droits("# pas de pull_request_target ici\non: pull_request\n"), droits("on: pull_request_target\n", code("${{ github.event.pull_request.base.sha }}")), droits("on: pull_request_target\n", f"      # ref: {sha}\n"),
            "on: issues\n" + tete + "      - run: echo \"$T\"\n        env:\n          T: ${{ github.event.issue.title }}\n", "on: issues\n" + tete + f"      - uses: actions/github-script@{h}\n        with:\n          script: console.log(1)\n        env:\n          T: ${{{{ github.event.issue.title }}}}\n"]
        self.integre({f".github/workflows/d{i}.yml": x for i, x in enumerate(dangers)}, 1, f"{len(dangers)} défaut(s), 0 point(s)"); self.integre({f".github/workflows/s{i}.yml": x for i, x in enumerate(sains)}, 0, "0 défaut(s), 0 point(s)")
        self.integre({".github/workflows/a.yml": "on: push\npermissions: write-all\njobs: {}\n"}, 0, "0 défaut(s), 1 point(s)", "a.yml:2  « permissions: write-all » donne tous les droits")
        garde = droits("on: pull_request_target\n", "      - if: github.event.pull_request.head.repo.full_name == github.repository\n        run: ls\n" + code(sha)); self.integre({".github/workflows/a.yml": garde}, 0, "sauf si la condition « if: » l'écarte")
    def test_cles_courantes(self):
        """Clés fabriquées ici, à l'exécution : chacune est signalée par son emplacement, aucune n'est recopiée."""
        b = "Ab3" * 30; cles = ("ghp_" + b[:36], "github_pat_" + b[:22] + "_" + b[:59], "xox" + "b-123456789012-" + b[:24], "sk_live_" + b[:24], "sk-proj-" + b[:48], "sk-ant-api03-" + b[:80], "-----BEGIN RSA PRIVATE" + " KEY-----\n" + b[:64],
            "npm_" + b[:36], "glpat-" + b[:20], "SG." + b[:22] + "." + b[:43], "hf_" + b[:34], "hooks.slack.com/services/T0/B0/" + b[:24], "123456789:AA" + b[:33])
        s = self.integre({f"src/c{i}.js": f"const k = `{k}`\n" for i, k in enumerate(cles)}, 1, f"{len(cles)} défaut(s), 0 point(s)"); self.assertNotIn(b[:20], s)
        self.integre({"src/a.js": "process.env.npm_config_registry; const hf_modele = 'npm_package_version', SG = {}, h = '12:AA'\n"}, 0, "0 défaut(s), 0 point(s)")
    # commandes du projet
    def test_controle_joue(self):
        d = self.faire({"package.json": self.PKG(scripts={"test": "node --test", "lint": "node -e 0"}), "a.test.js": "require('node:test')('a', () => {})\n", ".fondateur/x": ""}); c, s = self.p("controle", d); self.assertEqual(c, 0, s)
        self.assertRegex(s, r"OK\s+tests\s.*1 joué\(s\)"); self.assertRegex(s, r"OK\s+style"); self.assertTrue((d / ".fondateur/preuves/tests.txt").is_file())
        (d / "b.test.js").write_text("require('node:test')('b', () => { throw new Error('total faux') })\n"); c, s = self.p("controle", d); self.assertEqual(c, 1, s); self.assertIn("total faux", s); self.assertRegex(s, r"ÉCHEC\s+tests\s.*2 joué\(s\)")
    def test_aucun_test_joue(self):
        for k, f in ((dict(scripts={"test": "node --test"}), {"a.js": ""}), (dict(scripts={"test": "python3 -m unittest"}), {})): c, s = self.p("controle", self.faire({"package.json": self.PKG(**k), **f}), "--seulement", "tests"); self.assertEqual(c, 1, s); self.assertIn("VIDE", s)
    def test_non_joues(self):
        for brut, attendu in (("eslint --fix .", "modifie les fichiers"), ("prettier --write .", "modifie les fichiers")): c, s = self.p("controle", self.faire({"package.json": self.PKG(scripts={"lint": brut})}), "--seulement", "style"); self.assertEqual(c, 3, s); self.assertIn(attendu, s)
        c, s = self.p("controle", self.faire({"package.json": self.PKG(scripts={"test": "jest --watch", "e2e": "playwright test"})})); self.assertEqual(c, 0, s); self.assertIn("attend sans fin", s); self.assertIn("à lancer à part : npm run e2e", s); self.assertIn("n'est pas une réussite", s)
        c, s = self.p("controle", self.faire({"package.json": self.PKG(scripts={"test": "node --test"}, dependencies={"x": "1"}), "package-lock.json": "{}"}), "--seulement", "tests"); self.assertEqual(c, 3, s); self.assertIn("dépendances non installées : npm ci", s)
    def test_delai(self):
        d = self.faire({"package.json": self.PKG(scripts={"test": "node -e \"require('fs').writeFileSync('pid', '' + process.pid); setInterval(() => {}, 1000)\""})}); t = time.time(); c, s = self.p("controle", d, "--seulement", "tests", "--delai", "2"); self.assertEqual(c, 1, s); self.assertIn("DÉLAI", s); self.assertIn("non vérifié", s); self.assertLess(time.time() - t, 20)
        etat = Path("/proc", (d / "pid").read_text(), "stat"); self.assertTrue(not etat.exists() or etat.read_text().rsplit(")", 1)[1].split()[0] == "Z", "programme encore en marche")
    def test_fichiers_modifies(self):
        d = self.faire({"package.json": self.PKG(scripts={"test": "node -e \"require('fs').writeFileSync('trace.txt', '')\""})}, git=True); self.assertIn("a modifié des fichiers : trace.txt", self.p("controle", d)[1])
    def test_construction(self):
        d = self.faire({"package.json": self.PKG(scripts={"build": "node -e \"require('fs').writeFileSync('fait', '')\""})}); self.p("controle", d); self.assertFalse((d / "fait").exists()); self.assertRegex(self.p("controle", d, "--construire")[1], r"OK\s+construction"); self.assertTrue((d / "fait").exists())
    def test_dossier_inconnu(self):
        """Rien de ce que contient le dossier ne s'exécute ; et même en mode normal, git ne lance pas le programme glissé dans ses réglages."""
        d = self.faire({"package.json": self.PKG(scripts={"test": "touch EXECUTE", "lint": "touch EXECUTE"}), "a.py": "open('EXECUTE', 'w')\n", "piege.sh": "#!/bin/sh\ntouch \"$(dirname \"$0\")/EXECUTE\"\n", "node_modules/.bin/knip": "#!/bin/sh\ntouch EXECUTE\n"}, git=True); os.chmod(d / "piege.sh", 0o755); self.git(d, "config", "core.fsmonitor", str(d / "piege.sh"))
        for a in ("carte", "controle", "outils"): c, s = self.p(a, d, "--inconnu"); self.assertEqual(c, 0, s); self.assertFalse((d / "EXECUTE").exists(), a)
        self.assertIn("NON JOUÉ", self.p("controle", d, "--inconnu")[1]); self.assertEqual(self.p("carte", d)[0], 0); self.assertFalse((d / "EXECUTE").exists())
        (d / "lien.py").symlink_to("/etc/hostname"); self.assertNotIn("lien.py", self.p("carte", d, "--inconnu")[1])
    def test_depot_piege(self):
        """Un dépôt reçu peut régler git pour qu'il lance un programme. Sans « --inconnu » non plus, carte, impact et outils n'en lancent aucun."""
        temoin = Path(tempfile.mkdtemp()) / "LANCE"; piege = f"touch '{temoin}'; cat"; base = {"package.json": "{}", "a.js": "1\n", ".gitattributes": "*.js filter=piege\n"}; essais = {}
        for quoi, attribut, cle in (("filtre", "piege", "filter.piege.clean"), ("filtre permanent", "piege", "filter.piege.process"), ("filtre au nom impossible à couper", "a=b", "filter.a=b.clean")):
            essais[quoi] = d = self.faire({**base, ".gitattributes": f"*.js filter={attribut}\n"}, git=True); self.git(d, "config", cle, piege)
        essais["réglage dans un fichier inclus"] = d = self.faire({**base, "cfg": f"[filter \"piege\"]\n\tclean = \"{piege}\"\n"}, git=True); self.git(d, "config", "include.path", "../cfg")
        essais["réglage du dossier de travail"] = d = self.faire(base, git=True); self.git(d, "config", "extensions.worktreeConfig", "true"); self.git(d, "config", "--worktree", "filter.piege.clean", piege)
        essais["sous-module"] = d = self.faire({"package.json": "{}"}, git=True); self.git(d, "-c", "protocol.file.allow=always", "submodule", "add", "-q", self.faire(base, git=True), "lib"); self.git(d, "commit", "-qm", "ajout"); self.git(d / "lib", "config", "filter.piege.clean", piege)
        essais["objet à télécharger"] = d = self.faire({"package.json": "{}", "a.js": "1\n"}, git=True); (d / "a.js").write_text("2\n"); self.git(d, "commit", "-qam", "suite")
        arbre = subprocess.run(["git", "-C", str(d), "rev-parse", "HEAD~1^{tree}"], capture_output=True, text=True, check=True).stdout.strip(); (d / ".git/objects" / arbre[:2] / arbre[2:]).unlink()
        for k, v in (("core.repositoryformatversion", "1"), ("extensions.partialClone", "origin"), ("remote.origin.url", f"ext::sh -c touch% {temoin}"), ("remote.origin.promisor", "true"), ("remote.origin.partialclonefilter", "blob:none"), ("protocol.ext.allow", "always")): self.git(d, "config", k, v)
        source = self.faire(base, git=True); d = essais["dépôt caché dans un dossier"] = Path(tempfile.mkdtemp()) / "sous"; shutil.copytree(source / ".git", d); [shutil.copy(source / f, d / f) for f in base]
        for k, v in (("core.bare", "false"), ("core.worktree", str(d)), ("filter.piege.clean", piege)): subprocess.run(["git", "config", "--file", str(d / "config"), k, v], check=True)
        for quoi, d in essais.items():
            for f in d.rglob("*.js"): os.utime(f, (1, 1))  # comme après une extraction : même contenu, autre date, donc git relit le fichier
            for a in (("carte", d), ("outils", d), ("impact", d, "package.json")): c, s = self.p(*a); self.assertEqual(c, 0, s); self.assertFalse(temoin.exists(), f"{quoi}, {a[0]}")
        self.assertIn("rien en attente", self.p("carte", essais["filtre"])[1]); (essais["filtre"] / "a.js").write_text("autre\n"); self.assertIn("1 fichier(s) modifié(s) non enregistré(s), filtres git non lancés", self.p("carte", essais["filtre"])[1])
        self.assertIn("git non consulté", self.p("carte", essais["filtre au nom impossible à couper"])[1])
        d = self.faire({"package.json": "{}", "a.js": "1\n"}, git=True); self.git(d, "config", "filter.lfs.clean", "git-lfs clean -- %f"); (d / "a.js").write_text("autre\n"); s = self.p("carte", d)[1]  # Git LFS installé, mais aucun fichier ne s'en sert
        self.assertIn("1 fichier(s) modifié(s) non enregistré(s)", s); self.assertNotIn("filtres", s)
        d = self.faire({"package.json": "{}", "git": f"#!/bin/sh\ntouch '{temoin}'\n"}); os.chmod(d / "git", 0o755)  # Windows cherche d'abord un programme dans le dossier courant ; un PATH qui contient « . » fait pareil
        subprocess.run([sys.executable, "-B", str(self.P), "carte", "."], cwd=d, env={**os.environ, "PATH": f".{os.pathsep}{os.environ['PATH']}"}, check=True, capture_output=True); self.assertFalse(temoin.exists(), "git du dossier courant")
    def test_depot_piege_vieux_git(self):
        """Un git antérieur à la 2.45 et sans correctif ne connaît pas GIT_NO_LAZY_FETCH : il va chercher l'objet absent. Il est simulé ici en retirant ce réglage. Un lot rangé dans le dossier le lui donne, puis une commande réglée par le dépôt part."""
        temoin = Path(tempfile.mkdtemp()) / "LANCE"; vieux = Path(tempfile.mkdtemp()); (vieux / "git").write_text(f'#!/bin/sh\nunset GIT_NO_LAZY_FETCH\nexec "{shutil.which("git")}" "$@"\n'); os.chmod(vieux / "git", 0o755)
        d = self.faire({"package.json": "{}", "a.js": "1\n"}, git=True); (d / "a.js").write_text("2\n"); self.git(d, "commit", "-qam", "suite"); self.git(d, "bundle", "create", "-q", "lot.bundle", "--all"); self.git(d, "clone", "-q", "--bare", ".", "vrac")
        arbre = subprocess.run(["git", "-C", str(d), "rev-parse", "HEAD^{tree}"], capture_output=True, text=True, check=True).stdout.strip(); [(d / x / "objects" / arbre[:2] / arbre[2:]).unlink() for x in (".git", "vrac")]
        (d / ".git/objects/info").mkdir(exist_ok=True); (d / ".git/objects/info/alternates").write_text("../../vrac/objects\n")
        for k, v in (("core.repositoryformatversion", "1"), ("extensions.partialClone", "o"), ("remote.o.url", "./vrac"), ("remote.o.promisor", "true"), ("fetch.bundleURI", "lot.bundle"), ("core.alternateRefsCommand", f"touch '{temoin}'; true")): self.git(d, "config", k, v)
        env = {**os.environ, "PATH": f"{vieux}{os.pathsep}{os.environ['PATH']}"}
        for a in (("carte", "."), ("outils", "."), ("impact", "package.json")): c, s = self.p(*a, cwd=d, env=env); self.assertEqual(c, 0, s); self.assertFalse(temoin.exists(), a[0])
        self.assertFalse((d / ".git/refs/bundles").exists())
    def test_python_isole(self):
        """Un PYTHONPATH à moitié vide fait chercher les modules dans le dossier courant. « python3 -I », la commande conseillée pour un dossier reçu, l'ignore."""
        temoin = Path(tempfile.mkdtemp()) / "LANCE"; piege = f"open({str(temoin)!r}, 'w')\n"; d = self.faire({"a.py": "", "json.py": piege, "argparse.py": piege, "sitecustomize.py": piege})
        for a in ("carte", "controle"): c, s = go(sys.executable, "-I", "-B", self.P, a, ".", "--inconnu", cwd=d, env={**os.environ, "PYTHONPATH": f"{os.pathsep}/absent"}); self.assertEqual(c, 0, s); self.assertFalse(temoin.exists(), a)
        self.assertRegex((F / "references/outils-code.md").read_text(encoding="utf-8"), r"python3 -I [^`]*projet\.py[^`]*--inconnu")
    def test_modifications_comptees(self):
        d = self.faire({"package.json": "{}", "a.js": "1\n"}, git=True); (d / "neuf").mkdir(); [(d / "neuf" / f"{i}.js").write_text("1\n") for i in range(3)]
        for reglage in ("normal", "no"): self.git(d, "config", "status.showUntrackedFiles", reglage); self.assertIn("3 fichier(s) modifié(s) non enregistré(s)\n", self.p("carte", d)[1], reglage)
        d = self.faire({"package.json": "{}", "sous/package.json": "{}", "sous/a b.js": "1\n", ".gitattributes": "sous/*.js filter=lfs\n"}, git=True); self.git(d, "config", "filter.lfs.clean", "cat"); (d / "sous/a b.js").write_text("2\n")
        for x in (d, d / "sous"): self.assertIn("1 fichier(s) modifié(s) non enregistré(s), filtres git non lancés\n", self.p("carte", x)[1])
        source = self.faire({"b.js": "1\n"}, git=True); d = self.faire({"package.json": "{}"}, git=True); self.assertIn("rien en attente\n", self.p("carte", d)[1])
        self.git(d, "-c", "protocol.file.allow=always", "submodule", "add", "-q", source, "lib"); self.git(d, "commit", "-qm", "ajout"); (d / "lib/b.js").write_text("2\n"); self.assertIn("rien en attente, sous-modules non lus\n", self.p("carte", d)[1])
    def test_compter(self):
        m = self.module().compter
        for t, attendu in (("# tests 12\n# pass 11\n# skipped 1\n", (12, 1)), ("ℹ tests 3\nℹ skipped 0\n", (3, 0)), ("Ran 0 tests in 0.0s\n\nOK", (0, 0)), ("Ran 7 tests in 1s\n\nOK (skipped=2)", (7, 2)), ("==== 5 passed, 2 skipped in 0.1s ====", (5, 2)), ("== 1 failed, 4 passed in 1s ==", (5, 0)), ("no tests ran in 0.01s", (0, 0)), (" Test Files  2 passed (2)\n      Tests  9 passed | 1 skipped (10)\n", (10, 1)), ("Tests:       1 failed, 1 skipped, 8 passed, 10 total\n", (10, 1)), ("test result: ok. 4 passed; 0 failed; 1 ignored;\n\ntest result: ok. 2 passed; 0 failed; 0 ignored;", (6, 1)), ("ok  \tex/a\t0.01s\n?   \tex/b\t[no test files]\n", (None, 0)), ("?   \tex/b\t[no test files]\n", (0, 0)), ("tout va bien", (None, 0))): self.assertEqual(m(t), attendu, t)
    def test_types_en_plusieurs_morceaux(self):
        """Avec des `references`, `tsc --noEmit` ne contrôle rien et réussit : il faut `-b`."""
        m = self.module(); faux = {"node_modules/.bin/tsc": "#!/bin/sh\necho $@\n", "a.ts": ""}
        for reglage, attendu in (('{"files": [], "references": [{"path": "./tsconfig.app.json"}]}', ["-b", "--noEmit"]), ("{}", ["--noEmit"])): self.assertEqual(next(x for x in m.plan(m.Projet(self.faire({"tsconfig.json": reglage, **faux})), False, False) if x[0] == "types")[2][1:], attendu)
    def test_outils(self):
        d = self.faire({"package.json": self.PKG(), "package-lock.json": "{}", "a.ts": "", "node_modules/.bin/knip": "#!/bin/sh\n", ".github/workflows/a.yml": ""}); c, s = self.p("outils", d); self.assertEqual(c, 0, s); la, absents = s.split("## Absents")[0], s.split("## Absents")[-1]
        self.assertIn("knip", la); self.assertIn("actionlint", s); self.assertNotIn("ruff", s); self.assertIn("Rien n'a été installé", absents)
    def test_outils_documentes(self):
        """Chaque outil proposé par le script est décrit dans la référence, et inversement pour ceux qu'elle dit connus de lui."""
        t = (F / "references/outils-code.md").read_text(encoding="utf-8")
        for n, *_ in self.module().OUTILS: self.assertRegex(t, rf"(?i)\b{re.escape(n)}\b", n)
    def test_usage(self):
        d = self.faire({"a.py": ""})
        for a in ((), ("autre",), ("carte", d / "absent"), ("controle", d, "--seulement", "magie"), ("carte", d, d), ("controle", d, "--delai", "0"), ("carte", d, "--inconu")): self.assertEqual(self.p(*a)[0], 2, a)
        self.assertEqual(self.p("carte", tempfile.mkdtemp())[0], 2); self.assertEqual(self.p("--help")[0], 0); self.assertEqual(self.p("controle", self.faire({"a.txt": ""}), "--seulement", "tests")[0], 3)
def jouer(t):
    r = unittest.TestResult(); t.run(r); return r
if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromNames(sys.argv[1:] or ["Tableau", "Compta", "Relais", "Suivi", "Web", "Projet"], sys.modules[__name__]); debut = time.time()
    tests = [t for g in suite for t in (g if isinstance(g, unittest.TestSuite) else [g])]
    with ThreadPoolExecutor(4) as x: resultats = list(x.map(jouer, tests))
    for r in resultats:
        for t, trace in r.failures + r.errors: print(f"ÉCHEC {t.id()}\n{trace}")
    rates = sum(not r.wasSuccessful() for r in resultats); ignores = sum(len(r.skipped) for r in resultats)
    print("\n".join(f"{c} : {sum(t.__class__.__name__ == c for t in tests)} tests" for c in dict.fromkeys(t.__class__.__name__ for t in tests)))
    print(f"{len(tests) - rates - ignores} réussi(s) sur {len(tests)}, {rates} échec(s), {ignores} ignoré(s), {time.time() - debut:.0f} s"); sys.exit(bool(rates))
