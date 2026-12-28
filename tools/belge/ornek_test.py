"""Gerçek derleyici ve geçici Markdown belgeleriyle kapı denetimi."""
from collections import Counter
import json
import re
import subprocess
import sys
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

    def test_kardes_modul(self):
        self.dene(KOS.replace("işlev main", "// dosya: ana.kem\nkullan meyve;\nişlev main")
                  .replace('yazdir_metin("elma");', 'meyve::yaz();')
                  .replace('ver 0; }', 'ver 0; }\n// dosya: meyve.kem\n'
                           'genel işlev yaz() { yazdir_metin("elma"); }'))

    def test_dosya_siniri(self):
        for yol in ("../dis.kem", "/tmp/ad.kem", "a.txt", "a.kem\nişlev x() {}\n// dosya: a.kem"):
            with self.assertRaisesRegex(ValueError, "dosya başlığı"):
                self.dene(KOS.replace("işlev main", f"// dosya: {yol}\nişlev main"))

    def test_stdlib_basvuru_ornekleri(self):
        subprocess.run([sys.executable, "-B", "tests/stdlib/ek.py", "--kitap"],
                       check=True, timeout=90)

    def test_alistirmalar(self):
        kitap = Path("belgeler/kitap")
        cozum = (kitap / "cozumler.md").read_text(encoding="utf-8")
        parcalar = cozum.split('<a id="')[1:]
        baglar = []
        for dosya in sorted(kitap.glob("[0-9]*.md")):
            ders = dosya.read_text(encoding="utf-8")
            beklenen = [f"ders-{dosya.name[:2]}-{i}" for i in range(1, 4)]
            self.assertEqual(re.findall(r"cozumler\.md#([\w-]+)", ders), beklenen)
            baglar.extend(beklenen)
        self.assertEqual([p.split('"')[0] for p in parcalar], baglar)
        for p in parcalar:
            self.assertEqual(p.count("<!-- kos "), 1, p.split('"')[0])

    def test_tani_sikligi(self):
        say = Counter()
        for satir in Path("test/altin/sonuc.tsv").read_text(encoding="utf-8").splitlines():
            alan = satir.split("\t")
            if alan[0].startswith("test/check_korpus/") and alan[2] == "tanı":
                for g in json.loads(alan[5]):
                    kod = g.split(":")[0]
                    if re.fullmatch(r"[A-Z]+[0-9]{3}[a-z]?", kod):
                        say[kod] += 1
        ders = Path("belgeler/kitap/15-hatalar.md").read_text(encoding="utf-8")
        self.sik_tanilar(ders, say)

        # Başka tanıların çoğalması mevcut dersleri geçersiz kılamaz.
        say.update({f"DEN{n:03}": 1000 for n in range(25)})
        self.sik_tanilar(ders, say)
        with self.assertRaises(AssertionError):
            self.sik_tanilar(ders.replace("## T001 · ", "## Silindi "), say)
        with self.assertRaisesRegex(AssertionError, "SEY001"):
            self.sik_tanilar(ders.replace("T001", "SEY001"), say)

    def sik_tanilar(self, ders, say):
        baslik = re.findall(r"^## (\w+) · ", ders, re.M)
        self.assertEqual(len(baslik), 15)
        self.assertEqual(len(set(baslik)), 15)
        # G302: ders seçildiğinde en az görülen LR002 için 25 tanı vardı.
        for kod in baslik:
            self.assertGreaterEqual(say[kod], 25, kod)
        self.assertEqual(re.findall(r"<!-- ret (\w+) -->", ders), baslik)

    def test_cikis(self):
        with self.assertRaisesRegex(ValueError, "gelen"):
            self.dene(KOS.replace("cikis=0", "cikis=1"))


if __name__ == "__main__":
    unittest.main()
