"""Çakışma, gerçek başlangıç hatası, ortak süre ve tanı görüntüsü."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import MagicMock, patch

import calisma_dizini
from dinle272 import dinle


class Kaynak(unittest.TestCase):
    def setUp(self):
        self.w = Path(self.enterContext(TemporaryDirectory(dir='build')))
        self.t = 0
        self.port = 30000
        self.hata = 'Address already in use'
        self.p = MagicMock()
        self.p.poll.return_value = None

    def basla(self, komut, *, stderr, env):
        port = int(komut[komut.index('-p')+1])
        self.assertEqual(port, self.port)
        if self.port == 30000:
            self.port += 1
            self.t += 6
            stderr.write(f'Bind to port {port} on 127.0.0.1 failed: {self.hata}.\n'.encode())
            stderr.flush()
            son = MagicMock()
            son.poll.return_value = 1
            return son
        stderr.write(f'Server listening on 127.0.0.1 port {port}.\n'.encode())
        stderr.flush()
        return self.p

    def sunucu(self):
        self.enterContext(patch('dinle272.time.monotonic', lambda: self.t))
        soket = self.enterContext(patch('dinle272.socket.socket'))
        s = soket.return_value.__enter__.return_value
        s.getsockname.side_effect = lambda: ('127.0.0.1', self.port)
        self.ac = self.enterContext(patch('dinle272.subprocess.Popen', side_effect=self.basla))
        return dinle(self.w/'ayar', self.w/'gunluk')

    def test_cakisma(self):
        with self.sunucu() as port:
            self.assertEqual(port, 30001)
        self.assertEqual(self.ac.call_count, 2)
        self.p.terminate.assert_called_once()
        self.p.wait.assert_called_once_with(timeout=10)

    def test_baska_hata(self):
        self.hata = 'Permission denied'
        with self.assertRaisesRegex(RuntimeError, self.hata), self.sunucu():
            self.fail('Başka bir hata üzerine yeni port seçildi')
        self.assertEqual(self.ac.call_count, 1)

    def test_tek_sure(self):
        def gec(*a, **kw):
            p = self.basla(*a, **kw)
            if p is self.p:
                self.t += 5
            return p
        with self.assertRaises(TimeoutError):
            ctx = self.sunucu()
            self.ac.side_effect = gec
            with ctx:
                self.fail('İkinci port süreyi sıfırladı')
        self.p.terminate.assert_called_once()

    def test_goruntu(self):
        with patch.object(calisma_dizini, 'BUILD', self.w), redirect_stderr(StringIO()) as tani:
            yollar = [calisma_dizini.kusur_kaydet('kusur137', lambda f: f.write(veri))
                      for veri in (b'ilk', b'son')]
        self.assertEqual([p.read_bytes() for p in yollar], [b'ilk', b'son'])
        for p in yollar:
            self.assertIn(str(p), tani.getvalue())

    def test_iki_konuk(self):
        # Model ilk bitince kalan üç işin her biri bir konuk açabilir.
        isler = []
        with patch.object(sys, 'path', sys.path.copy()), redirect_stdout(StringIO()), \
                patch.dict('sys.modules', imaj197=MagicMock()), \
                patch('sys.argv', ['kapi.py']), patch('subprocess.run') as kos, \
                patch('concurrent.futures.ThreadPoolExecutor') as havuz:
            def esle(islem, sira):
                isler.extend(Path(ad[0]).name for ad in sira)
                return map(islem, sira)
            havuz.return_value.__enter__.return_value.map.side_effect = esle
            runpy.run_path('tests/aktarim213/kapi.py', run_name='__main__')
        self.assertEqual(isler, ['model.py', 'kayip.py', 'kapi.py', 'kapi.py'])
        self.assertEqual([k.kwargs['timeout'] for k in kos.call_args_list], [120]*4)
        havuz.assert_called_once_with(2)
