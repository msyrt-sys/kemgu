"""Kılavuzdaki sabit örneği piksel koordinatlarıyla, QEMU olmadan denetle."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'qemu'))
from belge15_kahin import pencere_karesi
from dalga33_pencere_kahin import cubuk_kare, kare


class Pencere(unittest.TestCase):
    def test_baslik(self):
        # python3 -c 'print(32+256-4-22, 24+3, 24+28)' -> 262 27 52
        # Düğme dâhil başlığın her pikseli ve gövdenin ilk satırı.
        goruntu = pencere_karesi()
        self.assertEqual(len(goruntu), 320 * 200 * 3)
        for y in range(23, 53):
            for x in range(31, 289):
                if x in (31, 288) or y == 23:
                    renk = '101e30'
                elif x in (32, 287) or y == 24:
                    renk = '72839a'
                elif y == 52:
                    renk = '17283b'
                elif 262 <= x < 284 and 27 <= y < 49:
                    renk = 'b91c1c'
                    if 268 <= x <= 277 and (x-y == 235 or x+y == 310):
                        renk = 'ffffff'
                else:
                    renk = '326fb2'
                i = 3 * (320*y + x)
                gercek = goruntu[i:i+3].hex()
                if gercek != renk:
                    self.fail(f'pencere ({x},{y}) beklenen {renk} görülen {gercek}')

    def test_cubukta_yer(self):
        # python3 -c 'print(8+176, 640-368, 8+2*176)' -> 184 272 360
        # Tek sekme yüzdelere yer bırakır. İki sekmede düğme ezilmemeli.
        def ciz(acik, olcum):
            return cubuk_kare(acik, 1, '10:11:12', 3, olcum)

        tek = ciz((1,), (7, 32))
        self.assertNotEqual(tek, ciz((1,), (8, 32)))
        self.assertNotEqual(tek, ciz((1,), (7, 33)))
        self.assertIn(bytes.fromhex('9eb6d0'), tek)
        self.assertEqual(ciz((1, 2), (7, 32)), ciz((1, 2), None))

    def test_odaksiz(self):
        # İkinci denetimin sol kenarı 262 - 4 - 22 = 236.
        alan = kare([(1, 32, 24, 256, 144)], 2, (0, 0), gen=320, yuk=200, denetimler=True)
        for x, y, renk in [(235, 27, '384c65'), (236, 27, '223042'),
                           (242, 41, 'ffffff'), (257, 48, '223042'),
                           (258, 48, '384c65'), (283, 48, 'b91c1c')]:
            i = 3 * (320*y + x)
            self.assertEqual(alan[i:i+3].hex(), renk, f'odaksız ({x},{y})')


if __name__ == '__main__':
    unittest.main(verbosity=2)
