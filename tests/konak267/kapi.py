"""Konak şemsiyesinin gerçek make ağacını h0/k121 tanıklarıyla karşılaştır."""
from dataclasses import replace
from pathlib import Path
import os
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

DIZIN = Path(__file__).resolve().parent
KOK = DIZIN.parents[1]
sys.path[:0] = [str(KOK / yol) for yol in ("tests/konak267", "tools/kapi", "tests/arac222", "tests/hiz195")]
from make_tarifleri import onkosul_agaci, tarifleri_oku
import depo
import nesne267
import rapor
from ortak import bozma_parcasi

KONAK = "calistir_surucu_konak"
SURUCU = "tests/drivers/Makefile.drivers"
KOLLAR = """calistir_mmio_mock_test calistir_blk_oku_test calistir_duzenle_pano
calistir_ext2_meta calistir_ext2_buyuk calistir_dalga28_qmp_akisi calistir_dalga36_vt calistir_fsonarim330""".split()
GIRDI = re.compile(r"(?:tools|test|tests|otomasyon)/[\w./-]+\.(?:py|sh|kem)\b|\./build/_d_\w+|\$\(MAKE\)")


class Kapsam(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Platforma göre atlanan tarifleri de görebilmek için Linux ağacını oku.
        with patch.dict(os.environ, KEMGU_TARIF_EK="OS=Linux PLATFORM=linux EXE= PAKET263_ARAC=var"):
            cls.kok = tarifleri_oku(KOK)[KONAK].komut
            cls.agac = tarifleri_oku(KOK, "Makefile", SURUCU)
        satirlar = (DIZIN / "taban.tsv").read_text(encoding="utf-8").splitlines()
        cls.taban = dict(s.split("\t") for s in satirlar if not s.startswith("#"))

    def denetle(self, kok, agac):
        cagri = "$(MAKE) -f Makefile -f " + SURUCU
        self.assertEqual(kok.count(cagri), 1)
        kollar = kok.split(cagri)[1].split()
        self.assertCountEqual(kollar, KOLLAR)
        ulasilan = set().union(*(onkosul_agaci(agac, k) for k in kollar))
        self.assertEqual(len(self.taban), 76)
        self.assertFalse(self.taban.keys() - ulasilan, self.taban.keys() - ulasilan)

        def parca(ana, ad, komut):
            hedef = "konak267-" + ad
            self.assertIn(hedef, agac[ana].onkosullar)
            gercek = agac[hedef].komut.strip()
            self.assertEqual(gercek, "@python3 -B -X utf8 " + komut)
            return gercek

        # Taşınan çağrıları eski sahibine bir kez say. Bölüm numarası ve
        # tekrar sayısı ayrıca sınanır. Yalnız betik adı bunu göstermez.
        for ad, beklenen in self.taban.items():
            komut = agac[ad].komut
            if ad == "hedef131-kanit":
                komut += "\n" + agac["konak267-boz131"].komut + "\n" + agac["konak267-eslik131"].komut
                self.assertTrue({"konak267-boz131", "konak267-eslik131"} <= set(agac[ad].onkosullar))
            if ad == "calistir_kesirli132":
                for k in ("uzun", "asan"):
                    komut += "\n" + parca(ad, k+"132", "test/kesirli132/eslik.py --"+k)
            if ad == "calistir_arac222":
                parcalar = {parca(ad, f"depo-{i}", "tests/arac222/depo.py --parca $*")
                            for i in depo.PARCALAR}
                ortak, = parcalar
                komut += "\n" + ortak
            if ad == "calistir_lig215":
                komut += "\n" + agac["konak267-olcum215"].komut
                self.assertIn("konak267-olcum215", agac[ad].onkosullar)
                gruplar = komut.split("--olcum ")[-1].split()
                self.assertCountEqual(gruplar, "regex dosya json metin sayi dizi".split())
                for grup in gruplar:
                    parca(ad, "215-"+grup, "tests/lig215/esle.py --adet 2048 --boz $*")
            if ad in ("calistir_lig198", "calistir_lig202"):
                self.assertTrue(komut.endswith(" --temel"))
                for i in (0, 1):
                    parca(ad, f"boz{ad[-3:]}-{i}", f"tests/lig{ad[-3:]}/denetle.py --bozma $*")
            self.assertCountEqual(GIRDI.findall(komut), beklenen.split(), ad)

    def test_taban(self):
        self.denetle(self.kok, self.agac)

    def test_kayip(self):
        with self.assertRaises(AssertionError):
            self.denetle(self.kok.rstrip().removesuffix(KOLLAR[-1]), self.agac)
        for ana, hedef in (("calistir_mmio_mock_test", "calistir_kapi178"),
                           ("calistir_arac222", "konak267-depo-2"),
                           ("calistir_lig198", "konak267-boz198-1"),
                           ("calistir_lig215", "konak267-215-json")):
            t = self.agac[ana]
            self.assertIn(hedef, t.onkosullar)
            bozuk = replace(t, onkosullar=tuple(x for x in t.onkosullar if x != hedef))
            with self.subTest(hedef=hedef), self.assertRaises(AssertionError):
                self.denetle(self.kok, self.agac | {ana: bozuk})

    def test_komut(self):
        for ad, eski, yeni in (("konak267-asan132", "--asan", "--uzun"),
                               ("konak267-215-dizi", "2048", "2047"),
                               ("calistir_kapi178", "tests/kapi178/boz.py", "eksik.py")):
            t = self.agac[ad]
            self.assertEqual(t.komut.count(eski), 1)
            bozuk = replace(t, komut=t.komut.replace(eski, yeni))
            with self.subTest(ad=ad), self.assertRaises(AssertionError):
                self.denetle(self.kok, self.agac | {ad: bozuk})

    def test_olcum(self):
        with tempfile.TemporaryDirectory(dir="build") as td:
            p = Path(td) / "deneme.tsv"
            veri = "".join(f"1 {ad} 2 1 0 0\n" for ad in self.taban)
            p.write_text(veri, encoding="utf-8", newline="")
            self.assertEqual({s[-1] for s in rapor.oku(p)}, {"50.0"})
            for bozuk in (veri.split("\n", 1)[1], veri[:-2] + "1\n",
                          veri + "1 konak267-depo-0 1 0 1 0\n"):
                p.write_text(bozuk, encoding="utf-8", newline="")
                with self.assertRaises(ValueError):
                    list(rapor.oku(p))

    def test_bolumler(self):
        self.assertEqual(list(depo.PARCALAR), [0, 1, 2, 3])
        for n in (1, 4, 5, 5790, 5791):
            yollar = list(range(n))
            self.assertEqual(depo.bol(yollar, None), yollar)
            self.assertCountEqual((x for i in depo.PARCALAR for x in depo.bol(yollar, i)), yollar)
        for n in (19, 20):
            isler = dict(enumerate(range(n)))
            kayit = []
            for i in ("0", "1"):
                bozma_parcasi(lambda d, s: kayit.extend(s), isler, ["--bozma", i])
            self.assertCountEqual(kayit, isler.items())


class Nesne(unittest.TestCase):
    def test_anahtar(self):
        girdi = ["clang", ["-O1"], "a.ll", b"define"]
        kod = nesne267.anahtar(*girdi)
        for i, veri in enumerate(("clang2", ["-O2"], "b.ll", b"define ")):
            fark = girdi.copy()
            fark[i] = veri
            self.assertNotEqual(kod, nesne267.anahtar(*fark))

    def test_bilinmeyen_bayrak(self):
        komut = ["-O3", "-march=native", Path("a.ll")]
        with patch.dict(os.environ, KEMGU_KONAK_NESNE="1"), \
                patch.object(nesne267.subprocess, "run") as kos:
            nesne267.bagla(komut, "a", 1)
            self.assertEqual(kos.call_count, 1)
            self.assertEqual(kos.call_args.args[0], ["clang", *komut, "-o", "a"])

    def test_urun(self):
        # Gerçek clang yerine çağrı sayan üretici. Bozma damgayı da sınar.
        with tempfile.TemporaryDirectory(dir="build") as td:
            d = Path(td)
            ll = d / "deney.ll"
            ll.write_bytes(b"IR1")
            kayit = d / "depo"
            kayit.mkdir()
            cagrilar = []

            def uret(cmd, **ayar):
                cagrilar.append(cmd)
                Path(cmd[-1]).write_bytes(ll.read_bytes() + b" nesne")
                return nesne267.subprocess.CompletedProcess(cmd, 0, b"", b"")

            def al():
                return nesne267.nesne(kayit, ll, ["-O2"], float("inf"))

            with patch.object(nesne267, "arac", return_value=["clang"]), \
                    patch.object(nesne267.subprocess, "run", uret):
                al().write_bytes(b"yerel")
                self.assertEqual(al().read_bytes(), b"IR1 nesne")
                self.assertEqual(len(cagrilar), 1)
                ilk, = kayit.iterdir()
                ll.write_bytes(b"IR2")
                self.assertEqual(al().read_bytes(), b"IR2 nesne")
                self.assertEqual(len(cagrilar), 2)
                ikinci, = set(kayit.iterdir()) - {ilk}
                ikinci.write_bytes(ilk.read_bytes())
                with self.assertRaisesRegex(ValueError, "Bozuk konak"):
                    al()
                ilk.write_bytes(ilk.read_bytes()[:-1])
                ll.write_bytes(b"IR1")
                with self.assertRaisesRegex(ValueError, "Bozuk konak"):
                    al()
                for kaynak in (b".incbin", b".INCLUDE", b"!DIFile"):
                    ll.write_bytes(kaynak)
                    self.assertEqual(al(), ll)


if __name__ == "__main__":
    unittest.main(verbosity=2)
