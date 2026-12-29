from datetime import datetime, timezone
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, "tools/sabotaj")
import yas


class Yas(unittest.TestCase):
    bugun = datetime(2026, 12, 29, 10, tzinfo=timezone.utc)
    veri = yas.BASLIK+"\n"+"a"*40+"\t2026-12-26T12:00:00+03:00\tKALDI\n"

    def test_bos(self):
        self.assertIn("bilinmiyor", yas.rapor(yas.BASLIK, self.bugun))

    def test_tarih(self):
        with patch.object(yas, "degisen", return_value=[]):
            sonuc = yas.rapor(self.veri, self.bugun)
            self.assertIn("KALDI · 3 gün 1 saat", sonuc)
            self.assertNotIn("UYARI", sonuc)

    def test_fark(self):
        with patch.object(yas.subprocess, "check_output",
                          side_effect=[b"drivers/x.kem\0", b"test/kullanici/masaustu.kem\0"]):
            self.assertIn("değişti (2 dosya)", yas.rapor(self.veri, self.bugun))

    def test_gecersiz(self):
        for eski, yeni in [("2026", "2027"), ("+03:00", ""), ("KALDI", "ATLANDI"), ("a"*40, "HEAD")]:
            with self.assertRaises(ValueError):
                yas.son(self.veri.replace(eski, yeni), self.bugun)
