"""Ölçüm aracını gerçek make, sahte hedef ve sıfır yükle denetle."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/yuk"))
import tekrar
import uret


class Arac(unittest.TestCase):
    def setUp(self):
        self.gecici = tempfile.TemporaryDirectory(dir="build")
        self.addCleanup(self.gecici.cleanup)
        self.yol = Path(self.gecici.name)
        (self.yol / "Makefile").write_text(
            ".PHONY: yesil kirmizi yari atla\nyesil:\n\t@echo OK\nkirmizi:\n\t@echo HATA\n\t@exit 1\n"
            "yari:\n\t@if test -f iz; then rm iz; exit 1; else touch iz; fi\n"
            "atla:\n\t@echo 'ATLANDI (QEMU yok): atla'\n", encoding="utf-8")

    def olc(self, ad, n):
        r = tekrar.tekrar(ad, n, "yok", cwd=self.yol, kok=self.yol)
        yol = next((self.yol / ad).glob("*/sonuc.json"))
        self.assertEqual(r, json.loads(yol.read_text(encoding="utf-8")))
        self.assertEqual(n, len(r["turlar"]))
        self.assertFalse((yol.parent / "yuk.jsonl").exists())
        return r

    def test_yesil(self):
        self.assertEqual(self.olc("yesil", 2)["oran"], 1)

    def test_kirmizi(self):
        r = self.olc("kirmizi", 4)
        self.assertEqual(r["oran"], 0)
        self.assertEqual(len(r["tanilar"]), 3)
        self.assertTrue(all("HATA" in Path(t["log"]).read_text(encoding="utf-8")
                            for t in r["turlar"]))

    def test_yari(self):
        self.assertEqual(self.olc("yari", 6)["oran"], .5)

    def test_atlama(self):
        self.assertEqual(self.olc("atla", 1)["oran"], 0)

    def test_konuk_alt_testi(self):
        self.assertIsNone(tekrar.ATLAMA.search("[24] UST BELLEK ATLANDI (RAM <= 1 GiB)"))
        self.assertTrue(tekrar.ATLAMA.search("ATLANDI (QEMU yok): ARM paralel asal matrisi"))

    def test_sinir(self):
        for hedef in ("-f", "../a", "test_tumu", "a=b"):
            with self.assertRaises(ValueError):
                tekrar.tekrar(hedef, 1, "yok")
        for deger in ((0, 0, 1, 1201), (1, 2**40, 0, 10), (-1, 0, 0, 1)):
            with self.assertRaises(ValueError):
                uret.sinir(*deger)

    def test_sessiz_kirmizi(self):
        from rapor import eksikler
        ad = "calistir_bm_x86_tcp_kayip"
        tek = "TCP KAYIP OK 4194304x2 konuk_tekrar=132 pcap_tekrar=132\n"
        self.assertFalse(eksikler(ad, tek*2))
        self.assertTrue(eksikler(ad, tek))
        self.assertTrue(eksikler(ad, tek + tek.replace("pcap_tekrar=132", "pcap_tekrar=131")))

    def test_cntv_ayrimi(self):
        from rapor import eksikler
        ad = "calistir_arm_zaman_orani"
        satir = "CNTV frekans=1000000 aralık=10000 seri/QMP=99.9 Hz\n"
        diger = "PPI seri/QMP=100 Hz\nEL2 giriş, EL1 çalışma doğrulandı\n"
        self.assertFalse(eksikler(ad, satir*2 + diger))
        self.assertTrue(eksikler(ad, satir + "CNTV frekans=1000000\n" + diger))
