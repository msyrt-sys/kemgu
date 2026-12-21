"""Geçici konuk süre hatası, sessiz hata ve doğruluk hatasını ayrı tut."""
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests/qemu"))
import arm_kilit_kahin as kilit


class Kilit(unittest.TestCase):
    def deneme(self, cevaplar, mesgul, tur, tarama="0"):
        with (patch.dict(os.environ, KEMGU_YUK_TARAMASI=tarama),
             patch.object(kilit, "olc", side_effect=cevaplar) as olc,
             patch.object(kilit, "cpu_mesgul", return_value=mesgul),
             patch.object(kilit, "sessizi_bekle", return_value=True)):
            try:
                kilit.tam_tur(None, "tcg", 2, 8)
            finally:
                self.assertEqual(olc.call_count, tur)

    def test_tek_tekrar(self):
        hata = kilit.KilitSuresi("ARM KILIT ZAMAN HATA", 12, None, [1, 2])
        self.deneme([hata, None], 1, 2)
        with self.assertRaises(kilit.KilitSuresi):
            self.deneme([hata, hata], 1, 2)
        with self.assertRaises(kilit.KilitSuresi):
            self.deneme([hata], 0, 1)
        with self.assertRaises(kilit.KilitSuresi):
            self.deneme([hata], 1, 1, "1")

    def test_dogruluk(self):
        for hata in (AssertionError("FIFO"), kilit.BeklemeAsimi("QMP", 5, None, None)):
            with self.assertRaises(type(hata)):
                self.deneme([hata], 1, 1)
