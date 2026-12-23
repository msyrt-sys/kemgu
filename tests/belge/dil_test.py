"""Dil kapısının eksik veya bozuk girdide sessiz kalmadığını doğrula."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/belge"))
import dil_denetle as dil
import dil_uret


class KuralTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.metin = dil_uret.oku(dil.TANIM)

    def test_crlf(self):
        with tempfile.TemporaryDirectory(dir="build") as td:
            yol = Path(td) / "örnek.md"
            yol.write_bytes(self.metin.replace("\n", "\r\n").encode("utf-8"))
            self.assertEqual(dil.oku(self.metin), dil.oku(dil_uret.oku(yol)))

    def test_eksik_ornek(self):
        for tur in ("kos", "ret"):
            with self.subTest(tur=tur):
                # Kuralın o türden TEK örneği silinmeli; ikinci örneği olan kural eksik sayılmaz.
                bolum = lambda m: self.metin.rfind("\n### ", 0, m.start())
                hepsi = [m for m in dil.ORNEK.finditer(self.metin) if m[0].startswith(f"<!-- {tur} ")]
                yerler = [bolum(m) for m in hepsi]
                m = next(m for m in hepsi if yerler.count(bolum(m)) == 1)
                with self.assertRaisesRegex(ValueError, "örnek gerekli"):
                    dil.oku(self.metin[:m.start()] + self.metin[m.end():])

    def test_sahipsiz(self):
        ornek = dil.ORNEK.search(self.metin)[0]
        with self.assertRaisesRegex(ValueError, "Sahipsiz"):
            dil.oku(ornek + "\n\n" + self.metin)

    def test_cift_kimlik(self):
        with self.assertRaisesRegex(ValueError, "yinelenmiş"):
            dil.oku(self.metin + "\n" + self.metin)

    def test_bozuk_baglanti(self):
        with tempfile.TemporaryDirectory(dir="build") as td:
            dizin = Path(td)
            for adres in ("yok.md", "#yok"):
                with self.subTest(adres=adres):
                    (dizin / "a.md").write_text(f"[başvuru]({adres})", encoding="utf-8")
                    with self.assertRaises(ValueError):
                        dil.baglantilar(dizin)

    def test_ebnf(self):
        g = dil_uret.oku(dil.DIZIN / "gramer.md")
        for once, sonra in [("dosya =", "yitik ="), ('"işlev"', '"işlevsiz"')]:
            with self.subTest(once=once), self.assertRaises(ValueError):
                dil.gramer(g.replace(once, sonra), dict(dil_uret.anahtarlar()))

    def test_oncelik_tablosu(self):
        metin = dil_uret.oku(dil.DIZIN / "gramer.md")
        bozuk = metin.replace('"*" | "/" | "%"', '"*" | "/" | "+"')
        self.assertNotEqual(bozuk, metin)
        with self.assertRaisesRegex(ValueError, "tablosu"):
            dil.oncelikler(bozuk)

    def test_yerlesik_ayrismasi(self):
        kem = dil_uret.oku("selfhost/codegen.kem")
        degisik = kem.replace('yerlesik_ekle(p, "yazdir", ', 'yerlesik_ekle(p, "yazdir_yeni", ')
        self.assertNotEqual(kem, degisik)
        with self.assertRaisesRegex(ValueError, "Geçersiz açıklama"):
            list(dil_uret.yerlesikler(degisik))


if __name__ == "__main__":
    unittest.main()
