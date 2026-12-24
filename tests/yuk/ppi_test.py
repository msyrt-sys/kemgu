"""G37 PPI doğruluğu, hız bandı ve tek çekişme tekrarı."""
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests/qemu"))
import arm_smp_kahin as smp


class Ppi(unittest.TestCase):
    def test_bant(self):
        self.assertTrue(smp.bantta([75, 125], [125, 75], 2, False))
        self.assertFalse(smp.bantta([75, 126], [100, 100], 2, False))
        self.assertFalse(smp.bantta([280, 290], [99, 101], 2, True))
        for oran in (50, 74.99, 125.01):
            self.assertFalse(smp.bantta([100, 100], [100, oran], 2, True))
        with self.assertRaises(AssertionError):
            smp.bantta([100, 100], [100], 2, True)
        with self.assertRaises(AssertionError):
            smp.bantta([100], [], 1, True)

    def test_kuyruk(self):
        self.assertEqual(smp.ppi_hizi(50,1000,1000,500,500000000), (50,100))
        for gecikme, kuyruk in ((500,0),(0,500000000),(500,100000000)):
            _, etkin = smp.ppi_hizi(50,1000,1000,gecikme,kuyruk)
            self.assertFalse(smp.bantta([etkin], [], 1, False))

    def test_karar(self):
        def kos(hatalar, mesgul, sanal):
            with (patch.dict(os.environ, KEMGU_YUK_TARAMASI="0"),
                  patch.object(smp, "cpu_mesgul", return_value=mesgul),
                  patch.object(smp, "dene", side_effect=hatalar) as dene):
                try:
                    smp.ppi_turu(None, None, None, 4, "tcg", 2)
                finally:
                    self.assertEqual([c.kwargs.get("sanal_saat", False)
                                      for c in dene.call_args_list], sanal)
        hata = smp.OlcumDisi("PPI")
        kos([hata, None], 1, [False, True])
        with self.assertRaises(smp.OlcumDisi):
            kos([hata, hata], 1, [False, True])
        with self.assertRaises(smp.OlcumDisi):
            kos([hata], 0, [False])
        with self.assertRaisesRegex(AssertionError, "DTB"):
            kos([AssertionError("DTB")], 1, [False])
