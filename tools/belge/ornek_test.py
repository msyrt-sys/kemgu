"""Gerçek derleyiciler ve geçici Markdown belgeleriyle kapı denetimi."""
import tempfile
import unittest
from pathlib import Path

from ornek_denetle import denetle

KOS = """<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 { yazdir_metin("elma"); ver 0; }
```
```cikti
elma
```
"""
RET = """<!-- ret T001 -->
```kemgu
işlev main() -> tam32 { değişken n: tam32 = "elma"; ver 0; }
```
"""
PARCA = """<!-- parca işlev gövdesi -->
```kemgu
ver 0;
```
"""


class Belge(unittest.TestCase):
    def dene(self, metin):
        with tempfile.TemporaryDirectory(dir="build") as td:
            p = Path(td) / "ders.md"
            p.write_text(metin, encoding="utf-8")
            denetle([p])

    def test_olumlu(self):
        self.dene(KOS + RET)

    def test_yanlis_cikti(self):
        with self.assertRaisesRegex(ValueError, "armut"):
            self.dene(KOS.replace("\nelma\n", "\narmut\n"))

    def test_yanlis_tani(self):
        with self.assertRaisesRegex(ValueError, "T002 bekleniyordu"):
            self.dene(RET.replace("T001", "T002"))

    def test_etiketsiz(self):
        with self.assertRaisesRegex(ValueError, "etiket"):
            self.dene(KOS.partition("\n")[2])

    def test_gerekcesiz(self):
        with self.assertRaisesRegex(ValueError, "gerekçe"):
            self.dene(PARCA.replace(" işlev gövdesi", ""))

    def test_bos(self):
        with self.assertRaisesRegex(ValueError, "örneği yok"):
            self.dene("# Ders\n")

    def test_oran(self):
        self.dene(9 * RET + PARCA)
        with self.assertRaisesRegex(ValueError, "parça sınırı"):
            self.dene(8 * RET + PARCA)

    def test_cikis(self):
        with self.assertRaisesRegex(ValueError, "gelen"):
            self.dene(KOS.replace("cikis=0", "cikis=1"))


if __name__ == "__main__":
    unittest.main()
