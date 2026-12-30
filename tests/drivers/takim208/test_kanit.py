"""Ad denetimi aynı sayıdaki değişimi de görmeli."""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[3]/'tools/kosucu'))
from kanit208 import gunluk, karsilastir


class Kanit(unittest.TestCase):
    def test_degisen(self):
        once = {tur: Counter(['a', 'a', 'b']) for tur in ('kapi', 'senaryo', 'bozma')}
        sonra = dict(once, kapi=once['kapi'] + Counter(['calistir_takim208']))
        with redirect_stdout(StringIO()):
            karsilastir(once, sonra)
            for tur in once:
                kopya = sonra[tur].copy()
                kopya.subtract(['a'])
                kopya.update(['b'])
                with self.assertRaisesRegex(ValueError, tur):
                    karsilastir(once, {**sonra, tur: kopya})

    def test_gunluk(self):
        metin = ''.join(f'PARCA208 ps2 {i} 1.234\n' for i in (2, 1, 6))
        metin += ''.join(f'Süreç OVMF ekran-ps2 #{i}: tek açılış\n' for i in range(1, 11))
        gunluk('ps2', metin)
        for yanlis in ('', metin*2, metin.replace('#2:', '#1:'), metin.replace('ps2 6 ', 'ps2 1 ')):
            with self.assertRaises(ValueError):
                gunluk('ps2', yanlis)

    def test_arm56(self):
        from kanit208 import arm56
        a = 'ARM56 der ilk 123 456\n'
        b = 'ARM56 der son 123 456\n'
        bitis = 'DALGA56 ARM OK der kvm 2\n'
        arm56(a+b+bitis, b+a+bitis)
        for yanlis in (a+a+bitis, b+bitis, a+'ARM56 der farklı 123 456\n'+bitis):
            with self.assertRaises(ValueError):
                arm56(a+b+bitis, yanlis)
