"""Seçim, kabul bayatlığı ve harita denetimi için ayırt edici örnekler."""

from itertools import permutations
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

KOK = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(KOK / "tools/kapi"), str(KOK / "tools/kabul")]
from durum import Yuzey
from kapi_haritasi import depo_denetle, harita_oku, haritayi_denetle
from kapi_secici import TAM, kurallari_oku, sec
from make_tarifleri import tarifleri_oku

GENEL = "*.md\tcalistir_genel"
OZEL = "d/ç.md\tcalistir_ozel"
EK = "+d/*\tcalistir_ek"
HEDEF = {"calistir_genel", "calistir_ozel", "calistir_ek"}


class Secim(unittest.TestCase):
    def test_sira(self):
        for sira in permutations((GENEL, OZEL, EK)):
            kurallar = kurallari_oku("\n".join(sira))
            sonuc, nedenler = sec(kurallar, ["d/ç.md", "d/ç.md"])
            self.assertEqual(sonuc, HEDEF)
            self.assertEqual(nedenler, [("d/ç.md", "*.md, +d/*, d/ç.md", HEDEF)])

    def test_parca_adi(self):
        with TemporaryDirectory() as td:
            d = Path(td)
            for ilk, son in ((GENEL, OZEL), (OZEL, GENEL)):
                for ad, satir in (("00.tsv", ilk), ("99.tsv", son), ("ek.txt", EK)):
                    (d / ad).write_text(satir + "\n", encoding="utf-8", newline="")
                kurallar = kurallari_oku(harita_oku(d, d / "ek.txt"))
                self.assertEqual(sec(kurallar, ["d/ç.md"])[0], HEDEF)

    def test_bayat(self):
        yuzey = Yuzey.__new__(Yuzey)
        yuzey.kurallar = kurallari_oku("\n".join((GENEL, OZEL, EK)))
        yuzey.fark = lambda _: ["d/ç.md"]
        for k in HEDEF:
            self.assertEqual(yuzey.bayat({"kapi": k, "yuzey": "-"}, "x"), "d/ç.md")
        self.assertFalse(yuzey.bayat({"kapi": "calistir_baska", "yuzey": "-"}, "x"))
        self.assertEqual(yuzey.eslesme("d/Ç.md"), HEDEF - {"calistir_ozel"})
        self.assertEqual(yuzey.eslesme("d/a"), {"calistir_ek"})
        self.assertFalse(yuzey.eslesme("yok"))

    def test_tam(self):
        kurallar = kurallari_oku(GENEL + "\nd/*\ttest_tumu\n+tests/*\tcalistir_ek")
        self.assertEqual(sec(kurallar, [])[0], set())
        for y in ("bilinmeyen", "d/a.md", "tests/a"):
            self.assertEqual(sec(kurallar, ["a.md", y])[0], TAM)
        self.assertEqual(sec(kurallar, ["tests/a"], {"tests/a": {"dalga1-genis"}})[0],
                         {"calistir_ek"})

    def test_gercek(self):
        kurallar = kurallari_oku(harita_oku())
        for yol, beklenen in (
            ("tests/qemu/rpi109.py", {"calistir_rpi", "calistir_pi109", "calistir_pi_kuyruk"}),
            ("tests/drivers/mk/101-eszaman.mk", {"calistir_chatgpt_kopru", "calistir_bm_arm_es101"}),
            ("belgeler/dil/KEMGU_Dil_Tanimi_1.0.md", {"calistir_belge_kapisi",
                                                    "calistir_dil_tanimi", "calistir_surucu_konak"}),
            ("tests/kural/korpus.py", {"calistir_dil_tanimi"}),
            ("tools/sabotaj/denetle.py", {"calistir_sabotaj158"}),
        ):
            self.assertLessEqual(beklenen, sec(kurallar, [yol])[0], yol)


class Harita(unittest.TestCase):
    def test_depo(self):
        depo_denetle(kurallari_oku(harita_oku()), tarifleri_oku(KOK))

    def test_olu(self):
        kurallar = kurallari_oku("\n".join((GENEL, OZEL, EK)))
        haritayi_denetle(kurallar, ["d/ç.md"], HEDEF)
        with self.assertRaisesRegex(ValueError, "Ölü.*d/ç.md"):
            haritayi_denetle(kurallar, ["d/a.md"], HEDEF)

    def test_olmayan(self):
        with self.assertRaisesRegex(ValueError, "takım dışı.*calistir_ozel"):
            haritayi_denetle(kurallari_oku(OZEL), ["d/ç.md"], HEDEF - {"calistir_ozel"})

    def test_cift(self):
        with TemporaryDirectory() as td:
            d = Path(td)
            (d / "a.tsv").write_text(GENEL, encoding="utf-8", newline="")
            for tekrar in (GENEL, "+" + GENEL):
                (d / "b.tsv").write_text("#\n" + tekrar, encoding="utf-8", newline="")
                with self.assertRaisesRegex(ValueError, "Çift desen.*a.tsv:1.*b.tsv:2"):
                    harita_oku(d)

    def test_bozuk(self):
        for satir in ("d/*", "d/*\t", "d/*\tgecersiz", GENEL + "\n" + GENEL):
            with self.assertRaisesRegex(ValueError, "geçersiz"):
                kurallari_oku(satir)


if __name__ == "__main__":
    unittest.main(verbosity=2)
