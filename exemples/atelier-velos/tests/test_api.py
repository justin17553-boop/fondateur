"""Contrat HTTP : routes, erreurs, protections, rafale et double envoi."""

import json
import re
import socket
import threading
import time
import unittest
from unittest import mock
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import regles
import serveur
from tests.outils import Serveur, compter, demande

RACINE = Path(__file__).resolve().parent.parent


class Routes(Serveur, unittest.TestCase):
    def json(self, methode, chemin):
        statut, _, contenu = self.appeler(methode, chemin)
        return statut, json.loads(contenu)

    def test_prestations(self):
        statut, corps = self.json("GET", "/api/prestations")
        self.assertEqual(statut, 200)
        self.assertEqual(
            [(p["id"], p["duree_min"], p["prix_eur"]) for p in corps["prestations"]],
            [("crevaison", 30, 14), ("reglage", 45, 25), ("diagnostic", 30, 15),
             ("revision", 90, 69)],
        )

    def test_la_page_reprend_les_prestations_du_serveur(self):
        page = (RACINE / "public" / "index.html").read_text(encoding="utf-8")
        for prestation in regles.PRESTATIONS:
            with self.subTest(prestation["id"]):
                self.assertIn(f'value="{prestation["id"]}"', page)
                self.assertIn(f'data-prix="{prestation["prix_eur"]}"', page)
                self.assertIn(f'{prestation["duree_min"]}&nbsp;min', page)

    def test_creneaux(self):
        self.reserver(demande())
        self.reserver(demande(heure="14:00"))
        self.reserver(demande(heure="14:00"))
        self.maintenant = datetime(2027, 1, 5, 9, 30)
        statut, corps = self.json("GET", "/api/creneaux?date=2027-01-05")
        self.assertEqual(statut, 200)
        self.assertEqual(corps["ouvert"], True)
        self.assertEqual(
            [(c["heure"], c["places"], c["disponible"]) for c in corps["creneaux"]],
            [("09:00", 2, False), ("10:30", 1, True), ("14:00", 0, False),
             ("15:30", 2, True), ("17:00", 2, True)],
        )

    def test_creneaux_jour_ferme(self):
        self.assertEqual(
            self.json("GET", "/api/creneaux?date=2027-01-10"),
            (200, {"date": "2027-01-10", "ouvert": False, "creneaux": []}),
        )

    def test_creneaux_date_refusee(self):
        for requete in ("", "?date=", "?date=2027-01-04", "?date=2027-02-05", "?date=demain",
                        "?date=2027-01-05&date=2027-01-06"):
            with self.subTest(requete):
                statut, corps = self.json("GET", "/api/creneaux" + requete)
                self.assertEqual(statut, 422)
                self.assertEqual(corps["erreur"]["code"], "saisie_invalide")
                self.assertIn("date", corps["erreur"]["champs"])

    def test_reservation_creee_puis_rejouee(self):
        corps = demande()
        statut, reponse = self.reserver(corps)
        self.assertEqual(statut, 201)
        self.assertEqual(set(reponse), {"reference", "prestation", "date", "heure"})
        self.assertEqual(self.reserver(corps), (200, reponse))
        statut, refus = self.reserver({**corps, "nom": "Autre Personne"})
        self.assertEqual((statut, refus["erreur"]["code"]), (409, "cle_reutilisee"))
        self.assertEqual(compter(self.base), 1)

    def test_saisie_invalide_tous_les_champs(self):
        statut, corps = self.reserver({})
        self.assertEqual(statut, 422)
        self.assertEqual(
            set(corps["erreur"]["champs"]),
            {"prestation", "date", "heure", "nom", "telephone", "cle_envoi"},
        )
        self.assertEqual(corps["erreur"]["message"], "Vérifiez les champs signalés.")

    def test_date_passee_fermee_hors_horizon_ou_trop_tard(self):
        self.maintenant = datetime(2027, 1, 5, 13, 15)
        for changements, champ in (({"date": "2027-01-02"}, "date"),
                                   ({"date": "2027-01-10"}, "date"),
                                   ({"date": "2027-02-06"}, "date"),
                                   ({"heure": "14:00"}, "heure")):
            with self.subTest(changements):
                statut, corps = self.reserver(demande(**changements))
                self.assertEqual(statut, 422)
                self.assertEqual(list(corps["erreur"]["champs"]), [champ])
        self.assertEqual(compter(self.base), 0)

    def test_json_casse_ou_non_objet(self):
        for corps in ("{", "[]", '"a"', "12", "null", b"\xff\xfe", "[" * 4000, ""):
            with self.subTest(corps=corps[:10]):
                statut, reponse = self.reserver(corps)
                self.assertEqual(statut, 400)
                self.assertEqual(reponse["erreur"]["code"], "requete_invalide")

    def test_format_refuse(self):
        for type_ in ("text/plain", "application/x-www-form-urlencoded", "application/jsonp"):
            with self.subTest(type_):
                statut, reponse = self.reserver(demande(), {"Content-Type": type_})
                self.assertEqual((statut, reponse["erreur"]["code"]), (415, "format_refuse"))
        statut, _ = self.reserver(demande(), {"Content-Type": "application/json; charset=utf-8"})
        self.assertEqual(statut, 201)

    def test_corps_trop_gros(self):
        for taille in (4097, 2_000_000):
            with self.subTest(taille):
                statut, reponse = self.reserver(b"a" * taille)
                self.assertEqual((statut, reponse["erreur"]["code"]), (413, "taille_invalide"))

    def brut(self, requete):
        with socket.create_connection(("127.0.0.1", self.port), timeout=5) as prise:
            prise.sendall(requete)
            recu = b""
            while morceau := prise.recv(65536):
                recu += morceau
        return recu

    def test_taille_non_annoncee_ou_incoherente(self):
        debut = (f"POST /api/reservations HTTP/1.1\r\nHost: 127.0.0.1:{self.port}\r\n"
                 "Content-Type: application/json\r\n").encode()
        self.assertIn(b" 411 ", self.brut(debut + b"\r\n"))
        self.assertIn(b" 411 ", self.brut(debut + b"Transfer-Encoding: chunked\r\n\r\n0\r\n\r\n"))
        self.assertIn(b" 411 ", self.brut(debut + b"Content-Length: -1\r\n\r\n"))
        self.assertIn(b" 411 ", self.brut(debut + b"Content-Length: 2\r\nContent-Length: 3\r\n\r\n{}"))
        self.assertIn(b" 413 ", self.brut(debut + b"Content-Length: " + b"9" * 5000 + b"\r\n\r\n"))

    def test_http_0_9_sans_en_tetes(self):
        for requete in (b"GET /\r\n\r\n", b"GET /api/prestations\r\n\r\n",
                        f"GET / HTTP/0.9\r\nHost: 127.0.0.1:{self.port}\r\n\r\n".encode()):
            with self.subTest(requete):
                recu = self.brut(requete)
                self.assertTrue(recu.startswith(b"HTTP/1.0 400"), recu[:40])
                self.assertIn(b"X-Content-Type-Options: nosniff", recu)
        self.assertNotIn("erreur interne", self.journal.getvalue())

    def test_purge_quand_le_jour_change_sans_aucune_demande(self):
        self.reserver(demande())
        self.maintenant = datetime(2027, 2, 4, 23, 59)
        time.sleep(0.2)
        self.assertEqual(compter(self.base), 1)
        self.maintenant = datetime(2027, 2, 5, 0, 0)
        limite = time.monotonic() + 3
        while compter(self.base) and time.monotonic() < limite:
            time.sleep(0.02)
        self.assertEqual(compter(self.base), 0)

    def test_hote_controle(self):
        for hote in ("exemple.test", f"exemple.test:{self.port}", "127.0.0.1", "127.0.0.1:1"):
            with self.subTest(hote):
                statut, _, contenu = self.appeler("GET", "/", entetes={"Host": hote})
                self.assertEqual(statut, 400)
                self.assertNotIn(b"<html", contenu)
        statut, _, _ = self.appeler("GET", "/", entetes={"Host": f"localhost:{self.port}"})
        self.assertEqual(statut, 200)
        self.assertTrue(self.brut(b"GET / HTTP/1.0\r\n\r\n").startswith(b"HTTP/1.0 400"))

    def test_fichiers_publics_seuls(self):
        types = {"/": "text/html", "/style.css": "text/css", "/app.js": "text/javascript",
                 "/logo.svg": "image/svg+xml", "/roue.svg": "image/svg+xml"}
        for chemin, type_ in types.items():
            with self.subTest(chemin):
                statut, entetes, _ = self.appeler("GET", chemin)
                self.assertEqual(statut, 200)
                self.assertTrue(entetes["Content-Type"].startswith(type_))
        for chemin in ("/atelier.py", "/../atelier.py", "/%2e%2e/atelier.py", "/..%2fregles.py",
                       "//etc/passwd", "/public/index.html", "/.fondateur/00-cadrage.md",
                       "/api/reservations/RT-222222", "/api", "/favicon.ico",
                       f"http://127.0.0.1:{self.port}/atelier.py"):
            with self.subTest(chemin):
                statut, _, contenu = self.appeler("GET", chemin)
                self.assertEqual(statut, 404)
                self.assertEqual(json.loads(contenu)["erreur"]["code"], "introuvable")

    def test_methodes_refusees(self):
        for methode, chemin in (("GET", "/api/reservations"), ("DELETE", "/api/reservations"),
                                ("PUT", "/api/prestations"), ("POST", "/"),
                                ("OPTIONS", "/api/reservations"), ("BIDON", "/api/creneaux")):
            with self.subTest(methode=methode, chemin=chemin):
                statut, entetes, contenu = self.appeler(methode, chemin)
                self.assertEqual(statut, 405)
                self.assertEqual(json.loads(contenu)["erreur"]["code"], "methode_refusee")
                self.assertIsNone(entetes["Access-Control-Allow-Origin"])

    def test_entetes_de_securite_partout(self):
        for methode, chemin, hote in (("GET", "/", None), ("GET", "/api/prestations", None),
                                      ("GET", "/absent", None), ("BIDON", "/", None),
                                      ("GET", "/", "exemple.test"), ("HEAD", "/", None)):
            with self.subTest(methode=methode, chemin=chemin, hote=hote):
                _, entetes, _ = self.appeler(
                    methode, chemin, entetes={"Host": hote} if hote else None
                )
                csp = entetes["Content-Security-Policy"]
                self.assertIn("default-src 'none'", csp)
                self.assertIn("frame-ancestors 'none'", csp)
                self.assertNotIn("unsafe", csp)
                self.assertEqual(entetes["X-Content-Type-Options"], "nosniff")
                self.assertEqual(entetes["Referrer-Policy"], "no-referrer")
                self.assertEqual(entetes["Cache-Control"], "no-store")
                self.assertEqual(entetes["Server"], "atelier")

    def test_page_sans_style_ni_script_en_ligne(self):
        page = (RACINE / "public" / "index.html").read_text(encoding="utf-8")
        self.assertIsNone(re.search(r"<style|\sstyle=|\son[a-z]+=|<script(?![^>]*\ssrc=)", page))
        self.assertNotRegex(page, r"(src|href)=\"(https?:)?//")

    def test_ni_nom_ni_telephone_dans_les_reponses_et_les_journaux(self):
        corps = demande(nom="Secretine Cachee", telephone="0639981234")
        recu = [json.dumps(self.reserver(corps)[1]), json.dumps(self.reserver(corps)[1])]
        recu.append(json.dumps(self.reserver({**corps, "heure": "14:00"})[1]))
        recu.append(json.dumps(self.reserver({**corps, "cle_envoi": "x"})[1]))
        for chemin in ("/api/creneaux?date=2027-01-05", "/api/prestations",
                       "/Secretine?nom=Secretine&t=0639981234"):
            recu.append(self.appeler("GET", chemin)[2].decode())
        recu.append(self.brut(b"Secretine 0639981234\r\n\r\n").decode())
        journal = self.journal.getvalue()
        for texte in [*recu, journal]:
            self.assertNotIn("Secretine", texte)
            self.assertNotIn("0639981234", texte)
        self.assertIn("POST /api/reservations 201", journal)

    def test_erreur_interne_sans_trace(self):
        self.base.write_bytes(b"ceci n'est pas une base" * 100)
        statut, reponse = self.reserver(demande(nom="Secretine Cachee"))
        self.assertEqual(statut, 500)
        self.assertEqual(
            reponse,
            {"erreur": {"code": "erreur_interne",
                        "message": "Une erreur est survenue. Réessayez.", "champs": {}}},
        )
        self.assertNotIn("Secretine", self.journal.getvalue())
        self.assertIn("DatabaseError", self.journal.getvalue())


class Simultaneite(Serveur, unittest.TestCase):
    def rafale(self, corps):
        depart = threading.Barrier(len(corps))

        def envoyer(un):
            depart.wait()
            return self.reserver(un)

        with ThreadPoolExecutor(len(corps)) as groupe:
            return list(groupe.map(envoyer, corps))

    def test_vingt_demandes_simultanees_deux_places(self):
        for heure in ("09:00", "10:30", "14:00", "15:30", "17:00"):
            with self.subTest(heure):
                avant = compter(self.base)
                statuts = [s for s, _ in self.rafale([demande(heure=heure) for _ in range(20)])]
                self.assertEqual(sorted(statuts), [201] * 2 + [409] * 18)
                self.assertEqual(compter(self.base) - avant, 2)

    def test_double_envoi_simultane_une_seule_reservation(self):
        corps = demande()
        resultats = self.rafale([corps] * 10)
        self.assertEqual(sorted(s for s, _ in resultats), [200] * 9 + [201])
        self.assertEqual(len({r["reference"] for _, r in resultats}), 1)
        self.assertEqual(compter(self.base), 1)


class Debit(Serveur, unittest.TestCase):
    debit = 3

    def test_creation_limitee(self):
        for _ in range(3):
            self.reserver({})
        statut, reponse = self.reserver(demande())
        self.assertEqual((statut, reponse["erreur"]["code"]), (429, "trop_de_demandes"))
        self.assertEqual(compter(self.base), 0)
        self.assertEqual(self.appeler("GET", "/api/prestations")[0], 200)

    def test_un_format_refuse_ne_consomme_pas_le_quota(self):
        # Une page tierce peut envoyer du text/plain sans accord préalable du navigateur.
        for _ in range(5):
            self.assertEqual(self.reserver({}, {"Content-Type": "text/plain"})[0], 415)
        self.assertEqual(self.reserver(demande())[0], 201)


class Delai(Serveur, unittest.TestCase):
    delai = 0.3

    def test_connexion_muette_fermee(self):
        for debut in (b"", b"POST /api/reservations HTTP/1.1\r\n"):
            with self.subTest(debut), socket.create_connection(
                ("127.0.0.1", self.port), timeout=5
            ) as prise:
                prise.sendall(debut)
                while prise.recv(4096):
                    pass

    def test_connexion_goutte_a_goutte_coupee(self):
        depart = time.monotonic()
        with socket.create_connection(("127.0.0.1", self.port), timeout=5) as prise:
            try:
                for octet in b"GET / HTTP/1.1\r\nX: " + b"a" * 100:
                    prise.sendall(bytes([octet]))
                    time.sleep(0.1)
            except OSError:
                pass
        self.assertLess(time.monotonic() - depart, 3)


class Interruption(Serveur, unittest.TestCase):
    def test_ctrl_c_pendant_le_lancement_d_un_fil_reste_une_interruption(self):
        def lance_puis_interrompu(atelier, requete, adresse):
            atelier.process_request_thread(requete, adresse)  # le fil a déjà rendu sa place
            raise KeyboardInterrupt

        prise, autre = socket.socketpair()
        autre.close()
        with mock.patch.object(
            serveur.ThreadingHTTPServer, "process_request", lance_puis_interrompu
        ), self.assertRaises(KeyboardInterrupt):
            self.serveur.process_request(prise, ("127.0.0.1", 0))


class Ecoute(unittest.TestCase):
    def test_boucle_locale_seulement(self):
        self.assertEqual(serveur.ADRESSE, "127.0.0.1")


if __name__ == "__main__":
    unittest.main()
