"""Commandes de l'atelier, jouées comme dans le mode d'emploi."""

import contextlib
import io
import os
import signal
import subprocess
import sys
import unittest
from unittest import mock
import urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path

import atelier
import serveur
import stockage
from tests.outils import BaseJetable, compter, demande

RACINE = Path(__file__).resolve().parent.parent


def jour_ouvert_a_venir():
    jour = date.today() + timedelta(days=2)
    while jour.weekday() not in (1, 2, 3, 4, 5):
        jour += timedelta(days=1)
    return jour


class Commandes(BaseJetable, unittest.TestCase):
    def setUp(self):
        super().setUp()
        self.environnement = {
            **os.environ, "ATELIER_BASE": str(self.base), "PYTHONDONTWRITEBYTECODE": "1",
        }

    def atelier(self, *arguments):
        return subprocess.run(
            [sys.executable, "atelier.py", *arguments], cwd=RACINE, env=self.environnement,
            capture_output=True, text=True, timeout=30,
        )

    def reserver(self, jour, maintenant=None):
        stockage.preparer(self.base)
        reponse, _ = stockage.reserver(
            self.base, demande(date=jour.isoformat()), maintenant or datetime.now()
        )
        return reponse["reference"]

    def test_lister_puis_supprimer(self):
        jour = jour_ouvert_a_venir()
        reference = self.reserver(jour)
        sortie = self.atelier("lister")
        self.assertEqual(sortie.returncode, 0, sortie.stderr)
        for attendu in (reference, jour.isoformat(), "10:30", "crevaison", "Camille Exemple",
                        "0639980000"):
            self.assertIn(attendu, sortie.stdout)
        autre_jour = (jour + timedelta(days=60)).isoformat()
        self.assertNotIn(reference, self.atelier("lister", "--date", autre_jour).stdout)
        self.assertEqual(self.atelier("supprimer", reference).returncode, 0)
        self.assertEqual(compter(self.base), 0)

    def test_supprimer_une_reference_inconnue(self):
        sortie = self.atelier("supprimer", "RT-222222")
        self.assertNotEqual(sortie.returncode, 0)
        self.assertIn("RT-222222", sortie.stderr)

    def test_date_illisible(self):
        sortie = self.atelier("lister", "--date", "demain")
        self.assertNotEqual(sortie.returncode, 0)
        self.assertNotIn("Traceback", sortie.stderr)

    def test_purger(self):
        ancien = date(2026, 1, 6)
        self.reserver(ancien, datetime(2026, 1, 5, 8, 0))
        sortie = self.atelier("purger")
        self.assertEqual(sortie.returncode, 0, sortie.stderr)
        self.assertIn("1 réservation", sortie.stdout)
        self.assertEqual(compter(self.base), 0)

    def test_lister_purge_avant_d_afficher(self):
        reference = self.reserver(date(2026, 1, 6), datetime(2026, 1, 5, 8, 0))
        sortie = self.atelier("lister")
        self.assertEqual(sortie.returncode, 0, sortie.stderr)
        self.assertNotIn(reference, sortie.stdout)
        self.assertEqual(compter(self.base), 0)

    def test_base_impossible_a_creer_n_accuse_pas_le_port(self):
        self.base.write_text("un fichier ordinaire")
        self.environnement["ATELIER_BASE"] = str(self.base / "sous" / "base.sqlite3")
        for commande in (("servir", "--port", "0"), ("lister",)):
            sortie = self.atelier(*commande)
            self.assertNotEqual(sortie.returncode, 0)
            self.assertIn("Base inutilisable", sortie.stderr)
            self.assertNotIn("port", sortie.stderr)
            self.assertNotIn("Traceback", sortie.stderr)

    def test_ctrl_c_juste_apres_une_demande(self):
        for essai in range(15):
            processus = subprocess.Popen(
                [sys.executable, "atelier.py", "servir", "--port", "0"], cwd=RACINE,
                env=self.environnement, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                text=True,
            )
            try:
                adresse = processus.stdout.readline().partition("http://")[2].split()[0]
                with urllib.request.urlopen("http://" + adresse, timeout=10) as reponse:
                    reponse.read()
                processus.send_signal(signal.SIGINT)
                self.assertEqual(processus.wait(timeout=10), 0, f"essai {essai}")
            finally:
                if processus.poll() is None:
                    processus.kill()
                    processus.wait()
                processus.stdout.close()

    def test_serveur_tombe_sans_ctrl_c_echec_annonce(self):
        self.addCleanup(signal.signal, signal.SIGINT, signal.getsignal(signal.SIGINT))
        sortie, erreurs = io.StringIO(), io.StringIO()
        with mock.patch.object(
            serveur.Atelier, "serve_forever", side_effect=RuntimeError("Secretine")
        ), contextlib.redirect_stdout(sortie), contextlib.redirect_stderr(erreurs):
            code = atelier.servir(self.base, 0, 60)
        self.assertEqual(code, 1)
        self.assertNotIn("Arrêt.", sortie.getvalue())
        self.assertIn("RuntimeError", erreurs.getvalue())
        self.assertNotIn("Secretine", erreurs.getvalue())
        self.assertNotIn("Traceback", erreurs.getvalue())

    def test_base_refusee_dans_le_dossier_public(self):
        self.environnement["ATELIER_BASE"] = str(RACINE / "public" / "base.sqlite3")
        for commande in (("lister",), ("servir", "--port", "0")):
            sortie = self.atelier(*commande)
            self.assertNotEqual(sortie.returncode, 0)
            self.assertNotIn("Traceback", sortie.stderr)
        self.assertFalse((RACINE / "public" / "base.sqlite3").exists())

    def test_base_illisible_message_sans_trace(self):
        self.base.write_bytes(b"pas une base" * 200)
        sortie = self.atelier("lister")
        self.assertNotEqual(sortie.returncode, 0)
        self.assertNotIn("Traceback", sortie.stderr)

    def test_servir_demarre_purge_et_s_arrete(self):
        self.reserver(date(2026, 1, 6), datetime(2026, 1, 5, 8, 0))
        processus = subprocess.Popen(
            [sys.executable, "atelier.py", "servir", "--port", "0"], cwd=RACINE,
            env=self.environnement, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        try:
            ligne = processus.stdout.readline()
            self.assertRegex(ligne, r"http://127\.0\.0\.1:\d+/")
            adresse = ligne[ligne.index("http://"):].split()[0]
            with urllib.request.urlopen(adresse, timeout=10) as reponse:
                self.assertEqual(reponse.status, 200)
            self.assertEqual(compter(self.base), 0)
            processus.send_signal(signal.SIGINT)
            self.assertEqual(processus.wait(timeout=10), 0)
        finally:
            if processus.poll() is None:
                processus.kill()
                processus.wait()
            processus.stdout.close()
            processus.stderr.close()


if __name__ == "__main__":
    unittest.main()
