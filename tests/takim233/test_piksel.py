"""Karede her piksel, her kanal ve ilk hata konumu aynı kalmalı."""
from array import array
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tests/qemu'))
from psf_kahin import kabuk_goruntu, karsilastir


class Piksel(unittest.TestCase):
    def test_kanallar(self):
        # PPM bayt sırası her konakta R, G, B.
        renk = [0x102040, 0, 0x123456, 0xFFFFFF]
        veri = b''.join(x.to_bytes(3, 'big') for x in renk)
        for beklenen in (renk, array('I', renk)):
            self.assertEqual(karsilastir(veri, beklenen, 2), (0, None))
            for kayma in range(3):
                boz = bytearray(veri)
                boz[6 + kayma] ^= 1
                boz[-1] ^= 1
                ilk = (0, 1, hex(int.from_bytes(boz[6:9], 'big')), hex(renk[2]))
                self.assertEqual(karsilastir(boz, beklenen, 2), (2, ilk))
            self.assertEqual(list(beklenen), renk)
        tasma = array('I', renk)
        tasma[0] |= 1 << 24
        self.assertEqual(karsilastir(veri, tasma, 2), (1, (0, 0, '0x102040', '0x1102040')))

    def test_kabuk(self):
        # İmleç boş hücrenin tamamını ters renkte gösterir.
        gen = 160
        resim = kabuk_goruntu('HATA dosya\n', 'ğ', gen=gen, yuk=80)
        self.assertEqual(len(resim), gen * 80)
        self.assertIn(0xff5555, resim)
        self.assertEqual(resim[0], 0x102040)
        for y in range(8 + 16, 8 + 32):
            x = gen * y + 8 + 3 * 8
            self.assertEqual(list(resim[x:x+8]), [0xffffff] * 8)
