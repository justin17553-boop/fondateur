"""Tests des huit scripts embarqués. python3 recette/test_scripts.py [dossier fondateur] [Tableau|Compta|Relais|Demandes|Suivi|Comparer|Retouche|Web|Projet ...]"""
import types, json, os, re, shutil, socket, subprocess, sys, tempfile, threading, time, unittest
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
if {"-h", "--help"} & set(sys.argv): sys.exit(__doc__)
ICI = Path(__file__).parent
F = Path(sys.argv.pop(1)).resolve() if len(sys.argv) > 1 and Path(sys.argv[1], "SKILL.md").is_file() else (ICI.parent / "fondateur/skills/fondateur").resolve()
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
    def test_case_omise_et_compte_vide(self):
        """Un tableur retire souvent la dernière case vide d'une ligne ; un compte oublié est un défaut nommé, pas un arrêt du programme."""
        c, s = self.jouer(journal=self.JOURNAL.replace(";120,00;\n", ";120,00\n").replace(";10,00;\n", ";10,00\n")); self.assertEqual(c, 0, s); self.assertIn("0 défaut(s)", s)
        c, s = self.jouer(journal=self.JOURNAL.replace(";AC1;A7;607;", ";AC1;A7;;")); self.assertEqual(c, 1, s); self.assertIn("compte «  » invalide", s); self.assertNotIn("Traceback", s)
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
    def test_le_solde_de_depart_entre_au_journal(self):
        """Sans écriture d'ouverture, le compte 512 du journal ne finit pas au solde du relevé : c'est dit, avec le montant qui manque. Avec elle, les deux se rejoignent."""
        complet = self.JOURNAL + "2026-11-12;BQ;BQ2;RELEVE-2026-11;471;x;5,50;\n2026-11-12;BQ;BQ2;RELEVE-2026-11;512;x;;5,50\n"; c, s = self.jouer(journal=complet)
        self.assertEqual(c, 0, s); self.assertIn("compte 512 : 102,50 au journal, 1 102,50 au relevé. Il manque le solde de départ, 1 000,00", s)
        depart = complet + "2026-11-01;AN;AN1;RELEVE-2026-11;512;x;1000,00;\n2026-11-01;AN;AN1;RELEVE-2026-11;471;x;;1000,00\n"; c, s = self.jouer(journal=depart)
        self.assertEqual(c, 0, s); self.assertIn("OK compte 512 : 1 102,50 au journal, comme le relevé", s); self.assertIn("comptes d'attente (47) : solde de -994,50", s)
        self.assertIn("compte 512 : 108,00 au journal, 1 102,50 au relevé, écart de -994,50 à expliquer", self.jouer()[1]); self.assertNotIn("compte 512", self.jouer("--periode", "2026-11")[1])
        go("python3", self.C, "export", self.d); c, s = self.jouer(journal=depart); go("python3", self.C, "export", self.d); self.assertIn("AN\tÀ-nouveaux\tAN1\t20261101\t512", (self.d / "export-comptable.txt").read_text(encoding="utf-8"))
    def test_une_facture_d_un_autre_mois_reste_a_payer(self):
        p = self.PIECES + "K8;k8.txt;2026-10-20;Grossiste;achat;100,00;20,00;120,00;hors période;à compter en octobre\n"; s = self.jouer(pieces=p)[1]; self.assertIn("K8 (Grossiste, 120,00) : hors période et sans règlement trouvé. Encore à payer", s)
        s = self.jouer(pieces=p, rapprochement=self.BANQUE + "2026-11-14;PRLV GROSSISTE;-120,00;K8;rapproché;\n")[1]; self.assertNotIn("sans règlement trouvé", s)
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
    def test_nom_de_projet_avec_une_espace(self):
        """Un chemin complet dans le projet n'est pas coupé à la première espace ; le dossier voisin reste signalé."""
        base = Path(tempfile.mkdtemp(dir="/tmp"))
        for nom in ("Mon projet", "Appli (v2)", "L'atelier"):
            d = base / nom; shutil.move(self.projet(), d); f = d / ".fondateur/03-verification.md"; t = f.read_text(); f.write_text(t + f"\nPreuve : {d}/a.txt, puis {d}/.fondateur/x.png\n")
            with self.subTest(nom): c, s = self.ctl(d); self.assertEqual(c, 0, s); self.assertNotIn("hors du projet", s)
            f.write_text(t + f"\nPreuve : {d} 2/a.png\n"); self.assertIn("hors du projet", self.ctl(d)[1])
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
    def test_formule_et_texte_cite_ne_sont_pas_des_reserves(self):
        """La formule demandée au contrôleur, même écrite dans Preuve, et un message de l'écran cité entre guillemets ne déclenchent pas d'alerte ; une vraie réserve à côté, si."""
        t = "| Critère | Résultat | Preuve |\n|---|---|---|\n"
        c, s = self.ctl(self.projet(rapport=t + "| C1 | réussi | 12 clients affichés |\n| C2 | réussi | non rejoué, réussi sur `6f7ff2d5ef97ad7e` |\n")); self.assertEqual(c, 0, s); self.assertNotIn("réussite commentée", s); self.assertIn("1 critère(s) réussi(s), 0 en échec, 1 non rejoué(s) sur cette version : C2", s)
        for x in ("Message « Votre demande n'a pas été transmise » affiché, aucune requête", "« La liste des clients n'a pas pu être chargée. » s'affiche"):
            c, s = self.ctl(self.projet(rapport=t + f"| C1 | réussi | {x} |\n")); self.assertEqual(c, 0, s); self.assertNotIn("À REVOIR", s, x)
        c, s = self.ctl(self.projet(rapport=t + "| C1 | réussi | « Envoyé » s'affiche ; Safari n'a pas été essayé |\n")); self.assertIn("réussite commentée", s)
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
    def test_empreinte_sans_plan_ni_maquettes(self):
        """PLAN.md, REPRISE.md et maquettes/ changent sans que le produit change : ils ne comptent que s'ils sont seuls, donc livrés pour eux-mêmes."""
        d = Path(tempfile.mkdtemp()); e = lambda: go("python3", F / "scripts/relais.py", "empreinte", d)[1].strip(); (d / "maquettes").mkdir(); (d / "maquettes/a.html").write_text("a"); seule = e()
        (d / "maquettes/a.html").write_text("b"); self.assertNotEqual(e(), seule, "seules, les maquettes sont le livrable"); (d / "PLAN.md").write_text("1"); avec = e(); (d / "PLAN.md").write_text("2"); self.assertNotEqual(e(), avec)
        (d / "app.js").write_text("x"); produit = e(); (d / "maquettes/b.html").write_text("c"); (d / "PLAN.md").write_text("3"); (d / "REPRISE.md").write_text("pour Inès"); self.assertEqual(e(), produit); shutil.rmtree(d / "maquettes"); (d / "PLAN.md").unlink(); (d / "REPRISE.md").unlink(); self.assertEqual(e(), produit); (d / "app.js").write_text("y"); self.assertNotEqual(e(), produit)
class Demandes(unittest.TestCase):
    """Demandes ajoutées en route dans relais.py : un destinataire, une fin, et rien d'oublié à la livraison."""
    R = F / "scripts/relais.py"
    def setUp(self): self.d = Path(tempfile.mkdtemp()); (self.d / "a.txt").write_text("a")
    def r(self, *a, e=""): return go("python3", self.R, a[0], self.d, *a[1:], input=e)
    def texte(self): return (self.d / ".fondateur/demandes.md").read_text()
    def change(self, d):
        """Un fichier du produit change après la demande ; les relais portent sur la nouvelle version."""
        avant = go("python3", self.R, "empreinte", d)[1].strip(); (d / "scan.html").write_text("scan"); apres = go("python3", self.R, "empreinte", d)[1].strip()
        for f in (d / ".fondateur").glob("0*.md"): f.write_text(f.read_text().replace(avant, apres))
    def test_du_message_a_la_fin(self):
        c, s = self.r("demande", e="demande: une palette style Apple\npour: fondateur:designer\ngenre: changement\nlot: 2\n---\ndemande: scanner tout type de colis,\n  avec des références par entreprise\npour: chef-produit et developpeur\ncritere: C7\n")
        self.assertEqual(c, 0, s); self.assertIn("M1 : attendue de designer, lot 2", s); self.assertIn("M2 : attendue de chef-produit, developpeur", s)
        self.assertIn("scanner tout type de colis, avec des références par entreprise", self.texte()); self.assertIn("- Critère : C7", self.texte())
        self.assertIn("M2 : attendue de chef-produit, developpeur ; « scanner", self.r("etat")[1])
        c, s = self.r("suite", "M2", e="par: developpeur\netat: faite\npreuve: scan.html"); self.assertEqual(c, 0, s); self.assertIn("M2 : attendue de chef-produit", s)  # un rôle sur deux
        c, s = self.r("suite", "M2", e="par: chef-produit\netat: faite\npreuve: PLAN.md"); self.assertIn("faite par developpeur, chef-produit", s)
        c, s = self.r("suite", "M1", e="par: PDG\netat: reportée\nraison: après la première version"); self.assertEqual(c, 0, s); self.assertIn("reportée : après la première version", s)
        self.assertIn("rien d'ouvert", self.r("etat")[1])
    def test_refus(self):
        self.assertEqual(self.r("demande", e="demande: x")[0], 2); self.assertEqual(self.r("suite", "M4", e="par: PDG\netat: faite\npreuve: p")[0], 2); self.assertEqual(self.r("suite", e="par: PDG\netat: faite\npreuve: p")[0], 2)
        c, s = self.r("demande", e="demande: combien de temps ?\npour: PDG\ngenre: question"); self.assertEqual(c, 2); self.assertIn("reçoit sa réponse", s); self.assertFalse((self.d / ".fondateur/demandes.md").exists())
        self.r("demande", e="demande: x\npour: designer"); self.assertIn("M1, ajout : designer", self.texte())
        for e, mot in (("par: designer\netat: reportée\nraison: plus tard", "seul le PDG"), ("par: testeur\netat: faite\npreuve: p", "destinée à designer"), ("par: designer\netat: presque\npreuve: p", "faite"), ("par: designer\netat: faite", "preuve")):
            c, s = self.r("suite", "M1", e=e); self.assertEqual(c, 2, e); self.assertIn(mot, s)
        self.r("suite", "M1", e="par: designer\netat: faite\npreuve: p"); c, s = self.r("suite", "M1", e="par: designer\netat: faite\npreuve: q"); self.assertEqual(c, 2); self.assertIn("déjà close", s)
        self.assertEqual(self.r("suite", "M1", e="par: PDG\netat: faite\npreuve: q")[0], 0, "le PDG confirme avec sa preuve"); c, s = self.r("suite", "M1", e="par: PDG\netat: refusée\nraison: r"); self.assertEqual(c, 2); self.assertIn("déjà close", s)
    def test_livraison(self):
        """Une demande sans suite empêche de conclure ; une demande laissée est rappelée, avec sa raison ; un verdict non conforme l'annonce déjà."""
        base = Relais(); d = base.projet(); r = lambda *a, e="": go("python3", self.R, a[0], d, *a[1:], input=e)
        self.assertEqual(base.ctl(d)[0], 0); r("demande", e="demande: exporter en CSV\npour: developpeur\n---\ndemande: une version anglaise\npour: redacteur")
        c, s = base.ctl(d); self.assertEqual(c, 1); self.assertIn("DÉFAUT M1 : demande sans suite, attendue de developpeur : « exporter en CSV »", s)
        r("suite", "M1", e="par: developpeur\netat: faite\npreuve: export.py"); r("suite", "M2", e="par: PDG\netat: refusée\nraison: hors du budget annoncé")
        c, s = base.ctl(d); self.assertEqual(c, 0, s); self.assertIn("À ANNONCER M2, refusée : hors du budget annoncé (« une version anglaise »)", s); self.assertIn("chaîne cohérente", s)
    def test_les_mots_de_la_personne_restent_entiers(self):
        """« Pour : les livreurs » dans le message n'est pas un champ, où que soit « demande: » ; « pour: » écrit par un agent en est un."""
        for e in ("pour: developpeur\ndemande: {}", "demande: {}\npour: developpeur\ngenre: ajout"):
            c, s = self.r("demande", e=e.format("une liste\nPour : les livreurs\nLot : 12 colis par tournée\ncritère : que ça aille vite\nGenre : comme une carte")); self.assertEqual(c, 0, s); self.assertIn("attendue de developpeur", s); self.assertNotIn(", lot", s)
            self.assertIn("- Demande : une liste Pour : les livreurs Lot : 12 colis par tournée critère : que ça aille vite Genre : comme une carte\n", self.texte())
        c, s = self.r("demande", e="demande: scanner\nPour : developpeur et designer\nLot : 3\nCritère : C9 : le code ouvre la fiche"); self.assertIn("M3 : attendue de developpeur, designer, lot 3", s); self.assertIn("- Critère : C9 : le code ouvre la fiche", self.texte())
    def test_role_inconnu(self):
        for nom, mot in (("dev", "developpeur"), ("Design", "designer"), ("chef de produit", "chef-produit"), ("les livreurs", "rôles :")):
            c, s = self.r("demande", e=f"pour: {nom}\ndemande: x"); self.assertEqual(c, 2, nom); self.assertIn("n'est pas un rôle", s); self.assertIn(mot, s)
        self.assertFalse((self.d / ".fondateur/demandes.md").exists()); self.assertEqual(self.r("demande", e="pour: fondateur:chef-produit, Développeur + PDG\ndemande: x")[0], 0); self.assertIn("M1, ajout : chef-produit, developpeur, PDG", self.texte())
    def test_remplacee(self):
        self.r("demande", e="pour: designer\ndemande: un site\n---\ndemande: plutôt une application")
        for etat in ("remplacée", "remplacée par M7", "remplacée par M1"): c, s = self.r("suite", "M1", e=f"par: PDG\netat: {etat}\npreuve: elle a changé d'avis"); self.assertEqual(c, 2, etat); self.assertIn("par quelle demande", s)
        self.assertEqual(self.r("suite", "M1", e="par: designer\netat: remplacée par M2")[0], 2); c, s = self.r("suite", "M1", e="par: PDG\netat: remplacée par M2"); self.assertEqual(c, 0, s); self.assertIn("remplacée : par M2", s)
        self.r("demande", e="pour: designer\ndemande: en bleu"); c, s = self.r("suite", "M2", e="par: PDG\netat: remplacée par M3\npreuve: il a changé d'avis"); self.assertIn("M2 : remplacée : par M3, il a changé d'avis", s)
    def test_faite_mais_controlee(self):
        """« Faite » ne suffit pas : le critère promis, ou la demande elle-même, a une ligne dans le tableau du contrôleur ; ou le PDG conclut avec sa preuve."""
        base = Relais()
        for rapport, conclut, code, mot in (("", 0, 1, "critères sans résultat : C99"), ("| C99 | réussi | scan.html |\n", 0, 0, "chaîne cohérente"), ("| M1 | réussi | scan.html |\n", 0, 0, "chaîne cohérente"), ("| M1 | échec | rien ne s'ouvre |\n", 0, 1, "critère est en échec : M1"), ("", 1, 0, "chaîne cohérente")):
            d = base.projet(rapport="| Critère | Résultat | Preuve |\n|---|---|---|\n| C1 | réussi | vu |\n" + rapport); r = lambda *a, e="": go("python3", self.R, a[0], d, *a[1:], input=e)
            r("demande", e="pour: developpeur\ncritere: C99 : le code ouvre la fiche\ndemande: scanner"); r("suite", "M1", e=f"par: {'PDG' if conclut else 'developpeur'}\netat: faite\npreuve: scan.html")
            with self.subTest(rapport=rapport, conclut=conclut): c, s = base.ctl(d); self.assertEqual(c, code, s); self.assertIn(mot, s)
        d = base.projet(); r = lambda *a, e="": go("python3", self.R, a[0], d, *a[1:], input=e); r("demande", e="pour: developpeur\ndemande: scanner"); r("suite", "M1", e="par: developpeur\netat: faite\npreuve: scan.html"); self.change(d)
        c, s = base.ctl(d); self.assertEqual(c, 0, s); self.assertIn("À REVOIR M1 : demande faite, mais aucun contrôle ne la cite", s); self.assertIn("mais 1 point(s) à régler", s)
    def test_preuve_creuse(self):
        """« ok » ou « c'est bon » ne dit pas où cela se voit ; un fichier, un écran ou une commande, si."""
        self.r("demande", e="pour: developpeur\ndemande: scanner")
        for creuse in ("ok", "C'est bon", "fait, tout marche", "Vérifié !", "RAS"): c, s = self.r("suite", "M1", e=f"par: PDG\netat: faite\npreuve: {creuse}"); self.assertEqual(c, 2, creuse); self.assertIn("ne montre rien", s)
        self.assertEqual(self.r("suite", "M1", e="par: developpeur\netat: faite\npreuve: scan.html")[0], 0)
    def test_faite_sans_rien_changer(self):
        """Une demande « faite » alors que les fichiers sont ceux d'avant est signalée, même rattachée à un critère déjà réussi ; dès qu'un fichier change, non."""
        base = Relais(); d = base.projet(); r = lambda *a, e="": go("python3", self.R, a[0], d, *a[1:], input=e); r("demande", e="pour: developpeur\ncritere: C1 : le code ouvre la fiche\ndemande: scanner"); self.assertRegex((d / ".fondateur/demandes.md").read_text(), r"- Fichiers avant : \w{12}")
        c, s = r("suite", "M1", e="par: developpeur\netat: faite\npreuve: src/scan.html"); self.assertEqual(c, 0, s); c, s = base.ctl(d); self.assertIn("À REVOIR M1 : dite faite, mais aucun fichier n'a changé", s); self.assertIn("mais 1 point(s) à régler", s)
        r("suite", "M1", e="par: PDG\netat: faite\npreuve: déjà tenu, essai de C1 rejoué"); c, s = base.ctl(d); self.assertNotIn("dite faite", s); self.assertIn("chaîne cohérente\n", s)
        d = base.projet(); r = lambda *a, e="": go("python3", self.R, a[0], d, *a[1:], input=e); r("demande", e="pour: developpeur\ncritere: C1 : le code ouvre la fiche\ndemande: scanner"); r("suite", "M1", e="par: developpeur\netat: faite\npreuve: scan.html"); self.change(d); c, s = base.ctl(d); self.assertEqual(c, 0, s); self.assertIn("chaîne cohérente\n", s)
    def test_role_sans_commandes(self):
        """Un rôle qui n'a pas de terminal annonce la demande dans sa note : elle compte. « Faite en partie » ou la note d'un autre rôle, non."""
        self.r("demande", e="pour: designer\ndemande: style Apple\n---\npour: designer, developpeur\ndemande: thème sombre\n---\npour: juriste\ndemande: mentions"); lots = self.d / ".fondateur/lots"; lots.mkdir()
        (lots / "2-designer.md").write_text("---\nrole: designer\nstatut: pret\n---\n## Résultats\n- **M1** : faite, maquettes/a.html\n| M2 | faite | tokens.css |\nM3 : faite, voir ailleurs\n"); (lots / "3-juriste.md").write_text("---\nrole: juriste\nstatut: pret\n---\nM3 : faite en partie\n")
        s = self.r("etat")[1]; self.assertIn("M1 (ajout, pour designer) : faite par designer", s); self.assertIn("M2 (ajout, pour designer, developpeur) : attendue de developpeur", s); self.assertIn("M3 (ajout, pour juriste) : attendue de juriste", s)
    def test_un_mot_connu_dans_un_constat(self):
        """« Demande : » ou « Pour : » au début d'une ligne de constat reste du texte ; « raison » dans une demande tient lieu de preuve."""
        c, s = self.r("constat", e="de: testeur\na: developpeur\ngravite: mineur\nconstat: le formulaire affiche\nDemande : envoyée\nPour : Léa\npreuve: capture\ncorrection: retirer")
        self.assertEqual(c, 0, s); self.assertIn("affiche Demande : envoyée Pour : Léa", (self.d / ".fondateur/corrections.md").read_text())
    def test_ecritures_simultanees(self):
        p = [subprocess.Popen(["python3", self.R, "demande", self.d], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) for _ in range(8)]
        for i, x in enumerate(p): x.stdin.write(f"demande: d{i}\npour: designer"); x.stdin.close()
        for x in p: x.wait(30); x.stdout.close()
        self.assertEqual(len(re.findall(r"(?m)^## M\d", self.texte())), 8); self.assertEqual({f"M{i}" for i in range(1, 9)}, set(re.findall(r"(?m)^## (M\d)", self.texte())))
    def test_faite_en_partie_reste_ouverte(self):
        """« Faite en partie » n'est pas « faite » : la demande reste ouverte, et le refus le dit."""
        self.r("demande", e="pour: developpeur\ndemande: scanner")
        for etat in ("faite en partie", "faite à moitié", "fait ? non, pas encore", "faite, sauf le lot abîmé"): c, s = self.r("suite", "M1", e=f"par: developpeur\netat: {etat}\npreuve: scan.html"); self.assertEqual(c, 2, etat); self.assertIn("elle reste ouverte", s)
        self.assertIn("attendue de developpeur", self.r("etat")[1]); self.assertEqual(self.r("suite", "M1", e="par: developpeur\netat: **Faite.**\npreuve: scan.html")[0], 0)
    def test_remplacee_sans_tourner_en_rond(self):
        """Revenir à un ancien choix est une nouvelle demande : deux demandes ne se remplacent pas l'une l'autre."""
        self.r("demande", e="pour: designer\ndemande: tout en bleu\n---\ndemande: non, en vert"); self.assertEqual(self.r("suite", "M1", e="par: PDG\netat: remplacée par la M2\npreuve: elle a changé d'avis")[0], 0)
        c, s = self.r("suite", "M2", e="par: PDG\netat: remplacée par M1"); self.assertEqual(c, 2, s); self.assertIn("même pour revenir à un choix ancien", s); self.assertIn("M2 (ajout, pour designer) : attendue", self.r("etat")[1])
    def test_mots_de_telephone(self):
        """« lot: 12 colis », tapé sans espace sur un téléphone, reste dans la demande ; « lot: 2 » écrit par un agent est un champ."""
        c, s = self.r("demande", e="pour: developpeur\ndemande: une fiche par tournée avec\nlot: 12 colis au plus\ncritère: le poids d abord\ngenre: comme Vinted\nlot: 2"); self.assertEqual(c, 0, s); self.assertIn("attendue de developpeur, lot 2", s)
        self.assertIn("- Demande : une fiche par tournée avec lot: 12 colis au plus critère: le poids d abord genre: comme Vinted\n", self.texte())
    def test_dossier_recu_piege(self):
        """Un lien posé dans le dossier reçu ne mène pas l'écriture ailleurs, et rien n'est lu à travers lui."""
        for nom in (".demandes.nouveau", "demandes.md", ".demandes.verrou"):
            d = Path(tempfile.mkdtemp()); (d / "recu/.fondateur").mkdir(parents=True); (d / "perso").write_text("à moi"); os.symlink(d / "perso", d / "recu/.fondateur" / nom)
            with self.subTest(nom): c, s = go("python3", self.R, "demande", d / "recu", input="pour: designer\ndemande: x"); self.assertEqual(c, 2, s); self.assertIn("est un lien vers", s); self.assertEqual((d / "perso").read_text(), "à moi")
        d = Path(tempfile.mkdtemp()); (d / "recu").mkdir(); (d / "ailleurs").mkdir(); os.symlink(d / "ailleurs", d / "recu/.fondateur"); self.assertEqual(go("python3", self.R, "demande", d / "recu", input="pour: designer\ndemande: x")[0], 2); self.assertEqual(list((d / "ailleurs").iterdir()), [])
    def test_entree_et_sortie_sous_windows(self):
        """Windows donne des flux en cp1252 : les accents restent justes, et « → » s'affiche."""
        w = {"env": {**os.environ, "PYTHONIOENCODING": "cp1252"}, "encoding": "utf-8"}; e = "pour: developpeur\ndemande: un système de scan pour « tout colis », même abîmé"
        c, s = go("python3", self.R, "demande", self.d, input=e, **w); self.assertEqual(c, 0, s); self.assertIn("système de scan pour « tout colis », même abîmé", (self.d / ".fondateur/demandes.md").read_text(encoding="utf-8")); self.assertIn("même abîmé", go("python3", self.R, "etat", self.d, **w)[1])
        go("python3", self.R, "constat", self.d, input=Suivi.C, **w); go("python3", self.R, "reponse", self.d, "D1", input="par: developpeur\ncorrection: signe", **w); c, s = go("python3", self.R, "rejeu", self.d, "D1", input="par: verificateur\nresultat: réussi\npreuve: rend 4 310,00", **w); self.assertEqual(c, 0, s)
        t = Path(tempfile.mkdtemp()) / "a.csv"; t.write_text("ville;n\nŁódź;2\n", encoding="utf-8"); c, s = go("python3", F / "scripts/tableau.py", "agrege", t, "--groupe", "ville", "--valeur", "n", **w); self.assertEqual(c, 0, s); self.assertIn("Łódź", s)
    @unittest.skipIf(not hasattr(os, "geteuid") or os.geteuid() == 0 and not shutil.which("setpriv"), "il faut un compte sans privilège")
    def test_dossier_illisible(self):
        """La base d'un conteneur, illisible, est nommée ; la demande est enregistrée quand même."""
        d = Path(tempfile.mkdtemp()); os.chmod(d, 0o777); (d / "a.txt").write_text("a"); (d / "pg").mkdir(); (d / ".fondateur").mkdir(); os.chmod(d / ".fondateur", 0o777); os.chmod(d / "pg", 0o000)
        seul = ["setpriv", "--reuid=65534", "--regid=65534", "--clear-groups"] if os.geteuid() == 0 else []; sac = Path(tempfile.mkdtemp()); os.chmod(sac, 0o755); shutil.copytree(F / "agents", sac / "agents"); (sac / "scripts").mkdir(); shutil.copy(self.R, sac / "scripts")
        if go(*seul, sys.executable, "-I", "-c", "pass")[0]: os.chmod(d / "pg", 0o700); self.skipTest("ce Python ne se lance pas depuis un autre compte")
        try: c, s = go(*seul, sys.executable, "-I", "-B", sac / "scripts/relais.py", "demande", d, input="pour: developpeur\ndemande: scanner"); self.assertEqual(c, 0, s); self.assertIn("ATTENTION dossier illisible, hors de l'empreinte", s); self.assertIn("M1 : attendue de developpeur", s)
        finally: os.chmod(d / "pg", 0o700)
class Comparer(unittest.TestCase):
    """comparer.py : plusieurs maquettes dans une page, sans rien laisser passer d'une ressource extérieure."""
    R = F / "scripts/comparer.py"
    M = '<!doctype html><html lang="{}"><head><meta name="viewport" content="width=device-width"><title>{}</title><meta name="description" content="{}"></head><body><p title="l\'essai">{}</p></body></html>'
    def dossier(self, **f):
        d = Path(tempfile.mkdtemp())
        for n, t in f.items(): (d / f"{n}.html").write_text(t, encoding="utf-8")
        return d
    def test_page(self):
        d = self.dossier(a=self.M.format("fr", "La question", "Un champ.", "<b>\"A\" &amp; B</b>"), b=self.M.format("fr", "Le plan", "Tout voir.", "b"), consigne="pas une maquette")
        c, s = go("python3", self.R, d); self.assertEqual(c, 0, s); self.assertIn("2 styles, A « La question », B « Le plan »", s); t = (d / "comparer.html").read_text(encoding="utf-8")
        self.assertIn("Deux styles à comparer", t); self.assertEqual(t.count("<iframe"), 2); self.assertIn('sandbox="allow-scripts allow-forms"', t); self.assertNotIn("allow-same-origin", t); self.assertIn("&lt;b&gt;&quot;A&quot; &amp;amp; B&lt;/b&gt;", t); self.assertNotIn("pas une maquette", t)
    def test_defauts(self):
        d = self.dossier(a='<html><head><link rel="stylesheet" href="https://exemple.invalid/x.css"></head><body style="background:url(fond.png)"><img src="photo.jpg"></body></html>', b=self.M.format("en", "Plan", "See all.", "b"))
        c, s = go("python3", self.R, d); self.assertEqual(c, 1)
        for mot in ("<title> absent", "description", "viewport", "x.css", "photo.jpg", "fond.png"): self.assertIn(mot, s)
        self.assertIn("Two styles to compare", (d / "comparer.html").read_text(encoding="utf-8"))
    def test_une_seule_maquette(self):
        d = self.dossier(a=self.M.format("fr", "A", "a", "a")); self.assertEqual(go("python3", self.R, d)[0], 2); self.assertFalse((d / "comparer.html").exists()); self.assertEqual(go("python3", self.R, d / "absent")[0], 2)
    def test_titre_choisi(self):
        d = self.dossier(a=self.M.format("fr", "A", "a", "a"), b=self.M.format("fr", "B", "b", "b")); go("python3", self.R, d, "--titre", "Mes <colis>", "--ordinateur"); t = (d / "comparer.html").read_text(encoding="utf-8")
        self.assertIn("<h1>Mes &lt;colis&gt;</h1>", t); self.assertIn("let vue = [1280,800]", t)
    def test_ressources_de_toutes_sortes(self):
        """Un module, un appel ou une image à plusieurs tailles viennent aussi d'ailleurs ; un lien ordinaire, non."""
        X = "https://cdn.example.net/"; ailleurs = {"srcset": f'<img srcset="{X}a.png 1x">', "poster": f'<video poster="{X}b.png"></video>', "image": f'<svg><image href="{X}c.png"/></svg>', "import": f'<script type="module">import {{ x }} from "{X}d.js"</script>', "fetch": f"<script>fetch('{X}e.json')</script>"}
        for nom, corps in ailleurs.items():
            with self.subTest(nom): c, s = go("python3", self.R, self.dossier(a=self.M.format("fr", "A", "a", corps), b=self.M.format("fr", "B", "b", "b"))); self.assertEqual(c, 1, nom); self.assertIn("ressource extérieure au fichier, à intégrer : https://cdn.example.net/", s)
        self.assertEqual(go("python3", self.R, self.dossier(a=self.M.format("fr", "A", "a", f'<a href="{X}">Voir</a><svg xmlns="http://www.w3.org/2000/svg"></svg>'), b=self.M.format("fr", "B", "b", "b")))[0], 0)
    def test_dossier_recu_piege(self):
        """Une lettre qui est un lien n'est pas lue ; la page n'écrase pas le fichier où mènerait un lien."""
        d = self.dossier(a=self.M.format("fr", "A", "a", "a"), b=self.M.format("fr", "B", "b", "b")); p = Path(tempfile.mkdtemp()); (p / "cle").write_text("CLE PRIVEE"); (p / "rapport.html").write_text("à moi"); os.symlink(p / "cle", d / "c.html"); os.symlink(p / "rapport.html", d / "comparer.html")
        c, s = go("python3", self.R, d); self.assertEqual(c, 0, s); self.assertIn("2 styles", s); self.assertNotIn("CLE PRIVEE", (d / "comparer.html").read_text()); self.assertEqual((p / "rapport.html").read_text(), "à moi"); self.assertFalse((d / "comparer.html").is_symlink())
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
        (l / "1-redacteur.md").write_text(n.format("redacteur", "aucun")); v.write_text(n.format("relecteur", "| Défaut | Gravité |\n|---|---|\n| V1 | grave | condition ambiguë |\n| V2 | mineur | date |\n\n- C1, mineur : ce critère n'est pas un défaut")); self.assertEqual(vu(), 1); self.assertIn("nomme V1, V2, absents", self.r("controle")[1])
    def test_lots_sans_numero_et_relecteur_final(self):
        """Des lots nommés A et B ne sont pas lus : le contrôle le dit au lieu d'annoncer une chaîne cohérente. Un relecteur placé au dernier lot rend le rapport final."""
        l = self.d / ".fondateur/lots"; l.mkdir(parents=True); note = "---\nrole: {}\nexecution: agent\nentrees: a\nstatut: pret\n---\n" + "".join(f"## {x}\naucune\n" for x in ("Périmètre", "Données", "Résultats", "Preuves", "Dépendances", "Corrections")); vu = lambda: self.r("controle")[1]
        (l / "A-developpeur.md").write_text(note.format("developpeur")); self.assertIn("lots/A-developpeur.md : nom sans numéro de lot", vu())
        (l / "A-developpeur.md").rename(l / "1-redacteur.md"); self.assertNotIn("nom sans numéro", vu())
        c = self.d / ".fondateur/00-cadrage.md"; t = "| Lot | Rôle | Livrable |\n|---|---|---|\n| 1 | redacteur | page |\n| 2 | relecteur | relecture |\n"; c.write_text(t); self.assertIn("lot 2 (relecteur) : aucune note", vu())
        (self.d / ".fondateur/03-verification.md").write_text("---\nrole: relecteur\n---\n"); self.assertNotIn("aucune note", vu())
        c.write_text(t + "| 3 | verificateur | contrôle |\n"); self.assertIn("lot 2 (relecteur) : aucune note", vu())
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
    def test_reussi_en_partie_est_un_echec(self):
        self.r("constat", e=self.C); self.r("reponse", "D1", e="par: developpeur\ncorrection: signe")
        c, s = self.r("rejeu", "D1", e="par: testeur\nresultat: réussi en partie, les avoirs restent faux\npreuve: python3 total.py"); self.assertEqual(c, 2, s); self.assertIn("réussi en partie est un échec", s); self.assertEqual(self.r("rejeu", "D1", e="par: testeur\nresultat: Réussi.\npreuve: python3 total.py")[0], 0)
    def test_rien_ne_se_perd_dans_un_constat(self):
        """« Résultat : 4 550 » ou « Raison : … » dans une preuve reste sous les yeux de celui qui corrige."""
        c, s = self.r("constat", e="de: testeur\na: developpeur\ngravite: grave\nconstat: total faux\npreuve: python3 total.py\nAttendu : 4 310,00\nRésultat : 4 550,00\nRaison : le signe des avoirs\ncorrection: appliquer le signe")
        self.assertEqual(c, 0, s); self.assertIn("- Preuve : python3 total.py Attendu : 4 310,00 Résultat : 4 550,00 Raison : le signe des avoirs\n", self.texte()); self.assertIn("- Correction proposée : appliquer le signe", self.texte())
    def test_lots_ecrits_autrement(self):
        for ecrit in ("1", "Lot 1", "L1", "1a", "**1**", "n° 1"):
            d = Path(tempfile.mkdtemp()); (d / ".fondateur").mkdir(); (d / ".fondateur/00-cadrage.md").write_text(f"| Lot | Exécutant | Contrôleur | Après |\n|---|---|---|---|\n| {ecrit} | developpeur | testeur | - |\n| {ecrit.replace('1', '2')} | redacteur | relecteur | {ecrit} |\n")
            with self.subTest(ecrit): s = go("python3", self.R, "etat", d)[1]; self.assertIn("lot 1 : obtenir la note de developpeur", s); self.assertNotIn("lot 2 : obtenir la note", s)
class Retouche(unittest.TestCase):
    """La fenêtre de retouche : ce qui s'écrit dans le code, ce qui est refusé, et qui peut parler au programme."""
    R = F / "scripts/retoucher.py"
    PAGE = """<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>Fleurs de Brume : accueil</title>
<link rel="stylesheet" href="style.css"></head>
<body>
  <header><img src="img/logo.png" alt="Logo" width="40" height="40"> Fleurs de Brume</header>
  <h1>Des fleurs <em>fraîches</em> &amp; locales</h1>
  <p class="intro">Livrées le jour même.</p>
  <a class="bouton" href="tel:+33600000000">Commander</a>
  <ul><li>Roses</li><li>Pivoines</li></ul>
  <script src="app.js"></script>
</body></html>
"""
    CSS = ":root { --rose: #c2185b; --marge: 24px }\n.bouton { background: var(--rose); color: #fff; font: 600 1.1rem/1.4 Georgia }\n@media (prefers-color-scheme: dark) { :root { --rose: #f06292 } }\n"
    JS = "const n = 3;\ndocument.title = 'Bouquets';\ndocument.querySelector('.intro').insertAdjacentHTML('afterend', `<p id=\"c\">Il reste ${n} bouquets aujourd'hui.</p>`);\nconst nom = \"L'atelier\";\n"
    PNG = bytes.fromhex("89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000d49444154789c6360000002000001e221bc330000000049454e44ae426082")
    def module(self):
        import importlib.util
        s = importlib.util.spec_from_file_location("retoucher", self.R); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
    def projet(self, **plus):
        d = Path(tempfile.mkdtemp()).resolve(); (d / "img").mkdir()
        for n, t in {"index.html": self.PAGE, "style.css": self.CSS, "app.js": self.JS, "img/logo.png": self.PNG, **{k.replace("__", "/"): v for k, v in plus.items()}}.items():
            (d / n).parent.mkdir(parents=True, exist_ok=True); (d / n).write_bytes(t if isinstance(t, bytes) else t.encode())
        return d
    def atelier(self, d): m = self.module(); return m, m.Atelier(d)
    def texte(self, a, texte, balise="p", **plus):
        """Ce que fait la fenêtre : elle demande où se trouve un texte, puis l'écrit."""
        e = next((e for e in a.elements(a.page) if any(" ".join(a.lire(a.page)[0][x:y].split()) == texte for x, y in e.textes)), None)
        i = next((i for i, (x, y) in enumerate(e.textes) if " ".join(a.lire(a.page)[0][x:y].split()) == texte), 0) if e else 0
        return a.quoi({"page": "/index.html", "structure": a.structure(a.page), "n": e.n if e else None, "balise": balise, "id": "", "classes": [], "genre": "texte", "textes": [{"n": e.n if e else None, "i": i, "texte": texte, "balise": balise, "id": "", "classes": [], "genre": "texte"}], "attributs": {}, "lien": None, "image": None, **plus})["champs"][0]
    def test_texte_ecrit_au_bon_endroit(self):
        d = self.projet(); m, a = self.atelier(d); c = self.texte(a, "Livrées le jour même.")
        a.ecrire_champ({"cle": c["cle"], "valeur": "Livrées <vite> & « bien »"})
        self.assertEqual((d / "index.html").read_text(), self.PAGE.replace("Livrées le jour même.", "Livrées &lt;vite&gt; &amp; « bien »"))
        a.annuler(-1); self.assertEqual((d / "index.html").read_text(), self.PAGE); a.annuler(1); self.assertIn("&lt;vite&gt;", (d / "index.html").read_text())
        with self.assertRaises(m.Refus): a.ecrire_champ({"cle": c["cle"], "valeur": "  "})
        self.assertEqual((d / ".fondateur/retouches/avant/index.html").read_text(), self.PAGE); self.assertIn("Livrées le jour même.", (d / ".fondateur/retouches/bilan.md").read_text())
    def test_texte_du_programme(self):
        d = self.projet(); m, a = self.atelier(d); c = self.texte(a, "Il reste 3 bouquets aujourd'hui."); self.assertIsNone(c["cle"]); self.assertEqual([p.get("calcule") or p["valeur"] for p in c["parts"]], ["Il reste", "3", "bouquets aujourd'hui."])
        a.ecrire_champ({"cle": c["parts"][2]["cle"], "valeur": "bouquets `ce soir` à ${prix}"}); js = (d / "app.js").read_text(); self.assertIn("Il reste ${n} bouquets \\`ce soir\\` à \\${prix}</p>`", js)
        c = self.texte(a, "L'atelier"); a.ecrire_champ({"cle": c["cle"], "valeur": 'Chez "Lou" \\ fils'}); self.assertIn(r'const nom = "Chez \"Lou\" \\ fils";', (d / "app.js").read_text())
        with self.assertRaises(m.Refus): a.ecrire_champ({"cle": c["cle"], "valeur": "<img src=x onerror=alert(1)>"})
        if shutil.which("node"): self.assertEqual(go("node", "--check", d / "app.js")[0], 0)
    def test_lecture_des_langages(self):
        """Ce qui se voit à l'écran est trouvé dans le code, quel que soit le langage ; « • » tient la place d'une valeur calculée."""
        m = self.module(); lire = lambda n, t: {" ".join((p.texte if not p.parts else "".join("•" if x is None else x[2] for x in p.parts)).split()) for p in m.passages(n, t)}
        for nom, code, attendus, absents in (
            ("a.tsx", "const [n, setN] = useState<string | null>(null), id = <T,>(x: T) => x;\nfunction f<T extends object>(a: Array<Map<string, number>>) { return a.length < 3 && a.length > 1 ? g(a) : h; }\nconst re = /<b>'\"`{/g, x = a / 2 / n;\nexport default () => (\n <>\n  {/* L'avis <b>caché</b> */}\n  <h1 className={cx('t')} title=\"Aide & plus\" onClick={() => { if (n < 3) setN('x'); }}>L'été, c'est {user.nom} !</h1>\n  {n && n.length > 2 ? <p>Il reste {n} place{n > 1 ? 's' : ''}.</p> : <p>Complet</p>}\n  {[1].map(i => <li key={i}>Numéro {i}</li>)}\n  <Carte titre=\"Révision\" className=\"grande carte\" />\n </>\n);", {"Aide & plus", "L'été, c'est • !", "Il reste • place•.", "Complet", "Numéro •", "Révision"}, {"caché", "grande carte", "avis"}),
            ("b.svelte", "<script>const t = \"L'heure\";</script><button on:click={() => { n = n > 3 ? 0 : n + 1 }}>Cliquer {n} fois</button>{#if n > 2}<p>Trop !</p>{/if}<Carte titre=\"Vélo\" on:x={e => f(e)} />", {"L'heure", "Cliquer • fois", "Trop !", "Vélo"}, set()),
            ("c.vue", "<template><h2 @click=\"n > 3 ? f() : g()\">Bonjour {{ nom }}</h2></template><script setup>const m = 'Salut à tous';</script>", {"Bonjour •", "Salut à tous"}, set()),
            ("d.astro", "---\nconst t = \"Le garage\";\n---\n<p>Ouvert</p>{liste.map(x => <li>Prix {x.prix} €</li>)}", {"Le garage", "Ouvert", "Prix • €"}, set()),
            ("e.php", "<?php $a = \"x > y\"; ?><h1>Accueil</h1><p>Bonjour <?= $nom ?> et merci</p>", {"Accueil", "Bonjour • et merci"}, set()),
            ("f.js", "el.innerHTML = '<h2>Panier</h2><p>' + n + ' articles</p>'; const c = b / 2, d = \"d'accord\", s = `Total : ${x > 1 ? `${x} colis` : 'un colis'} ici`;", {"Panier", "articles", "d'accord", "• colis", "un colis", "Total : • ici"}, set())):
            with self.subTest(nom): t = lire(nom, code); self.assertLessEqual(attendus, t); self.assertFalse(absents & t, t)
    def test_couleur_taille_police(self):
        d = self.projet(); m, a = self.atelier(d); s = a.style("index.html"); v = {(x["nom"], bool(x["conditions"])): x for x in s["variables"]}
        a.ecrire_champ({"cle": v["--rose", False]["cle"], "valeur": "#0a5a8c"}); css = (d / "style.css").read_text(); self.assertIn("--rose: #0a5a8c; --marge: 24px", css); self.assertIn(":root { --rose: #f06292 }", css)
        p = next(p for r in s["regles"] if r["selecteur"] == ".bouton" for n, p in r["proprietes"].items() if n in ("font", "font-size")); a.ecrire_champ({"cle": p["cle"], "facteur": 2}); self.assertIn("font: 600 2.2rem/1.4 Georgia", (d / "style.css").read_text())
        for faux in ("rouge", "#12", "#0a5a8c; } body { display: none", "url(x)"):
            with self.subTest(faux), self.assertRaises(m.Refus): a.ecrire_champ({"cle": v["--rose", False]["cle"], "valeur": faux})
    def test_couleur_ici_puis_comme_partout(self):
        d = self.projet(); _, a = self.atelier(d); e = next(e for e in a.elements("index.html") if e.balise == "h1"); q = {"page": "/index.html", "structure": a.structure("index.html"), "n": e.n, "propriete": "color"}
        a.style_ici({**q, "valeur": "#112233"}); self.assertIn('<h1 style="color: #112233">', (d / "index.html").read_text()); a.style_ici({**q, "valeur": ""}); self.assertEqual((d / "index.html").read_text(), self.PAGE)
    def test_nom_partout(self):
        d = self.projet(**{"autre.html": "<title>Contact : Fleurs de Brume</title><p>Écrire à fleurs de brume.</p>", "manifest.webmanifest": '{"name": "Fleurs de Brume", "start_url": "/fleurs-de-brume/"}', "README.md": "# Fleurs de Brume\n"}); _, a = self.atelier(d)
        n = a.renommer("Fleurs de Brume", "Chez Lou", True)["nombre"]; self.assertEqual((d / "index.html").read_text(), self.PAGE); r = a.renommer("Fleurs de Brume", "Chez Lou", False); self.assertTrue(r["fait"]); self.assertEqual(r["nombre"], n)
        self.assertNotIn("Fleurs de Brume", (d / "index.html").read_text()); self.assertEqual(json.loads((d / "manifest.webmanifest").read_text()), {"name": "Chez Lou", "start_url": "/fleurs-de-brume/"}); self.assertIn("Contact : Chez Lou", (d / "autre.html").read_text())
        a.annuler(-1); self.assertEqual((d / "index.html").read_text(), self.PAGE)
    def test_image(self):
        d = self.projet(); m, a = self.atelier(d); e = next(e for e in a.elements("index.html") if e.balise == "img"); x, y, g = e.attributs["src"]; cle = a.poser("index.html", x, y, "attribut" + g, "attribut:src")
        a.image({"cle": cle, "nom": "Photo d'été.PNG", "largeur": 400, "hauteur": 200}, self.PNG + b"x"); self.assertIn('<img src="img/photo-d-ete.png" alt="Logo" width="40" height="20">', (d / "index.html").read_text()); self.assertEqual((d / "img/photo-d-ete.png").read_bytes(), self.PNG + b"x"); self.assertTrue((d / "img/logo.png").exists())
        for faux in (b"MZ programme", b"<svg xmlns='http://www.w3.org/2000/svg'><script>1</script></svg>", b"<svg onload='x()'></svg>", b""):
            with self.subTest(faux[:12]), self.assertRaises(m.Refus): a.image({"cle": cle, "nom": "x.png"}, faux)
        a.annuler(-1); self.assertEqual((d / "index.html").read_text(), self.PAGE)
    def test_image_importee_par_le_code(self):
        svg = '<svg xmlns="http://www.w3.org/2000/svg">\n  <circle r="2"/>\n</svg>'; d = self.projet(**{"src__App.jsx": "import logo from './logo.svg';\nexport const App = () => <div><img src={logo} alt=\"Logo\" width={40} height={40} /><img src=\"/vue.png\" width=\"80\" height=\"60\" /></div>;\n", "src__logo.svg": svg, "public__vue.png": self.PNG}); m, a = self.atelier(d); a.adresse = "http://127.0.0.1:1"
        for vue, nom in (("/src/logo.svg?t=17", "./logo.svg"), ("data:image/svg+xml,%3csvg%20xmlns='http://www.w3.org/2000/svg'%3e%3ccircle%20r='2'/%3e%3c/svg%3e", "./logo.svg"), ("/_next/image?url=%2Fvue.png&w=640&q=75", "/vue.png"), ("/assets/vue-Bx81kQz2.png", "/vue.png")):
            with self.subTest(vue): x = a.adresse_dans_le_code(None, {"valeur": vue}, "attribut:src", {}); p, t = a.place(x["cle"]); self.assertEqual(t[p.debut:p.fin], nom)
        for vue, attendu in (("/src/logo.svg", ("import logo from './photo.png';", 'src={logo} alt="Logo" width={40} height={20}')), ("/vue.png", ('src="/photo.png" width="80" height="40"',))):
            a.image({"cle": a.adresse_dans_le_code(None, {"valeur": vue}, "attribut:src", {})["cle"], "nom": "photo.png", "largeur": 200, "hauteur": 100}, self.PNG)
            for x in attendu: self.assertIn(x, (d / "src/App.jsx").read_text())
        self.assertTrue((d / "src/photo.png").exists() and (d / "public/photo.png").exists())
    def test_image_d_un_gabarit(self):
        """Vue, Svelte, Astro : l'adresse de l'image est écrite dans une balise du gabarit."""
        for nom, code in (("src/App.vue", "<template><main><img src=\"/logo.png\" alt=\"Logo\"></main></template>"), ("src/App.svelte", "<main><img src='/logo.png' alt='Logo' /></main>"), ("src/pages/index.astro", "---\nconst x = 1;\n---\n<main><img src=\"/logo.png\" alt=\"Logo\" /></main>")):
            with self.subTest(nom):
                d = Path(tempfile.mkdtemp()).resolve(); (d / nom).parent.mkdir(parents=True); (d / nom).write_text(code); (d / "public").mkdir(); (d / "public/logo.png").write_bytes(self.PNG); m = self.module(); a = m.Atelier(d, None, "http://127.0.0.1:9")
                c = a.quoi({"page": "/", "balise": "img", "image": {"valeur": "/logo.png"}})["image"]
                self.assertTrue(c["cle"], c); self.assertEqual(c["ou"][0], nom)
                a.image({"cle": c["cle"], "nom": "ruche.png"}, self.PNG); self.assertIn("/ruche.png", (d / nom).read_text()); self.assertTrue((d / "public/ruche.png").is_file())
    def test_valeurs_des_donnees(self):
        """Un prix ou un nom rangé dans les données du programme se change là, quand une seule fiche peut l'avoir donné."""
        code = "const pots = [\n  { nom: 'Acacia', prix: 8, stock: 12 },\n  { nom: 'Châtaignier', prix: 9.5, stock: 9 },\n];\nconst stages = [{ titre: 'Poterie du samedi', tarif: 4500, duree: 45 }, { titre: 'Poterie du soir', tarif: 1200 }];\nconst vieux = [{ nom: 'Tilleul', prix: 7 }, { nom: 'Tilleul', prix: 7 }];\nexport default () => <ul>{pots.map(p => <li>{p.nom} : {p.prix} €</li>)}</ul>;\n"
        d = self.projet(**{"src__App.jsx": code}); m = self.module(); a = m.Atelier(d, None, "http://127.0.0.1:9"); (d / "app.js").unlink()
        voir = lambda t, autour="": a.champ_texte(None, {"texte": t, "autour": autour}, {}); morceaux = lambda c: ["cle" in p and p["valeur"] or p["calcule"] for p in c.get("parts") or []]
        for t, autour, attendu in (("Acacia : 8 €", "", ["Acacia", " : ", "8", " €"]), ("Châtaignier : 9,50 €", "", ["Châtaignier", " : ", "9,50", " €"]), ("Acacia : 8 €", "Acacia : 8 € Châtaignier : 9,5 €", ["Acacia", " : ", "8", " €"]), ("8 €", "Acacia 8 €", ["8", " €"]), ("12,00 €", "Poterie du soir 12,00 €", ["12,00", " €"]),
                                   ("8 €", "", []), ("45,00 €", "Poterie du samedi 45,00 €", []), ("Tilleul : 7 €", "", []), ("3 pots en tout", "3 pots en tout", [])):
            with self.subTest(t + autour): self.assertEqual(morceaux(voir(t, autour)), attendu)
        ecrire = lambda c, i, v: a.ecrire_champ({"cle": c["parts"][i]["cle"], "valeur": v})
        c = voir("Acacia : 8 €"); ecrire(c, 0, "Miel d'acacia"); ecrire(c, 2, "8,90"); s = voir("12,00 €", "Poterie du soir 12,00 €"); ecrire(s, 0, "13,5")
        t = (d / "src/App.jsx").read_text(); self.assertIn(r"{ nom: 'Miel d\'acacia', prix: 8.90, stock: 12 }", t); self.assertIn("tarif: 1350 }", t); self.assertIn("« 12,00 » → « 13,5 »", (d / ".fondateur/retouches/bilan.md").read_text())
        for faux in ("douze", "8 €", "1.23456", "-3", "", "1e5"):
            with self.subTest(faux), self.assertRaises(m.Refus): ecrire(c, 2, faux)
        for _ in range(3): a.annuler(-1)
        self.assertEqual((d / "src/App.jsx").read_text(), code)
    def test_phrase_a_trous_et_donnees(self):
        """La phrase vient du programme, ce qui la remplit vient des données : tout se change, à deux endroits du code."""
        code = "const pots = [\n  { nom: 'Acacia', stock: 12 },\n  { nom: 'Tilleul (corsé) }', stock: 9 }, // { pas un objet\n];\nconst vue = pots.map(p => `<p>${p.nom} : ${p.stock} pots</p>`).join('');\nconst total = n + ' en tout';\n"
        d = self.projet(**{"app.js": code}); m = self.module(); a = m.Atelier(d, "index.html")
        c = a.champ_texte("index.html", {"texte": "Tilleul (corsé) } : 9 pots", "autour": ""}, {})
        self.assertEqual([(p.get("nom"), p.get("valeur"), p.get("calcule")) for p in c["parts"]], [("nom", "Tilleul (corsé) }", None), (None, None, " : "), ("stock", "9", None), (None, "pots", None)]); self.assertEqual([p["ou"][1] for p in c["parts"] if "ou" in p], [3, 3])
        for i, v in ((0, "Tilleul"), (2, "11"), (3, "bocaux")): a.ecrire_champ({"cle": c["parts"][i]["cle"], "valeur": v})
        t = (d / "app.js").read_text(); self.assertIn("{ nom: 'Tilleul', stock: 11 }, // { pas un objet", t); self.assertIn("${p.stock} bocaux</p>", t)
        self.assertEqual([p.get("calcule") for p in a.champ_texte("index.html", {"texte": "9 en tout", "autour": ""}, {})["parts"]], ["9 ", None])
    def test_donnees_a_emporter(self):
        """La page à emporter connaît les données du programme, et le message s'applique à la bonne fiche."""
        d = self.projet(**{"app.js": "const pots = [{ nom: 'Acacia', cents: 1200 }, { nom: 'Tilleul', prix: 9.5 }];\n"})
        c, s = go("python3", self.R, "seule", d); self.assertEqual(c, 0, s); t = next((d / ".fondateur/retouches").glob("retoucher-*.html")).read_text(encoding="utf-8"); r = json.loads(re.search(r"const R = (\{.*\}), EN =", t)[1])["seule"]
        f = r["pages"][0]["cles"]["donnees"]; self.assertEqual([[*x["mots"]] for x in f], [["Acacia"], ["Tilleul"]]); self.assertEqual([[n[0], n[3]] for x in f for n in x["nombres"]], [[1200, "cents"], [9.5, "prix"]])
        envoi = d / "message.txt"; envoi.write_text("fondateur-retouches " + r["id"] + " " + json.dumps({f[0]["nombres"][0][2]: "13,50", f[1]["mots"]["Tilleul"][0]: "Tilleul d'été"}))
        c, s = go("python3", self.R, "appliquer", d, envoi); self.assertEqual(c, 0, s); self.assertEqual((d / "app.js").read_text(), "const pots = [{ nom: 'Acacia', cents: 1350 }, { nom: 'Tilleul d\\'été', prix: 9.5 }];\n")
        c, s = go("python3", self.R, "appliquer", d, envoi); self.assertIn("DÉJÀ ÉCRIT : 2", s)
    def test_feuille_module(self):
        """Next et Vite renomment les classes d'une feuille « module » : la fenêtre reçoit de quoi les reconnaître."""
        d = self.projet(**{"src__Page.module.css": ".titre { color: #111 }\n.carte .texte { color: #222 }\n", "src__App.jsx": "import s from './Page.module.css';"}); m = self.module(); a = m.Atelier(d, None, "http://127.0.0.1:9")
        r = {x["selecteur"]: x.get("module") for x in a.style(None)["regles"]}; self.assertEqual(r[".titre"], ["Page|src", {"titre": 1}]); self.assertEqual(r[".carte .texte"], ["Page|src", {"carte": 2, "texte": 2}]); self.assertIsNone(r[".bouton"])
    def test_annuler_passe_ce_qui_a_change_depuis(self):
        d = self.projet(); m, a = self.atelier(d); f = d / "index.html"; a.ecrire_champ({"cle": self.texte(a, "Livrées le jour même.")["cle"], "valeur": "Vite."}); a.ecrire_champ({"cle": self.texte(a, "Pivoines")["cle"], "valeur": "Iris"}); f.write_text(f.read_text().replace("<li>Iris</li>", "<li>Iris bleus</li>"))
        with self.assertRaisesRegex(m.Refus, "Un nouvel appui"): a.annuler(-1)
        a.annuler(-1); self.assertIn("Livrées le jour même.", f.read_text()); self.assertIn("Iris bleus", f.read_text())
        with self.assertRaisesRegex(m.Refus, "Rien à annuler"): a.annuler(-1)
        a.annuler(1); self.assertIn("Vite.", f.read_text())
    def test_blocs(self):
        d = self.projet(); _, a = self.atelier(d); li = [e for e in a.elements("index.html") if e.balise == "li"]; cle = a.poser("index.html", li[0].debut, li[0].fin, "bloc", "li")
        a.bloc({"cle": cle, "geste": "descendre"}); self.assertIn("<ul><li>Pivoines</li><li>Roses</li></ul>", (d / "index.html").read_text()); a.annuler(-1)
        li = [e for e in a.elements("index.html") if e.balise == "li"]; a.bloc({"cle": a.poser("index.html", li[1].debut, li[1].fin, "bloc", "li"), "geste": "supprimer"}); self.assertIn("<ul><li>Roses</li></ul>", (d / "index.html").read_text()); a.annuler(-1); self.assertEqual((d / "index.html").read_text(), self.PAGE)
    def test_fins_de_ligne_et_accents_gardes(self):
        page = b"\xef\xbb\xbf" + self.PAGE.replace("\n", "\r\n").encode(); d = self.projet(**{"index.html": page}); _, a = self.atelier(d); a.ecrire_champ({"cle": self.texte(a, "Livrées le jour même.")["cle"], "valeur": "Livrées\nvite."})
        neuf = (d / "index.html").read_bytes(); self.assertEqual(neuf, page.replace("Livrées le jour même.".encode(), "Livrées<br>vite.".encode()))
    def test_le_travail_de_claude_n_est_pas_efface(self):
        d = self.projet(); m, a = self.atelier(d); c = self.texte(a, "Livrées le jour même."); f = d / "index.html"; s = f.stat(); f.write_text(self.PAGE.replace("Roses", "Lilas")); os.utime(f, ns=(s.st_atime_ns, s.st_mtime_ns))  # même taille, même date : le cache n'y voit rien
        with self.assertRaises(m.Refus) as e: a.ecrire_champ({"cle": c["cle"], "valeur": "Vite."})
        self.assertTrue(e.exception.relire); self.assertIn("Lilas", f.read_text()); a.ecrire_champ({"cle": self.texte(a, "Livrées le jour même.")["cle"], "valeur": "Vite."}); self.assertIn("Lilas", f.read_text()); self.assertIn("Vite.", f.read_text())
        f.write_text(f.read_text().replace("<ul>", "<ul class='x'>")); a.annuler(-1); self.assertIn("Livrées le jour même.", f.read_text()); self.assertIn("<ul class='x'>", f.read_text())  # annuler ne touche pas à ce que Claude a fait depuis
    def test_tout_ou_rien(self):
        d = self.projet(**{"autre.html": "<title>Contact</title><h2>Fleurs de Brume</h2>"}); m, a = self.atelier(d); (d / "autre.html").chmod(0o444)
        with self.assertRaises(m.Refus) as e: a.renommer("Fleurs de Brume", "Chez Lou", False)
        self.assertIn("autre.html", str(e.exception)); self.assertEqual((d / "index.html").read_text(), self.PAGE); self.assertEqual(a.journal, []); self.assertEqual([x.name for x in d.iterdir() if x.name.startswith(".") and x.name != ".fondateur"], [])
    def test_hors_du_projet(self):
        d = self.projet(**{".env": "CLE=secrete", "node_modules__x.js": "1"}); dehors = Path(tempfile.mkdtemp()) / "autre.css"; dehors.write_text("a{color:#000}"); (d / "lien.css").symlink_to(dehors); m, a = self.atelier(d)
        self.assertEqual({"index.html", "style.css", "app.js"}, set(a.fichiers()))
        for u in ("/.env", "/../../etc/passwd", "/%2e%2e/%2e%2e/etc/passwd", "/lien.css", "/.fondateur/retouches/bilan.md"): self.assertFalse(a.servi(u), u)
        (d / "style.css").unlink(); (d / "style.css").symlink_to(dehors)
        with self.assertRaises(m.Refus): a.ecrire(("style.css", None, b"x"))
        self.assertEqual(dehors.read_text(), "a{color:#000}")
    def test_texte_apres_une_longue_marge(self):
        """Une balise JSX loin de son « ( » ou de son « ? » reste une balise, pas une comparaison."""
        m = self.module(); marge = " " * 60
        for code in (f"export default () => (\n{marge}<h1>Bonjour Lou</h1>\n);", f"const v = ok ?\n\n{marge}<b>Bonjour Lou</b> : null;", f"const l = x.map(p =>\n{marge}<li>Bonjour Lou</li>);"):
            with self.subTest(code[:30]): self.assertIn("Bonjour Lou", {p.texte for p in m.passages("a.jsx", code)})
        self.assertNotIn("b.length", {p.texte for p in m.passages("a.jsx", f"const v = a\n{marge}<b.length && c > d;")})
    def test_retours_a_la_ligne_gardes(self):
        d = self.projet(**{"index.html": self.PAGE.replace("Livrées le jour même.", "Lundi : fermé\n   Mardi : ouvert")}); _, a = self.atelier(d); e = next(e for e in a.elements("index.html") if e.balise == "p")
        lire = lambda **x: a.champ_texte("index.html", {"n": e.n, "i": 0, "texte": "Lundi : fermé Mardi : ouvert", "balise": "p", **x}, {})["valeur"]
        self.assertEqual(lire(pre=True), "Lundi : fermé\nMardi : ouvert"); self.assertEqual(" ".join(lire().split()), "Lundi : fermé Mardi : ouvert")
    def test_jumeaux(self):
        """Le même texte se change ailleurs avec lui : même partie des autres pages, et programme qui le réécrit. Pas un texte pareil dans une autre partie."""
        page = lambda nav, corps: f"<!doctype html><title>x</title><nav><a href='/'>{nav}</a></nav><main><a href='/'>{corps}</a></main><script src='app.js'></script>"
        d = self.projet(**{"index.html": page("Nos fleurs", "Voir"), "autre.html": page("Nos fleurs", "Voir"), "tiers.html": page("Accueil", "Nos fleurs"), "app.js": "document.querySelector('nav a').textContent = 'Nos fleurs';\n"}); _, a = self.atelier(d)
        c = self.texte(a, "Nos fleurs", "a"); self.assertEqual(sorted(j["fichier"] for j in c["jumeaux"]), ["app.js", "autre.html"]); self.assertTrue(c["repete"])
        a.ecrire_champ({"cle": c["cle"], "valeur": "Bouquets d'été", "jumeaux": c["jumeaux"]})
        self.assertIn(">Bouquets d'été</a></nav>", (d / "autre.html").read_text()); self.assertIn("'Bouquets d\\'été'", (d / "app.js").read_text()); self.assertIn("<main><a href='/'>Nos fleurs", (d / "tiers.html").read_text()); a.annuler(-1); self.assertIn("'Nos fleurs'", (d / "app.js").read_text())
    def test_mot_partiel_present_ailleurs(self):
        """« Nous » tapé à moitié pour « Nous trouver » : l'autre lien « Nous » du menu, sur l'autre page, ne suit pas."""
        page = "<!doctype html><title>x</title><nav><a href='a'>Nos pains</a> <a href='b'>Nous</a></nav>"; d = self.projet(**{"index.html": page, "autre.html": page}); _, a = self.atelier(d); c = self.texte(a, "Nos pains", "a")
        for v in ("Nous", "Nous trouver"): a.ecrire_champ({"cle": c["cle"], "valeur": v, "de": "Nos pains", "jumeaux": c["jumeaux"]})
        for f in ("index.html", "autre.html"): self.assertIn("<nav><a href='a'>Nous trouver</a> <a href='b'>Nous</a></nav>", (d / f).read_text())
        a.annuler(-1); self.assertEqual({(d / f).read_text() for f in ("index.html", "autre.html")}, {page})
    def site(self):
        """Trois pages, dont une dans un dossier : même en-tête, même bas de page, et une photo que chacune montre à sa façon."""
        page = lambda h, img: f"""<!doctype html><title>x</title><header><a href="{h}index.html"><img src="{h}img/logo.png" {img}></a><nav><a href="#">Suivez-nous</a> <a href="#">Avis</a></nav></header><main><img src="{h}img/logo.png"></main><footer><a href="{h}contact.html">Écrire</a> <a href="https://fleurs.example/ancien">Réseau</a></footer>"""
        return self.projet(**{"index.html": page("", 'width="40" height="40"'), "contact.html": page("./", 'width="80" height="80"'), "blog/un.html": page("../", 'srcset="../img/logo.png 2x"')})
    def element(self, a, balise, k=0, **plus):
        """La description que la page donne d'un lien ou d'une image."""
        e = [e for e in a.elements(a.page) if e.balise == balise][k]; nom = "src" if balise == "img" else "href"; v = a.lire(a.page)[0][slice(*e.attributs[nom][:2])]
        return {"page": "/" + a.page, "structure": a.structure(a.page), "n": e.n, "balise": balise, "id": "", "classes": [], "textes": [], "attributs": {}, "image" if nom == "src" else "lien": {"n": e.n, "valeur": v, **plus}}
    def test_logo_et_lien_sur_toutes_les_pages(self):
        d = self.site(); avant = {f: f.read_text() for f in d.rglob("*.html")}; _, a = self.atelier(d); x = a.quoi(self.element(a, "img"))["image"]
        self.assertEqual((sorted(j["fichier"] for j in x["jumeaux"]), x["repete"]), (["blog/un.html", "contact.html"], True)); self.assertFalse(a.quoi(self.element(a, "img", 1))["image"]["repete"])
        a.image({"cle": x["cle"], "jumeaux": x["jumeaux"], "nom": "Neuf.png", "largeur": 200, "hauteur": 100}, self.PNG); t = {f.name: f.read_text().partition("</header>") for f in avant}
        self.assertIn('<img src="img/neuf.png" width="40" height="20">', t["index.html"][0]); self.assertIn('<img src="img/neuf.png" width="80" height="40">', t["contact.html"][0])
        self.assertIn('<img src="../img/neuf.png">', t["un.html"][0]); self.assertTrue(all("img/logo.png" in x[2] for x in t.values())); a.annuler(-1); self.assertEqual({f: f.read_text() for f in avant}, avant)
        x = a.quoi(self.element(a, "a", 3))["lien"]; a.ecrire_champ({"cle": x["cle"], "valeur": "blog/un.html#ici", "de": x["valeur"], "jumeaux": x["jumeaux"]})
        self.assertEqual([(d / f).read_text().count(v) for f, v in (("index.html", 'href="blog/un.html#ici"'), ("contact.html", 'href="blog/un.html#ici"'), ("blog/un.html", 'href="un.html#ici"'))], [1, 1, 1])
        x = a.quoi(self.element(a, "a", 1))["lien"]; a.ecrire_champ({"cle": x["cle"], "valeur": "fleurs.example/nous", "de": "#", "jumeaux": x["jumeaux"]})  # deux liens « # » : seul celui qui dit la même chose suit
        for f in avant: self.assertIn('<a href="https://fleurs.example/nous">Suivez-nous</a> <a href="#">Avis</a>', f.read_text())
    def test_meme_adresse_dans_un_programme(self):
        """React : le logo et un lien écrits à deux endroits. La balise et le texte les départagent ; sinon, ils changent ensemble et la fenêtre le dit."""
        app = """export default () => <><header><img className="logo" src="/logo.png" alt="Accueil" /><a href="#contact">Contact</a></header><a className="btn" href="#contact">Commander</a><footer><img className="logo petit" src="/logo.png" alt="" /><img src="/rose.png" /><img src="/rose.png" /></footer></>;\n"""
        d = self.projet(**{"index.html": "<!doctype html><title>x</title><div id='root'></div><script type='module' src='/App.jsx'></script>", "App.jsx": app}); _, a = self.atelier(d)
        ou = lambda nom, v, **plus: a.quoi({"page": "/", "n": None, "balise": "x", "textes": [], "attributs": {}, nom: {"n": None, "valeur": v, "id": "", **plus}})[nom]
        for nom, v, plus, neuf in (("image", "/logo.png", {"classes": ["logo"], "texte": "Accueil"}, 'className="logo" src="/a.png"'), ("image", "/logo.png", {"classes": ["logo", "petit"], "texte": ""}, 'className="logo petit" src="/a.png"'),
                                   ("lien", "#contact", {"classes": ["btn"], "texte": "Commander"}, 'className="btn" href="/a.png"'), ("lien", "#contact", {"classes": [], "texte": "Contact"}, '<a href="/a.png">Contact')):
            with self.subTest(neuf):
                x = ou(nom, v, **plus); self.assertEqual((x["ensemble"], x["jumeaux"]), (1, [])); a.ecrire_champ({"cle": x["cle"], "valeur": "/a.png"}); t = (d / "App.jsx").read_text(); self.assertIn(neuf, t); self.assertEqual(t.count("/a.png"), 1); a.annuler(-1)
        x = ou("image", "/rose.png", classes=[], texte=""); self.assertEqual(x["ensemble"], 2); a.image({"cle": x["cle"], "jumeaux": x["jumeaux"], "nom": "lis.png"}, self.PNG); self.assertEqual((d / "App.jsx").read_text().count("lis.png"), 2)
    def test_photo_a_plusieurs_tailles(self):
        """srcset et <source> gardaient l'ancienne photo à l'écran. Ils suivent, ou la fenêtre dit pourquoi elle n'écrit rien."""
        cas = {"App.jsx": """export default () => <picture><source type="image/webp" srcSet="/v.webp 800w" /><img onClick={() => ouvrir()} src="/v.png" srcSet={"/v.png 400w, /g.png 800w"} width={400} height={200} /></picture>;\n""", "Vue.vue": """<template><picture><source srcset="/v.webp"><img src="/v.png" srcset="/v.png 2x" sizes="50vw"></picture></template>\n"""}
        for f, code in cas.items():
            with self.subTest(f):
                d = self.projet(**{"index.html": "<!doctype html><title>x</title>", f: code, "v.png": self.PNG}); m, a = self.atelier(d); x = a.quoi({"page": "/", "n": None, "balise": "img", "textes": [], "attributs": {}, "image": {"n": None, "valeur": "/v.png"}})["image"]
                a.image({"cle": x["cle"], "nom": "neuve.png", "largeur": 100, "hauteur": 100}, self.PNG); t = (d / f).read_text(); self.assertNotRegex(t, r"/(v|g)\.(png|webp)"); self.assertIn("neuve.png", t); a.annuler(-1); self.assertEqual((d / f).read_text(), code)
        for f, code in {"App.jsx": 'export default () => <img src="/v.png" srcSet={`${base}/v.png 2x`} />;\n', "Vue.vue": '<template><img src="/v.png" :srcset="tailles(photo)"></template>\n'}.items():
            with self.subTest(f):
                d = self.projet(**{"index.html": "<!doctype html><title>x</title>", f: code, "v.png": self.PNG}); m, a = self.atelier(d); x = a.quoi({"page": "/", "n": None, "balise": "img", "textes": [], "attributs": {}, "image": {"n": None, "valeur": "/v.png"}})["image"]
                with self.assertRaisesRegex(m.Refus, "plusieurs tailles"): a.image({"cle": x["cle"], "nom": "neuve.png"}, self.PNG)
                self.assertEqual((d / f).read_text(), code)
    def test_page_a_emporter_sur_plusieurs_pages(self):
        """Un mot du menu, un lien et le logo changés dans la page à emporter : une clé dans le message, toutes les pages dans le code."""
        d = self.site(); sortie = d.parent / f"{d.name}.html"; self.assertEqual(go("python3", self.R, "seule", d, "--sortie", sortie)[0], 0);
        g = json.loads(next((d / ".fondateur/retouches/seule").glob("*.json")).read_text()); numero = next((d / ".fondateur/retouches/seule").glob("*.json")).stem; cle = lambda f, mot: next(k for k, (x, y, z, *_) in g["places"].items() if x == f and g["textes"][x][y:z] == mot)
        mot, lien, logo = cle("index.html", "Avis"), cle("index.html", "https://fleurs.example/ancien"), cle("index.html", "img/logo.png"); photos = d.parent / f"{d.name}-photos"; photos.mkdir(); (photos / "neuf.png").write_bytes(self.PNG)
        seul = cle("contact.html", "Avis"); renvoi = d.parent / f"{d.name}.txt"; renvoi.write_text(f"Voici.\nfondateur-retouches {numero} " + json.dumps({mot: "Vos avis", lien: "https://fleurs.example/neuf", logo: {"image": "neuf.png"}, seul: "Livre d'or", "aussi": [mot, lien, logo]}))
        code, t = go("python3", self.R, "appliquer", d, renvoi, "--images", photos); self.assertEqual(code, 0, t)
        for f, avis, img in (("index.html", "Vos avis", "img/neuf.png"), ("contact.html", "Livre d'or", "img/neuf.png"), ("blog/un.html", "Vos avis", "../img/neuf.png")):
            t = (d / f).read_text(); self.assertIn(f">{avis}</a>", t); self.assertIn('href="https://fleurs.example/neuf"', t); self.assertIn(f'<img src="{img}"', t.partition("</header>")[0]); self.assertIn("img/logo.png", t.partition("</header>")[2])
        apres = {f: f.read_text() for f in d.rglob("*.html")}; code, t = go("python3", self.R, "appliquer", d, renvoi, "--images", photos); self.assertEqual({f: f.read_text() for f in apres}, apres, t); self.assertEqual(code, 0, t); self.assertIn("DÉJÀ ÉCRIT", t)
    def test_site_range_dans_un_dossier(self):
        """Un site dans docs/ : « /style.css » et « /images/ » partent du même dossier, quelle que soit la page montrée."""
        page = lambda t: f'<!doctype html><html><head><title>{t}</title><link rel="stylesheet" href="/style.css"></head><body><img src="/images/pain.png" alt="Pain"><h1>{t}</h1></body></html>'
        d = Path(tempfile.mkdtemp()).resolve(); (d / "docs/images").mkdir(parents=True); (d / "docs/carte").mkdir(); (d / "docs/images/pain.png").write_bytes(self.PNG); (d / "docs/style.css").write_text(":root{--brun:#5a3825}")
        (d / "docs/index.html").write_text(page("Accueil")); (d / "docs/carte/index.html").write_text(page("Carte")); m, a = self.atelier(d)
        for vue in ("docs/index.html", "docs/carte/index.html"):
            a.page = vue
            with self.subTest(vue): self.assertEqual([a.servi(x) for x in ("/style.css", "/images/pain.png", "/carte/", "/")], ["docs/style.css", "docs/images/pain.png", "docs/carte/index.html", "docs/index.html"]); self.assertIn("docs/style.css", a.liens(vue)); self.assertEqual([v["nom"] for v in a.style(vue)["variables"]], ["--brun"])
        a.image({"cle": a.quoi(self.element(a, "img"))["image"]["cle"], "nom": "neuve.png"}, self.PNG); self.assertTrue((d / "docs/images/neuve.png").is_file()); self.assertIn('src="/images/neuve.png"', (d / "docs/carte/index.html").read_text())
        c, sortie = go(sys.executable, "-I", self.R, "seule", d); self.assertEqual(c, 0, sortie); self.assertNotRegex(Path(re.search(r"PAGE (\S+)", sortie)[1]).read_text(), r'(?:src|href)=\\?"/(?:style|images)')
    def test_texte_aussi_dans_un_dictionnaire(self):
        """La page porte un texte que son programme réécrit : les deux changent, sinon l'ancien reviendrait. Seulement dans la langue de la page."""
        page = '<!doctype html><html lang="fr"><head><title>Le Canal</title></head><body><h1 data-i18n="hero.titre">Au bord du canal</h1><p data-i18n="pied">Au bord du canal</p><a data-i18n="nav.contact">Contact</a>%s</body></html>'
        fr, en = '{"nav": {"contact": "Contact"}, "hero": {"titre": "Au bord du canal"}, "pied": "Au bord du canal"}', '{"nav": {"contact": "Contact"}, "hero": {"titre": "By the canal"}, "pied": "By the canal"}'
        prog = "async function changer(l) { const t = await (await fetch(`lang/${l}.json`)).json(); }"; dedans = f"<script>const T = {{ fr: {fr}, en: {en} }};</script>"
        for nom, f in (("fichiers", {"index.html": page % '<script src="i18n.js"></script>', "i18n.js": prog, "lang__fr.json": fr, "lang__en.json": en}), ("dans la page", {"index.html": page % dedans})):
            d = self.projet(**{"app.js": "", **f}); m, a = self.atelier(d); ou = "lang/fr.json" if nom == "fichiers" else "index.html"; lire = lambda: (d / ou).read_text()
            for balise, texte, neuf, attendu in (("h1", "Au bord du canal", "Face au canal", '"titre": "Face au canal"}, "pied": "Au bord du canal"'), ("a", "Contact", "Nous écrire", '{"nav": {"contact": "Nous écrire"}, "hero": {"titre": "Face')):
                e = next(x for x in a.elements("index.html") if x.balise == balise); c = a.quoi({"page": "/index.html", "structure": a.structure("index.html"), "n": e.n, "balise": balise, "langue": "fr", "textes": [{"n": e.n, "i": 0, "texte": texte, "balise": balise}], "attributs": {}})["champs"][0]
                with self.subTest(nom + balise): self.assertEqual([(j["fichier"], j["code"]) for j in c["jumeaux"]], [(ou, True)]); self.assertTrue(c["repete"]); a.ecrire_champ({"cle": c["cle"], "valeur": neuf, "jumeaux": c["jumeaux"]}); self.assertIn(attendu, lire()); self.assertIn(f">{neuf}<", (d / "index.html").read_text())
            self.assertIn('"contact": "Contact"', (d / "lang/en.json").read_text() if nom == "fichiers" else lire().split("en:")[1])
    def test_langue_affichee(self):
        """« Contact » est dans deux dictionnaires : la langue affichée désigne le bon, si le programme la tient à jour. Sinon la personne choisit."""
        for suit in (True, False):
            d = self.projet(**{"app.js": "const T = {\n  fr: { c: 'Contact' },\n  en: { c: 'Contact' },\n};\n" + "document.documentElement.lang = l;\n" * suit}); m, a = self.atelier(d)
            for l, ligne in (("fr", 2), ("en-GB", 3)):
                c = self.texte(a, "Contact", langue=l)
                with self.subTest(suit=suit, langue=l): self.assertEqual((c["ou"][1] if suit else 0, len(c.get("choix") or ())), (ligne, 0) if suit else (0, 2))
        for t, i, attendu in (('{"fr": {"hero": {"titre": "X"}}}', "X", ["fr", "hero", "titre"]), ("const T = { en: { a: f({ b: 1 }), titre: 'X' } }", "X", ["en", "titre"]), ("// fr: {\nconst a = ['X']", "X", [])): self.assertEqual(m.cles_autour(t, t.index(i)), attendu)
        for f, cles, attendu in (("lang/fr.json", ["titre"], "fr"), ("i18n/messages.pt-BR.json", [], "pt"), ("en/accueil.json", [], "en"), ("app.js", ["de", "titre"], "de"), ("data/liste.json", ["id"], "id"), ("app.js", ["titre"], "")): self.assertEqual(m.langue_de(f, cles), attendu, f)
    def test_page_a_photos_lourdes(self):
        """Une page peut porter ses photos en elle. Trop lourde ou mal enregistrée : la vraie raison est dite, et rien n'est écrit."""
        import base64; lourde = base64.b64encode(os.urandom(2_400_000)).decode(); html = lambda n, t="Album": f'<!doctype html><html><head><title>{t}</title></head><body><h1>{t}</h1>' + f'<img src="data:image/png;base64,{lourde}" alt="">' * n + "</body></html>"
        d = self.projet(**{"index.html": html(2), "app.js": ""}); m, a = self.atelier(d); self.assertIsNotNone(a.lire("index.html")); a.image({"cle": a.quoi(self.element(a, "img"))["image"]["cle"], "nom": "a.png"}, self.PNG); self.assertIn("photo écrite dans la page → photo écrite dans la page", (d / ".fondateur/retouches/bilan.md").read_text())
        (d / "index.html").write_text(html(3) + " " * 1_800_000); avant = (d / "index.html").read_bytes(); cle = a.quoi(self.element(a, "img"))["image"]["cle"]
        with self.assertRaisesRegex(m.Refus, "trop lourde"): a.image({"cle": cle, "nom": "b.png"}, self.PNG + b"\0" * 800_000)
        self.assertEqual((d / "index.html").read_bytes(), avant)
        for contenu, mot in ((html(4).encode(), "trop lourd"), ("<!doctype html><html><body><h1>Été</h1></body></html>".encode("latin-1"), "UTF-8")):
            d = self.projet(**{"index.html": contenu, "app.js": ""})
            for x in ((d,), ("seule", d)): c, sortie = go(sys.executable, "-I", self.R, *x, env={k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_REMOTE"}); self.assertEqual(c, 2, sortie); self.assertIn(mot, sortie)
    def test_couleurs_de_tailwind(self):
        """« --primary: 221 83% 53% » n'est une couleur que par hsl(var(--primary)), écrit dans le réglage de Tailwind."""
        d = self.projet(**{"style.css": ":root { --primary: 221 83% 53%; --pas: 1 2% 3% }", "tailwind.config.js": "export default { theme: { extend: { colors: { primary: 'hsl(var(--primary))' } } } }"}); a = self.atelier(d)[1]
        self.assertEqual({v["nom"]: v["genre"] for v in a.style("index.html")["variables"]}["--primary"], "couleur"); self.assertNotEqual({v["nom"]: v["genre"] for v in a.style("index.html")["variables"]}["--pas"], "couleur")
    def test_projet_a_construire(self):
        """« import './style.css' » ou « import x from 'paquet' » : aucun navigateur ne sait le lire seul. Une adresse, une carte des imports ou des données, si."""
        page = lambda plus="": f'<!doctype html><html><head><title>A</title>{plus}</head><body><div id="app"></div><script type="module" src="/main.js"></script></body></html>'
        for t, plus, attendu in (("import './style.css'\n", "", "main.js"), ("import {\n a,\n} from 'paquet'\n", "", "main.js"), ("import x from './autre.js'\n", "", None), ("import x from 'https://cdn.example/x.js'\n", "", None), ("import x from 'paquet'\n", '<script type="importmap">{}</script>', None), ("import d from './d.json' with { type: 'json' }\n", "", None), ("const a = \"import './style.css'\"\n", "", None)):
            d = self.projet(**{"index.html": page(plus), "app.js": "", "main.js": t, "autre.js": "export default 1", "d.json": "{}"}); m, a = self.atelier(d)
            with self.subTest(t): self.assertEqual(m.a_construire(a), attendu)
    def test_titre_d_un_gabarit(self):
        """« {% block titre %}{{ nom }} | {% endblock %}Miel&nbsp;doré » : ce que le serveur calcule n'est pas un titre."""
        d = self.projet(**{"index.html": "<!doctype html><html><head><title>{% block titre %}{{ nom }} | {% endblock %}Miel&nbsp;doré</title></head><body><h1>Miel doré</h1></body></html>", "app.js": ""}); a = self.atelier(d)[1]
        self.assertEqual([p["titre"] for p in a.pages()], ["Miel doré"]); self.assertEqual(a.nom_actuel("index.html"), "Miel doré")
    def test_grand_site(self):
        """Quatre-vingts pages : la page à emporter se fait en quelques secondes, pas en une minute."""
        css = ":root {" + "".join(f" --c{i}: #{i:02x}5a8c;" for i in range(40)) + " }"; pages = {f"blog__article-{i}.html": self.PAGE.replace("Fleurs de Brume : accueil", f"Article {i} | Fleurs de Brume").replace("style.css", "../style.css") + "<p>Un paragraphe.</p>\n" * 80 for i in range(80)}
        d = self.projet(**{"style.css": css, **pages}); t = time.time(); c, sortie = go(sys.executable, "-I", self.R, "seule", d); self.assertEqual(c, 0, sortie); self.assertIn("20 pages sur 81", sortie); self.assertLess(time.time() - t, 25)
    def test_reperes_de_style_stables(self):
        d = self.projet(); _, a = self.atelier(d); cle = lambda: next(v["cle"] for v in a.style("index.html")["variables"] if v["nom"] == "--rose" and not v["conditions"]); k = cle(); self.assertEqual(k, cle()); a.ecrire_champ({"cle": k, "valeur": "#0a5a8c"}); a.style("index.html"); a.ecrire_champ({"cle": k, "valeur": "#0a5a8d"}); self.assertIn("--rose: #0a5a8d; --marge", (d / "style.css").read_text())
    def test_frappes_reunies_seulement_si_rien_n_a_bouge(self):
        d = self.projet(); m, a = self.atelier(d); f = d / "index.html"; k = self.texte(a, "Livrées le jour même.")["cle"]; a.ecrire_champ({"cle": k, "valeur": "Livrées ce soir."}); a.ecrire_champ({"cle": k, "valeur": "Livrées ce soir, promis."}); self.assertEqual(len(a.journal), 1)
        f.write_text(f.read_text().replace("Roses", "Lilas")); a.ecrire_champ({"cle": k, "valeur": "Livrées ce soir !"}); self.assertEqual(len(a.journal), 2); a.annuler(-1); self.assertIn("Lilas", f.read_text()); self.assertIn("Livrées ce soir, promis.", f.read_text())
    def test_facteur_de_taille(self):
        d = self.projet(**{"style.css": ".a { font-size: 102.4px } .b { font-size: 0.8125rem }"}); _, a = self.atelier(d); t = {r["selecteur"]: r["proprietes"]["font-size"]["cle"] for r in a.style("index.html")["regles"]}
        a.ecrire_champ({"cle": t[".a"], "facteur": 1.1}); a.ecrire_champ({"cle": t[".b"], "facteur": 1.1}); self.assertEqual((d / "style.css").read_text(), ".a { font-size: 112.64px } .b { font-size: 0.894rem }")
    def test_style_ici_garde_les_autres(self):
        dedans = """font-family: 'A;B', serif; background: url("data:image/png;base64,AAAA"); color: red""".replace('"', "&quot;"); d = self.projet(**{"index.html": f'<!doctype html><title>x</title><h1 style="{dedans}">Titre</h1>'}); _, a = self.atelier(d); e = next(e for e in a.elements("index.html") if e.balise == "h1")
        a.style_ici({"page": "/index.html", "structure": a.structure("index.html"), "n": e.n, "propriete": "color", "valeur": "#112233"}); t = (d / "index.html").read_text(); self.assertIn("font-family: 'A;B', serif", t); self.assertIn("url(&quot;data:image/png;base64,AAAA&quot;)", t); self.assertIn("color: #112233", t); self.assertNotIn("red", t)
    def test_bloc_dont_le_programme_se_sert(self):
        """Un programme cherche un bloc par son identifiant, sa classe ou sa balise : supprimer le seul qui la porte arrêterait la page. S'il en reste un autre, ou si le programme les prend tous, il se supprime."""
        for nom, bloc, code, refuse in (("identifiant", "<ul id='liste'>", "document.getElementById('liste').append('x');", 1), ("identifiant composé", "<ul id='erreur-nom'>", "const f = nom => document.getElementById(`erreur-${nom}`).remove();", 1), ("classe", "<ul class='grand liste'>", "document.querySelector('.liste').append('x');", 1),
                ("classe au bout d'un chemin", "<ul class='liste'>", "document.querySelector('main > .liste li').remove();", 1), ("balise", "<ul>", "document.querySelector('ul').append('x');", 1), ("tous à la fois", "<ul class='liste'>", "document.querySelectorAll('.liste').forEach(f);", 0),
                ("un autre la porte", "<ol class='liste'></ol><ul class='liste'>", "document.querySelector('.liste').append('x');", 0), ("simple mot", "<ul class='liste'>", "const aide = 'La liste est vide.';", 0)):
            with self.subTest(nom):
                d = self.projet(**{"index.html": self.PAGE.replace("<ul>", bloc), "app.js": code + "\n"}); m, a = self.atelier(d); e = next(e for e in a.elements("index.html") if e.balise == "ul"); ote = lambda: a.bloc({"cle": a.poser("index.html", e.debut, e.fin, "bloc", "ul"), "geste": "supprimer"})
                if refuse:
                    with self.assertRaisesRegex(m.Refus, "se sert de ce bloc"): ote()
                else: ote()
                self.assertEqual("</ul>" in (d / "index.html").read_text(), bool(refuse))
    def test_deux_menus_dans_l_en_tete(self):
        """Un menu pour l'ordinateur, un autre pour le téléphone, dans la même page : un mot ou un lien changé dans l'un change dans l'autre, et la fenêtre le dit."""
        menu = "<nav class='%s'><a href='/tarifs.html'>Tarifs</a></nav>"; d = self.projet(**{"index.html": f"<!doctype html><title>x</title><header>{menu % 'large'}{menu % 'petit'}</header><main><p><a href='/tarifs.html'>Tarifs</a></p></main>", "tarifs.html": f"<!doctype html><title>y</title><header>{menu % 'large'}{menu % 'petit'}</header>"}); _, a = self.atelier(d)
        c = self.champ(a, "index.html", "Tarifs", "a"); self.assertEqual([(j["fichier"], j["ligne"]) for j in c["jumeaux"]], [("index.html", 1), ("tarifs.html", 1), ("tarifs.html", 1)]); self.taper(a, c, "Nos prix")
        e = next(e for e in a.elements("index.html") if e.balise == "a"); x = a.adresse_dans_le_code("index.html", {"n": e.n, "valeur": "/tarifs.html"}, "attribut:href", {}); self.assertEqual(len(x["jumeaux"]), 3); a.ecrire_champ({"cle": x["cle"], "valeur": "/prix.html", "jumeaux": x["jumeaux"]})
        self.assertEqual([(d / f).read_text().count(">Nos prix<") for f in ("index.html", "tarifs.html")], [2, 2]); self.assertEqual([(d / f).read_text().count("'/prix.html'") for f in ("index.html", "tarifs.html")], [2, 2]); self.assertIn("<p><a href='/tarifs.html'>Tarifs</a></p>", (d / "index.html").read_text())
    def test_texte_d_un_champ_a_remplir(self):
        """Dans une zone de texte, un retour à la ligne s'écrit tel quel ; dans un choix, il devient une espace. « <br> » s'y lirait tel quel."""
        d = self.projet(**{"index.html": "<!doctype html><title>x</title><textarea>Bonjour,</textarea><select><option>Petit</option></select><p>Loin</p>"}); _, a = self.atelier(d)
        for balise, avant, tape in (("textarea", "Bonjour,", "Bonjour,\nune table pour deux ?"), ("option", "Petit", "Petit\nmodèle"), ("p", "Loin", "Loin\net près")): self.taper(a, self.champ(a, "index.html", avant, balise), tape)
        self.assertIn("<textarea>Bonjour,\nune table pour deux ?</textarea><select><option>Petit modèle</option></select><p>Loin<br>et près</p>", (d / "index.html").read_text())
    def test_liens_a_la_meme_adresse(self):
        """Deux liens vers la même page : celui que la personne touche, reconnu à son texte, jamais l'autre."""
        page = "<!doctype html><title>x</title><nav><a href='/panier'>Panier</a></nav><main></main><script src='app.js'></script>"; lien = lambda a, texte: a.quoi({"page": "/index.html", "structure": a.structure("index.html"), "balise": "a", "textes": [], "lien": {"n": None, "valeur": "/panier", "texte": texte, "classes": []}})["lien"]
        for nom, code, texte, attendu in (("écrit par le programme", "document.querySelector('main').innerHTML = '<a href=\"/panier\">Voir le panier</a>';", "Voir le panier", ("app.js", 1)), ("dans une liste", "const L = [\n  { href: '/panier', label: 'Mon panier' },\n  { href: '/panier', label: 'Commander' },\n];\ndocument.querySelector('main').innerHTML = L.map(l => `<a href=\"${l.href}\">${l.label}</a>`).join('') + '<p>Merci</p>';", "Commander", ("app.js", 3)),
                ("texte coupé par une balise", "document.querySelector('main').innerHTML = `<a href=\"/panier\">Voir <b>mon panier</b></a>\n<a href=\"/panier\">Payer</a>`;", "Voir mon panier", ("app.js", 1)), ("aucun ne convient", "document.querySelector('main').innerHTML = `<a href=\"/panier\">Payer</a>\n<a href=\"/panier\">Commander</a>` + lien('/autre');", "Livraison", None)):
            with self.subTest(nom):
                d = self.projet(**{"index.html": page, "app.js": code + "\n"}); _, a = self.atelier(d); x = lien(a, texte); self.assertEqual(tuple(x["ou"][:2]) if x.get("ou") else None, attendu, x); self.assertFalse(x.get("jumeaux"))
    def test_ce_que_le_code_ecrit_se_lit_a_l_ecran(self):
        """Le lien touché se reconnaît à son texte, même avec une apostrophe, une partie calculée, un composant ou des morceaux mis bout à bout."""
        m = self.module()
        for contexte, code, vu, attendu in (("jsx", "Voir <b onClick={() => f(1)}>le panier</b>", "Voir le panier", True), ("jsx", "Voir {n} articles", "Voir 3 articles", True), ("jsx", "Voir {n} articles", "Payer 3 articles", False), ("jsx", "<Badge n={3} /> Voir", "3 Voir", True), ("jsx", "<Icone /> Voir", "Payer", False), ("jsx", "{t('panier')}", "Panier", None), ("jsx", "L&apos;équipe", "L'équipe", True),
                ("js' html attribut", "L\\'équipe", "L'équipe", True), ("js' html attribut", "Voir ' + n + ' articles", "Voir 12 articles", True), ("js' html attribut", "' +\n '<b>Voir</b>' +\n '", "Voir", True), ("js' html attribut", "Voir\\u00a0tout", "Voir tout", True), ("js` html attribut", "${nom}", "Lou", None), ("attribut'", "<?= $nom ?> (fleurs)", "Lou (fleurs)", True), ("attribut'", "{{ nom }}", "Lou", None),
                ("attribut'", "", "Panier", False), ("attribut'", "", "", True), ("jsx", "{titre} " + "mot " * 90, ("Lou " + "mot " * 90)[:300], True)):
            with self.subTest(code=code[:40], vu=vu[:20]): self.assertIs(m.se_lit(contexte, code, vu), attendu)
        for balise, attendu in (('<img src="a.png" alt="L\'équipe" />', "L'équipe"), ("<img alt={'Photo de ' + nom} src='a.png'>", "Photo de ' + nom"), ("<img :alt=\"'Photo de ' + nom\">", "Photo de ' + nom"), ("<img alt={`Photo de ${nom}`}>", "Photo de ${nom}"), ("<img :alt='nom'>", "{}"), ("<img alt={ouvert ? 'a' : 'b'}>", "{}"), ("<img data-alt='x'>", "{}"), ("<img alt=''>", ""), ('<img alt=\\"Vue\\" src=\\"a.png\\">', "Vue")):
            with self.subTest(balise): self.assertEqual(m.valeur_ecrite("alt", balise), attendu)
        d = self.projet(**{"src__App.jsx": "export const App = () => <main>\n  <img src=\"/equipe.png\" alt=\"L'équipe\" />\n  <a href=\"/p\"><Icone nom=\"oeil\" /> Voir</a>\n  <a href=\"/p\"><Icone nom=\"carte\" /> Payer</a>\n</main>;\n"}); _, a = self.atelier(d); a.adresse = "http://127.0.0.1:1"
        for genre, x, ligne in (("attribut:src", {"valeur": "/equipe.png", "texte": "L'équipe"}, 2), ("attribut:href", {"valeur": "/p", "texte": "Voir"}, 3), ("attribut:href", {"valeur": "/p", "texte": "Payer"}, 4)):
            with self.subTest(x["texte"]): r = a.adresse_dans_le_code(None, x, genre, {}); self.assertEqual(r["ou"][:2], ["src/App.jsx", ligne]); self.assertFalse(r["jumeaux"])
    def test_image_et_lien_ecrits_par_un_programme(self):
        """Une petite application écrit sa page dans une chaîne : son image et son lien se changent là, et l'image neuve va dans le dossier de l'ancienne."""
        code = "document.querySelector('main').innerHTML = `<img src=\"img/logo.png\" alt=\"Logo\" width=\"40\" height=\"40\"><a class=\"grand\" href=\"menu.html\">Voir la carte</a><img src=\"img/${nom}.png\" alt=\"\">`;\n"; d = self.projet(**{"index.html": "<!doctype html><title>x</title><main></main><script src='js/app.js'></script>", "js__app.js": code}); _, a = self.atelier(d); vu = lambda genre, **x: a.adresse_dans_le_code("index.html", {"n": None, **x}, genre, {})
        x = vu("attribut:src", valeur="img/logo.png", texte="Logo"); self.assertEqual(x["ou"][:2], ["js/app.js", 1]); a.image({"cle": x["cle"], "nom": "Photo.png", "largeur": 200, "hauteur": 100}, self.PNG); self.assertTrue((d / "img/photo.png").is_file())
        x = vu("attribut:href", valeur="menu.html", texte="Voir la carte"); a.ecrire_champ({"cle": x["cle"], "valeur": "carte.html", "jumeaux": []}); self.assertEqual((d / "js/app.js").read_text(), code.replace("img/logo.png", "img/photo.png").replace('height="40"', 'height="20"').replace("menu.html", "carte.html"))
        self.assertIsNone(vu("attribut:src", valeur="img/rose.png", texte="")["cle"]); a.annuler(-1); a.annuler(-1); self.assertEqual((d / "js/app.js").read_text(), code)
    def test_image_refusee_ne_laisse_rien(self):
        d = self.projet(**{"src__App.jsx": "export const App = () => <div><img src=\"/vue.png\" srcSet={tailles('/vue.png')} alt=\"Vue\" /></div>;\n", "public__vue.png": self.PNG}); m, a = self.atelier(d); a.adresse = "http://127.0.0.1:1"; c = a.adresse_dans_le_code(None, {"valeur": "/vue.png"}, "attribut:src", {})["cle"]
        with self.assertRaisesRegex(m.Refus, "plusieurs tailles"): a.image({"cle": c, "nom": "neuve.png"}, self.PNG)
        self.assertEqual(sorted(x.name for x in (d / "public").iterdir()), ["vue.png"])
    def test_bloc_supprime_avec_sa_ligne(self):
        for saut in ("\n", "\r\n"):
            with self.subTest(repr(saut)):
                p = saut.join(["<!doctype html><title>x</title>", "<ul>", "  <li>Un</li>", "  <li>Deux</li>", "</ul>", ""]); d = self.projet(**{"index.html": p.encode()}); _, a = self.atelier(d); e = next(e for e in a.elements("index.html") if e.balise == "li")
                a.bloc({"cle": a.poser("index.html", e.debut, e.fin, "bloc", "li"), "geste": "supprimer"}); self.assertEqual((d / "index.html").read_bytes().decode(), p.replace("  <li>Un</li>" + saut, "")); a.annuler(-1); self.assertEqual((d / "index.html").read_bytes().decode(), p)
    def test_nom_ecrit_autrement(self):
        """Entités, apostrophe courbe, espace insécable, antislash : c'est le même nom. Coupé en deux balises : la fenêtre le dit."""
        d = self.projet(**{"index.html": "<!doctype html><title>L’Atelier&nbsp;&amp; Fils</title><h1>L'Atelier &amp; Fils</h1><p class='logo'>L'Atelier <b>&amp; Fils</b></p><script src='app.js'></script>", "app.js": "const nom = 'L\\'Atelier & Fils';\n", "autre.html": "<p>L&rsquo;Atelier & Fils</p>"}); _, a = self.atelier(d)
        r = a.renommer("L'Atelier & Fils", "Chez Lou & Co", False); self.assertEqual(r["nombre"], 4, r); t = (d / "index.html").read_text(); self.assertIn("<title>Chez Lou &amp; Co</title><h1>Chez Lou &amp; Co</h1>", t); self.assertIn("const nom = 'Chez Lou & Co';", (d / "app.js").read_text()); self.assertEqual(r["coupes"], [("index.html", 1)])
    def test_adresses(self):
        m = self.module(); lien = m.adresse
        for vu, ecrit in (("fleurs.paris", "https://fleurs.paris"), ("www.fleurs.example/a", "https://www.fleurs.example/a"), ("contact.html", "contact.html"), ("tarifs.pdf", "tarifs.pdf"), ("catalogue.odt", "catalogue.odt"), ("rdv.ics", "rdv.ics"), ("flux.rss", "flux.rss"), ("#avis", "#avis"), ("lou@fleurs.example", "mailto:lou@fleurs.example"), ("06 00 00 00 00", "tel:0600000000")):
            with self.subTest(vu): self.assertEqual(lien(vu), ecrit)
        for faux in ("javascript:alert(1)", "data:text/html,x", " JaVaScRiPt:x"):
            with self.subTest(faux), self.assertRaises(m.Refus): lien(faux)
    def test_mot_dont_le_programme_se_sert(self):
        """« statut === 'En attente' » : changer ce mot à un seul endroit casserait l'application. La fenêtre ne le propose pas."""
        d = self.projet(**{"app.js": "const l = [{ nom: 'Lou', statut: 'En attente' }];\nif (l[0].statut === 'En attente') f();\ndocument.body.append('Tout est prêt', l[0].statut);\n"}); _, a = self.atelier(d)
        self.assertTrue(self.texte(a, "Tout est prêt")["cle"]); c = self.texte(a, "En attente"); self.assertIsNone(c["cle"]); self.assertFalse(c.get("choix")); c = a.champ_texte("index.html", {"texte": "Lou : En attente", "autour": ""}, {}); self.assertEqual([p.get("valeur") for p in c["parts"]], ["Lou", None])
    def champ(self, a, page, texte, balise="p"):
        """Le champ de ce texte, là où la balise le porte ; sans page, là où un programme l'écrit."""
        for e in a.elements(page):
            for i, (x, y) in enumerate(e.textes):
                if e.balise == balise and " ".join(a.lire(page)[0][x:y].replace("&nbsp;", " ").split()) == texte: return a.champ_texte(page, {"n": e.n, "i": i, "texte": texte}, {})
        return a.champ_texte(page, {"texte": texte, "balise": balise}, {"balise": balise})
    def taper(self, a, c, *etapes, coche=True):
        """La personne tape : chaque pause écrit ce qui est là."""
        for v in etapes: g = a.ecrire_champ({"cle": c["cle"], "valeur": v, "de": c["valeur"], "jumeaux": c.get("jumeaux", []) if coche else []})
        return g
    def test_numero_et_email_changent_partout(self):
        """En-tête, pied de page, autres pages, WhatsApp, données pour Google, programme : un numéro laissé quelque part, c'est un client perdu. Un seul « Annuler » rend tout."""
        page = lambda corps, tete="": f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Delvaux</title>{tete}</head><body><header><a class="tel" href="tel:+33536494567">05 36 49 45 67</a></header>{corps}<footer><p>Tél. 05 36 49 45 67, <a href="mailto:bonjour@delvaux.example?subject=Commande&amp;body=Bonjour">bonjour@delvaux.example</a></p></footer><script src="app.js"></script></body></html>'
        base = {"index.html": page('<h1>Le bon pain</h1><p>Ouvert le 31/12/2026, 09.00-12.00. Appelez le 05&nbsp;36&nbsp;49&nbsp;45&nbsp;67 ou <a href="https://wa.me/33536494567">écrivez</a>.</p>', '<script type="application/ld+json">{"telephone":"+33 5 36 49 45 67","email":"bonjour@delvaux.example"}</script>'), "contact.html": page("<p>Fax : 05 36 49 45 68</p>"), "app.js": "const TEL = '0536494567', AIDE = `Appelez le 05.36.49.45.67`; console.log(TEL, AIDE);\n"}
        d = self.projet(**base); _, a = self.atelier(d); lu = lambda f: (d / f).read_text(encoding="utf-8"); tout = lambda: "".join(map(lu, base))
        for coche in (True, False):
            c = self.champ(a, "index.html", "05 36 49 45 67", "a"); self.assertTrue(c["repete"]); self.taper(a, c, "05 36 49", "05 36 49 88 7", "05 36 49 88 77", coche=coche)
            with self.subTest(coche=coche):
                self.assertIn('href="tel:+33536498877">05 36 49 88 77</a>', lu("index.html")); self.assertIn("31/12/2026, 09.00-12.00", lu("index.html")); self.assertIn("05 36 49 45 68", lu("contact.html"))
                if coche:
                    self.assertEqual(re.findall(r"36\D{0,6}49\D{0,6}45\D{0,6}67", tout()), []); self.assertIn('"telephone":"+33 5 36 49 88 77"', lu("index.html")); self.assertIn("wa.me/33536498877", lu("index.html")); self.assertIn("05&nbsp;36&nbsp;49&nbsp;88&nbsp;77", lu("index.html")); self.assertIn("'0536498877', AIDE = `Appelez le 05.36.49.88.77`", lu("app.js"))
                else: self.assertEqual((lu("index.html").count("49 88 77"), lu("contact.html"), lu("app.js")), (1, base["contact.html"], base["app.js"]))
                a.annuler(-1); self.assertEqual({f: lu(f) for f in base}, base)
        self.taper(a, self.champ(a, "index.html", "bonjour@delvaux.example", "a"), "contact", "contact@delv", "contact@delvaux.example"); self.assertNotIn("bonjour@", tout()); self.assertEqual(tout().count('href="mailto:contact@delvaux.example?subject=Commande&amp;body=Bonjour">contact@delvaux.example</a>'), 2); a.annuler(-1); self.assertEqual({f: lu(f) for f in base}, base)
        self.assertFalse(self.champ(a, "index.html", "Le bon pain", "h1").get("jumeaux"))
    def test_numero_d_un_autre_pays(self):
        for texte, lien, neuf, attendu in (("02 123 45 67", "+3221234567", "02 999 88 77", "+3229998877"), ("(514) 555-0199", "+15145550199", "(514) 555-0142", "+15145550142"), ("+44 20 7946 0018", "+442079460018", "+44 20 7946 0999", "+442079460999")):
            d = self.projet(**{"index.html": f'<!doctype html><title>x</title><p><a href="tel:{lien}">{texte}</a></p>'}); _, a = self.atelier(d); self.taper(a, self.champ(a, "index.html", texte, "a"), neuf)
            with self.subTest(texte): self.assertIn(f'<a href="tel:{attendu}">{neuf}</a>', (d / "index.html").read_text())
        d = self.projet(**{"index.html": '<!doctype html><div id="root"></div><script type="module" src="/src/main.jsx"></script>', "src__main.jsx": "import { CONTACT } from './donnees';\nexport const Pied = () => <footer><a href=\"tel:+33536494567\">05 36 49 45 67</a></footer>;\n", "src__donnees.js": "export const CONTACT = { tel: '05 36 49 45 67', lien: '+33536494567' };\n"}); _, a = self.atelier(d); self.taper(a, self.champ(a, "index.html", "05 36 49 45 67", "a"), "05 36 49 88 77")
        self.assertIn('<a href="tel:+33536498877">05 36 49 88 77</a>', (d / "src/main.jsx").read_text()); self.assertIn("{ tel: '05 36 49 88 77', lien: '+33536498877' }", (d / "src/donnees.js").read_text())
    def test_mots_reperes(self):
        """Un mot que le programme compare, cherche dans une liste ou dont il tire une couleur est confié à Claude. Une simple donnée se change."""
        for nom, code, libre in (("===", "const l=[{s:'Prête'}]; if (c.s === 'Prête') f();", 0), ("switch", "const l=[{s:'Prête'}]; switch (s) { case 'Prête': f(); }", 0), ("table", "const l=[{s:'Prête'}]; const COULEURS = { 'Prête': 'vert', 'Livrée': 'gris' }; f(COULEURS[c.s]);", 0), ("table sans guillemets", "const l=[{s:'Prête'}]; const COULEURS: Record<string, string> = { Prête: 'vert', Livrée: 'gris' }; f(COULEURS[c.s]);", 0), ("table directe", "const l=[{s:'Prête'}]; f({ Prête: 'vert', Livrée: 'gris' }[c.s]);", 0), ("liste", "const l=[{s:'Prête'}]; const FINIES = ['Prête', 'Livrée']; if (FINIES.includes(c.s)) f();", 0), ("ensemble", "const l=[{s:'Prête'}]; const FINIES = new Set<string>(['Prête', 'Livrée']); if (FINIES.has(c.s)) f();", 0), ("table de paires", "const l=[{s:'Prête'}]; const COULEURS = new Map([['Prête', 'vert'], ['Livrée', 'gris']]); f(COULEURS.get(c.s));", 0), ("filtre", "const C=['Tous','Prête']; const l=[{categorie:'Prête'},{categorie:'Prête'}]; l.filter(p => p.categorie === filtre);", 0),
                                 ("clé jamais lue", "const l=[{s:'Prête'}]; const routes = { Prête: '/p' }; f(routes.Prête);", 1), ("écrit une fois", "const l=[{nom:'Prête'}]; l.find(p => p.nom === choix);", 1), ("affiché", "e.textContent = ok ? 'Prête' : 'Non';", 1), ("deux fiches", "const l=[{nom:'Café', prix:'Prête'},{nom:'Thé', prix:'Prête'}]; l.find(p => p.nom === x);", 1), ("paires affichées", "const M = [['Prête', '2,50 €'], ['Livrée', '3 €']]; M.map(([a, b]) => a + b); M[0]; M[i];", 1), ("liste lue par son rang", "const MOTS = ['Prête', 'Livrée']; let i = 0; setInterval(() => { b.textContent = MOTS[i++ % 2]; }, 900);", 1), ("traduction", "const T = { fr: { a: 'Prête' }, en: { a: 'Ready' } }; f(T[langue].a);", 1)):
            _, a = self.atelier(self.projet(**{"app.js": code}))
            with self.subTest(nom): self.assertEqual(bool(self.champ(a, "index.html", "Prête")["cle"]), bool(libre))
        d = self.projet(**{"index.html": "<!doctype html><title>x</title><button data-type='Tous'>Tous</button><button data-type='Vélos'>Vélos</button><ul></ul><script src='app.js'></script>", "app.js": "const l = [{ nom: 'Rando', type: 'Vélos' }];\nconst f = t => l.filter(x => t === 'Tous' || x.type === t);\n"}); _, a = self.atelier(d); js = (d / "app.js").read_text()
        c = self.champ(a, "index.html", "Vélos", "button"); self.assertFalse(c.get("jumeaux")); self.taper(a, c, "Bicyclettes"); self.assertIn("<button data-type='Vélos'>Bicyclettes</button>", (d / "index.html").read_text()); self.assertEqual((d / "app.js").read_text(), js)
    def test_meme_texte_sous_deux_cles(self):
        """Le menu et le titre disent « Nos horaires » : la balise nomme sa clé, seul cet endroit du dictionnaire suit, dans la langue de la page."""
        d = self.projet(**{"index.html": "<!doctype html><html lang='fr'><title>x</title><nav><a data-i18n='nav.horaires'>Nos horaires</a> <a data-i18n='nav.contact'>Contact</a></nav><h2 data-i18n='horaires.titre'>Nos horaires</h2><script src='app.js'></script></html>", "app.js": "const T = {\n  fr: {\n    nav: { horaires: 'Nos horaires', contact: 'Contact' },\n    horaires: { titre: 'Nos horaires' },\n  },\n  en: {\n    nav: { horaires: 'Opening hours', contact: 'Contact' },\n    horaires: { titre: 'Opening hours' },\n  },\n};\n"}); _, a = self.atelier(d); js = d / "app.js"
        self.taper(a, self.champ(a, "index.html", "Nos horaires", "h2"), "Quand venir ?"); self.assertEqual(re.findall(r"nav: \{ horaires: '(.*?)'|horaires: \{ titre: '(.*?)'", js.read_text()), [("Nos horaires", ""), ("", "Quand venir ?"), ("Opening hours", ""), ("", "Opening hours")])
        self.taper(a, self.champ(a, "index.html", "Contact", "a"), "Nous écrire"); self.assertEqual(re.findall(r"contact: '(.*?)'", js.read_text()), ["Nous écrire", "Contact"])
    def test_legende_de_chaque_choix(self):
        """Le même prix pour deux cafés : chaque choix dit de quel café il s'agit."""
        for nom, code, attendu in (("fiches", "const l = [\n  {\n    nom: 'Café allongé',\n    prix: '2,50 €',\n    tags: ['chaud'],\n  },\n  {\n    nom: 'Café noisette',\n    prix: \"2,50 €\",\n  },\n];", ["Café allongé · 2,50 € · chaud", "Café noisette · 2,50 €"]), ("listes", "function carte() { return [['Café allongé', '2,50 €'], ['Café noisette', '2,50 €']]; }", ["Café allongé · 2,50 €", "Café noisette · 2,50 €"]), ("appels", "plat('Café allongé', '2,50 €'); plat('Café noisette', '2,50 €');", ["Café allongé · 2,50 €", "Café noisette · 2,50 €"])):
            _, a = self.atelier(self.projet(**{"app.js": code}))
            with self.subTest(nom): self.assertEqual([x["extrait"] for x in self.champ(a, "index.html", "2,50 €")["choix"]], attendu)
    def test_nom_en_deux_morceaux(self):
        """« Martin <span>Dupont</span> » : le nom ne s'y change pas tout seul, la fenêtre le signale, puis l'oublie quand c'est réglé."""
        for logo, coupe in (("<a>Martin <span>Dupont</span></a>", True), ("<a>Martin<br>Dupont</a>", True), ("<a>Martin<b>Dupont</b></a>", True), ("<a><b>Martin</b>&nbsp;<i>Dupont</i></a>", True), ("<a><img src='l.png' alt=''> Martin Dupont</a>", False), ("<a><svg width='10'><path d='M0 0'/></svg> Martin Dupont</a>", False)):
            d = self.projet(**{"index.html": f"<!doctype html><html lang='fr'><title>Accueil | Martin Dupont</title>\n<body>\n<header>{logo}</header>\n<p>Chez Martin Dupont.</p></body></html>"}); _, a = self.atelier(d); r = a.renommer("Martin Dupont", "Lune Bleue", False)
            with self.subTest(logo): self.assertEqual((r["nombre"], r["coupes"]), (2, [("index.html", 3)]) if coupe else (3, [])); self.assertEqual([re.search(r"index.html, ligne \d", x)[0] for x in a.noms_restes()], ["index.html, ligne 3"] if coupe else [])
            if coupe: (d / "index.html").write_text((d / "index.html").read_text().replace(logo, "<a>Lune Bleue</a>")); self.assertEqual(a.noms_restes(), [], logo)
    def test_nom_change_a_un_seul_endroit(self):
        """Elle a changé le nom du site en cliquant dessus, sans le changer partout : Claude le sait à la fermeture. Une phrase réécrite, elle, n'est pas un nouveau nom."""
        page = "<!doctype html><html lang='fr'><head><title>{} | Fleurs de Brume</title></head><body><header><a>Fleurs de Brume</a></header>\n<h1>Bienvenue chez Fleurs de Brume, à Nantes</h1>\n<p>Ouvert le matin.</p></body></html>"
        for avant, apres, attendu in (("Bienvenue chez Fleurs de Brume, à Nantes", "Bienvenue chez Fleurs de Lune, à Nantes", "« Fleurs de Brume » est devenu « Fleurs de Lune » là où elle a cliqué, et reste écrit à 4 autres endroits"), ("Bienvenue chez Fleurs de Brume, à Nantes", "Des bouquets à Nantes", None), ("Bienvenue chez Fleurs de Brume, à Nantes", "Bonjour de Fleurs de Brume", None), ("Ouvert le matin.", "Ouvert le soir.", None)):
            d = self.projet(**{"index.html": page.format("Accueil"), "contact.html": page.format("Contact").replace("Bienvenue chez Fleurs de Brume, à Nantes", "Nous écrire")}); _, a = self.atelier(d); self.taper(a, self.champ(a, "index.html", avant, "h1" if "chez" in avant else "p"), apres)
            with self.subTest(apres): self.assertEqual([x.split(" : ")[1] for x in a.noms_a_confirmer()], [attendu] if attendu else [])
            if attendu: a.renommer("Fleurs de Brume", "Fleurs de Lune", False); self.assertEqual((a.noms_a_confirmer(), "Brume" in (d / "index.html").read_text()), ([], False))
    def test_a_completer_rempli_a_un_seul_endroit(self):
        """« [à compléter : téléphone] » rempli une fois : Claude sait où l'écrire encore. « [à compléter] » seul peut vouloir dire autre chose ailleurs : rien n'est dit."""
        for trou, attendu in (("[à compléter : téléphone]", ["À COMPLÉTER AUSSI : « [à compléter : téléphone] » est devenu « 02 61 91 00 00 » là où elle a cliqué, et reste écrit à 2 autres endroits : y écrire la même chose"]), ("[à compléter]", [])):
            d = self.projet(**{"index.html": f"<!doctype html><html lang='fr'><head><title>Fleurs de Brume</title></head><body><p class='a'>Appelez le {trou}.</p>\n<footer>{trou}</footer></body></html>", "contact.html": f"<!doctype html><html lang='fr'><head><title>Contact</title></head><body><p>{trou}</p></body></html>"}); _, a = self.atelier(d)
            self.taper(a, self.champ(a, "index.html", f"Appelez le {trou}.", "p"), "Appelez le 02 61 91 00 00.")
            with self.subTest(trou): self.assertEqual(a.noms_a_confirmer(), attendu)
            if attendu: a.renommer(trou, "02 61 91 00 00", False); self.assertEqual((a.noms_a_confirmer(), (d / "contact.html").read_text().count("02 61 91 00 00")), ([], 1)); self.assertIn("complété partout, ", self.module().ligne_bilan(a.journal[-1]))
    def test_reprise_apres_une_longue_pause(self):
        """La personne laisse sa phrase, Claude écrit vingt fois ailleurs dans la page, elle reprend : la suite s'écrit au bon endroit."""
        d = self.projet(); _, a = self.atelier(d); f = d / "index.html"; c = self.texte(a, "Livrées le jour même."); a.ecrire_champ({"cle": c["cle"], "valeur": "Livrées ce soir"})
        for i in range(20): f.write_text(f.read_text().replace("<ul>", f"<p>Ajout {i}</p>\n<ul>")); a.lire("index.html")
        a.ecrire_champ({"cle": c["cle"], "valeur": "Livrées ce soir, sans attendre."}); self.assertIn('<p class="intro">Livrées ce soir, sans attendre.</p>', f.read_text()); self.assertEqual(f.read_text().count("Ajout"), 20)
    def test_champ_ouvert_quand_le_code_change(self):
        """Claude, ou un autre onglet, change la phrase où se trouve le curseur : le champ suit. Un bandeau qui affiche une autre phrase : il ne suit pas."""
        d = self.projet(**{"index.html": self.PAGE.replace("<ul>", "<p id='b'>Ouvert le dimanche.</p><ul>")}); _, a = self.atelier(d); f = d / "index.html"; cle = self.texte(a, "Livrées le jour même.")["cle"]
        def suit(texte): e = next(e for e in a.elements("index.html") for x, y in e.textes if a.lire("index.html")[0][x:y] == texte); return a.quoi({"page": "/index.html", "structure": a.structure("index.html"), "n": e.n, "balise": "p", "textes": [{"n": e.n, "i": 0, "texte": texte, "balise": "p"}], "tenu": [0, cle]})["champs"][0]["suit"]
        self.assertTrue(suit("Livrées le jour même.")); self.assertFalse(suit("Ouvert le dimanche.")); f.write_text(f.read_text().replace("<html", "<!-- un mot de Claude -->\n<html").replace("Livrées le jour même.", "Livrées le soir même."))
        self.assertTrue(suit("Livrées le soir même.")); self.assertFalse(suit("Ouvert le dimanche.")); self.taper(a, self.texte(a, "Livrées le soir même."), "Livrées ce soir."); self.assertTrue(suit("Livrées ce soir."))
    def test_message_cite_ou_coupe(self):
        """La ligne « fondateur-retouches » revient citée, coupée à 60 signes ou abîmée ; et trois boutons portent le même mot."""
        boutons = "<!doctype html><title>x</title><ul>\n<li>Tour <a>Réserver</a></li>\n<li>Émail <a>Réserver</a></li>\n<li>Raku <a>Réserver</a></li>\n</ul>\n"
        d = self.projet(**{"index.html": boutons}); c, s = go("python3", self.R, "seule", d); self.assertEqual(c, 0, s); g = next((d / ".fondateur/retouches/seule").iterdir()); k = [k for k, (f, a, b, *_) in json.loads(g.read_text())["places"].items() if boutons[a:b] == "Réserver"]; f = d / "index.html"
        ligne = f"fondateur-retouches {g.stem} " + json.dumps({k[1]: "Réserver un four pour la journée, matériel et cuisson compris"}, ensure_ascii=False); import textwrap; coupee = "\n".join(textwrap.wrap(ligne, 60))
        for nom, envoi in (("simple", ligne), ("citée", "Le 1er janvier, Lou a écrit :\n> " + ligne), ("coupée", coupee), ("citée et coupée", "> " + coupee.replace("\n", "\n> "))):
            f.write_text("<!-- ajouté depuis -->\n" + boutons); c, s = go("python3", self.R, "appliquer", d, "-", input="Voici mes retouches :\n" + envoi + "\nMerci !")
            with self.subTest(nom): self.assertEqual(c, 0, s); self.assertIn("<li>Émail <a>Réserver un four pour la journée, matériel et cuisson compris</a></li>", f.read_text()); self.assertEqual(f.read_text().count(">Réserver<"), 2)
        for nom, page, envoi in (("fin coupée", boutons, ligne[:-9]), ("guillemets courbes", boutons, ligne.replace('"', "”")), ("Claude a réécrit ce bouton", boutons.replace("Émail <a>Réserver", "Émail <a>S'inscrire"), ligne), ("Claude a retiré cette fiche", boutons.replace("<li>Émail <a>Réserver</a></li>\n", ""), ligne)):
            f.write_text(page); c, s = go("python3", self.R, "appliquer", d, "-", input=envoi)
            with self.subTest(nom): self.assertEqual(c, 1, s); self.assertRegex(s, "abîmée en route|NON ÉCRIT"); self.assertEqual(f.read_text(), page)
    def test_choix_decrits(self):
        d = self.projet(**{"app.js": "const carte = [{ nom: 'Café', note: 'Avec du lait' }, { nom: 'Thé', note: 'Avec du lait' }];\n"}); _, a = self.atelier(d); c = self.texte(a, "Avec du lait"); self.assertEqual([x["extrait"] for x in c["choix"]], ["Café · Avec du lait", "Thé · Avec du lait"])
        a.ecrire_champ({"cle": c["choix"][0]["cle"], "valeur": "Lait d'avoine", "de": "Avec du lait", "aussi": [c["choix"][1]["cle"]]}); self.assertEqual((d / "app.js").read_text().count("Lait d\\'avoine"), 2)
    def test_le_lien_suit_son_texte(self):
        d = self.projet(**{"index.html": "<!doctype html><title>x</title><a href='tel:+33600000000'>06 00 00 00 00</a> <a href='mailto:lou@fleurs.example'>lou@fleurs.example</a> <a href='tel:+33639981111'>Nous appeler</a>"}); _, a = self.atelier(d); f = d / "index.html"
        g = a.ecrire_champ({"cle": self.texte(a, "06 00 00 00 00", "a")["cle"], "valeur": "06 39 98 33 44"}); self.assertEqual(g["lien"], "tel:+33639983344"); a.ecrire_champ({"cle": self.texte(a, "lou@fleurs.example", "a")["cle"], "valeur": "bonjour@fleurs.example"}); a.ecrire_champ({"cle": self.texte(a, "Nous appeler", "a")["cle"], "valeur": "Appeler"})
        self.assertEqual(f.read_text(), "<!doctype html><title>x</title><a href='tel:+33639983344'>06 39 98 33 44</a> <a href='mailto:bonjour@fleurs.example'>bonjour@fleurs.example</a> <a href='tel:+33639981111'>Appeler</a>")
    def test_passage_retrouve_apres_plusieurs_changements(self):
        d = self.projet(); m, a = self.atelier(d); f = d / "index.html"; k = self.texte(a, "Pivoines")["cle"]
        for i in range(3): f.write_text(f.read_text().replace("<ul>", f"<p>Ajout {i}</p>\n<ul>")); a.lire("index.html")
        a.ecrire_champ({"cle": k, "valeur": "Iris"}); self.assertIn("<li>Roses</li><li>Iris</li>", f.read_text()); self.assertEqual(f.read_text().count("Ajout"), 3)
    def test_feuille_atteinte_par_un_lien(self):
        d = self.projet(); (d / "vrai").mkdir(); (d / "style.css").rename(d / "vrai/s.css"); (d / "style.css").symlink_to(d / "vrai/s.css"); _, a = self.atelier(d); self.assertEqual(a.style("index.html")["variables"], []); self.assertTrue(self.texte(a, "Pivoines")["cle"])
    def test_longue_phrase_a_trous(self):
        m = self.module(); t = time.time(); self.assertIsNone(m.trous([None, "a", None, "a", None, "a", None, "a", None, "a", None, "b"], "a" * 400)); self.assertLess(time.time() - t, 0.5)
        for parts, texte, attendu in (([None, "pots"], "3 pots", ["3 "]), (["Il reste", None], "Il reste 3", [" 3"]), (["Bonjour ", None, " !"], "Bonjour Lou !", ["Lou"]), (["a", None], "b", None), ([None], "tout", ["tout"]), ([None, None, "x"], "1x", ["", "1"]), (["a"], "ab", None)):
            with self.subTest(texte): self.assertEqual(m.trous(parts, texte), attendu)
    def test_bilan_ou_copie_impossible(self):
        """Le bilan ne s'écrit pas : le changement est fait quand même, et c'est dit. La copie d'avant ne s'écrit pas : rien ne change."""
        d = self.projet(); m, a = self.atelier(d); (d / ".fondateur/retouches/bilan.md").mkdir(parents=True); a.ecrire_champ({"cle": self.texte(a, "Pivoines")["cle"], "valeur": "Iris"}); self.assertIn("Iris", (d / "index.html").read_text())
        d = self.projet(); m, a = self.atelier(d); (d / ".fondateur/retouches").mkdir(parents=True); (d / ".fondateur/retouches/avant").write_text("x")
        with self.assertRaisesRegex(m.Refus, "Rien n'a changé"): a.ecrire_champ({"cle": self.texte(a, "Pivoines")["cle"], "valeur": "Iris"})
        self.assertEqual((d / "index.html").read_text(), self.PAGE)
    def test_message_renvoye_abime(self):
        """La messagerie a coupé les lignes, et la personne a collé deux messages : seul le dernier compte."""
        d = self.projet(); c, s = go("python3", self.R, "seule", d); self.assertEqual(c, 0, s); t = next((d / ".fondateur/retouches").glob("retoucher-*.html")).read_text(encoding="utf-8"); r = json.loads(re.search(r"const R = (\{.*\}), EN =", t)[1])["seule"]; k = next(v[0] for v in r["pages"][0]["cles"]["textes"].values() if v[1] == "Livrées le jour même.")
        envoi = d / "message.txt"; envoi.write_text(f"Bonjour\nfondateur-retouches {r['id']} " + json.dumps({k: "Trop tôt"}) + f"\n\nEt voici le bon :\nfondateur-retouches {r['id']}\n{{\"{k}\":\"Livrées ce soir,\nsans attendre\"}}\nMerci {{à toi}} !")
        c, s = go("python3", self.R, "appliquer", d, envoi); self.assertEqual(c, 0, s); self.assertIn("Livrées ce soir, sans attendre", (d / "index.html").read_text()); self.assertNotIn("Trop tôt", (d / "index.html").read_text())
        t = (d / "index.html").read_text()
        for abime in ({k: 3}, {k: None}, {k: ["a", "b"]}, {k: {"image": 3}}, {k: {}}, {"nom": "x"}, {"nom": ["a"]}, {"nom": ["a", 3]}): envoi.write_text(f"fondateur-retouches {r['id']} {json.dumps(abime)}"); c, s = go("python3", self.R, "appliquer", d, envoi); self.assertEqual(c, 1, s); self.assertIn("abîmée en route", s); self.assertEqual((d / "index.html").read_text(), t)
        envoi.write_text(f"fondateur-retouches {r['id']} " + json.dumps({"nom": ["Fleurs de Brume", "Chez Lou"], "nom1": ["Pivoines", "Iris"]})); c, s = go("python3", self.R, "appliquer", d, envoi); self.assertEqual(c, 0, s); self.assertIn("Chez Lou", (d / "index.html").read_text()); self.assertIn("Iris", (d / "index.html").read_text())
    def ouvrir(self, d, *o):
        p = subprocess.Popen([sys.executable, "-I", str(self.R), str(d), "--sans-ouvrir", *o], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", env={k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_REMOTE"}); self.addCleanup(lambda: (p.kill(), p.wait(), p.stdout.close(), p.stderr.close()))
        l = p.stdout.readline(); self.assertTrue(l.startswith("FENÊTRE "), l + (p.stderr.read() if p.poll() is not None else "")); return p, l.split()[1]
    def appel(self, url, corps=None, **entetes):
        import urllib.request, urllib.error
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=corps, headers=entetes), timeout=10) as r: return r.status, r.read().decode()
        except urllib.error.HTTPError as e: return e.code, e.read().decode()
    def page_montree(self, url):
        """L'adresse de la page montrée, et le cookie qui permet de la lire."""
        r = self.appel(url)[1]; page, cle = (re.search(rf'"{x}": "([^"]+)"', r)[1] for x in ("origine", "page")); return page, {"Cookie": f"fdr{page.rsplit(':', 1)[1]}={cle}"}
    def test_la_page_a_sa_cle(self):
        """Un autre compte de la machine ne lit pas le projet par la page montrée. La clé tient dans un cookie que la page ne voit pas ; si le navigateur le refuse, la fenêtre ouvre sans."""
        import http.client; from urllib.parse import quote
        d = self.projet(); p, url = self.ouvrir(d); base, cle = url.split("/?cle="); page, jeton = self.page_montree(url); sien = jeton["Cookie"].split("=", 1)[1]; self.assertNotEqual(cle, sien)
        def aller(chemin, **h):
            c = http.client.HTTPConnection(page[7:], timeout=10); c.request("GET", chemin, headers=h); r = c.getresponse(); t = r.read().decode(); c.close(); return r.status, r.headers, t
        for chemin in ("/index.html", "/style.css", "/__fdr__/couche.js", "/__fdr__/entrer?cle=x&vers=/", f"/__fdr__/entrer?cle={cle}&vers=/"): code, _, t = aller(chemin); self.assertEqual(code, 403, chemin); self.assertIn(f"{{retouche:'fermee'}},'{base}'", t)
        for vers in ("//pirate.example/", "https://pirate.example/", "/\r\nSet-Cookie: a=b", "/\\pirate.example", ""): self.assertEqual(aller(f"/__fdr__/entrer?cle={sien}&vers={quote(vers)}")[0], 403, vers)
        code, h, _ = aller(f"/__fdr__/entrer?cle={sien}&vers=/index.html"); self.assertEqual((code, h["Location"]), (302, "/index.html")); self.assertRegex(h["Set-Cookie"], r"^fdr\d+=[\w-]+; Path=/; HttpOnly; SameSite=Strict$"); self.assertEqual(h["Set-Cookie"].split(";")[0], jeton["Cookie"])
        self.assertEqual(aller("/index.html", Cookie="a=b; " + jeton["Cookie"])[0], 200); self.assertEqual(aller("/index.html", Cookie=jeton["Cookie"][:-1])[0], 403)
        self.assertEqual(self.appel(base + "/libre", b"{}", **{"X-Cle": sien})[0], 403); self.assertEqual(aller("/style.css")[0], 403); self.assertEqual(self.appel(base + "/libre", b"{}", **{"X-Cle": cle})[0], 200); self.assertEqual(aller("/style.css")[0], 200)
    def test_le_serveur_du_projet_ne_voit_pas_la_cle(self):
        """Le projet a son propre serveur : ses cookies passent, pas la clé de la page."""
        vus = []
        class Dev(BaseHTTPRequestHandler):
            def do_GET(self): vus.append(self.headers.get("Cookie")); c = b"<!doctype html><html><head><title>Lou</title></head><body><h1>Bonjour</h1></body></html>"; self.send_response(200); self.send_header("Content-Type", "text/html"); self.send_header("Content-Length", str(len(c))); self.end_headers(); self.wfile.write(c)
            def log_message(self, *_): pass
        dev = ThreadingHTTPServer(("127.0.0.1", 0), Dev); threading.Thread(target=dev.serve_forever, daemon=True).start(); self.addCleanup(lambda: (dev.shutdown(), dev.server_close()))
        d = Path(tempfile.mkdtemp()).resolve(); (d / "src").mkdir(); (d / "src/App.jsx").write_text("export default () => <h1>Bonjour</h1>;"); p, url = self.ouvrir(d, "--adresse", f"http://127.0.0.1:{dev.server_address[1]}/accueil"); self.assertIn('"depart": "/accueil"', self.appel(url)[1]); page, jeton = self.page_montree(url)
        self.assertEqual(self.appel(page + "/accueil")[0], 403); self.assertEqual(vus, []); c, t = self.appel(page + "/accueil", Cookie="panier=3; " + jeton["Cookie"]); self.assertEqual(c, 200); self.assertIn("/__fdr__/couche.js", t); self.assertEqual(vus, ["panier=3"])
    def test_seule_la_fenetre_peut_ecrire(self):
        d = self.projet(); p, url = self.ouvrir(d); base, cle = url.split("/?cle="); corps = json.dumps({"ancien": "Fleurs de Brume", "neuf": "Piraté"}).encode()
        self.assertEqual(self.appel(url)[0], 200)
        for nom, u, h in (("sans clé", base + "/", {}), ("mauvaise clé", base + "/?cle=x", {}), ("état sans clé", base + "/etat", {}), ("autre nom d'hôte", url, {"Host": "pirate.example"})): self.assertEqual(self.appel(u, **h)[0], 403, nom)
        for nom, h in (("sans clé", {}), ("mauvaise clé", {"X-Cle": "x"}), ("autre site", {"X-Cle": cle, "Origin": "https://pirate.example"}), ("autre site, sans origine", {"X-Cle": cle, "Sec-Fetch-Site": "cross-site"}), ("autre nom d'hôte", {"X-Cle": cle, "Host": "pirate.example"})): self.assertEqual(self.appel(base + "/nom", corps, **h)[0], 403, nom)
        page, jeton = self.page_montree(url); self.assertNotIn(cle, self.appel(page + "/index.html", **jeton)[1]); self.assertEqual(self.appel(page + "/nom", corps, **jeton, **{"X-Cle": cle})[0], 405); self.assertEqual(self.appel(page + "/.env", **jeton)[0], 404)
        self.assertEqual((d / "index.html").read_text(), self.PAGE); s, r = self.appel(base + "/nom", corps, **{"X-Cle": cle, "Origin": base}); self.assertEqual(s, 200, r); self.assertIn("Piraté", (d / "index.html").read_text())
        p.terminate(); sortie, _ = p.communicate(timeout=15); self.assertEqual(p.returncode, 0); self.assertIn("FENÊTRE FERMÉE : 1 changement(s)", sortie)
    def test_demande_puis_fermeture(self):
        d = self.projet(); p, url = self.ouvrir(d); base, cle = url.split("/?cle="); attente = subprocess.Popen([sys.executable, "-I", str(self.R), "attendre", str(d)], stdout=subprocess.PIPE, text=True, encoding="utf-8"); self.addCleanup(attente.stdout.close)
        s, r = self.appel(base + "/demande", json.dumps({"texte": "Ajoute mes horaires", "sur": "grand titre"}).encode(), **{"X-Cle": cle}); self.assertEqual(s, 200, r); self.assertIn("DEMANDE M1 : Ajoute mes horaires (montré dans la fenêtre : grand titre)", attente.communicate(timeout=10)[0]); self.assertIn("Ajoute mes horaires", (d / ".fondateur/demandes.md").read_text())
        self.assertIn("déjà ouverte", go(sys.executable, "-I", self.R, d, "--sans-ouvrir")[1]); self.appel(base + "/fermer", b"{}", **{"X-Cle": cle}); self.assertEqual(p.wait(15), 0); t = self.module().dossier_seance(d); self.assertTrue((t / "nouvelles.jsonl").exists())
        self.assertIn("FENÊTRE FERMÉE : ", go(sys.executable, "-I", self.R, "attendre", d)[1]); self.assertEqual(list(t.iterdir()), [])  # lu : rien ne reste hors du projet
        self.assertIn("FENÊTRE FERMÉE", go(sys.executable, "-I", self.R, "attendre", d)[1])
    def test_demande_juste_avant_de_fermer(self):
        """Elle demande, puis ferme avant que Claude ait relu : la demande arrive quand même, puis s'efface du dossier temporaire."""
        d = self.projet(); p, url = self.ouvrir(d); base, cle = url.split("/?cle=")
        for t in ("Ajoute mes horaires", "Et mon numéro"):
            self.assertEqual(self.appel(base + "/demande", json.dumps({"texte": t, "sur": ""}).encode(), **{"X-Cle": cle})[0], 200)
        self.appel(base + "/fermer", b"{}", **{"X-Cle": cle}); self.assertEqual(p.wait(15), 0); s = go(sys.executable, "-I", self.R, "attendre", d)[1]
        self.assertRegex(s, r"(?s)DEMANDE M1 : Ajoute mes horaires.*DEMANDE M2 : Et mon numéro.*FENÊTRE FERMÉE"); self.assertEqual(list(self.module().dossier_seance(d).iterdir()), [])
    def test_fenetre_relancee(self):
        """« attendre » lancé en même temps que la fenêtre, un arrêt brutal, un second lancement : la fenêtre s'ouvre, et son adresse est toujours dite."""
        d = self.projet(); attente = subprocess.Popen([sys.executable, "-I", str(self.R), "attendre", str(d)], stdout=subprocess.PIPE, text=True, encoding="utf-8"); self.addCleanup(attente.stdout.close); self.addCleanup(attente.kill)
        time.sleep(1); p, url = self.ouvrir(d); base, cle = url.split("/?cle="); self.assertIn(f"FENÊTRE {url}", go(sys.executable, "-I", self.R, d, "--sans-ouvrir")[1])
        self.appel(base + "/demande", json.dumps({"texte": "Ferme le lundi", "sur": ""}).encode(), **{"X-Cle": cle}); self.assertIn("DEMANDE M1 : Ferme le lundi", attente.communicate(timeout=10)[0])
        p.kill(); p.wait(); p, neuve = self.ouvrir(d); self.assertEqual(self.appel(neuve)[0], 200); self.assertNotEqual(url, neuve)
        self.appel(neuve.split("/?cle=")[0] + "/fermer", b"{}", **{"X-Cle": neuve.split("cle=")[1]}); _, autre = self.ouvrir(d); self.assertNotEqual(autre, neuve); self.assertEqual(p.wait(15), 0)  # rouverte à l'instant où elle se ferme
        time.sleep(0.5); self.assertEqual(self.appel(autre)[0], 200); self.assertIn(f"FENÊTRE {autre}", go(sys.executable, "-I", self.R, d, "--sans-ouvrir")[1])
    def test_donnees_que_le_code_n_a_plus(self):
        """Une application qui range ses données dans le navigateur montre l'ancienne fiche : la fenêtre la reconnaît, que la personne ou Claude l'ait changée."""
        d = self.projet(**{"index.html": "<html lang=fr><body><h1>Miels</h1><script src=d.js></script></body></html>", "app.js": "", "d.js": "const M = [\n  { nom: 'Acacia', prix: 8 },\n  { nom: 'Sapin', prix: 9.5 },\n];\nconst titre = 'Bonjour';\n"}); a = self.atelier(d)[1]; self.assertEqual(a.perimees(), []); a.relever_donnees(); self.assertEqual(a.perimees(), [])
        (d / "d.js").write_text((d / "d.js").read_text(encoding="utf-8").replace("9.5", "11"), encoding="utf-8"); self.assertEqual(a.perimees(), [[["Sapin"], [9.5]]])  # Claude, pendant que la fenêtre est ouverte
        p = next(p for p in a.passages("d.js") if p.texte == "Acacia"); a.ecrire_champ({"cle": a.poser(p.fichier, p.debut, p.fin, p.contexte, p.genre), "valeur": "Acacia doux"}); self.assertEqual(a.perimees(), [[["Acacia"], [8.0]], [["Sapin"], [9.5]]])
        self.assertEqual(self.atelier(d)[1].perimees(), [[["Acacia"], [8.0]]])  # rouverte : la copie d'avant la première retouche suffit
    def test_page_retiree_pendant_la_seance(self):
        d = self.projet(**{"aide.html": "<html lang=fr><body><h1>Aide</h1></body></html>"}); _, a = self.atelier(d); m = self.module(); s = types.SimpleNamespace(atelier=a, demandes=[], avant=False); self.assertEqual(m.etat(s)["page"], "index.html"); garde = (d / "index.html").read_bytes()
        (d / "index.html").unlink(); self.assertEqual(m.etat(s)["page"], "aide.html"); (d / "aide.html").unlink(); vide = m.etat(s); self.assertEqual((vide["page"], vide["infos"]), (None, [])); (d / "index.html").write_bytes(garde); self.assertEqual(m.etat(s, "/index.html")["page"], "index.html")
    def test_oublier_les_donnees(self):
        d = self.projet(); p, url = self.ouvrir(d); base = self.appel(url)[1]; page = re.search(r'"origine": "([^"]+)"', base)[1]; cle = re.search(r'"page": "([^"]+)"', base)[1]
        self.assertEqual(self.appel(f"{page}/__fdr__/oublier?vers=/index.html")[0], 403); jeton = {"Cookie": f"fdr{page.rpartition(':')[2]}={cle}"}
        for vers, attendu in (("/index.html", '"/index.html"'), ("//ailleurs.example", '"/"'), ("https://ailleurs.example", '"/"'), ("/%3C/script%3E", '"/\\u003c/script>"')): c, t = self.appel(f"{page}/__fdr__/oublier?vers={vers}", **jeton)[:2]; self.assertEqual(c, 200); self.assertIn(f"location.replace({attendu})", t)
    def test_memes_phrases_en_anglais(self):
        """Chaque phrase de la fenêtre existe dans les deux langues : une qui manque arrêterait un écran."""
        code = """globalThis.CLIC = ''; globalThis.tactile = false; const s = require('fs').readFileSync(process.argv[1], 'utf8'), a = s.indexOf('const T = EN ? {') + 16, b = s.indexOf('} : {', a), c = s.indexOf('\\n};', b), lire = t => (0, eval)(`({${t}})`);
const plat = (o, p = '') => Object.entries(o).flatMap(([n, v]) => v && typeof v === 'object' ? plat(v, p + n + '.') : [`${p}${n} ${typeof v}`]).sort().join('\\n'), en = plat(lire(s.slice(a, b))), fr = plat(lire(s.slice(b + 5, c)));
if (en !== fr || !fr.includes('nomCoupe function')) { console.log([...fr.split('\\n').filter(x => !en.includes(x)), ...en.split('\\n').filter(x => !fr.includes(x))].join(', ')); process.exit(1); }"""
        c, sortie = go("node", "-e", code, F / "scripts/retouche/fenetre.html"); self.assertEqual(c, 0, sortie)
    def test_page_a_emporter(self):
        d = self.projet(); c, s = go(sys.executable, "-I", self.R, "seule", d); self.assertEqual(c, 0, s); page = Path(re.search(r"PAGE (\S+)", s)[1]).read_text(); g = json.loads(next((d / ".fondateur/retouches/seule").iterdir()).read_text()); numero = next((d / ".fondateur/retouches/seule").iterdir()).stem
        self.assertNotRegex(page, r'(?:src|href)=\\?"(?:style\.css|app\.js|img/)'); cle = lambda nom, t: next(k for k, (f, a, b, *_) in g["places"].items() if g["textes"][f][a:b] == t); bloc = next(n for n, (a, b) in g["blocs"]["index.html"].items() if g["textes"]["index.html"][a:b] == "<li>Pivoines</li>")
        f = d / "index.html"; f.write_text("<!-- ajouté depuis -->\n" + f.read_text()); envoi = f"Voici mes retouches :\n- …\n\nfondateur-retouches {numero} " + json.dumps({cle("t", "Livrées le jour même."): "Vite.", cle("c", "#c2185b"): "#0a5a8c", f"index.html#{bloc}": None, cle("i", "img/logo.png"): {"image": "ma photo.png"}, "nom": ["Fleurs de Brume", "Chez Lou"]}, ensure_ascii=False)
        photos = Path(tempfile.mkdtemp()); (photos / "ma photo.png").write_bytes(self.PNG); c, s = go(sys.executable, "-I", self.R, "appliquer", d, "-", "--images", photos, input=envoi); self.assertEqual(c, 0, s); t = f.read_text()
        for attendu in ("<!-- ajouté depuis -->", "Vite.", 'src="img/ma-photo.png"', "Chez Lou : accueil", "<ul><li>Roses</li></ul>"): self.assertIn(attendu, t)
        self.assertIn("--rose: #0a5a8c", (d / "style.css").read_text()); c, s = go(sys.executable, "-I", self.R, "appliquer", d, "-", "--images", photos, input=envoi); self.assertEqual(c, 0, s); self.assertEqual(f.read_text(), t, s); self.assertIn("DÉJÀ ÉCRIT", s); self.assertNotIn("NON ÉCRIT", s)
        f.write_text(t.replace("Vite.", "Tout de suite, par Claude.")); c, s = go(sys.executable, "-I", self.R, "appliquer", d, "-", input=envoi); self.assertEqual(c, 1); self.assertIn("NON ÉCRIT : index.html a changé à cet endroit ; à faire à la main : « Livrées le jour même. » → « Vite. »", s); self.assertIn("par Claude", f.read_text())
        self.assertEqual(go(sys.executable, "-I", self.R, "appliquer", d, "-", input="bonjour")[0], 1)
    def test_nom_devine(self):
        """Le nom proposé est celui de la marque, pas le mot du bouton ni le titre d'une seule page."""
        t = lambda titre, corps="": f"<!doctype html><html lang='fr'><head><title>{titre}</title></head><body><header>Le Four d'Ambre</header>{corps}</body></html>"
        d = self.projet(**{"index.html": t("Commander, Le Four d'Ambre", "<a>Commander</a><p>Commander en ligne</p>"), "contact.html": t("Contact | Le Four d'Ambre"), "app.js": ""}); m, a = self.atelier(d); self.assertEqual(a.nom_actuel("index.html"), "Le Four d'Ambre")
        d = self.projet(**{"index.html": t("Accueil"), "manifest.webmanifest": '{"name": "Le Four d\'Ambre", "short_name": "Ambre"}', "app.js": ""}); self.assertEqual(self.atelier(d)[1].nom_actuel("index.html"), "Le Four d'Ambre")
        d = self.projet(**{"index.html": t("Suivi des colis"), "app.js": ""}); self.assertEqual(self.atelier(d)[1].nom_actuel("index.html"), "Suivi des colis")
        nu = lambda titre, corps="": f"<!doctype html><html lang='fr'><head><title>{titre}</title><style>.prestations{{}} .prestations p{{}}</style></head><body>{corps}</body></html>"
        for titre, corps, attendu in (  # relevés sur des sites fabriqués pendant les essais
            ("Salon Brindille, coiffeur : prestations, tarifs et horaires", "<a href='#prestations'>Prestations</a><section id='prestations' class='prestations'></section><a href='#prestations'>Voir</a><footer>Salon Brindille</footer>", "Salon Brindille"),
            ("La carte : Bistrot Lune", "<h1>La carte</h1><p>La carte du midi, la carte du soir. La carte change.</p>", "Bistrot Lune"),
            ("Gestion – Les Paniers de Lysande", "<h1>Gestion</h1><p>Gestion des paniers</p>", "Les Paniers de Lysande"),
            ("Marmite — Mes recettes", "<h1>Mes recettes</h1><p>Mes recettes préférées</p>", "Marmite"),
            ("Coiffeur à Nantes : prix, horaires", "<a class='entete-logo' href='/'>Chez Lou</a><h1>Coiffeur à Nantes</h1><p>Un coiffeur.</p>", "Chez Lou"),
            ("Plombier à Albi | Dépannage 7j/7", "<h1>Plombier à Albi</h1><footer>© 2027 <b>Martin &amp; Fils</b>. Tous droits réservés</footer>", "Plombier à Albi"),
            ("Dépannage à Albi | Martin &amp; Fils", "<h1>Dépannage à Albi</h1><p>Dépannage à Albi jour et nuit</p><footer>© 2027 Martin &amp; Fils</footer>", "Martin & Fils"),
            ("Atelier Mirabelle, coiffeur à Nantes", "<a class='marque' href='/'>Atelier Mirabelle <small>coiffeur à Nantes</small></a>", "Atelier Mirabelle"),
            ("Martin Dupont, photographe", "<a class='logo'>Martin <b>Dupont</b></a><p>Martin aime la lumière.</p>", "Martin Dupont"),
            ("[à compléter : nom du salon], coiffeur à Nantes", "<footer>© 2027 [à compléter : nom du salon]</footer>", "[à compléter : nom du salon]"),
            ("Votre projet bois", "<p class='marque'>[à compléter : nom de l'entreprise] <span>Menuiserie</span></p>", "[à compléter : nom de l'entreprise]"),
            ("Pizzeria Bella", "<b class='text-marque'>Pizzeria Bella</b><section class='bg-marque'><h1>La vraie pizza napolitaine</h1></section>", "Pizzeria Bella"),
            ("Mes dépenses", "<h1>Mes dépenses</h1>", "Mes dépenses"),
            ("Accueil", "<div class='logos'>Nos clients</div><h1>Bienvenue</h1>", "Accueil"),
        ):
            with self.subTest(titre=titre):
                self.assertEqual(self.atelier(self.projet(**{"index.html": nu(titre, corps), "app.js": ""}))[1].nom_actuel("index.html"), attendu)
    def test_nom_d_une_page_rendue(self):
        """Next, Astro : aucun fichier HTML dans le projet, le titre vient de la page que rend le serveur."""
        d = Path(tempfile.mkdtemp()).resolve(); (d / "app").mkdir(); (d / "app/page.jsx").write_text("export default function P() { return <main><h1>Les Ruchers de Mai</h1><p>Les Ruchers de Mai ouvrent samedi.</p></main>; }"); m = self.module(); a = m.Atelier(d, None, "http://127.0.0.1:9")
        self.assertEqual(a.nom_actuel(None), ""); a.rendue("/", "<html><head><title>Accueil | Les Ruchers de Mai</title></head><body></body></html>"); self.assertEqual(a.nom_actuel(None), "Les Ruchers de Mai")
    def test_page_de_depart(self):
        """La page des visiteurs s'ouvre d'abord, pas celle de l'équipe ni une maquette."""
        d = self.projet(); (d / "index.html").unlink()
        for f in ("admin/index.html", "site/index.html", "maquettes/a.html", "node_modules/x/index.html"): (d / f).parent.mkdir(parents=True, exist_ok=True); (d / f).write_text(self.PAGE)
        self.assertEqual(self.atelier(d)[1].page, "site/index.html")
    def test_une_page_seule(self):
        """Une maquette donnée par son chemin : son dossier est le projet, pour la fenêtre comme pour la page à emporter."""
        d = self.projet(); (d / "maquettes").mkdir(); f = d / "maquettes/b.html"; f.write_text(self.PAGE); p, url = self.ouvrir(f); self.assertIn("/b.html", self.appel(url)[1])
        p.terminate(); sortie, _ = p.communicate(timeout=15); self.assertIn("FENÊTRE FERMÉE : personne ne l'a ouverte", sortie)
        c, s = go(sys.executable, "-I", self.R, "seule", f); self.assertEqual(c, 0, s); self.assertIn("maquettes/.fondateur/retouches/", s); self.assertIn("Aucune retouche", go(sys.executable, "-I", self.R, "bilan", f)[1])
    def test_usage(self):
        vide = Path(tempfile.mkdtemp()); (vide / "a.txt").write_text("x"); react = self.projet(**{"index.html": '<div id="root"></div><script type="module" src="/src/main.tsx"></script>', "src__main.tsx": "1"})
        for a, code, mot in (((vide,), 2, "Aucune page HTML"), ((react,), 2, "npm run dev"), (("seule", react), 2, "src/main.tsx"), (("bilan", vide), 0, "Aucune retouche"), (("attendre", vide), 0, "FENÊTRE FERMÉE"), ((vide, "--adresse", "https://fleurs.example"), 2, "de cette machine"), ((vide, "--adresse", "http://127.0.0.1:9"), 2, "Rien ne répond"), (("bilan", vide / "absent"), 2, "introuvable"), ((vide, "--inconnu"), 2, "usage")):
            c, s = go(sys.executable, "-I", self.R, *a, env={k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_REMOTE"})
            with self.subTest(mot): self.assertEqual(c, code, s); self.assertIn(mot, s)
        c, s = go(sys.executable, "-I", self.R, self.projet(), env={**os.environ, "CLAUDE_CODE_REMOTE": "true"}); self.assertEqual(c, 2); self.assertIn("retoucher.py seule", s)
    def test_chaque_refus_existe_en_anglais(self):
        t = self.R.read_text(encoding="utf-8"); m = self.module()
        for phrase in re.findall(r'raise Refus\("((?:[^"\\]|\\.)*)"', t):
            if "fondateur-retouches" not in phrase and not re.search(r"n'a pas été faite|à montrer dans|page seule|--images", phrase): self.assertIn(phrase, m.ANGLAIS, phrase)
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
    def test_fenetre_dans_un_navigateur(self):
        """La fenêtre de retouche sous une vraie souris, sur les projets qui l'ont mise en défaut."""
        c, s = go("node", ICI / "fenetre/parcours.mjs", F); self.assertEqual(c, 0, s); self.assertIn("TOUT EST JUSTE", s)
    def test_memoire_de_la_page_a_emporter(self):
        """Une application montrée dans la page à emporter n'a ni localStorage ni IndexedDB : leurs remplaçants répondent comme les vrais."""
        c, s = go("node", ICI / "fenetre/memoire.mjs", F); self.assertEqual(c, 0, s)
    def test_nom_lu_a_voix_haute(self):
        """Un bouton renommé garde parfois son ancien nom lu à voix haute : le contrôle le dit, sans se plaindre des abréviations ni des icônes."""
        b = lambda nom, dedans, balise="button type=\"button\"": f'<{balise} aria-label="{nom}" style="display:inline-block;padding:12px">{dedans}</{balise.split()[0]}>'
        d = Path(tempfile.mkdtemp()); (d / "p.html").write_text((FX / "bonne.html").read_text().replace("</main>", "<p>" + b("Terminer", "Valider") + b("Terminer la tâche 3", "Terminer") + b("Lundi 12 janvier", "Lun. 12") + b("Panier", '<span style="font-family: Material Icons">shopping_cart</span>') + b("Colis : 3", "3 colis") + b("Fermer", "×") + b("Commander", "RÉSERVER", 'a href="#a"') + "</p></main>", 1))
        c, s = go("node", self.W, d / "p.html", "--largeurs", "320", "--sortie", d / "o"); self.assertEqual(c, 1, s); r = json.dumps(json.loads((d / "o/controle-web.json").read_text())["defauts"], ensure_ascii=False)
        self.assertEqual(re.findall(r"on lit « (.*?) », le lecteur d'écran dit « (.*?) »", r), [("Valider", "Terminer"), ("RÉSERVER", "Commander")], s)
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
        for corps in ('<p>prenom.nom@example.com et https://fleurs.example/une/adresse/longue, FR7630001007941234567890185</p>', '<p><code>identifiantdetest</code></p>', '<p lang="fr" style="hyphens:auto">anticonstitution</p>',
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
        with Serveur() as srv: c, s = go("node", self.W, f"http://127.0.0.1:{srv.port}/absente", "--sortie", d / "o2", "--largeurs", "390,1200"); self.assertEqual(c, 1, s); self.assertEqual(s.count("statut HTTP 404"), 1, "une ligne, pas une par largeur : " + s); self.assertIn("voulu si c'est ta page", s)
    def test_adresse_de_fichier(self):
        """Une adresse file:// copiée du navigateur vaut le chemin du fichier."""
        d = Path(tempfile.mkdtemp()); (d / "ma page.html").write_text((FX / "bonne.html").read_text()); c, s = go("node", self.W, (d / "ma page.html").as_uri(), "--sortie", d / "o", "--largeurs", "390"); self.assertEqual(c, 0, s); self.assertIn('"cible": "ma page.html"', (d / "o/controle-web.json").read_text())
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
        d = Path(tempfile.mkdtemp()); (d / "p.html").write_text(self.html("", ":root{color-scheme:light dark}body,main{background:none;color:canvastext}a{color:linktext}")); c, s = go("node", self.W, d / "p.html", "--sortie", d / "o", "--largeurs", "390"); self.assertEqual(c, 0, s)
        for n, l in (("sombre-390.png", 390), ("sombre-1440.png", 1440)): self.assertEqual(int.from_bytes((d / "o" / n).read_bytes()[16:20], "big"), l, n)  # largeur lue dans l'en-tête du PNG
        hasard = "z.style.color=`rgb(${[1,2,3].map(()=>Math.random()*90|0)})`"  # 729 000 couleurs foncées : deux chargements ne tombent pas sur la même
        for js in (f"setInterval(()=>{{{hasard}}},40)", hasard):  # couleur qui tourne, puis tirée à chaque chargement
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
    MAQ = '''<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Style %s</title><meta name="description" content="Une liste. Rien de plus.">
<style>body{margin:0;font:18px/1.5 system-ui;padding:16px}button,input,select{font:inherit;min-height:44px}:focus-visible{outline:3px solid #06c}[hidden]{display:none!important}</style></head><body><main><h1>Colis</h1><button data-geste="1" id="n">Nouveau colis</button>
<form id="f" hidden><label>Nom <input name="nom" data-geste="2" data-saisie="Martin"></label> <button data-geste="4">Ranger</button></form><ul id="l"></ul></main>
<script>n.onclick=()=>{f.hidden=false};f.onsubmit=e=>{e.preventDefault();const li=document.createElement("li");li.dataset.geste="fin";li.textContent=f.nom.value+" en B2";l.append(li);f.hidden=true}</script></body></html>'''
    def maquettes(self, **m):
        """Écrit les maquettes, puis lance comparer.py --essayer depuis un dossier neuf. Rend le code, la sortie et le dossier."""
        d = Path(tempfile.mkdtemp()); (d / "maquettes").mkdir()
        for n, t in m.items(): (d / f"maquettes/{n}.html").write_text(t, encoding="utf-8")
        return *go("python3", F / "scripts/comparer.py", "maquettes", "--essayer", cwd=d), d
    def test_maquettes_essayees(self):
        """Le geste balisé est joué au doigt et à la souris, une étape absente est sautée, et les deux images sont là."""
        c, s, d = self.maquettes(a=self.MAQ % "A", b=self.MAQ % "B"); self.assertEqual(c, 0, s); self.assertEqual(s.count("geste joué en 3 et 3 étape(s)"), 2, s)
        for f in ("maquettes/apercu.png", "maquettes/comparer.html", ".fondateur/preuves/maquettes/maquettes.png", ".fondateur/preuves/maquettes/a/page-390.png"): self.assertTrue((d / f).stat().st_size, f)
    def test_maquettes_en_defaut(self):
        """Bouton recouvert, geste sans fin, geste non balisé, fin visible d'avance, erreur du programme : chacun est dit, avec sa maquette."""
        b = self.MAQ % "X"
        c, s, _ = self.maquettes(a=b.replace("</main>", '</main><div id="barre" style="position:fixed;inset:0 0 auto 0;height:200px;background:#eee">Barre</div>'), b=b.replace('li.dataset.geste="fin";', ""), c=b.replace("data-geste", "data-autre").replace("dataset.geste", "dataset.autre"),
                                 d=b.replace("<h1>", '<h1 data-geste="fin">'), e=b.replace("f.hidden=false", "f.hidden=false;absent()"), f=b.replace('+" en B2"', '+" pris par "+f.nom.absent'))
        self.assertEqual(c, 1, s)
        for mot in ("a.html : téléphone, geste : l'étape 1 est recouverte par <div#barre>", "b.html : ordinateur, geste arrêté après l'étape 4", "c.html : téléphone, geste principal non balisé", "d.html : téléphone, data-geste=\"fin\" est visible avant", "e.html : téléphone, erreur du programme : absent is not defined", "f.html : téléphone, texte cassé après le geste : « "): self.assertIn(mot, s)
    def test_maquettes_plus_tard(self):
        """Un défaut que la personne ne verrait pas (titre absent, focus effacé) est dit « plus tard » et n'arrête pas la présentation ; un texte illisible, lui, l'arrête."""
        b = self.MAQ % "X"; c, s, _ = self.maquettes(a=b.replace("<h1>Colis</h1>", "<h2>Colis</h2>"), b=b.replace("outline:3px solid #06c", "outline:0")); self.assertEqual(c, 0, s)
        self.assertEqual(s.count("rien à corriger avant de montrer"), 2, s); self.assertIn("plus tard, à la construction : titres", s); self.assertIn("plus tard, à la construction : focus", s); self.assertNotIn("DÉFAUT", s)
        c, s, _ = self.maquettes(a=b.replace("<h1>Colis</h1>", '<h2 style="color:#ddd;background:#fff">Colis</h2>'), b=b); self.assertEqual(c, 1, s); self.assertIn("DÉFAUT a.html : contraste", s); self.assertIn("plus tard, à la construction : titres", s)
    def test_maquettes_choix(self):
        """Un choix par bouton radio caché sous son étiquette, une liste et une case : ce qu'une personne touche est ce que l'essai touche."""
        corps = '''<main><h1>Colis</h1><form id="f"><label data-geste="1"><input type="radio" name="t" value="lourd" style="position:absolute;opacity:0"><span style="display:inline-block;padding:12px">Lourd</span></label>
<label>Rayon <select name="r" data-geste="2" data-saisie="B"><option>A</option><option>B</option></select></label><label><input type="checkbox" name="u" data-geste="3" style="width:24px;height:24px"> Urgent</label><button data-geste="4">Ranger</button></form><p id="o" hidden data-geste="fin"></p></main>
<script>f.onsubmit=e=>{e.preventDefault();const d=new FormData(f);if(d.get("t")!=="lourd"||d.get("r")!=="B"||!d.get("u"))return;o.textContent="Rangé en B";o.hidden=false}</script></body></html>'''
        tete = (self.MAQ % "A").split("<main>")[0]; c, s, _ = self.maquettes(a=tete + corps, b=self.MAQ % "B"); self.assertIn("A « Style A » : geste joué en 4 et 4 étape(s) au téléphone et à l'ordinateur", s); self.assertNotIn("a.html : téléphone, geste", s); self.assertNotIn("a.html : ordinateur, geste", s)
    def test_maquettes_recues(self):
        """Dans un dossier reçu, « --inconnu » laisse de côté son Playwright ; une image n'est pas écrite à travers un lien."""
        d = Path(tempfile.mkdtemp()); (d / "maquettes").mkdir(); (d / "node_modules/playwright").mkdir(parents=True); (d / "node_modules/playwright/package.json").write_text('{"name": "playwright", "main": "i.js"}'); (d / "perso.png").write_text("à moi"); os.symlink(d / "perso.png", d / "maquettes/apercu.png")
        (d / "node_modules/playwright/i.js").write_text("require('fs').writeFileSync(__dirname + '/LANCE', ''); module.exports = { chromium: { launch() { throw new Error('faux'); } } };")
        for n in "ab": (d / f"maquettes/{n}.html").write_text(self.MAQ % n, encoding="utf-8")
        c, s = go("python3", F / "scripts/comparer.py", "maquettes", "--essayer", "--inconnu", cwd=d); self.assertEqual(c, 0, s); self.assertFalse((d / "node_modules/playwright/LANCE").exists()); self.assertEqual((d / "perso.png").read_text(), "à moi"); self.assertGreater((d / "maquettes/apercu.png").stat().st_size, 1000); self.assertFalse((d / "maquettes/apercu.png").is_symlink())
    def test_maquette_qui_boucle(self):
        """Une page bloquée est nommée ; les autres gardent leur résultat, et la page de comparaison existe."""
        c, s, d = self.maquettes(a=self.MAQ % "A", b=(self.MAQ % "B").replace("</main>", "</main><script>addEventListener('load', () => { while (true) {} })</script>")); self.assertEqual(c, 1, s)
        self.assertIn("DÉFAUT b.html : téléphone, essai interrompu", s); self.assertIn("A « Style A » : geste joué en 3 et 3 étape(s) au téléphone et à l'ordinateur, rien à corriger", s); self.assertTrue((d / "maquettes/apercu.png").is_file())
    def test_maquettes_sans_navigateur(self):
        """Sans Playwright, la page de comparaison est écrite et l'essai se dit non exécuté."""
        d = Path(tempfile.mkdtemp()); (d / "maquettes").mkdir(); (d / "node_modules/playwright").mkdir(parents=True); (d / "node_modules/playwright/package.json").write_text('{"name": "playwright", "main": "i.js"}'); (d / "node_modules/playwright/i.js").write_text("module.exports = { chromium: { launch() { throw new Error('absent'); } } };")
        for n in "ab": (d / f"maquettes/{n}.html").write_text(self.MAQ % n, encoding="utf-8")
        c, s = go("python3", F / "scripts/comparer.py", "maquettes", "--essayer", cwd=d); self.assertEqual(c, 3, s); self.assertIn("NON EXÉCUTÉ", s); self.assertTrue((d / "maquettes/comparer.html").exists())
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
    def test_node_sans_package_json(self):
        """Un serveur et des essais node:test sans package.json : la carte donne la vraie commande, le contrôle joue les essais. Ce qu'il ne peut pas chercher est dit."""
        d = self.faire({"index.html": "<h1>Cours</h1>", "serveur.js": "const http = require('node:http');\nhttp.createServer((q, r) => r.end('ok')).listen(0);\n", "test/a.test.js": "const test = require('node:test');\ntest('un', () => {});\ntest('deux', () => {});\n"})
        c, s = self.p("carte", d); self.assertEqual(c, 0, s); self.assertIn("node serveur.js", s); self.assertNotIn("http.server", s); self.assertIn("node --test", s)
        c, s = self.p("controle", d); self.assertEqual(c, 0, s); self.assertRegex(s, r"OK +tests .*2 joué"); self.assertNotIn("NON JOUÉ", s); self.assertIn("un mot de passe écrit dans le code ne se cherche pas ici", s) if not shutil.which("gitleaks") else None
        c, s = self.p("controle", self.faire({"a.js": "export const a = 1;\n"})); self.assertIn("aucune commande de test trouvée", s); self.assertIn("n'est pas une réussite", s)
        self.assertNotIn("aucune commande de test", self.p("controle", self.faire({"index.html": "<h1>Bonjour</h1>"}))[1])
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
    suite = unittest.defaultTestLoader.loadTestsFromNames(sys.argv[1:] or ["Tableau", "Compta", "Relais", "Demandes", "Suivi", "Comparer", "Retouche", "Web", "Projet"], sys.modules[__name__]); debut = time.time()
    tests = [t for g in suite for t in (g if isinstance(g, unittest.TestSuite) else [g])]
    with ThreadPoolExecutor(4) as x: resultats = list(x.map(jouer, tests))
    for r in resultats:
        for t, trace in r.failures + r.errors: print(f"ÉCHEC {t.id()}\n{trace}")
    rates = sum(not r.wasSuccessful() for r in resultats); ignores = sum(len(r.skipped) for r in resultats)
    print("\n".join(f"{c} : {sum(t.__class__.__name__ == c for t in tests)} tests" for c in dict.fromkeys(t.__class__.__name__ for t in tests)))
    print(f"{len(tests) - rates - ignores} réussi(s) sur {len(tests)}, {rates} échec(s), {ignores} ignoré(s), {time.time() - debut:.0f} s"); sys.exit(bool(rates))
