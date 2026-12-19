"""G6 için yalnız yerel soketler ve geçici test verileri."""
from pathlib import Path
import sys
import tempfile
import unittest
import xml.etree.ElementTree as xml

sys.path.insert(0, 'tools/g6')
import guc
import sol
import dongu
import os
from contextlib import contextmanager
import socket
import base64
import json
from unittest.mock import patch
import m900_amt_test as ws


class Yerel(unittest.TestCase):
    def setUp(self):
        yer = tempfile.TemporaryDirectory(dir='build')
        self.addCleanup(yer.cleanup)
        self.w = Path(yer.name)
        self.dosya = self.w/'sahte'
        self.dosya.write_bytes(b'ornek-satir\r\n')
        self.dosya.chmod(0o600)


class Guc(Yerel):
    def test_izin(self):
        self.assertEqual(guc.parola_oku(self.dosya), 'ornek-satir')
        bag = self.w/'bag'
        bag.symlink_to(self.dosya.name)
        with self.assertRaises(OSError):
            guc.parola_oku(bag)
        self.dosya.chmod(0o644)
        with self.assertRaises(ValueError):
            guc.parola_oku(self.dosya)

    def test_bicim(self):
        for b in (b'\n', b'iki\nsatir', b'a\0b', b'x'*1025):
            self.dosya.write_bytes(b)
            with self.assertRaises(ValueError):
                guc.parola_oku(self.dosya)

    def test_wsman(self):
        # CIM_PowerManagementService.RequestPowerStateChange_OUTPUT, ReturnValue.
        sunucu = ws.AmtTest()
        sunucu.setUp()
        self.addCleanup(sunucu.tearDown)
        s = sunucu.server
        for komut, kod in [('ac', '2'), ('kapat', '8'), ('yeniden-baslat', '10')]:
            guc.uygula(komut, guc.parola_oku(self.dosya), '127.0.0.1', s.server_port)
            yol, kimlik, govde = s.istekler[-1]
            self.assertEqual(yol, '/wsman')
            self.assertIn('username="admin"', kimlik)
            self.assertNotIn('ornek-satir', kimlik)
            self.assertNotIn(b'ornek-satir', govde)
            self.assertEqual(xml.fromstring(govde).findtext('.//{*}PowerState'), kod)
        s.kod = 2
        with self.assertRaises(ValueError):
            guc.uygula('ac', guc.parola_oku(self.dosya), '127.0.0.1', s.server_port)
        self.assertEqual(s.sorgular, 4)



class Sol(Yerel):
    def test_akis(self):
        with self.kanal() as fd:
            veri = b'KABUK_HAZIR\nKEMGU ACILIS\r\nDONANIM\nKABUK_HAZIR\n'
            self.yaz.sendall(veri)
            yol = self.w/'sol.jsonl'
            sol.kaydet(fd.fileno(), yol, 1)
            satir = json.loads(yol.read_text(encoding='utf-8'))
            self.assertEqual(base64.b64decode(satir['baytlar']), veri)
            self.assertTrue(satir['zaman'].endswith('+00:00'))
            self.assertEqual(yol.stat().st_mode & 0o777, 0o600)
            with self.assertRaises(FileExistsError):
                sol.kaydet(fd.fileno(), yol, 1)

    def test_sure(self):
        yol = self.w/'sure.jsonl'

        def ekle(ms, veri, yon='al'):
            with yol.open('a', encoding='utf-8') as f:
                f.write(json.dumps(dict(zaman=f'2026-01-01T00:00:00.{ms:03}+00:00',
                                        yon=yon, baytlar=base64.b64encode(veri).decode()))+'\n')

        ekle(0, b'KEMGU ACILIS\nKABUK_HAZIR\nKEMGU EFI GIRIS\n')
        ekle(2, b'KEMGU ACILIS', 'yaz')
        ekle(4, b'KEMGU ACILIS\r')
        ekle(7, b'\nACILIS_TSC a 100\nACILIS_CEVRIM_MS 200\n')
        ekle(19, b'ACILIS_TSC b 550\nKABUK_HAZIR\n')
        self.assertEqual(dongu.olc(yol), {'seri_ms': {'efi_acilis': 7, 'acilis_istem': 12},
                                          'konuk_ms': {'a_b': 2.25}})
        ekle(20, b'KEMGU ACILIS\n')
        with self.assertRaises(ValueError):
            dongu.olc(yol)
        ekle(18, b'KABUK_HAZIR\n')
        with self.assertRaises(ValueError):
            dongu.olc(yol)
        yol.unlink()
        ekle(0, b'KEMGU ACILIS\nACILIS_TSC a 10\nACILIS_TSC b 9\nKABUK_HAZIR\n')
        with self.assertRaises(ValueError):
            dongu.olc(yol)

    def kanal(self):
        oku, self.yaz = socket.socketpair()
        self.addCleanup(self.yaz.close)
        return oku

    def test_eksik(self):
        with self.kanal() as fd:
            self.yaz.sendall(b'KABUK_HAZIR\nKEMGU ACILIS MENUSU\nKABUK_HAZIR\n')
            with self.assertRaises(TimeoutError):
                sol.kaydet(fd.fileno(), self.w/'eksik', 0.1)
            self.yaz.close()
            with self.assertRaises(EOFError):
                sol.kaydet(fd.fileno(), self.w/'kapali', 1)

    def test_istemci(self):
        with patch('sol.socket.create_connection') as bag:
            with self.assertRaises(ValueError):
                with sol.oturum(self.dosya, '192.0.2.1'):
                    self.fail()
            bag.assert_not_called()


class Dongu(Yerel):
    def test_yayin(self):
        yayin = self.w/'pxe'
        yayin.mkdir()
        anahtar = self.w/'test.key'
        anahtar.write_bytes(os.urandom(32))
        sunucu = ws.AmtTest()
        sunucu.setUp()
        self.addCleanup(sunucu.tearDown)
        s = sunucu.server
        cikti = self.w/'sonuc'

        @contextmanager
        def sahte(parola):
            with self.okuma:
                yield self.okuma.fileno()

        sira = []
        def guc_iste(komut, parola):
            sira.append(komut)
            if komut == 'sol':
                return
            self.assertEqual(komut, 'yeniden-baslat')
            self.assertEqual(sorted(p.name for p in yayin.iterdir()), ['KEMGU.EFI', 'KEMGU.KGU'])
            guc.uygula(komut, parola, '127.0.0.1', s.server_port)
            self.yaz.sendall(b'KEMGU ACILIS\nKEMGU DONANIM 1 1\nCPU ornek\nKEMGU DONANIM SON\nKABUK_HAZIR\n')

        self.okuma, self.yaz = socket.socketpair()
        self.addCleanup(self.yaz.close)
        with patch('dongu.oturum', sahte), patch('dongu.uygula', guc_iste):
            dongu.dongu(yayin, guc.parola_oku(self.dosya), anahtar, 2, cikti)
            self.assertIn('acilis_rapor', json.loads((cikti/'sure.json').read_text())['seri_ms'])
            self.assertEqual((cikti/'DONANIM.TXT').read_bytes(), b'CPU ornek\n')
            with self.assertRaises(FileExistsError):
                dongu.dongu(yayin, guc.parola_oku(self.dosya), anahtar, 2, cikti)
            self.assertEqual(sira, ['sol', 'yeniden-baslat'])
            self.assertEqual(len(s.istekler), 1)

    def test_yarim(self):
        for veri in (b'', b'KEMGU ACILIS\nKABUK_HAZIR\n',
                     b'KEMGU ACILIS\nKEMGU DONANIM 1 2\nCPU\nKEMGU DONANIM SON\nKABUK_HAZIR\n'):
            with self.assertRaises(ValueError):
                dongu.donanim(veri)


if __name__ == '__main__':
    unittest.main()
