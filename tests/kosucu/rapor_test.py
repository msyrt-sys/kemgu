"""Sınıf toplamını ve saat farkına dayanıklı bölünmüş raporu sınar."""
from contextlib import redirect_stdout
from io import StringIO
import os
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tools/kosucu"))
from olcum import cpu_ozeti
from rapor import bagimlilik_zinciri, bolum_butceleri, en_uzun_kapilar, gerilemeler, kosum_olaylari
from make_tarifleri import Tarif
from zaman_raporu import Olcum


class RaporTest(unittest.TestCase):
    def test_cpu_bos_suresi(self):
        with TemporaryDirectory() as td:
            yol = Path(td) / "cpu.procstat"
            yol.write_text(
                "10\ncpu  10 0 0 3 2 0 0 0 8 0\n"
                "15\ncpu  20 0 0 8 7 0 0 0 17 0\n"
                "17\ncpu  24 0 0 10 9 0 0 0 20 0\n",
                encoding="ascii")
            self.assertEqual(cpu_ozeti(yol), (50.0, 3.5, 7.0))

    def test_onkosullar_kritik_yolu_degistirir(self):
        tarifler = {
            "test_tumu": Tarif(("calistir_a", "calistir_b"), 0, ""),
            "calistir_a": Tarif(("build/x",), 1, "a"),
            "calistir_b": Tarif((), 2, "b"),
            "build/x": Tarif((), 3, "derle"),
        }
        sureler = {"calistir_a": 25, "calistir_b": 40, "build/x": 20}
        self.assertEqual(bagimlilik_zinciri(tarifler, sureler), (45, ("build/x", "calistir_a")))

    def test_bolumler_semsiye_butcesini_korur(self):
        tarifler = {"calistir_a": Tarif(("calistir_a_bolum_1", "calistir_a_bolum_2"), 0, "")}
        kayit = Olcum()
        kayit.kaydet("calistir_a_bolum_1", 10, 50, 0)
        kayit.kaydet("calistir_a_bolum_2", 15, 60, 0)
        self.assertFalse(bolum_butceleri(kayit, {"calistir_a": 50}, tarifler))
        stdout = StringIO()
        with redirect_stdout(stdout):
            self.assertTrue(bolum_butceleri(kayit, {"calistir_a": 49}, tarifler))
        self.assertIn("calistir_a (50.000 sn > 49 sn)", stdout.getvalue())

    def test_sinif_kritik_yol_ve_verim(self):
        with TemporaryDirectory() as td:
            yol = Path(td) / "zaman.tsv"
            yol.write_text("calistir_x86\t1000\t1006\t0\tx86-qemu\n"
                           "calistir_arm\t6000\t6004\t0\tarm-qemu\n")
            r = subprocess.run([sys.executable, str(KOK / "tools/kosucu/rapor.py"),
                                str(yol), td, "--kip", "bölünmüş", "--duvar", "8", "--is", "2"],
                               env={**os.environ, "ZAMAN_BUTCE_SIKI": "0"},
                               capture_output=True, encoding="utf-8", check=True)
            for ifade in ("Takım kipi: bölünmüş", "duvar saati 00 dk 08 sn",
                          "x86-qemu 00 dk 06 sn", "arm-qemu 00 dk 04 sn",
                          "Kritik yol (en uzun kapı): calistir_x86", "Paralellik verimi: %62.5"):
                self.assertIn(ifade, r.stdout)

    def test_en_uzun_on_kapi_konaklarin_kendi_saatini_kullanir(self):
        yerel = Olcum()
        uzak = Olcum()
        for no in range(1, 12):
            yerel.kaydet(f"calistir_{no}", 100 + no, 100 + 2 * no, 0)
        uzak.kaydet("calistir_uzak", 9_000, 9_020, 0)
        sonuc = en_uzun_kapilar([("yerel", yerel), ("kosucu", uzak)])
        self.assertEqual(len(sonuc), 10)
        self.assertEqual(sonuc[0], (20, "kosucu", "calistir_uzak", 0, 20))
        self.assertEqual(sonuc[-1][2], "calistir_3")

    def test_farkli_makinelerin_bitis_beklemesi_ve_yerel_yedek(self):
        with TemporaryDirectory() as td:
            dizin = Path(td)
            (dizin / "evreler.json").write_text(json.dumps({
                "yerel": [1, 20], "kosucu": [2, 50], "kosucu-2": [2, 25],
                "yerel-yedek-kosucu-2": [50, 65],
            }))
            (dizin / "yedekler.json").write_text('{"kosucu-2":"SSH çevrimdışı"}')
            stdout = StringIO()
            with redirect_stdout(stdout):
                kosum_olaylari(dizin)
            sonuc = stdout.getvalue()
            self.assertIn("kosucu: koordinasyon başlangıcından bitiş 00 dk 50 sn · diğer tarafı bekleme 00 dk 15 sn", sonuc)
            self.assertIn("yerel: koordinasyon başlangıcından bitiş 01 dk 05 sn · diğer tarafı bekleme 00 dk 00 sn", sonuc)
            self.assertIn("SSH çevrimdışı. Doğrulanamayan kapılar Spark", sonuc)

    def test_gerileme_esigi_ve_kirmizi_ornekler(self):
        kayit = Olcum()
        kayit.kaydet("calistir_asim", 0, 16, 0)
        kayit.kaydet("calistir_esik", 0, 15, 0)
        kayit.kaydet("calistir_kirmizi", 0, 17, 1)
        kayit.kaydet("calistir_yeni", 0, 20, 0)
        taban = {"calistir_asim": 10, "calistir_esik": 10, "calistir_kirmizi": 10}
        self.assertEqual(gerilemeler(kayit, taban), [(1.6, "calistir_asim", 16, 10)])


if __name__ == "__main__":
    unittest.main()
