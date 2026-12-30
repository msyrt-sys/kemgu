"""İzlenen dosyalara yazmadan gerçek kapının bozuk girdileri reddettiğini göster."""
from dataclasses import replace
from subprocess import CompletedProcess
from rapor import satirlar
from ayrisma import ayir
import unittest

from kahin import beklenti, karsilastir
from sina import llvm_ret, TABLO, TANIM, baglar, dogrula, katalog


class Bozma(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.metin = TANIM.read_text(encoding="utf-8")
        cls.veri = dogrula(cls.metin)
        cls.kat = katalog()
        cls.tablo = TABLO.read_text(encoding="utf-8")
        cls.bag = baglar(cls.veri, cls.tablo, cls.kat)

    def test_numara(self):
        for eski, yeni in ((".01 .02", ".01 .01"), (".01 .02", ".02 .01"),
                           ("#### Ayrılmış adlar", "#### Ayrılmış adlar\nEk kural.")):
            with self.subTest(yeni=yeni):
                self.assertIn(eski, self.metin)
                with self.assertRaises(ValueError):
                    dogrula(self.metin.replace(eski, yeni, 1))

    def test_eksik(self):
        for i in (1, 2):
            bas, ilk, kalan = self.tablo.split("\n", 2)
            alan = ilk.split("\t")
            alan[i] = ""
            with self.assertRaisesRegex(ValueError, "örneksiz"):
                baglar(self.veri, "\n".join([bas, "\t".join(alan), kalan]), self.kat)
        with self.assertRaisesRegex(ValueError, "Madde ile örnek"):
            baglar(self.veri, bas + "\n" + kalan, self.kat)

    def test_yanlis(self):
        for eski, yeni in (("nul-ret:L013", "nul-ret:L012"), ("ad,DT-SOZ-001#1", "yorum-ret")):
            self.assertIn(eski, self.tablo)
            with self.assertRaisesRegex(ValueError, "örneği"):
                baglar(self.veri, self.tablo.replace(eski, yeni, 1), self.kat)

    def test_yurutme(self):
        eski = "k338552682,görünürlük"
        self.assertIn(eski, self.tablo)
        with self.assertRaisesRegex(ValueError, "çalıştırılabilir"):
            baglar(self.veri, self.tablo.replace(eski, "k338552682"), self.kat)

    def test_sahipsiz(self):
        with self.assertRaisesRegex(ValueError, "bağlanmayan örnekler"):
            baglar(self.veri, self.tablo.replace(",DT-SOZ-001#3:L012", ""), self.kat)

    def test_belge_ciktisi(self):
        ad = "DT-SOZ-002#1"
        with self.assertRaisesRegex(ValueError, "kâhin"):
            beklenti(ad, replace(self.kat[ad], cikti="1020\n25\n"))

    def test_anilan_kodlar(self):
        for tanik in ("vektör-döngü-ret:T027", "iç-yol-ret:T016", "tutamaç-eşit-ret:T053",
                      "vektör-dönüşüm-ret:E004", "kapanış-ömrü-ret:G006", "özellik-adı-ret:T031",
                      "kesir-sınırı-ret:T001", "küresel-üye-ret:P051", "DT-SOZ-003#5:L014"):
            with self.subTest(tanik=tanik):
                self.assertIn("," + tanik, self.tablo)
                with self.assertRaisesRegex(ValueError, "metindeki tanı örneksiz"):
                    baglar(self.veri, self.tablo.replace("," + tanik, ""), self.kat)

    def test_atlanan(self):
        with self.assertRaisesRegex(ValueError, "ölçülmedi"):
            list(satirlar(self.veri, self.bag, {}))

    def test_ayrisma(self):
        for a, b in (("T001", "T001"), ("kabul", "kabul"), ("T002", "T001")):
            with self.assertRaisesRegex(ValueError, "C239-001"):
                ayir(a, b)

    def test_konum(self):
        ir = CompletedProcess([], 1, b"", b"T001 1 3\n")
        llvm_ret(ir, "T001:1:3")
        with self.assertRaisesRegex(ValueError, "LLVM ret"):
            llvm_ret(ir, "T001:1:4")

    def test_sonuc(self):
        for i, ad, bozuk in ((0, "DT-CAL-001#1", 0), (1, "DT-TIP-008#8", b"7\n11\n2\n"),
                              (2, "dizi-panik", b""), (3, "K10-boşalt", b"")):
            with self.subTest(ad=ad):
                o = self.kat[ad]
                gelen = list(beklenti(ad, o))
                self.assertNotEqual(gelen[i], bozuk)
                gelen[i] = bozuk
                with self.assertRaisesRegex(ValueError, "beklenen"):
                    karsilastir(ad, o, tuple(gelen))


if __name__ == "__main__":
    unittest.main()
