"""Üretim, ikinci okuyucu, bozulma ve aynı boyda girdi değişimi."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

KOK = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(KOK/'tests/qemu'))
import urun208


class Urun(unittest.TestCase):
    def test_anahtar(self):
        with TemporaryDirectory(dir=KOK/'build') as td:
            d = Path(td)
            derleyici, kaynak, rt, modul = [d/ad for ad in ('arac', 'a.kem', 'rt.c', 'b.kem')]
            for p in (derleyici, rt, modul):
                p.write_bytes(b'aa')
            kaynak.write_bytes(b'kullan b; // 1')

            def anahtar(bayrak='-O2'):
                return urun208.anahtar('ir', (derleyici,), (kaynak, rt), (bayrak,))

            ilk = anahtar()
            self.assertNotEqual(ilk, anahtar('-Oz'))
            for p in (derleyici, kaynak, rt, modul):
                veri, an = p.read_bytes(), p.stat().st_mtime_ns
                p.write_bytes(veri[:-1] + b'2')
                os.utime(p, ns=(an, an))
                self.assertNotEqual(ilk, anahtar(), p)
                p.write_bytes(veri)
                self.assertEqual(ilk, anahtar())

    def test_yayin(self):
        with TemporaryDirectory(dir=KOK/'build') as td:
            d = Path(td)
            say = []

            def uret(ara):
                say.append(ara)
                (ara/'a').write_bytes(b'konuk')

            def oku(ad):
                return urun208.ortak(d, ad, ('a',), uret)

            with ThreadPoolExecutor(2) as havuz:
                bir, iki = havuz.map(oku, ['01'*32]*2)
            self.assertEqual((bir, len(say)), (iki, 1))
            diger = oku('02'*32)
            (bir/'damga.json').write_bytes((diger/'damga.json').read_bytes())
            with self.assertRaisesRegex(ValueError, 'anahtar'):
                oku(bir.name)
            (diger/'a').write_bytes(b'bayat')
            with self.assertRaisesRegex(ValueError, 'Bayat'):
                oku(diger.name)
            with self.assertRaises(FileNotFoundError):
                urun208.ortak(d, '03'*32, ('a', 'b'), uret)
            self.assertFalse((d/('03'*32)).exists())

    def test_ir(self):
        from ir_calisma import hazirla
        from surec_elf import CODEGEN, ORTAK

        with TemporaryDirectory(dir=KOK/'build') as td, patch.dict(
                os.environ, KEMGU_ELF_ONBELLEK='1', KEMGU_CEKIRDEK_ONBELLEK_KOK=td):
            w = Path(td)
            ilk = hazirla(w, CODEGEN, ORTAK)
            paket = (w/'paket.o').read_bytes()
            (w/'paket.o').unlink()
            with patch('ir_calisma._paket', side_effect=AssertionError('ikinci üretim')):
                self.assertEqual(hazirla(w, CODEGEN, ORTAK), ilk)
                self.assertEqual((w/'paket.o').read_bytes(), paket)

    def test_bayat(self):
        with TemporaryDirectory(dir=KOK/'build') as td:
            def uret(d):
                (d/'imaj').write_bytes(b'AA')

            def oku():
                return urun208.ortak(Path(td), 'ab'*32, ('imaj',), uret)

            imaj = oku()/'imaj'
            self.assertEqual(imaj.read_bytes(), b'AA')
            imaj.write_bytes(b'AB')
            with self.assertRaisesRegex(ValueError, 'Bayat'):
                oku()

    def test_yabanci_ek(self):
        from ramfb_eski import paylasilabilir
        with patch.dict(os.environ, KEMGU_CEKIRDEK_ONBELLEK='1'):
            self.assertTrue(paylasilabilir('.incbin "boot/kilavuz.dat"'))
            self.assertFalse(paylasilabilir('.incbin "deney.dat"'))
            self.assertFalse(paylasilabilir('.INCLUDE "ek.s"'))
        with patch.dict(os.environ, KEMGU_CEKIRDEK_ONBELLEK='0'):
            self.assertFalse(paylasilabilir(''))
