"""Sarılmış halkada bırakmanın E0 baytı henüz bütün tuş değildir."""
from types import SimpleNamespace
import struct
import unittest

from tus import kabuk_vur


class Tus(unittest.TestCase):
    def test_birakma(self):
        for tuslar, adet in [(('a',), 2), (('down',), 4), (('l', 'meta_l'), 6)]:
            with self.subTest(tuslar=tuslar):
                adim = iter([0, adet-2, adet-1, adet])
                okunan, olay = [], []

                def oku(adres, boy):
                    if boy == 4:
                        return b'\xff'*4
                    if boy == 8:
                        return (42).to_bytes(8, 'little')
                    self.assertEqual((adres, boy), (42, 16))
                    okunan.append(next(adim))
                    i = (1023 + okunan[-1]) % 1024
                    return struct.pack('<QQ', i, i)

                c = SimpleNamespace(mem=oku, symbols={'kl_hid_indeksi': 1, 'ps2_irq_klavye': 2},
                                    p=None, qcodes=tuslar, acilis_saati=lambda: 0,
                                    q=SimpleNamespace(call=lambda *a: olay.append(a)))
                kabuk_vur(c, *tuslar)
                self.assertEqual(okunan[-1], adet)
                self.assertEqual(len(olay), 1)
                self.assertEqual(olay[0][0], 'input-send-event')
                yon = [(o['data']['down'], o['data']['key']['data']) for o in olay[0][1]['events']]
                sira = [*tuslar[1:], tuslar[0]]
                self.assertEqual(yon, [(True, t) for t in sira]+[(False, t) for t in sira[::-1]])
