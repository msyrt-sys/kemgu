"""Yerel açılış ayarı ve dosya izinleri."""
from unittest.mock import patch
import unittest
import xml.etree.ElementTree as xml

from dalga58_g6 import Yerel, guc, ws
from acilis import AYAR, HIZMET, SOAP


class Acilis(Yerel):
    def test_parola(self):
        yol = self.w/'.config/kemgu/amt_g6'
        yol.parent.mkdir(parents=True)
        with patch('guc.Path.home', return_value=self.w), patch('guc.getpass', return_value='sahte') as sor:
            self.assertEqual(guc.parola_al(), 'sahte')
            self.dosya.rename(yol)
            self.assertEqual(guc.parola_al(), 'ornek-satir')
            for kip in (0o400, 0o640, 0o700):
                yol.chmod(kip)
                with self.assertRaises(ValueError):
                    guc.parola_al()
            sor.assert_called_once()

    def test_rol(self):
        class Karsi(ws.SahteAmt):
            def do_POST(self):
                if not self.headers.get('Authorization', '').startswith('Digest '):
                    return super().do_POST()
                veri = self.rfile.read(int(self.headers['Content-Length']))
                istekler.append(xml.fromstring(veri))
                govde = (f'<a:AMT_BootSettingData xmlns:a="{AYAR}"><a:UseSOL>false</a:UseSOL>'
                         '<a:BIOSSetup>false</a:BIOSSetup><a:ID>42</a:ID></a:AMT_BootSettingData>'
                         if len(istekler) % 3 == 1 else
                         f'<a:SetBootConfigRole_OUTPUT xmlns:a="{HIZMET}"><a:ReturnValue>{kod}</a:ReturnValue>'
                         '</a:SetBootConfigRole_OUTPUT>')
                self.send_response(200)
                self.end_headers()
                self.wfile.write(f'<s:Envelope xmlns:s="{SOAP}"><s:Body>{govde}</s:Body></s:Envelope>'.encode())

        sunucu = ws.AmtTest()
        sunucu.setUp()
        self.addCleanup(sunucu.tearDown)
        s = sunucu.server
        s.RequestHandlerClass = Karsi
        istekler = []
        kod = 0
        for ad in ('sol', 'bios'):
            guc.uygula(ad, 'sahte', '127.0.0.1', s.server_port)
            self.assertEqual([i.findtext('.//{*}Action').split('/')[-1] for i in istekler[-3:]],
                             ['Get', 'Put', 'SetBootConfigRole'])
            self.assertEqual(istekler[-2].findtext('.//{*}UseSOL'), 'true')
            self.assertEqual(istekler[-2].findtext('.//{*}BIOSSetup'), str(ad == 'bios').lower())
            self.assertEqual(istekler[-2].findtext('.//{*}ID'), '42')
            self.assertEqual(istekler[-1].findtext('.//{*}Role'), '1')
        kod = 1
        with self.assertRaises(ValueError):
            guc.uygula('sol', 'sahte', '127.0.0.1', s.server_port)


if __name__ == '__main__':
    unittest.main()
