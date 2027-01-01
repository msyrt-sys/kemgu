"""Ölçüm kaydı, katı eşikler ve durma saatini birlikte sına."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tests/qemu'))
from acilis_suresi import acilis_olc
from arm_paralel_kahin import hizlanma
from bekle import BeklemeAsimi, bekle
from dalga12_kahin import Console
from cpu_cekisme import OlcumDisi
from sure_takimi import ayir, kaydet, ozet


class Sure(unittest.TestCase):
    def setUp(self):
        # Kurmaca kararlar tam takımın gerçek raporuna karışmasın.
        from contextlib import redirect_stdout
        from io import StringIO
        self.enterContext(redirect_stdout(StringIO()))
        td = TemporaryDirectory(dir='build')
        self.addCleanup(td.cleanup)
        self.d = Path(td.name)
        env = patch.dict(os.environ, KEMGU_SURE_DIZINI=str(self.d), KEMGU_YUK_TARAMASI='0')
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop('KEMGU_ACILIS_RAPORU', None)

    def test_hid_birakma(self):
        # QMP yanıtı gecikse de bırakma için ikinci bir konak komutu gerekmemeli.
        c = Console.__new__(Console)
        c.qcodes = {'9'}
        c.q, c.p = Mock(), Mock()
        c.p.poll.return_value = None
        c.p.kemgu_iz = None   # sahte süreçte konuk saati yok
        c.symbols = {'kl_hid_indeksi': 8, 'bh_kayitlar': 16, 'kl_rapor_sayisi': 24}
        c.acilis_saati = lambda: 0
        raporlar = iter((0, 1, 2))
        def oku(adres, boy):
            if adres == 24:
                return next(raporlar).to_bytes(8, 'little')
            if adres == 16:
                return (100).to_bytes(8, 'little')
            self.assertIn(adres, (8, 156))
            return bytes(boy)
        c.mem = oku
        c.vurus('9')
        c.q.call.assert_called_once()
        ad, arg = c.q.call.call_args.args
        self.assertEqual(ad, 'input-send-event')
        self.assertEqual([(o['data']['down'], o['data']['key']['data']) for o in arg['events']],
                         [(True, '9'), (False, '9')])
        self.assertIsNone(next(raporlar, None))

    def test_sessiz(self):
        hizlanma(3.01, 2, 0)
        acilis_olc(lambda: (649, 649, 0), 650)
        with self.assertRaises(OlcumDisi):
            hizlanma(3, 2, 0)
        with self.assertRaises(AssertionError):
            acilis_olc(lambda: (651, 649, 0), 650)
        with self.assertRaises(AssertionError):
            acilis_olc(lambda: (649, 650, 0), 650)
        hizlanma(1, 2, .8)
        acilis_olc(lambda: (400, 400, 1), 650)
        durum = [s.split()[0] for s in (self.d/'olcum.tsv').read_text().splitlines()]
        self.assertEqual(durum.count('OLCULEMEDI'), 2)
        self.assertEqual(durum.count('OLCULDU'), 2)

    def test_bes(self):
        gecmis = self.d / 'gecmis.json'
        for i in range(10):
            yol = self.d / str(i)
            os.environ['KEMGU_SURE_DIZINI'] = str(yol)
            kaydet('kapi', '', 1)
            if i != 4:
                kaydet('kapi', 'yük', 2)
                kaydet('kapi', 'yük', 3)
            if i == 9:
                with self.assertRaises(RuntimeError):
                    ozet(yol, gecmis)
            else:
                ozet(yol, gecmis)
                ozet(yol, gecmis)

    def test_surekli_eksik(self):
        # Ölçüm sürekli eksik bildirilirse beşinci takım kırmızı olmalı.
        for i in range(5):
            yol = self.d / str(i)
            os.environ['KEMGU_SURE_DIZINI'] = str(yol)
            acilis_olc(lambda: (700, 690, 1), 650)
            if i < 4:
                ozet(yol, self.d/'gecmis.json')
        with self.assertRaises(RuntimeError):
            ozet(yol, self.d/'gecmis.json')

    def test_butce(self):
        self.assertEqual([ayir(600) for _ in range(22)], [12]*20+[0, 0])

    def test_ilerleme(self):
        with patch('bekle.time.monotonic') as saat, patch('bekle.time.sleep'):
            def kos(artis, hedef):
                saat.return_value = 0
                def oku():
                    saat.return_value += 1
                    return saat.return_value * artis
                return bekle('bilet', oku, lambda n: n == hedef, sure=3,
                             saat=saat, ilerleme=lambda n: n)
            self.assertEqual(kos(1, 9), 9)
            with self.assertRaises(BeklemeAsimi):
                kos(0, 1)
            self.assertEqual(saat(), 4)
            with self.assertRaises(BeklemeAsimi):
                kos(1, 30)
            self.assertEqual(saat(), 12)

    def test_vcpu_saati(self):
        # Duvar saati 3 sn'yi geçse de vCPU henüz 1 sn çalışmış olabilir.
        with patch('bekle.time.monotonic', return_value=0) as saat, patch('bekle.time.sleep'):
            def oku():
                saat.return_value += 1
                return saat.return_value
            self.assertEqual(bekle('ilk bayt', oku, lambda n: n == 6, sure=3,
                                   saat=lambda: saat() / 6), 6)
            with self.assertRaises(BeklemeAsimi):
                bekle('sabit vCPU', oku, lambda _: False, sure=3, saat=lambda: 0)
            self.assertEqual(saat(), 18)
            with self.assertRaises(BeklemeAsimi):
                bekle('çalışan vCPU', oku, lambda _: False, sure=3, saat=lambda: saat())
            self.assertEqual(saat(), 21)
