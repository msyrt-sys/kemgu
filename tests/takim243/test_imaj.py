"""İmaj anahtarı, bozuk ürün ve kopyaların birbirinden ayrılması."""
import os
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'qemu'))
import imaj243
import uefi_imaj


class Imaj(unittest.TestCase):
    def setUp(self):
        self.w = Path(self.enterContext(TemporaryDirectory(dir='build')))
        self.enterContext(patch.dict(os.environ, KEMGU_CEKIRDEK_ONBELLEK='1',
                                     KEMGU_CEKIRDEK_ONBELLEK_KOK=str(self.w / 'depo'),
                                     KEMGU_IMAJ_ONBELLEK='1'))

    def test_bilesenler(self):
        # Alanlar, iç içe sınırlar ve boşluk da kimliğin parçasıdır.
        a = self.w / 'a'
        girdiler = [{'a': b'ab'}, {'b': b'ab'}, {'a': None}, {'a': b''}, {'a': False},
                    {'a': True}, {'a': (b'ab', b'c')}, {'a': (b'a', b'bc')}]
        for i, girdi in enumerate(girdiler):
            veri = bytes([i]) + imaj243.BOS_BLOK * 2 + b'x'
            imaj243.paylas(a, lambda: veri, __file__, girdi)
            self.assertEqual(a.read_bytes(), veri)
        a.write_bytes(b'bozuk')
        imaj243.paylas(a, self.fail, __file__, girdiler[-1])
        self.assertEqual(a.read_bytes(), veri)
        paket = next(self.w.rglob('disk'))
        paket.write_bytes(b'eksik')
        with self.assertRaisesRegex(ValueError, 'Bayat'):
            for girdi in girdiler:
                imaj243.paylas(a, self.fail, __file__, girdi)

    def test_esp(self):
        efi, elf, ram, disk = [self.w / ad for ad in ('a.efi', 'a.elf', 'ram', 'a.img')]
        efi.write_bytes(b'MZ' + bytes(58) + struct.pack('<I', 64) + b'PE\0\0d\xaa')
        elf.write_bytes(b'\x7fELF')
        ram.write_bytes(b'a')
        from hashlib import sha256

        def yaz(**ayar):
            uefi_imaj.hazirla_uefi(disk, efi, elf, ram, **ayar)
            return sha256(disk.read_bytes()).digest()

        with patch.dict(os.environ, KEMGU_IMAJ_ONBELLEK='0'):
            bek = yaz()
        with (patch.object(uefi_imaj, 'disk_uret', wraps=uefi_imaj.disk_uret) as uret,
              patch.object(uefi_imaj, 'esp_dogrula', wraps=uefi_imaj.esp_dogrula) as oku):
            self.assertEqual(yaz(), bek)
            disk.write_bytes(b'konuk')
            self.assertEqual(yaz(), bek)
            self.assertEqual(uret.call_count, 1)
            for p in ram, elf, efi:
                p.write_bytes(p.read_bytes() + b'b')
                yeni = yaz()
                self.assertNotEqual(yeni, bek)
                bek = yeni
            self.assertNotEqual(yaz(tani=True), bek)
            self.assertEqual(uret.call_count, 5)
            self.assertEqual(oku.call_count, 6)
