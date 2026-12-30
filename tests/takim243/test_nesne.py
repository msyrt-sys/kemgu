"""Geçici deneyler arasında yalnız aynı ARM nesnesi paylaşılabilir."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'qemu'))
import deney_nesne


@unittest.skipUnless(sys.platform.startswith('linux'), 'Linux nesne paylaşımı')
class Nesne(unittest.TestCase):
    def test_kimler_paylasir(self):
        with TemporaryDirectory(dir='build') as td, patch.dict(
                os.environ, KEMGU_ARM_NESNE_PAYLAS='1', KEMGU_CEKIRDEK_ONBELLEK='1',
                KEMGU_CEKIRDEK_ONBELLEK_KOK=td):
            def derle(no, deger=1, kip='-O2'):
                w = Path(td) / str(no)
                w.mkdir()
                yol, ir, nesne = [w / ad for ad in ('a.kem', 'a.ll', 'a.o')]
                yol.write_bytes(b'// deneme')
                ir.write_bytes(f'define i32 @a() {{ ret i32 {deger} }}\n'.encode())
                komut = [shutil.which('clang'), '-target', 'aarch64-unknown-none', kip,
                         '-Wno-override-module', '-x', 'ir', ir, '-c', '-o', nesne]
                with patch.dict(os.environ, KEMGU_ARM_DENEY_DEPO=str(w / 'yerel')), \
                        patch.object(subprocess, 'run', wraps=subprocess.run) as kos:
                    deney_nesne.derle(yol, 'build/codegen', ('arm64', False), ir, nesne, komut)
                veri = nesne.read_bytes()
                nesne.write_bytes(b'ozel')
                return veri, kos.call_count

            ilk, adet = derle(1)
            self.assertEqual(adet, 1)
            self.assertEqual(derle(2), (ilk, 0))
            self.assertNotEqual(derle(3, 2)[0], ilk)
            self.assertEqual(derle(4, kip='-O0')[1], 1)
            with patch.dict(os.environ, KEMGU_ARM_NESNE_PAYLAS='0'):
                self.assertEqual(derle(5), (ilk, 1))
            for yol in (Path(td) / 'arm243').glob('*.o'):
                yol.write_bytes(b'bozuk')
            with self.assertRaisesRegex(ValueError, 'Bozuk ARM'):
                derle(6)
