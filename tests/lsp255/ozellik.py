"""Çerçeveler üzerinden açık belgelerdeki sonuçları tam konumlarıyla denetle."""
from pathlib import Path
import sys
import unittest

from olc import URI, aralik, konum, oturum

KOMUT = [sys.executable, "-B", "tools/lsp/sunucu.py"]
KOD = '''işlev topla(a: tam32, b: tam32) -> tam32 { ver a + b; }
işlev main() -> tam32 {
    değişken ilk: tam32 = 2;
    // topla(ilk, ilk)
    yazdir("😀 topla"); ver topla(topla(ilk, 3), ilk);
}'''


def nokta(s, ad, i=0):
    return konum(i, len(s[:s.index(ad)].encode("utf-16-le")) // 2)


def konumlar(s, ad, i, uri=URI):
    import re
    for m in re.finditer(ad, s):
        k = len(s[:m.start()].encode("utf-16-le")) // 2
        yield dict(uri=uri, range=aralik(i, k, len(ad)))


class Ozellik(unittest.TestCase):
    def setUp(self):
        self.o = self.enterContext(oturum(KOMUT))

    def test_yerel(self):
        o = self.o
        self.assertEqual(o.ac(KOD), [])
        s = KOD.splitlines()
        yer = nokta(s[4], "ilk", 4)
        aday = [x["label"] for x in o.belge("completion", yer)["items"]]
        self.assertIn("ilk", aday)
        self.assertIn("topla", aday)
        self.assertNotIn("a", aday)
        self.assertIn("a", [x["label"] for x in o.belge("completion", nokta(s[0], "ver"))["items"]])
        tanim, = konumlar(s[2], "ilk", 2)
        self.assertEqual(o.belge("definition", yer), tanim)
        asil = list(konumlar(s[4], "ilk", 4))
        self.assertEqual(o.belge("references", yer, context=dict(includeDeclaration=False)), asil)
        self.assertEqual(o.belge("references", tanim["range"]["start"]), [tanim, *asil])
        degisim = [dict(range=x["range"], newText="sayı") for x in [tanim, *asil]]
        self.assertEqual(o.belge("rename", yer, newName="sayı"), dict(changes={URI: degisim}))
        for yeni in ("işlev", "7a", "main", "iki kelime"):
            o.gonder("textDocument/rename", dict(textDocument=dict(uri=URI), position=yer,
                                                 newName=yeni), True)
            from istemci import oku
            self.assertEqual(oku(o.p.stdout)["error"]["code"], -32602)

    def test_imza(self):
        o = self.o
        self.assertEqual(o.yetenek["signatureHelpProvider"]["triggerCharacters"], ["(", ","])
        self.assertEqual(o.ac(KOD), [])
        s = KOD.splitlines()
        for parca, sira in [("ilk, 3", 0), ("3)", 1), ("ilk);", 1)]:
            bilgi = o.belge("signatureHelp", nokta(s[4], parca, 4))
            self.assertEqual(bilgi["activeParameter"], sira)
            self.assertEqual(bilgi["signatures"], [dict(label="topla(a: tam32, b: tam32) -> tam32",
                parameters=[dict(label="a: tam32"), dict(label="b: tam32")])])
        self.assertIsNone(o.belge("signatureHelp", konum(3, 12)))
        o.degistir(2, dict(text=s[0] + '\nişlev f() { topla("a,b", '))
        self.assertEqual(o.belge("signatureHelp", konum(1, 90))["activeParameter"], 1)

    def test_golge(self):
        o = self.o
        s = "işlev f(x: tam32) -> tam32 { eğer doğru { değişken x = 4; yazdir_tam(x); } ver x; }"
        self.assertEqual(o.ac(s), [])
        yerler = list(konumlar(s, "x", 0))
        self.assertEqual(o.belge("references", nokta(s, "x:")), [yerler[0], yerler[-1]])
        self.assertEqual(o.belge("references", nokta(s, "x =")), yerler[1:3])

    def test_baglama(self):
        o = self.o
        s = "işlev f(x: tam32) -> tam32 { yazdir_tam(x); değişken z = 4; ver z; }"
        self.assertEqual(o.ac(s), [])
        yer = nokta(s, "x:")
        o.gonder("textDocument/rename", dict(textDocument=dict(uri=URI), position=yer,
                                             newName="z"), True)
        from istemci import oku
        self.assertEqual(oku(o.p.stdout).get("error", {}).get("code"), -32602)
        ilk = list(konumlar(s, "x", 0))
        self.assertEqual(o.belge("references", yer), ilk)
        o.degistir(2, dict(range=aralik(0, s.rindex("z"), 1), text="x"))
        self.assertEqual(o.belge("references", yer), list(konumlar(s.replace("ver z", "ver x"), "x", 0)))

    def test_ayni_ad(self):
        o = self.o
        for ust, satir, ad in [
            ("işlev f(f: tam32) -> tam32 { ver f; }",
             "işlev main() -> tam32 { ver f(1); }", "f"),
            ("sabit x: tam32 = 7;",
             "işlev main() -> tam32 { değişken x: tam32 = x; ver x; }", "x")
        ]:
            with self.subTest(ad=ad):
                self.assertEqual(o.ac(ust + "\n" + satir), [])
                tum = [*konumlar(ust, ad, 0), *konumlar(satir, ad, 1)]
                dis = [tum[0], tum[3 if ad == "f" else 2]]
                ic = [x for x in tum if x not in dis]
                self.assertEqual(o.belge("references", dis[0]["range"]["start"]), dis)
                self.assertEqual(o.belge("references", ic[0]["range"]["start"]), ic)
                self.assertEqual(o.belge("definition", dis[1]["range"]["start"]), dis[0])
                self.assertEqual(o.belge("definition", ic[1]["range"]["start"]), ic[0])
                self.assertEqual(o.bildir("didClose"), [])

    def test_alan_ve_golge(self):
        o = self.o
        s = ["sabit say: tam32 = 1;", "yapı K { say: tam32; }", "işlev f() -> tam32 {",
             "    değişken", "    başka: tam32 = 0;", "    yazdir_tam(başka);",
             "    değişken k = K { say: say };", "    ver say + k.say;", "}",
             "işlev g() -> tam32 {", "    değişken say = 9;", "    ver say;", "}"]
        self.assertEqual(o.ac("\n".join(s)), [])
        bekle = [list(konumlar(s[i], "say", i))[j] for i, j in [(0, 0), (6, 1), (7, 0)]]
        yer = nokta(s[0], "say")
        self.assertEqual(o.belge("references", yer), bekle)
        o.gonder("textDocument/rename", dict(textDocument=dict(uri=URI), position=yer,
                                             newName="başka"), True)
        from istemci import oku
        self.assertEqual(oku(o.p.stdout).get("error", {}).get("code"), -32602)

    def test_modul(self):
        o = self.o
        ilk = Path("build/yan.kem").resolve().as_uri()
        ana = Path("build/ana.kem").resolve().as_uri()
        kaynak = "genel işlev çarp(x: tam32) -> tam32 { ver x; }"
        s = "kullan yan; işlev main() -> tam32 { ver yan::çarp(3); }"
        self.assertEqual(o.ac(kaynak, ilk), [])
        self.assertEqual(o.ac(s, ana), [])
        yer = nokta(s, "çarp")
        tanim, = konumlar(kaynak, "çarp", 0, ilk)
        kullanim, = konumlar(s, "çarp", 0, ana)
        self.assertEqual(o.belge("definition", yer, ana), tanim)
        self.assertEqual(o.belge("completion", yer, ana)["items"],
                         [dict(label="çarp", kind=3, detail="işlev")])
        self.assertEqual(o.belge("references", yer, ana), [tanim, kullanim])
        self.assertEqual(o.belge("rename", yer, ana, newName="çarpım")["changes"],
                         {x["uri"]: [dict(range=x["range"], newText="çarpım")]
                          for x in [tanim, kullanim]})
        o.gonder("textDocument/didClose", dict(textDocument=dict(uri=ilk)))
        self.assertEqual(o.yayin(ilk), [])
        o.yayin(ana)
        self.assertIsNone(o.belge("definition", yer, ana))

    def test_yenile(self):
        o = self.o
        self.assertEqual(o.ac(KOD), [])
        self.assertEqual(o.belge("definition", konum(0, 7))["range"], aralik(0, len("işlev "), 5))
        o.degistir(2, dict(range=aralik(0, 0, 0), text="//😀\n"),
                   dict(range=aralik(1, len("işlev "), 5), text="toplam"))
        yer = konum(1, 8)
        self.assertEqual(o.belge("definition", yer)["range"], aralik(1, len("işlev "), 6))
        o.bildir("didSave", text="işlev yeni() {}")
        self.assertEqual(o.belge("definition", konum(0, 7))["range"], aralik(0, len("işlev "), 4))
        self.assertIsNone(o.belge("definition", yer))


if __name__ == "__main__":
    if len(sys.argv) == 2:
        KOMUT = [sys.argv.pop(), "--lsp"]
    unittest.main()
