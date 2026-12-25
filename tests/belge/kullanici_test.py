"""Kullanıcı belgelerini üreten ve seri çıktıyı karşılaştıran kurallar."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/belge"))
import kullanici as k
sys.path.insert(0, str(k.KOK / 'tools/kapi'))
import kilavuz


class KilavuzTest(unittest.TestCase):
    def test_yeni_komut(self):
        oku = k.oku
        for ad, islev in [("x86", "kb_tek_komut"), ("arm64", "av_tek_komut")]:
            def ekle(yol):
                metin = oku(yol)
                if ad not in yol:
                    return metin
                bas = metin.index("{", metin.index("işlev " + islev + "(")) + 1
                return metin[:bas] + ' eğer bm_esit(cmd, "yeni_komut") {} ' + metin[bas:]

            with self.subTest(ad=ad), patch.object(k, "oku", ekle):
                with self.assertRaisesRegex(ValueError, "yeni_komut"):
                    k.komutlar()

    def test_tus(self):
        oku = k.oku
        with patch.object(k, "oku", lambda ad: oku(ad).replace("[1044,", "[1045,")):
            self.assertIn("Alt+Y ile Terminal", k.kisayollar())

    def test_ayrisma(self):
        with TemporaryDirectory(dir="build") as td:
            d = Path(td)
            k.uret(d, True)
            for ad in ("komutlar.md", "kisayollar.md"):
                p = d / ad
                eski = p.read_bytes()
                p.write_bytes(eski[:-1])
                with self.assertRaisesRegex(ValueError, "bayat"):
                    k.uret(d)
                p.write_bytes(eski)
            k.uret(d)

    def test_gomulu_yardim(self):
        kilavuz.yardimi_denetle()
        with TemporaryDirectory(dir="build") as td:
            for modul, alan, hata in [(kilavuz, "KABUK_YARDIMI", ValueError),
                                      (k.dizin, "METIN", SystemExit),
                                      (k.dizin, "MASA_YARDIM", SystemExit)]:
                hedef = getattr(modul, alan)
                bozuk = Path(td) / hedef.name
                bozuk.write_bytes(hedef.read_bytes()[:-1])
                with self.subTest(ad=hedef.name), patch.object(modul, alan, bozuk):
                    with self.assertRaisesRegex(hata, "farklı"):
                        kilavuz.yardimi_denetle()

    def test_cikti(self):
        k.karsilastir("saat", "{tarih} {saat}\n", "2026-12-25 10:09:58\n")
        for komut, beklenen, gelen in [("saat", "{tarih} {saat}\n", "2026-12-25 25:09:58\n"),
                                       ("pwd", "/ev\n", "/ev\nfazla\n"), ("sync", "", "\n")]:
            with self.assertRaises(ValueError):
                k.karsilastir(komut, beklenen, gelen)


if __name__ == "__main__":
    unittest.main()
