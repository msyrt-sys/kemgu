"""Dalga 64 konak ölçümleri için bağımsız örnekler."""
from pathlib import Path
import sys
import unittest

KOK = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(KOK / "tools/kosucu"), str(KOK / "tools/kapi")]
import profil


class Profil(unittest.TestCase):
    def test_sinif(self):
        for ad, tur in (("qemu-system-x86", "qemu"), ("qemu-system-aar", "qemu"),
                        ("python3.12", "python"), ("ld.lld", "llvm"), ("clang-18", "llvm"),
                        ("mkfs.fat", "imaj"), ("mcopy", "imaj"), ("sleep", "sleep"),
                        ("codegen", "kemgu"), ("bash", "diger")):
            self.assertEqual(profil.sinif(ad), tur)

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux /proc gerekir")
    def test_surec_agaci(self):
        kod = "import subprocess; subprocess.run(['sleep','.15']); sum(range(5000000)); exit(17)"
        sonuc = profil.izle([sys.executable, "-c", kod], .005)
        self.assertEqual(sonuc["rc"], 17)
        self.assertGreater(sonuc["duvar"]["sleep"], 0)
        self.assertGreater(sonuc["cpu"]["python"], 0)
        self.assertGreaterEqual(sonuc["sure"], .15)
        self.assertEqual(profil.izle(["true"])["rc"], 0)


class Tarama(unittest.TestCase):
    def test_onkosul(self):
        from make_tarifleri import Tarif
        from uzun_once import tarama_sirasi
        t = Tarif((), 1, "true")
        ilk = "calistir_ilk"
        d = {ilk: t, "grup": Tarif((ilk, "calistir_ikinci"), 0, ""),
             "calistir_ikinci": t, "calistir_son": t}
        s = tarama_sirasi(d, [ilk, "grup", "calistir_son"], 2)
        self.assertIn("calistir_son: | _kemgu_tarama_2", s)
        self.assertNotIn(ilk, s)
        self.assertNotIn("grup", s)

    def test_kirmizi_korunur(self):
        from tempfile import TemporaryDirectory
        from make_tarifleri import Tarif
        from uzun_once import tarama_sirasi
        import subprocess
        t = {f"calistir_{i}": Tarif((), 1, "true") for i in range(8)}
        with TemporaryDirectory(dir=KOK/"build") as w:
            p = Path(w)/"deney.mk"
            p.write_text(" ".join(t) + ":\n\t@echo $@\n\t@test $@ != calistir_1\n"
                         + tarama_sirasi(t, t, 2), encoding="utf-8")
            r = subprocess.run(["make", "--no-print-directory", "-f", str(p), "-j2", "-k", *t],
                               cwd=w, capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)
            self.assertCountEqual(r.stdout.split(), t.keys())


class Elf(unittest.TestCase):
    def test_gecersizlesme(self):
        from contextlib import redirect_stdout
        from io import StringIO
        import os
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        import surec_elf

        with TemporaryDirectory(dir=KOK/"build") as td:
            yol = Path(td)
            kaynak = yol/"merhaba.kem"
            asil = (KOK/"test/kullanici/merhaba.kem").read_text(encoding="utf-8")
            farkli = asil.replace("ver 124;", "ver 123;")
            self.assertNotEqual(asil, farkli)
            hedef = yol/"merhaba.elf"

            def uret(metin, acik, iz):
                kaynak.write_text(metin, encoding="utf-8")
                ortam = {"KEMGU_ELF_ONBELLEK": str(acik), "KEMGU_ELF_ONBELLEK_KOK": str(yol/"depo")}
                with patch.dict(os.environ, ortam), redirect_stdout(StringIO()) as cikti:
                    surec_elf.derle(derleyici, kaynak, hedef)
                self.assertIn(iz, cikti.getvalue())
                return hedef.read_bytes()

            for derleyici in ("build/kemgu", "build/codegen"):
                referans = uret(asil, 0, "ET_EXEC")
                self.assertEqual(referans, uret(asil, 1, "derlendi"))
                self.assertEqual(referans, uret(asil, 1, "isabet"))
                degisen = uret(farkli, 1, "derlendi")
                self.assertNotEqual(referans, degisen)
                self.assertEqual(degisen, uret(farkli, 0, "ET_EXEC"))
                self.assertEqual(referans, uret(asil, 1, "isabet"))


class Piksel(unittest.TestCase):
    def test_fark(self):
        from psf_kahin import karsilastir
        from random import Random
        rng = Random(64)
        for n in (1, 7, 128, 3072):
            ham = rng.randbytes(n * 3)
            renk = [int.from_bytes(ham[i:i+3], "big") for i in range(0, len(ham), 3)]
            for bit in (0, 1, 256, 65536, 0xffffff, 1 << 24, 1 << 32, -1):
                bek = renk.copy()
                for i in range(n-1, -1, -7):
                    bek[i] ^= bit
                fark = [i for i, (a, b) in enumerate(zip(renk, bek)) if a != b]
                ilk = None
                if fark:
                    i = fark[0]
                    ilk = i % 64, i // 64, hex(renk[i]), hex(bek[i])
                self.assertEqual(karsilastir(ham, bek, 64), (len(fark), ilk))


class Sira(unittest.TestCase):
    def test_zincir(self):
        from make_tarifleri import Tarif
        from takim import hedefleri_sirala
        a, b, c, d = ("calistir_" + harf for harf in "abcd")
        tablo = {ad: Tarif((), 1, "true") for ad in (a, b, c, d)}
        tablo[b] = Tarif((a,), 1, "true")
        tablo[d] = Tarif((a, c), 0, "")
        # Seri 6+6, paralel max(6,10) ve tek 10. Eşit zincirde iş toplamı belirler.
        self.assertEqual(hedefleri_sirala(tablo, (c, d, b), {a: 6, b: 6, c: 10}), (b, d, c))
        self.assertEqual(hedefleri_sirala(tablo, (a, b), {}), (a, b))


class Acilis(unittest.TestCase):
    def test_sinir(self):
        from acilis_suresi import olcumlu_karar
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        import os

        with TemporaryDirectory(dir=KOK/"build") as td:
            def dene(*turlar):
                return olcumlu_karar(iter(turlar).__next__, 650, bekle=lambda _: True)
            with patch.dict(os.environ, KEMGU_ACILIS_RAPORU=td, SUREC_KAHIN_DERLEYICI="build/kemgu"):
                sonuc = Path(td)/"kemgu.txt"
                dene((649, 649, 0))
                self.assertEqual(sonuc.read_text(encoding="ascii"), "0")
                dene((651, 651, 3), (649, 649, 0))
                self.assertEqual(sonuc.read_text(encoding="ascii"), "1")
                with self.assertRaisesRegex(AssertionError, "eşiği"):
                    dene((650, 649, 1), (649, 650, 1))
                self.assertEqual(sonuc.read_text(encoding="ascii"), "1")
                with patch("acilis_suresi.karar", lambda olc, *_a, **_k: all(olc() for _ in range(3))):
                    with self.assertRaisesRegex(AssertionError, "İkinci"):
                        dene(*[(651, 651, 2)]*3)


class Sayfa(unittest.TestCase):
    def test_harita(self):
        import struct
        from smp_sayfa import kullanilabilir, esle
        def kayit(tur, ilk, n, bayrak=0):
            return struct.pack("<IIQQQQ8x", tur, 0, ilk*4096, 0, n, bayrak)
        ham = kayit(7, 255, 8) + kayit(4, 263, 2) + kayit(3, 265, 1, 1 << 63) + kayit(5, 261, 1)
        uygun = kullanilabilir(ham, 48, [(257*4096+1, 258*4096)])
        self.assertEqual(uygun, {256, 258, 259, 260, 262, 263, 264})
        esle(uygun, bytes([3]), {256, 258}, 5)
        esle(uygun | {266}, bytes([3]), {256, 258}, 6)
        with self.assertRaises(AssertionError):
            esle(uygun, bytes([7]), {256, 258}, 4)
        with self.assertRaises(AssertionError):
            esle(uygun, bytes([5]), {256, 258}, 5)
        with self.assertRaises(AssertionError):
            kullanilabilir(ham[:-1], 48, [])


class Rapor(unittest.TestCase):
    def test_toplam(self):
        import json
        from tempfile import TemporaryDirectory
        from contextlib import redirect_stdout
        from io import StringIO
        with TemporaryDirectory(dir=KOK/"build") as td:
            self.assertFalse(profil.birlestir(Path(td)))
            for i in range(3):
                r = dict(kapi=str(i%2), cpu={"qemu": .5}, duvar={"qemu": 2}, yazilan=4096)
                (Path(td)/f"{i}.json").write_text(json.dumps(r), encoding="utf-8")
            ozet = profil.birlestir(Path(td))
            self.assertEqual(ozet["0"]["yazilan"], 8192)
            with redirect_stdout(StringIO()) as cikti:
                profil.raporla(ozet)
            self.assertIn("duvar 6.00 sn · CPU 1.50 sn", cikti.getvalue())
            self.assertIn("En çok disk yazan 20 kapı", cikti.getvalue())
            self.assertEqual([s.split()[-1] for s in cikti.getvalue().splitlines() if "MiB" in s],
                             ["0", "1"])


class Fat(unittest.TestCase):
    def test_ayni_bayt(self):
        from hashlib import sha256
        from tempfile import TemporaryDirectory
        from fat_yazici import fat_taban, seyrek_yaz
        # Eski hazirla(p, kaydir=k) çıktısı için Python hashlib.sha256(p.read_bytes()).hexdigest()
        beklenen = ("936a732a6c615e751b2602fdf4e149769438dc6c24eb7667982252988620adee",
                    "35c5bd50988ea2e19e6d8e49ec5868ceef7a5ccc86141d3300cc28a9e5b46365")
        for kaydir in (False, True):
            self.assertEqual(sha256(fat_taban(kaydir=kaydir)).hexdigest(), beklenen[kaydir])
        with TemporaryDirectory(dir=KOK/"build") as td:
            p = Path(td)/"disk.img"
            for veri in (b"A"+bytes(2**17)+b"B"+bytes(300000), bytes(65537)):
                seyrek_yaz(p, veri)
                self.assertEqual(p.read_bytes(), veri)


class Harita(unittest.TestCase):
    def test_dalga_kapilari(self):
        from kapi_secici import TAM, kurallari_oku, sec
        from kapi_haritasi import harita_oku
        kurallar = kurallari_oku(harita_oku())
        for yol, hedef in (("tests/qemu/dalga57_korpus.py", "calistir_bm_x86_boru"),
                           ("tests/qemu/dalga56_arm.py", "calistir_kem_os_arm_ag"),
                           ("tests/drivers/uygulama/t1_baglanti_test.kem", "calistir_chatgpt_kopru")):
            self.assertIn(hedef, sec(kurallar, [yol])[0])
        self.assertEqual(sec(kurallar, ["tools/g6/gelecek.py"])[0], TAM)


if __name__ == "__main__":
    unittest.main()
