"""İstem tamamlanmadan dönme. Eş hatası ve konuk çıkışı kaybolmamalı."""
from concurrent.futures import Future
from contextlib import contextmanager
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tests/qemu'))
import bekle
from ag_arac_kahin import komut


class Olay(unittest.TestCase):
    def setUp(self):
        yer = self.enterContext(TemporaryDirectory(dir='build'))
        self.seri = Path(yer) / 'seri'
        self.seri.write_bytes(b'KABUK_HAZIR\n')
        self.konsol = SimpleNamespace(ser=self.seri, p=None, input=lambda _: None)

    def test_bolunmus(self):
        gelen = iter((b'OK\nKABUK_', b'HAZIR\n'))

        @contextmanager
        def bildirim(yol, *_):
            self.assertEqual(yol, self.seri)
            def yaz(kalan):
                self.assertGreater(kalan, 0)
                with yol.open('ab') as f:
                    f.write(next(gelen))
            yield yaz

        with patch.object(bekle, 'dosya_bildirimi', bildirim):
            self.assertEqual(komut(self.konsol, 'ls'), b'OK\nKABUK_HAZIR\n')

    def test_es(self):
        es = Future()
        es.set_exception(ValueError('eş durdu'))
        with patch.object(bekle, 'dosya_bildirimi', wraps=bekle.dosya_bildirimi) as izle:
            with self.assertRaisesRegex(ValueError, 'eş durdu'):
                komut(self.konsol, 'ls', es=es)
            self.assertIsNone(izle.call_args.args[0])

    def test_erken_cikis(self):
        self.konsol.p = SimpleNamespace(poll=lambda: 17)
        with self.assertRaises(bekle.BeklemeAsimi) as hata:
            komut(self.konsol, 'ls')
        self.assertEqual(hata.exception.kod, 17)
