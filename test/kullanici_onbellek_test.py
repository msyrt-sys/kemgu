"""Gerçek derleyiciyle kullanıcı ELF önbelleğinin olumlu ve olumsuz örnekleri."""
from contextlib import redirect_stdout
from io import StringIO
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path("tests/qemu").resolve()))
import surec_elf as elf


class KullaniciOnbellek(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory(dir="build", prefix="elf147_")
        self.addCleanup(tmp.cleanup)
        self.w = Path(tmp.name)
        self.depo = self.w / "depo"
        self.kod = self.w / "merhaba.kem"
        self.kod.write_bytes(Path("test/kullanici/merhaba.kem").read_bytes())
        self.hedef = self.w / "merhaba.elf"
        self.derleyici = self.w / Path(elf.CODEGEN).name
        shutil.copy2(elf.CODEGEN, self.derleyici)
        ortam = patch.dict(os.environ, KEMGU_ELF_ONBELLEK="1", KEMGU_ELF_ONBELLEK_KOK=str(self.depo))
        ortam.start()
        self.addCleanup(ortam.stop)

    def uret(self, beklenen):
        with redirect_stdout(StringIO()) as iz:
            elf.derle(self.derleyici, self.kod, self.hedef)
        satirlar = [s.split()[1] for s in iz.getvalue().splitlines()
                    if s.startswith("KULLANICI_ELF_ONBELLEK ")]
        self.assertEqual(satirlar, [beklenen] if beklenen else [])
        self.assertIn("ET_EXEC", iz.getvalue())
        return self.hedef.read_bytes()

    def test_bayt_ve_kapali(self):
        with patch.dict(os.environ, KEMGU_ELF_ONBELLEK="0", KEMGU_TAM_TAKIM="1"):
            referans = self.uret(None)
        self.assertFalse(self.depo.exists())
        self.assertEqual(referans, self.uret("derlendi"))
        self.assertEqual(referans, self.uret("isabet"))
        with patch.dict(os.environ, KEMGU_ELF_ONBELLEK="0"):
            with patch.object(elf, "derlemeyi_yurut", wraps=elf.derlemeyi_yurut) as derle:
                self.assertEqual(referans, self.uret(None))
                derle.assert_called_once()

    def test_kaynak_ve_gecisli_modul(self):
        # Kaynak sabit kalırken yalnız ikinci düzey modülün sonucunu değiştir.
        yol = f"build::{self.w.name}"
        alt = self.w / "alt.kem"
        alt.write_text("genel işlev alt_deger() -> tam64 { ver 124; }", encoding="utf-8")
        (self.w / "ara.kem").write_text(
            f"kullan {yol}::alt::{{alt_deger}};\n"
            "genel işlev ara_deger() -> tam64 { ver alt_deger(); }", encoding="utf-8")
        kod = self.kod.read_text(encoding="utf-8")
        self.assertEqual(kod.count("ver 124;"), 1)
        self.kod.write_text(f"kullan {yol}::ara::{{ara_deger}};\n" +
                            kod.replace("ver 124;", "ver ara_deger();"), encoding="utf-8")
        asil = self.uret("derlendi")
        self.assertEqual(asil, self.uret("isabet"))
        alt.write_text("genel işlev alt_deger() -> tam64 { ver 123; }", encoding="utf-8")
        farkli = self.uret("derlendi")
        self.assertNotEqual(asil, farkli)
    def test_yalniz_kaynak(self):
        asil = self.uret("derlendi")
        kod = self.kod.read_text(encoding="utf-8")
        self.kod.write_text(kod.replace("ver 124;", "ver 122;"), encoding="utf-8")
        self.assertNotEqual(asil, self.uret("derlendi"))

    def test_arac_bayrak_ve_baglayici(self):
        asil = self.uret("derlendi")
        with patch.object(elf, "IR_BAYRAKLARI", (*elf.IR_BAYRAKLARI, "-O1")):
            self.assertNotEqual(asil, self.uret("derlendi"))
        ld = self.w / "yeni.ld"
        ld.write_bytes(elf.BAGLAYICI.read_bytes() + b"\n/* 147 */\n")
        with patch.object(elf, "BAGLAYICI", ld):
            self.uret("derlendi")
        self.assertEqual(asil, self.uret("isabet"))
        with self.derleyici.open("ab") as f:
            f.write(b"147")
        self.uret("derlendi")

    def test_bozuk_ve_yarim(self):
        asil = self.uret("derlendi")
        kayit, = self.depo.glob("*.elf")
        # Başlık ve sembol tablosunu koruyup yalnız kod baytını değiştir.
        veri = bytearray(asil)
        veri[elf.SAYFA] ^= 1
        for bozuk in (veri, asil[:32], b""):
            kayit.write_bytes(bozuk)
            self.assertEqual(asil, self.uret("derlendi"))
        kayit.with_suffix(".sha256").unlink()
        self.assertEqual(asil, self.uret("derlendi"))
        self.assertEqual(asil, self.uret("isabet"))

    def test_yaris(self):
        def baslat(ad):
            return subprocess.Popen([sys.executable, "-B", elf.__file__, self.w / ad,
                                     "--kaynak", self.kod], stdout=subprocess.PIPE, text=True)
        isler = [baslat(ad) for ad in ("a.elf", "b.elf")]
        iz = "".join(p.communicate()[0] for p in isler)
        self.assertEqual([p.returncode for p in isler], [0, 0])
        for tur in ("isabet", "derlendi"):
            self.assertEqual(iz.count("KULLANICI_ELF_ONBELLEK " + tur), 1, iz)
        self.assertEqual((self.w / "a.elf").read_bytes(), (self.w / "b.elf").read_bytes())
        self.assertFalse(list(self.depo.glob(".yaz-*")))

    def test_budama(self):
        self.depo.mkdir()
        yabanci = self.depo / "ornek.elf"
        yabanci.write_bytes(b"kal")
        yollar = [self.depo / f"{i:064x}.elf" for i in range(elf.KAYIT_SINIRI + 1)]
        for i, yol in enumerate(yollar):
            yol.write_bytes(b"x")
            os.utime(yol, (i + 1, i + 1))
        elf.buda(self.depo)
        self.assertFalse(yollar[0].exists())
        self.assertTrue(yollar[1].exists())
        with patch.object(elf, "BAYT_SINIRI", 2):
            elf.buda(self.depo)
        self.assertEqual(set(self.depo.iterdir()), {yabanci, *yollar[-2:]})


    def test_arac_surumu(self):
        asil = elf.ortak_ozet(self.derleyici).digest()
        oku = subprocess.check_output
        for ad in ("clang", "ld.lld"):
            def surum(komut):
                return oku(komut) + (b"147" if komut == [elf.arac(ad), "--version"] else b"")
            with patch.object(subprocess, "check_output", surum):
                self.assertNotEqual(asil, elf.ortak_ozet(self.derleyici).digest(), ad)


class Secim(unittest.TestCase):
    def sec(self, senaryo="", kahin="", acik="1", **ek):
        ortam = dict(os.environ, SUREC_SENARYO=senaryo, SUREC_KAHIN=kahin,
                     SUREC_USB_CIKTI="", PROGRAM15_TEK="", KEMGU_ELF_ONBELLEK=acik)
        ortam.update(ek)
        komut = ('source test/kullanici_onbellek.sh; surec_kaynaklari; '
                 'printf "%s\\n" "${kaynaklar[@]}"')
        yollar = subprocess.check_output([shutil.which("bash") or "bash", "-eu", "-c", komut], env=ortam, text=True)
        return [Path(s).stem for s in yollar.splitlines() if s]

    def test_senaryolar(self):
        self.assertEqual(self.sec("hesap arka cocuk"),
                         ["merhaba", "hesap", "isden", "sinyal", "surecden"])
        self.assertEqual(self.sec("kaynak-editor"), ["merhaba", "duzenle"])
        self.assertEqual(self.sec("v1-kesinti"), ["merhaba", "dosyalar", "duzenle"])
        self.assertEqual(self.sec(kahin="log_kahin"), [])
        self.assertEqual(self.sec(kahin="program15_kahin", PROGRAM15_TEK="saat"), ["saat"])
        self.assertCountEqual(self.sec(kahin="boru_kahin"),
                              "kedi say bul boruden echo wc head tail sort uniq grep diff".split())

    def test_kabuk_yardimi(self):
        from yardim_kayit import imaj_konulari, yardim_satirlari

        secilen = self.sec("kabuk14")
        konular = [ad for ad, _ in yardim_satirlari()]
        self.assertEqual(imaj_konulari(ad + ".elf" for ad in secilen), konular)
        self.assertNotEqual(imaj_konulari(["merhaba.elf", "kedi.elf"]), konular)
        self.assertNotIn("boruden", secilen)
        self.assertEqual(len(secilen), len(set(secilen)))

    def test_tam_liste(self):
        tumu = [p.stem for p in Path("test/kullanici").glob("*.kem")]
        self.assertCountEqual(self.sec("hesap", acik="0"), tumu)
        self.assertCountEqual(self.sec("yeni"), tumu)
        self.assertCountEqual(self.sec(kahin="yeni_kahin"), tumu)
        self.assertCountEqual(self.sec(SUREC_USB_CIKTI="build/usb.img"), tumu)


if __name__ == "__main__":
    unittest.main(verbosity=2)
