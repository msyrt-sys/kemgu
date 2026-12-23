"""Kabul tablosunun kırmızı satırları ve yarım seri oturum."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import socketserver
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from unittest.mock import patch

import os
if os.name == 'nt':   # seri koşucu `termios` ister
    print('ATLANDI (Windows, termios yok): kabul78_test')
    raise SystemExit(0)
import kabul
from kabul import dayanim as uzun_plan


class Yansit(socketserver.StreamRequestHandler):
    def handle(self):
        self.request.settimeout(5)
        v = self.rfile.read(1024)
        self.wfile.write(bytes([v[0] ^ self.server.boz])+v[1:])


class Seri:
    def __init__(self, hata):
        self.hata = hata
        self.emirler = []

    def bekle(self, *a, **kw):
        if a:
            if self.hata == 'Masaüstü':
                raise TimeoutError('hazır satırı yok')
            return b'MASAUSTU HAZIR 1024x768\n'
        v = (b'KEMGU EFI GIRIS\nKEMGU EFI AG IMZA OK\nGOP 1024 768 4096 1\nport 0 bos\nNVME YOL\n'
             b'RAMDISK bagli /mnt/agram yazilabilir\nKABUK_HAZIR\n')
        return v.replace(b'KABUK_HAZIR', b'') if self.hata == 'Açılış' else v

    def komut(self, komut, **kw):
        self.emirler.append(komut)
        if komut == 'echo $KABUL78':
            return self.oturum.encode()+b'\n'
        if komut.startswith('yaz '):
            if self.hata == 'RAM diski':
                return b'HATA salt okunur\n'
            self.veri = komut.split()[-1].encode()
        if komut.startswith('cat '):
            return self.veri+b'\n'
        if komut == 'ag dhcp' and self.hata == 'kop':
            raise EOFError('kesildi')
        if komut == 'bolum durum':
            ret = int(self.hata == 'KEMGU bölümü')
            return f'BOLUM YOK\nBOLUM kabul 0 ret {ret} son_bosaltma 0\n'.encode()
        if komut == 'dayanim disk':
            return b'YAZMA ic usb 1 0\n' if self.hata == 'İç disk' else b'YAZMA ic usb 0 0\n'
        if komut in ('echo H6', 'ekran ozet'):
            return b'\n'.join(kabul.adimlar()[0][2])+b'\n'
        return {'ag dhcp': b'DHCP OK\n', 'ag durum': b'DHCP 3 ip 10.0.2.15 dns 10.0.2.3\nAG DURUM bagli\n',
                'ag tcp dinle': b'TCP dinle 9001\n', 'echo devam': b'devam\n',
                'dayanim klavye': b'TR-Q 305 287 252 351 246 231\n'}.get(komut, b'')


class Kabul(unittest.TestCase):
    def setUp(self):
        self.enterContext(redirect_stdout(StringIO()))
        td = self.enterContext(TemporaryDirectory(dir='build'))
        self.sunucu = self.enterContext(socketserver.TCPServer(('127.0.0.1', 0), Yansit))
        self.sunucu.boz = 0
        isci = Thread(target=self.sunucu.serve_forever, args=(.02,))
        isci.start()
        self.addCleanup(isci.join)
        self.addCleanup(self.sunucu.shutdown)
        self.a = kabul.parametre(['--qemu', '--baglanti', 'unix:test', '--adres', '127.0.0.1',
            '--port', str(self.sunucu.server_address[1]), '--dns', '10.0.2.100', '--dns-port', '53',
            '--ad', 'cache.test', '--yanit', '192.0.2.17', '--durum', str(Path(td)/'durum')])
        for ad in ('dayanim', 'ad_saat'):
            self.enterContext(patch.object(kabul, ad, return_value='örnek'))

    def oku(self):
        return json.loads(self.a.durum.read_text(encoding='utf-8'))['sonuc']

    def test_satirlar(self):
        for ad in ('', 'RAM diski', 'TCP', 'Açılış', 'Masaüstü', 'İç disk', 'KEMGU bölümü'):
            with self.subTest(ad=ad):
                self.a.durum.unlink(missing_ok=True)
                self.sunucu.boz = int(ad == 'TCP')
                self.assertEqual(kabul.kos(Seri(ad), self.a), 1 if ad else 2)
                self.assertEqual([k for k, (d, _) in self.oku().items() if d == kabul.KALDI],
                                 [ad] if ad else [])

    def test_gecersiz_acilis(self):
        s = Seri('Açılış')
        self.assertEqual(kabul.kos(s, self.a), 1)
        self.a.surdur = True
        self.assertEqual(kabul.kos(s, self.a), 1)
        self.assertEqual(s.emirler, [])

    def test_uzun(self):
        # İki saatlik planı sanal saatle iki örnek grubuna sıkıştır.
        self.a.uzun = 2
        with patch('kabul.monotonic', side_effect=[0, 1, 3601, 3602, 3603, 7203]), \
             patch('kabul.dayan', return_value=([1], 'tamam')) as islem, \
             patch('kabul.oyna') as masa, patch('kabul.denetle', return_value='eğim') as egim:
            self.assertEqual(uzun_plan(None, self.a), '2 saat, eğim')
            self.assertEqual((islem.call_count, masa.call_count, egim.call_count), (2, 2, 2))

    def test_kopma(self):
        ara = StringIO()
        self.assertEqual(kabul.kos(Seri('kop'), self.a, cikti=ara), 3)
        self.assertIn('Genel | ÖLÇÜLMEDİ | 13 ölçülmedi', ara.getvalue().splitlines())
        self.assertNotIn('DHCP', self.oku())
        self.assertEqual(self.oku()['RAM diski'][0], kabul.GECTI)
        self.a.surdur = True
        s = Seri('')
        s.oturum = 'yeni'
        with self.assertRaises(ValueError):
            kabul.kos(s, self.a)
        s.emirler.clear()
        s.oturum = json.loads(self.a.durum.read_text(encoding='utf-8'))['oturum']
        self.assertEqual(kabul.kos(s, self.a), 2)
        self.assertEqual(s.emirler[:2], ['echo $KABUL78', 'ag dhcp'])
        self.assertFalse(any(k.startswith('yaz ') for k in s.emirler))


if __name__ == '__main__':
    unittest.main()
