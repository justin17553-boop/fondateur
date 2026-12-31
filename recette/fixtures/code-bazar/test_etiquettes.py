import unittest

from etiquettes import ttc


class Prix(unittest.TestCase):
    def test_taux_reduit(self):
        self.assertEqual(ttc({"famille": "alimentaire", "ht": "310"}), 327)

    def test_taux_normal(self):
        self.assertEqual(ttc({"famille": "maison", "ht": "1240"}), 1488)


if __name__ == "__main__":
    unittest.main()
