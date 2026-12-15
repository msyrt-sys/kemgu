"""AMT betiğini sahte bir yerel Digest/WS-Man hizmetiyle denetle."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from unittest import TestCase, main
from unittest.mock import patch
import xml.etree.ElementTree as xml

from m900 import ADDR, METHOD, POWER, SOAP, WSMAN, guc, main as amt_main


class SahteAmt(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        govde = self.rfile.read(int(self.headers['Content-Length']))
        kimlik = self.headers.get('Authorization', '')
        if not kimlik.startswith('Digest '):
            self.server.sorgular += 1
            self.send_response(401)
            self.send_header('WWW-Authenticate', 'Digest realm="kemgu", nonce="test", qop="auth"')
            self.end_headers()
            return
        self.server.istekler.append((self.path, kimlik, govde))
        yanit = (f'<s:Envelope xmlns:s="{SOAP}" xmlns:p="{POWER}"><s:Body>'
                 f'<p:{METHOD}_OUTPUT><p:ReturnValue>{self.server.kod}</p:ReturnValue>'
                 f'</p:{METHOD}_OUTPUT></s:Body></s:Envelope>').encode()
        self.send_response(200)
        self.send_header('Content-Length', str(len(yanit)))
        self.end_headers()
        self.wfile.write(yanit)


class AmtTest(TestCase):
    def setUp(self):
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), SahteAmt)
        self.server.kod = 0
        self.server.istekler = []
        self.server.sorgular = 0
        self.isci = Thread(target=self.server.serve_forever, daemon=True)
        self.isci.start()
        self.adres = f'http://127.0.0.1:{self.server.server_port}/wsman'

    def tearDown(self):
        self.server.shutdown()
        self.isci.join()
        self.server.server_close()

    def test_guc_komutlari(self):
        for komut, beklenen in (('ac', '2'), ('kapat', '8'), ('yeniden-baslat', '10')):
            guc(self.adres, 'sahte', 'test-parola', komut)
            yol, kimlik, govde = self.server.istekler[-1]
            self.assertEqual(yol, '/wsman')
            self.assertIn('username="sahte"', kimlik)
            self.assertNotIn('test-parola', kimlik)
            self.assertNotIn(b'test-parola', govde)
            zarf = xml.fromstring(govde)
            self.assertEqual(zarf.findtext(f'.//{{{ADDR}}}Action'), f'{POWER}/{METHOD}')
            self.assertEqual(zarf.findtext(f'.//{{{WSMAN}}}ResourceURI'), POWER)
            self.assertEqual(zarf.findtext(f'.//{{{POWER}}}PowerState'), beklenen)
        self.assertEqual(self.server.sorgular, 3)

    def test_hata_donusu(self):
        self.server.kod = 2
        with self.assertRaisesRegex(ValueError, 'dönüş 2'):
            guc(self.adres, 'sahte', 'test-parola', 'ac')

    def test_sol_istemcisi(self):
        with patch('sys.argv', ['m900.py', 'sol', '127.0.0.1', '--kullanici', 'sahte']), \
                patch('m900.subprocess.run') as calistir:
            calistir.return_value.returncode = 0
            self.assertEqual(amt_main(), 0)
            calistir.assert_called_once_with(['amtterm', '-u', 'sahte', '--', '127.0.0.1'], check=False)


if __name__ == '__main__':
    main()
