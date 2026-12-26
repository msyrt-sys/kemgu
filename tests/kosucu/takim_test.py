"""Takım kapsamını, gerçekten örtüşen iki süreci ve kırmızı birleştirmeyi sınar."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import os
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/kosucu"))
from takim import (
    KOK, WSL_YEREL_KAPILAR, Parca, birlestir, dogrula, hedefleri_sirala, koordinasyon,
    lpt_yerlesim, planla, tarifleri_oku,
)
from make_tarifleri import Tarif
from sureler import gecmisi_oku, kaydet, medyanlar
from tasima import BaglantiKoptu

YEREL = {"is": 10}
KOSUCU = {"is": 12, "konuk_havuzu_mib": 8701}


class TakimTest(unittest.TestCase):
    def test_lpt_bellek_ve_paylasilan_onkosul(self):
        hedefler = ("calistir_buyuk", "calistir_a", "calistir_b", "calistir_c", "calistir_arm")
        ortak = "calistir_ortak"
        tarifler = {ad: Tarif((), 1, "komut") for ad in (*hedefler, ortak)}
        for ad in ("calistir_buyuk", "calistir_a"):
            tarifler[ad].onkosullar = (ortak,)
        siniflar = dict.fromkeys(tarifler, "x86-qemu")
        siniflar["calistir_arm"] = "arm-qemu"
        kaynaklar = [YEREL, KOSUCU]
        bellek = {"calistir_buyuk": 12288}
        sureler = {"calistir_a": 60, "calistir_b": 200, "calistir_c": 60, "calistir_arm": 100,
                   "calistir_buyuk": 300, ortak: 20}
        yerel, uzak = lpt_yerlesim(tarifler, siniflar, hedefler, kaynaklar, bellek, [sureler, {}], False)
        self.assertIn("calistir_buyuk", yerel)
        self.assertIn("calistir_a", yerel)
        self.assertIn("calistir_arm", yerel)
        self.assertEqual(uzak, ("calistir_b", "calistir_c"))

    def test_gercek_kapi_kumesi_lpt_ile_korunur(self):
        tarifler = tarifleri_oku(KOK)
        siniflar = dogrula(tarifler)
        yerel, uzak = planla(tarifler, siniflar, [YEREL, KOSUCU])
        self.assertEqual(yerel.kapsam | uzak.kapsam, siniflar.keys())
        self.assertFalse(yerel.kapsam & uzak.kapsam)
        self.assertIn("calistir_x86_pc_genis", yerel.kapsam)
        self.assertIn("calistir_bm_x86_ag_iki", yerel.kapsam)
        self.assertTrue(uzak.kapsam)

    def test_wsl_tabaninda_kirmizi_gruplar_sparkta_kalir(self):
        tarifler = tarifleri_oku(KOK)
        siniflar = dogrula(tarifler)
        yerel_kapilar = {"calistir_bm_x86_http", "calistir_bm_x86_ag_arac", "calistir_bm_x86_ag_udp",
                         "calistir_bm_x86_uefi_kabuk", "calistir_bm_x86_ekran_fare",
                         "calistir_bm_x86_paket", "calistir_x86_usb_matris"}
        olculen = yerel_kapilar | {"calistir_bm_x86_ekran_fare_bolum_self_usb"}
        yerel, uzak = planla(tarifler, siniflar, [YEREL, {**KOSUCU, "wsl": True}],
                             sureler=[dict.fromkeys(olculen, 1000), dict.fromkeys(olculen, 20)])
        self.assertEqual(yerel.kapsam | uzak.kapsam, siniflar.keys())
        self.assertFalse(yerel.kapsam & uzak.kapsam)
        self.assertTrue(WSL_YEREL_KAPILAR <= yerel.kapsam)
        self.assertTrue(yerel_kapilar <= yerel.kapsam)
        self.assertTrue(uzak.kapsam)

    def test_gercek_kapi_agaci(self):
        tarifler = tarifleri_oku(KOK)
        siniflar = dogrula(tarifler)
        tek, = planla(tarifler, siniflar)
        yerel, uzak = planla(tarifler, siniflar, [YEREL, KOSUCU])
        self.assertFalse(any(k.startswith("calistir_surucu84_") for k in tek.kapsam))
        self.assertEqual(tek.kapsam, yerel.kapsam | uzak.kapsam)
        self.assertFalse(yerel.kapsam & uzak.kapsam)
        self.assertEqual({siniflar[k] for k in uzak.kapsam}, {"x86-qemu"})
        self.assertIn("calistir_bm_x86_ag_iki", yerel.kapsam)
        self.assertEqual(siniflar["calistir_codegen_bootstrap"], "derleyici")
        self.assertEqual(siniflar["calistir_parser_diff"], "derleyici")
        self.assertEqual(siniflar["calistir_lean_tam"], "diger")
        self.assertIn("calistir_uart_merhaba_bare_metal", yerel.onbellekli)
        self.assertNotIn("calistir_uart_merhaba_bare_metal", yerel.tarifli)

    def test_arm_tcg_istege_bagli(self):
        tarifler = tarifleri_oku(KOK)
        siniflar = dogrula(tarifler)
        _, eski = planla(tarifler, siniflar, [YEREL, KOSUCU])
        yerel, uzak = planla(tarifler, siniflar, [YEREL, KOSUCU], arm_tcg=True)
        tasinan = {"calistir_spark_imaj_denetimi", "calistir_smp_queue_test_arm",
                   "calistir_arm_uart_mmio32"}
        self.assertEqual(uzak.kapsam - eski.kapsam - {k for k in uzak.kapsam if siniflar[k] == "x86-qemu"},
                         tasinan)
        self.assertFalse(tasinan & yerel.kapsam)
        self.assertIn("calistir_arm_mcs_ilerleme", yerel.kapsam)
        self.assertIn("calistir_arm_smp", yerel.kapsam)

    def test_arm_tcg_yavas_kosucuda_yerel_kalir(self):
        tarifler = tarifleri_oku(KOK)
        siniflar = dogrula(tarifler)
        arm = "calistir_smp_queue_test_arm"
        yerel, uzak = planla(tarifler, siniflar, [YEREL, KOSUCU], arm_tcg=True,
                             sureler=[{arm: 1}, {arm: 1000}])
        self.assertIn(arm, yerel.kapsam)
        self.assertNotIn(arm, uzak.kapsam)

    def test_gecmis_sirasi(self):
        tarifler = tarifleri_oku(KOK)
        with TemporaryDirectory() as td:
            yol = Path(td) / "kapilar.tsv"
            gecmis = Path(td) / "sureler.json"
            baslik = "kapi\tkonum\tsure_sn\tkod\n"
            for kvm in (800, 900, 1000):
                yol.write_text(baslik + "calistir_bm_x86_nvme\tyerel\t300\t0\n"
                               f"calistir_bm_x86_nvme\tkosucu\t{kvm}\t0\n"
                               "calistir_x86_usb_cikar_tak\tkosucu\t600\t0\n"
                               "calistir_bm_x86_ahci\tkosucu\t5000\t1\n")
                kaydet(gecmis, yol, {"yerel": "yerel", "kosucu": "x86"})
            sureler = medyanlar(gecmisi_oku(gecmis), ["yerel", "x86"], tohum=False)
            self.assertEqual(sureler[0]["calistir_bm_x86_nvme"], 300)
            self.assertEqual(sureler[1]["calistir_bm_x86_nvme"], 900)
            self.assertNotIn("calistir_bm_x86_ahci", sureler[1])
            hedefler = ("calistir_bm_x86_ahci", "calistir_x86_usb_cikar_tak", "calistir_bm_x86_nvme")
            self.assertEqual(hedefleri_sirala(tarifler, hedefler, sureler[1]), hedefler[::-1])

    def test_konak_olcumu_yerlesimi_degistirir(self):
        hedefler = ("calistir_a", "calistir_b")
        tarifler = {ad: Tarif((), 1, "komut") for ad in hedefler}
        siniflar = dict.fromkeys(hedefler, "x86-qemu")
        yerel = dict.fromkeys(hedefler, 100)
        kapsam = [YEREL, KOSUCU]
        for hizli, yavas in (hedefler, hedefler[::-1]):
            uzak = {hizli: 40, yavas: 270}
            self.assertEqual(lpt_yerlesim(tarifler, siniflar, hedefler, kapsam, {}, [yerel, uzak], False),
                             [(yavas,), (hizli,)])

    def test_havuzu_dolduran_iki_kapi_ayri_konaga_gider(self):
        hedefler = ("calistir_a", "calistir_b")
        tarifler = {ad: Tarif((), 1, "komut") for ad in hedefler}
        siniflar = dict.fromkeys(hedefler, "x86-qemu")
        bellek = dict.fromkeys(hedefler, 8192)
        sure = dict.fromkeys(hedefler, 120)
        sonuc = lpt_yerlesim(tarifler, siniflar, hedefler, [YEREL, KOSUCU], bellek, [sure, sure], False)
        self.assertEqual(sonuc, [("calistir_b",), ("calistir_a",)])

    def test_pvh_ust_make_ortak_urunleri_bilir(self):
        tarifler = tarifleri_oku(KOK)
        self.assertEqual(tarifler["calistir_kem_os_x86"].onkosullar,
                         tarifler["_kem_os_x86_derle"].onkosullar)
        self.assertEqual(tarifler["_kem_os_x86_kos"].onkosullar, ("_kem_os_x86_derle",))
        self.assertIn("build/kemgu", tarifler["calistir_kem_os_x86"].onkosullar)

    def test_wsl_tcg_yalniz_secilen_tarifte(self):
        with TemporaryDirectory() as td:
            yol = Path(td) / "zaman.tsv"
            env = {**os.environ, "KEMGU_WSL_TCG_KAPILARI": "calistir_secilen",
                   "KEMGU_HIZLANDIRICI": "auto", "KEMGU_ZAMAN_DOSYASI": str(yol)}
            for ad, kip in (("calistir_secilen", "tcg"), ("calistir_diger", "auto")):
                r = subprocess.run(["bash", str(KOK / "test/zaman_kabuk.sh"), ad, "-c",
                                    'printf "%s" "$KEMGU_HIZLANDIRICI"'],
                                   env=env, capture_output=True, text=True, check=True)
                self.assertEqual(r.stdout, kip)

    def test_iki_kosucu_kapilari_bolmeden_dagitir(self):
        tarifler = tarifleri_oku(KOK)
        siniflar = dogrula(tarifler)
        yerel, a, b = planla(tarifler, siniflar, [YEREL, KOSUCU, KOSUCU])
        self.assertEqual(siniflar.keys(), yerel.kapsam | a.kapsam | b.kapsam)
        self.assertFalse(a.kapsam & b.kapsam or yerel.kapsam & (a.kapsam | b.kapsam))
        self.assertTrue(a.kapsam and b.kapsam)
        disk = next(p for p in (yerel, a, b) if "calistir_bm_x86_disk" in p.kapsam)
        self.assertIn("calistir_bm_x86_ramdisk", disk.kapsam)

    def test_es_zamanli_ve_kirmizi(self):
        def parca(ad, kapi):
            return Parca(ad, (kapi,), {kapi}, {kapi})

        parcalar = [parca("yerel", "calistir_arm"), parca("kosucu", "calistir_x86")]
        siniflar = {"calistir_arm": "arm-qemu", "calistir_x86": "x86-qemu"}
        program = """
from pathlib import Path
from time import sleep, monotonic
import json, sys
yol, digeri = Path(sys.argv[1]), Path(sys.argv[2])
yol.mkdir()
(yol / 'hazir').touch()
sinir = monotonic() + 3
while not (digeri / 'hazir').exists():
    if monotonic() > sinir:
        raise SystemExit('öbür süreç eşzamanlı başlamadı')
    sleep(.02)
ad, kod, satir = sys.argv[3:]
(yol / 'make.log').write_text(satir, encoding='utf-8')
(yol / 'sonuc.json').write_text(json.dumps({'kod': int(kod), 'sure': .1}), encoding='utf-8')
(yol / 'zaman.ham.tsv').write_text(f'{ad}\\t100\\t100.1\\t{kod}\\n', encoding='utf-8')
"""
        for kod, atlama, beklenen in ((0, "", 0), (2, "", 1), (0, "QEMU yok: kapı atlandı", 1)):
            with self.subTest(kod=kod, atlama=atlama), TemporaryDirectory() as td:
                kok = Path(td)

                def isci(dizin, hedefler):
                    digeri = kok / ("kosucu" if dizin.name == "yerel" else "yerel")
                    yerel = dizin.name == "yerel"
                    subprocess.run([sys.executable, "-c", program, str(dizin), str(digeri),
                                    hedefler[0], str(0 if yerel else kod), "" if yerel else atlama],
                                   check=True, timeout=5)

                # Çıktı yutulur: takım günlüğüne düşen sahte "QEMU yok: atlandı" satırı gerçek atlama sayılıyordu.
                with redirect_stdout(StringIO()) as cikti:
                    self.assertEqual(koordinasyon(kok, parcalar, siniflar, isci, (isci,)), beklenen)
                self.assertEqual("önkoşul yüzünden atlama" in cikti.getvalue(), bool(atlama))
                rapor = (kok / "kapilar.tsv").read_text(encoding="utf-8")
                self.assertIn("calistir_arm\tarm-qemu\tyerel", rapor)
                self.assertIn("calistir_x86\tx86-qemu\tkosucu", rapor)


    def test_ic_hedef_ve_yanlis_parca(self):
        # Şemsiye kapının alt make ile çağırdığı iç hedef kabul; kök takımın BAŞKA parçadaki kapısı red.
        parcalar = [Parca("yerel", ("calistir_a",), {"calistir_a"}, {"calistir_a"})]
        siniflar = {"calistir_a": "diger", "calistir_b": "x86-qemu"}
        for ek, beklenen in (("calistir_ic_hedef", 0), ("calistir_b", None)):
            with self.subTest(ek=ek), TemporaryDirectory() as td, redirect_stdout(StringIO()):
                dizin = Path(td) / "yerel"
                dizin.mkdir()
                (dizin / "sonuc.json").write_text('{"kod":0,"sure":1}')
                (dizin / "zaman.ham.tsv").write_text(f"calistir_a\t100\t101\t0\n{ek}\t100\t101\t0\n")
                (dizin / "make.log").write_text("geçti", encoding="utf-8")
                if beklenen is None:
                    with self.assertRaisesRegex(ValueError, "beklenmeyen kapı calistir_b"):
                        birlestir(Path(td), parcalar, siniflar, {}, {})
                else:
                    self.assertEqual(birlestir(Path(td), parcalar, siniflar, {}, {}), beklenen)

    def test_kopma_yerel_delili_saklar(self):
        parcalar = [Parca("yerel", ("calistir_a",), {"calistir_a"}, {"calistir_a"}),
                    Parca("kosucu", ("calistir_b",), {"calistir_b"}, {"calistir_b"})]
        siniflar = {"calistir_a": "diger", "calistir_b": "x86-qemu"}

        def yerel(dizin, hedefler):
            dizin.mkdir()
            (dizin / "sonuc.json").write_text('{"kod":0,"sure":1}')
            (dizin / "zaman.ham.tsv").write_text(f"{hedefler[0]}\t100\t101\t0\n")
            (dizin / "make.log").write_text("geçti", encoding="utf-8")

        def uzak(_dizin, _hedefler):
            raise BaglantiKoptu("koşucu bağlantısı koptu")

        with TemporaryDirectory() as td:
            kok = Path(td)
            self.assertEqual(koordinasyon(kok, parcalar, siniflar, yerel, (uzak,)), 0)
            rapor = (kok / "kapilar.tsv").read_text(encoding="utf-8")
            self.assertIn("calistir_a\tdiger\tyerel\t-\t1.000000\t0", rapor)
            self.assertIn("calistir_b\tx86-qemu\tyerel-yedek\t-\t1.000000\t0", rapor)
            self.assertIn("bağlantısı koptu", (kok / "yedekler.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
