import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import stock
class T(unittest.TestCase):
    def test_remise(self): self.assertEqual(stock.remise(34.9, 10), 31.41)
    def test_sortie(self):
        d = {"articles": [{"code": "A", "prix": 1.0, "quantite": 5}]}
        self.assertEqual(stock.sortie(d, "A", 2)["quantite"], 3)
if __name__ == "__main__": unittest.main()
