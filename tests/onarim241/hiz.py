"""Gerçek ölçüm yordamlarının sınırları ve geçici kaynak bozmaları."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

TEST = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TEST))
from drivers.hiz174 import kapi as hiz174
from hiz175.deney import denetle as denetle175
from hiz180.kapi import denetle as denetle180

# 187 ve 195 kendi ortak.py dosyalarını üst düzey adla yüklüyor.
with patch.dict(sys.modules), patch.object(sys, "path", [str(TEST / "hiz187"), *sys.path]):
    from hiz187.kapi import json as json187
with patch.object(sys, "path", [str(TEST / "hiz195"), *sys.path]):
    from hiz195.kapi import BOZ, kod


class Olcum(unittest.TestCase):
    def test_fd(self):
        hiz174.fd()
        dene = hiz174.dene
        for iz in ("kv_iz_isit(d,k,&değişken f);", "kv_iz_kaydet(d,k,&f);"):
            def eksik(ad, s):
                self.assertEqual(s.count(iz), 1)
                dene(ad, s.replace(iz, ""))
            with self.subTest(iz=iz), patch.object(hiz174, "dene", eksik):
                with self.assertRaises(subprocess.CalledProcessError) as hata:
                    hiz174.fd()
                # Dört yazma şekli de iz sırası için 6 döndürmeli.
                self.assertEqual(hata.exception.returncode, 4*6)

    def test_bolme(self):
        def kabul(ad, bol):
            d = [dict(tepe=0, bol=b) for b in bol]
            return denetle175(ad, d, [1, 1, 1], 128)
        for ad in ("tablo_bul", "tablo_koy", "tablo_sil"):
            self.assertTrue(kabul(ad, [0, 0, 1]))
            for yanlis in ([1, 0, 1], [0, 1, 1], [0, 0, 0], [0, 0, 2]):
                self.assertFalse(kabul(ad, yanlis))
        self.assertTrue(kabul("mat_konum", [1, 1, 1]))
        self.assertFalse(kabul("mat_konum", [0, 0, 1]))

    def test_dal(self):
        for n, bol, dolu in [(128, 0, 1286), (1280, 1, 12809)]:
            for no, tavan in enumerate((4*n+11, 4*n+15, 4*n, 10*n, dolu, 10*n, 10*n, 10*n), 1):
                s = dict(kalan=0, dizi=0, oku=n, dal=tavan, bol=bol)
                self.assertTrue(denetle180(no, n, s))
                self.assertFalse(denetle180(no, n, dict(s, dal=tavan+1)))
                if no > 3:
                    self.assertFalse(denetle180(no, n, dict(s, bol=1-bol)))

    def test_json(self):
        with tempfile.TemporaryDirectory(dir="build") as d:
            json187(Path(d))
            with self.assertRaisesRegex(ValueError, "JSON blokları"):
                json187(Path(d), ("iken bitis - i >= 64 {", "iken yanlış {"))
            with self.assertRaisesRegex(ValueError, "girdi kopyası"):
                json187(Path(d), ("    değişken a: JsonAyristirici = JsonAyristirici {",
                                   "    b[0] = b[0];\n    değişken a: JsonAyristirici = JsonAyristirici {"))

    def test_bozma_hedefleri(self):
        s = kod()
        self.assertCountEqual([ad for ad, _, _ in BOZ],
                              "denetim kacis tam regex sinir say utf8 utf8_ic suz us".split())
        for ad, once, sonra in BOZ:
            with self.subTest(ad=ad):
                self.assertNotEqual(once, sonra)
                self.assertEqual(s.count(once), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
