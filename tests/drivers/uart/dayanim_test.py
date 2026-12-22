"""H5 araçlarının komut satırını yalnız sahte günlükler ve yerel yankıyla sına."""
import base64
from contextlib import contextmanager
import json
from pathlib import Path
from socketserver import BaseRequestHandler, TCPServer
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
import unittest

KOK = Path(__file__).resolve().parents[3]
ARAC = KOK/'tools/g6'


def gunluk(adim=0, kullanici=0, hata=-1):
    # Her saniye bir tahliye basamağı ve bir başarılı TCP kapanışı.
    return ''.join(
        f'DAYANIM t={i*1000} cekirdek_heap={1000000+i%8*65584+i*adim} '
        f'kullanici_heap={kullanici*i} surec=0 tcp_acik=0 tcp_biten={i} hata={int(i==hata)}\r\n'
        for i in range(40)).encode()


def sol(veri):
    def kayit(yon, b):
        return json.dumps(dict(yon=yon, baytlar=base64.b64encode(b).decode())).encode()+b'\n'
    return kayit('yaz', b'DAYANIM bozuk\n')+b''.join(
        kayit('al', veri[i:i+37]) for i in range(0, len(veri), 37))


def kos(ad, *args):
    return subprocess.run([sys.executable, '-B', ARAC/ad, *args], capture_output=True,
                          encoding='utf-8', timeout=15)


@contextmanager
def sunucu(boz):
    class Yanit(BaseRequestHandler):
        def handle(self):
            self.request.settimeout(5)
            with self.request.makefile('rb') as akis:
                satir = akis.readline(256)
                self.request.sendall(b'!' if boz else satir)
    with TCPServer(('127.0.0.1', 0), Yanit) as sun:
        t = Thread(target=sun.serve_forever)
        t.start()
        try:
            yield str(sun.server_address[1])
        finally:
            sun.shutdown()
            t.join()


class Dayanim(unittest.TestCase):
    def dene(self, veri, rc, iz):
        with TemporaryDirectory(dir=KOK/'build') as tmp:
            yol = Path(tmp)/'gunluk'
            yol.write_bytes(veri)
            r = kos('dayanim.py', yol)
        self.assertEqual(r.returncode, rc, r)
        self.assertEqual(len(r.stdout.splitlines()), 1, r)
        self.assertIn(iz, r.stdout)
        self.assertFalse(r.stderr, r)

    def test_seri_ve_sol(self):
        for v in (gunluk(), sol(gunluk())):
            self.dene(v, 0, 'DAYANIM OK örnek=40 tcp=39')

    def test_sizinti(self):
        self.dene(gunluk(adim=80), 1, 'eğilim: cekirdek_heap')
        self.dene(sol(gunluk(kullanici=80)), 1, 'eğilim: kullanici_heap')

    def test_sinir(self):
        self.dene(gunluk().replace(b'cekirdek_heap=1000000', b'cekirdek_heap=33554433'), 1, 'tepe sınırı')
        self.dene(gunluk().replace(b'kullanici_heap=0', b'kullanici_heap=8388609'), 1, 'tepe sınırı')
        self.dene(gunluk(adim=16), 0, 'taban=16.00')

    def test_isinma(self):
        self.dene(gunluk(hata=0), 1, 'hata=1')
        self.dene(gunluk().replace(b't=1000 cekirdek_heap=1065584', b't=1000 cekirdek_heap=50000000'), 0, 'OK')

    def test_yarim(self):
        self.dene(gunluk()[:-1], 1, 'yarım')
        self.dene(sol(gunluk()[:-12]), 1, 'yarım')
        self.dene(b'', 1, 'örnek')
        self.dene(b'{"yon":"al"}\n', 1, 'SOL')

    def test_sureklilik(self):
        self.dene(gunluk()+b'PANIK: test\n', 1, 'panik')
        self.dene(gunluk()+gunluk(), 1, 'geriledi')
        self.dene(gunluk().replace(b'tcp_biten=39', b'tcp_biten=0'), 1, 'geriledi')

    def test_zorunlu(self):
        for arg in (['--hedef', '127.0.0.1'], ['--port', '1']):
            self.assertEqual(kos('dayanim_istemci.py', '--sure', '1', *arg).returncode, 2)

    def test_yanki(self):
        for boz in (False, True):
            with sunucu(boz) as port:
                r = kos('dayanim_istemci.py', '--hedef', '127.0.0.1', '--port', port, '--sure', '1')
            self.assertEqual(r.returncode, int(boz), r)
            self.assertIn('TCP RED' if boz else 'TCP OK', r.stdout)


if __name__ == '__main__':
    unittest.main()
