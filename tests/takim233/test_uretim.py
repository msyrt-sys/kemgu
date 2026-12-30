"""Girdi, araç, bayrak veya ürün değişince eski nesneyi kullanma."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / 'tests/qemu'))
from uretim233 import c_nesnesi, ir_uret


class Uretim(unittest.TestCase):
    def setUp(self):
        gecici = TemporaryDirectory(dir='build')
        self.addCleanup(gecici.cleanup)
        self.w = Path(gecici.name)
        self.depo = self.w / 'depo'
        self.enterContext(patch.dict(os.environ, KEMGU_CEKIRDEK_ONBELLEK='1',
                                     KEMGU_ARM_DENEY_DEPO=str(self.depo)))
        self.kos = self.enterContext(patch('subprocess.run', wraps=subprocess.run))

    def test_baslik(self):
        baslik = self.w / 'deger.h'
        kaynak = self.w / 'kod.c'
        kaynak.write_bytes(b'#include "deger.h"\nint f(void) { return X + Y; }\n')
        baslik.write_bytes(b'#define X 5\n')

        def derle(i, y=1):
            yer = self.w / str(i)
            yer.mkdir()
            hedef = yer / 'kod.o'
            c_nesnesi('clang', ['-target', 'aarch64-unknown-none', f'-DY={y}'], kaynak, hedef)
            return hedef.read_bytes()

        with ThreadPoolExecutor(2) as havuz:
            a, b = havuz.map(derle, (1, 2))
        self.assertEqual(a, b)
        self.assertEqual(sum('-c' in c.args[0] for c in self.kos.call_args_list), 1)
        with patch.dict(os.environ, KEMGU_CEKIRDEK_ONBELLEK='0'):
            self.assertEqual(derle(3), a)
        baslik.write_bytes(b'#define X 6\n')
        self.assertNotEqual(derle(4), a)
        self.assertEqual(derle(5, 0), a)
        baslik.write_bytes(b'#define X 5\n')
        for dosya in self.depo.glob('*/kod.o'):
            dosya.write_bytes(b'bozuk')
        with self.assertRaises(ValueError):
            derle(6)

    def test_ir(self):
        d = shutil.which('build/codegen') or 'build/codegen.exe'
        kaynak = self.w / 'girdi.kem'
        ham, ir = self.w / 'a.ham.ll', self.w / 'a.ll'

        def uret(n):
            kaynak.write_bytes(f'işlev main() -> tam32 {{ ver {n}; }}\n'.encode())
            ir_uret(d, 'awk', kaynak, ham, ir)
            return ham.read_bytes(), ir.read_bytes()

        a = uret(41)
        self.assertEqual(self.kos.call_count, 2)
        ir.write_bytes(b'bozuk')
        self.assertEqual(uret(41), a)
        self.assertEqual(self.kos.call_count, 2)
        self.assertNotEqual(uret(42), a)
        self.assertEqual(self.kos.call_count, 4)
        with patch.dict(os.environ, KEMGU_CEKIRDEK_ONBELLEK='0'):
            self.assertEqual(uret(41), a)
