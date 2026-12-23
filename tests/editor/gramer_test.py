"""TextMate kapsam ve bayt sınırlarını her izlenen kaynakta C ile karşılaştır."""
import json
import subprocess
import sys
import unittest

from lexer_test import KOK, dokum

sys.path.insert(0, str(KOK / "tools/editor"))
from gramer_uret import GRAMER, SOZ, siniflar
from tm_belirtec import Belirtec, derle

ORNEK = KOK / "tests/editor/ornekler/sinir.kem"
OZEL = {"METIN": "string.quoted.double", "KARAKTER": "string.quoted.single",
        "HAM_METIN": "string.quoted.other.raw", "TAMSAYI": "constant.numeric",
        "ONDALIK": "constant.numeric"}
SINIF = siniflar(SOZ)
ANAHTAR = {t: SINIF[k] for k, t in SOZ["anahtar"].items()}


def yorumlar(veri, i, son):
    # C'nin atladığı aralık yalnız yorum ve ASCII boşluklardan oluşmalı.
    while i < son:
        if veri[i] in b" \t\r\n":
            i += 1
            continue
        bas = i
        if veri.startswith(b"//", i):
            i = veri.find(b"\n", i, son)
            if i < 0:
                i = son
            yield bas, i, "comment.line.double-slash"
        elif veri.startswith(b"/*", i):
            i += 2
            seviye = 1
            while seviye and i < son:
                parca = veri[i:i+2]
                if parca in (b"/*", b"*/"):
                    seviye += 1 if parca == b"/*" else -1
                    i += 2
                else:
                    i += 1
            yield bas, i, "comment.block"
        else:
            raise ValueError(f"Lexer boşluğunda beklenmedik bayt, ofset {i}")


def beklenen(yol, veri):
    i = 0
    for tur, bas, boy in dokum(yol):
        yield from yorumlar(veri, i, bas)
        i = bas + boy
        if tur == "DOSYA_SONU":
            if i != len(veri):
                raise ValueError("Eksik lexer dökümü")
            return
        if tur in ANAHTAR or tur in OZEL:
            yield bas, i, ANAHTAR.get(tur, OZEL.get(tur))
        elif tur == "TANIMLAYICI":
            yield bas, i, SINIF.get(veri[bas:i].decode(), "ad")
        elif tur != "HATALI":
            yield bas, i, "simge"
        elif veri[bas:bas + 2] == b"/*":   # kapanmayan yorum derleyicide hata, düzenleyicide yorum rengi
            yield bas, i, "comment.block"
        elif veri[bas:bas + 1] == b"r":    # kapanmayan ham metin: aynı
            yield bas, i, "string.quoted.other.raw"
    raise ValueError("DOSYA_SONU yok")


def olculen(tm, metin):
    once = bayt = 0
    for bas, son, ad in tm.tara(metin):
        kapsam = ad.removesuffix(".kemgu")
        ilk = bayt + len(metin[once:bas].encode())
        bayt = ilk + len(metin[bas:son].encode())
        once = son
        if kapsam.startswith("invalid."):
            continue
        if kapsam in ("variable.other", "support.function") or kapsam.startswith("entity.name."):
            kapsam = "ad"
        elif kapsam == "keyword.operator" or kapsam.startswith("punctuation."):
            kapsam = "simge"
        yield ilk, bayt, kapsam


class GramerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tm = Belirtec(json.loads(GRAMER.read_text(encoding="utf-8")))

    def test_soz(self):
        for ad, tur in SINIF.items():
            self.assertEqual(list(self.tm.tara(ad)), [(0, len(ad), tur + ".kemgu")], ad)
            for adi in (ad + "ı", "ü" + ad, ad + "_2"):
                self.assertEqual(list(self.tm.tara(adi)), [(0, len(adi), "variable.other.kemgu")])
        for s in SOZ["simgeler"]:
            self.assertEqual([(i, j) for i, j, _ in self.tm.tara(s)], [(0, len(s))], s)

    def test_sekiller(self):
        metin = ORNEK.read_text(encoding="utf-8") + "\nyapı Ölçü {} çeşit Renk {} a::oku()"
        gorulen = {(metin[a:b], ad.removesuffix(".kemgu")) for a, b, ad in self.tm.tara(metin)}
        for s, ad in [('/* dış /* iç */ hâlâ yorum // " */', "comment.block"),
                      ('"/* // */"', "string.quoted.double"), ('r#"a"b//"#', "string.quoted.other.raw"),
                      ('r##"ilk "#\nikinci"##', "string.quoted.other.raw"), ("'ş'", "string.quoted.single"),
                      ("Çağrı_1", "entity.name.function"), ("Ölçü", "entity.name.type"),
                      ("Renk", "entity.name.type"), ("a", "entity.name.namespace"),
                      ("oku", "support.function"), ("::", "punctuation.accessor.generic"),
                      ("1_000", "constant.numeric"), ("ve", "keyword.operator.logical"),
                      ("veya", "keyword.operator.logical"), ("değil", "keyword.operator.logical")]:
            self.assertIn((s, ad), gorulen)

    def test_ortak_alt_kume(self):
        for hatali in [r"\G", "a++", "b*+", "(?<ad>x)", "(?>a)", "(?P<t>a)", "a*"]:
            with self.assertRaises(ValueError, msg=hatali):
                derle(hatali)

    def test_depo(self):
        yollar = subprocess.check_output(["git", "ls-files", "-z", "--", "*.kem"], cwd=KOK)
        yollar = yollar.decode().rstrip("\0").split("\0")
        self.assertIn("selfhost/lexer.kem", yollar)
        sayi = fark = 0
        for yol in yollar:
            veri = (KOK / yol).read_bytes().removeprefix(b"\xef\xbb\xbf")   # derleyici de atar
            c = set(beklenen(yol, veri))
            tm = set(olculen(self.tm, veri.decode()))
            sayi += len(c)
            if c != tm:
                fark += max(len(c - tm), len(tm - c))
                print(yol, "C", sorted(c - tm)[:3], "TM", sorted(tm - c)[:3])
        print(f"Gramer: {len(yollar)} kaynak, {fark}/{sayi} fark ({fark/sayi:.6%})")
        self.assertEqual(fark, 0)
