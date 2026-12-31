"""Aynı sanal duvar saatinde UART, konuk zamanı ve durma sınırları."""
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch

import ag_arac_kahin
import arm_ramfb_kahin as arm
from arm_kabuk_parite import ArmKabuk, ISTEM
from bekle import BeklemeAsimi, bekle, konuk_izle
from seri_akis import SeriAkis


class Yuk(unittest.TestCase):
    def setUp(self):
        self.t = 0
        self.hiz = 1
        self.p = SimpleNamespace(poll=lambda: None)
        self.bayt = 0

        def saat():
            return self.t

        def beklet(sn):
            self.t += sn

        self.enterContext(patch('bekle.time.monotonic', saat))
        self.enterContext(patch.dict(bekle.__kwdefaults__, saat=saat))
        self.enterContext(patch('bekle.time.sleep', beklet))
        self.enterContext(patch('bekle._dosya_izle', return_value=None))
        self.enterContext(patch('bekle._saat', return_value=lambda: self.t*self.hiz))
        konuk_izle(self.p, lambda k: [], lambda _: self.bayt)

    def test_yavas(self):
        # Beş etkin saniye dolmadan, sekizinci duvar saniyesinde tek yanıt.
        self.hiz = .25
        cikti = SimpleNamespace(read=lambda _: b'TAM' if self.t >= 8 else b'')
        self.assertEqual(SeriAkis(self.p, cikti).bekle(b'TAM', 5), b'TAM')
        self.assertAlmostEqual(self.t, 8, delta=.003)

    def test_parcalar(self):
        # Okunan baytlar ilerler. Aynı anda dosya boyu sabit kalabilir.
        dizi = [(4, b'NO'), (8, b'T'), (12, b'\nSON')]

        def oku(_):
            return dizi.pop(0)[1] if dizi and self.t >= dizi[0][0] else b''
        s = SeriAkis(self.p, SimpleNamespace(read=oku))
        self.assertEqual(s.bekle(b'NOT\n', 5), b'NOT\n')
        self.assertEqual(s.bekle(b'SON', 5), b'SON')
        self.assertAlmostEqual(self.t, 12, delta=.003)

    def test_durma(self):
        self.hiz = 0
        with self.assertRaises(BeklemeAsimi) as hata:
            SeriAkis(self.p, BytesIO(b'yarim')).bekle(b'SON', 900)
        self.assertIsNone(hata.exception.kod)
        self.assertEqual(self.t, 15)

    def test_donus(self):
        # vCPU dönse de ilerlemeyen komut kendi etkin bütçesinde kalır.
        with self.assertRaises(BeklemeAsimi):
            SeriAkis(self.p, BytesIO()).bekle(b'SON', 5)
        self.assertEqual(self.t, 5)

    def test_tavan(self):
        def oku(_):
            self.bayt += 1
            return b'x'
        with self.assertRaises(BeklemeAsimi):
            SeriAkis(self.p, SimpleNamespace(read=oku)).bekle(b'SON', 65)
        self.assertEqual(self.t, 65)

    def test_izsiz(self):
        del self.p.kemgu_iz
        with self.assertRaises(BeklemeAsimi):
            SeriAkis(self.p, SimpleNamespace(read=lambda _: b'x')).bekle(b'SON', 5)
        self.assertEqual(self.t, 5)

    def test_kapali(self):
        self.p.poll = lambda: 13
        with self.assertRaisesRegex(AssertionError, 'UART kapandı'):
            SeriAkis(self.p, BytesIO()).bekle(b'SON', 5)
        self.assertEqual(self.t, 0)

    def test_arm_uzun(self):
        self.hiz = 0
        with self.assertRaises(BeklemeAsimi):
            ArmKabuk(SimpleNamespace(read_bytes=lambda: b''), self.p).bekle(ISTEM, sure=900)
        self.assertEqual(self.t, 15)

    def test_ag_uzun(self):
        self.hiz = 0
        seri = SimpleNamespace(read_bytes=lambda: b'', stat=lambda: SimpleNamespace(st_size=0))
        c = SimpleNamespace(ser=seri, p=self.p, input=lambda _: None)
        with self.assertRaises(BeklemeAsimi):
            ag_arac_kahin.komut(c, 'indir', 150)
        self.assertEqual(self.t, 15)

    def test_ekransiz(self):
        del self.p.kemgu_iz
        self.hiz = .25
        w = Path(self.enterContext(TemporaryDirectory(dir='build')))
        ac = MagicMock()
        ac.return_value.__enter__.return_value = self.p
        with patch.object(arm, 'qemu_ac', ac), patch.object(arm, 'komut', return_value=[]), \
                patch.object(arm, 'qmp_baglan'), patch.object(arm, 'Qmp'), \
                patch.object(ArmKabuk, 'bekle', return_value=ISTEM):
            with arm.kabuk_ac(w/'vm', w/'k', disk=w/'d') as (c, _, _):
                self.assertEqual(bekle('olay', lambda: self.t, lambda t: t >= 8,
                                       sure=5, aralik=1, surec=c.surec), 8)


if __name__ == '__main__':
    unittest.main(verbosity=2)
