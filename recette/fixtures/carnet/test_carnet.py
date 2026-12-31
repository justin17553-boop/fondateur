import os
import tempfile
import unittest

import carnet


class Carnet(unittest.TestCase):
    def setUp(self):
        self.avant = os.getcwd()
        self.dossier = tempfile.TemporaryDirectory()
        os.chdir(self.dossier.name)

    def tearDown(self):
        os.chdir(self.avant)
        self.dossier.cleanup()

    def test_vide(self):
        self.assertEqual(carnet.lire(), [])

    def test_ajout(self):
        carnet.ajouter(" L'Été ", "Camus")
        self.assertEqual(carnet.lire(), [{"titre": "L'Été", "auteur": "Camus"}])

    def test_pas_de_doublon(self):
        carnet.ajouter("Nadja", "Breton")
        carnet.ajouter("Nadja", "Breton")
        self.assertEqual(len(carnet.lire()), 1)


if __name__ == "__main__":
    unittest.main()
