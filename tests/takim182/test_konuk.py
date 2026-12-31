"""Zamanlama değişse de hatalı konuk işi reddedilir."""
from importlib.util import find_spec
from pathlib import Path
from struct import pack, pack_into
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

KOK = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(KOK / p) for p in ('tests/qemu', 'tests/drivers/uart',
                                      'tests/drivers/disk', 'tests/drivers/ag', 'tools', 'tools/codex')]


@unittest.skipUnless(sys.platform.startswith('linux') and find_spec('PIL'), 'Linux ve PIL gerekli')
class Konuk(unittest.TestCase):
    def test_klavye(self):
        from oturum104 import klavye_bos

        # 16 bitlik sayaç 65535'ten sarar. Önce aygıt, sonra konuk boşalır.
        veri = bytearray(2072)
        pack_into('<H', veri, 2, 63)
        pack_into('<H', veri, 258, 65535)
        self.assertTrue(klavye_bos(veri))
        pack_into('<H', veri, 258, 0)
        self.assertFalse(klavye_bos(veri))
        pack_into('<H', veri, 2, 64)
        pack_into('<QQQ', veri, 2048, 1, 0, 0)
        self.assertFalse(klavye_bos(veri))
        pack_into('<QQQ', veri, 2048, 1, 1, 1)
        with self.assertRaisesRegex(AssertionError, 'klavye kaybı'):
            klavye_bos(veri)

    def test_tel(self):
        from http111 import denetle, kesitler, PORT, SYN

        # Ethernet + 20 bayt IPv4 + 20 bayt TCP. Kayıt henüz bitmemiş
        # olabilir, ama kapanmış dosyada aynı eksik kuyruk kesin hatadır.
        f = bytearray(14 + 20 + 20)
        f[12:15] = b'\x08\x00\x45'
        f[23] = 6
        pack_into('>H', f, 16, 40)
        pack_into('>HHIIBB', f, 34, 10000, PORT, 1, 0, 80, SYN)
        kayit = pack('<IIII', 0, 0, len(f), len(f)) + f
        with TemporaryDirectory() as td:
            tel = Path(td) / 'tel'
            tel.write_bytes(bytes(24) + kayit[:-1])
            self.assertIsNone(kesitler(tel))
            with self.assertRaisesRegex(AssertionError, 'eksik'):
                denetle(tel, 1)
            tel.write_bytes(bytes(24) + kayit)
            denetle(tel, 1)
            tel.write_bytes(bytes(24) + kayit * 2)
            with self.assertRaisesRegex(AssertionError, 'yinelendi'):
                denetle(tel, 1)

    def test_ppi(self):
        from arm_smp_kahin import bantta
        self.assertTrue(bantta([75, 125], [125, 75], 2, True))
        self.assertFalse(bantta([74, 100], [100, 100], 2, False))
        self.assertFalse(bantta([100, 100], [100, 126], 2, True))

    def test_acilis(self):
        from acilis_suresi import acilis_olc
        with patch('acilis_suresi.kaydet'), patch('acilis_suresi.tekrar_yaz'):
            acilis_olc(lambda: (649, 649, 0), 650)
            for deger in ((650, 649, 0), (649, 650, 0)):
                with self.assertRaisesRegex(AssertionError, 'eşiği aşıldı'):
                    acilis_olc(lambda: deger, 650)
