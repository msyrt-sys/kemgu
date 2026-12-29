"""Kaynak, adet ve kanıt kâhinlerinin olumsuz örnekleri."""
import ast
from dataclasses import replace
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, "tools/sabotaj")
from denetle import denetle
from kalip import Kalip, Sinama
from envanter import qemu
from tarama import aday


class Denetim(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory(dir="build")
        self.addCleanup(d.cleanup)
        self.yol = Path(d.name) / "ornek.kem"
        self.yol.write_text("eğer doğru {}\n", encoding="utf-8", newline="")
        self.p = Kalip("deney.py", 7, str(self.yol), "doğru", "yanlış", "örnek")

    def reddet(self, ileti, **alan):
        hata, = denetle([replace(self.p, **alan)])
        self.assertIn("deney.py:7", hata)
        self.assertIn(ileti, hata)

    def test_silinen(self):
        self.assertEqual(denetle([self.p]), [])
        self.yol.write_bytes(b"")
        self.reddet("bulunan 0")

    def test_cift(self):
        self.yol.write_bytes(self.yol.read_bytes()*2)
        self.reddet("bulunan 2")
        self.assertEqual(denetle([replace(self.p, adet=2)]), [])

    def test_ayni(self):
        self.reddet("aynı metin", yeni=self.p.eski)

    def test_yanlis_hedef(self):
        baska = self.yol.with_name("baska.kem")
        self.reddet(str(baska), hedef=str(baska))
        baska.write_bytes(b"baska")
        self.reddet("bulunan 0", hedef=str(baska))

    def test_bos(self):
        with self.assertRaisesRegex(ValueError, "boş liste"):
            denetle(iter([]))
        self.reddet("boş kalıp", eski="")
        self.reddet("geçersiz adet", adet=0)

    def test_okunamayan(self):
        self.reddet(str(self.yol.parent), hedef=str(self.yol.parent))
        self.yol.write_bytes(b"\xff")
        self.reddet("utf-8")

    def test_belirsiz_yeni(self):
        self.reddet("bulunan 0", eski="olmayan", neden="Adım çalışma anında seçilir")

    def test_masaustu_siniri(self):
        # Ürün dosyasına yazmadan Dalga 107'nin gerçek menü kalıbını kaybet.
        menu, = (p for p in qemu() if p.dosya.endswith("/sabotaj107.py") and "MENU_GEN" in p.eski)
        metin = Path(menu.hedef).read_text(encoding="utf-8")
        self.yol.write_text(metin.replace(menu.eski, menu.yeni), encoding="utf-8", newline="")
        hata, = denetle([replace(menu, hedef=str(self.yol))])
        self.assertIn("bulunan 0", hata)
        self.assertIn("sabotaj107.py", hata)

    def test_bozuk_satir_da_tekil(self):
        self.yol.write_text("doğru\nyanlış\n", encoding="utf-8", newline="")
        p = replace(self.p, dosya="tests/drivers/dalga25_sabotaj.py")
        hata, = denetle([p])
        self.assertIn("bozuk satır tekil değil", hata)

    def test_veri_ifadesi(self):
        s = Sinama("örnek.py", kod="yama(s, 'söz', calistir())")
        x, = s.cagrilar("yama")
        with self.assertRaisesRegex(ValueError, "calistir"):
            s.kalip(x, str(self.yol), *x.args[1:])

    def test_yeni_betik(self):
        p, = aday("tests/sabotaj999.py", "s = s.replace(a, b)")
        self.assertTrue(p.neden)
        self.assertEqual(p.satir, 1)


class Kanit(unittest.TestCase):
    def test_dalga11(self):
        # Eski betiklerin kendisi üretim dosyalarına yazar. Yalnız karar
        # ifadesini al, sahte sonuçlarla aynı mantığı iki yönde sına.
        for ad, yol, kod in [("irq", "ps2/fare", 1), ("guc", "acpi/fadt_guc", 2),
                             ("apic", "acpi/yonlendirme", 2)]:
            s = Path(f"tools/codex/dalga11_{ad}_sabotaj.py").read_text(encoding="utf-8")
            karar, = (n for n in ast.walk(ast.parse(s)) if isinstance(n, ast.Assert)
                      and "HATA[çalıştır]" in ast.unparse(n))
            kosul = compile(ast.Expression(karar.test), ad, "eval")
            beklenen = f"HATA[çalıştır] tests/drivers/{yol}_test.kem exit={kod}\n"
            if ad == "irq":
                beklenen += "BASARISIZ senkron\n"
            for rc, ileti, sonuc in [(1, beklenen, True), (0, beklenen, False),
                                     (1, beklenen.replace("çalıştır", "link"), False),
                                     (1, beklenen.replace("exit=", "exit=9"), False)]:
                r = subprocess.CompletedProcess([], rc, stdout=ileti.encode())
                self.assertEqual(eval(kosul, {"__builtins__": {}, "r": r}), sonuc)

    def test_istisna_nedeni(self):
        # Yalnız tanı satırını seçen ve değerlendiren dalı kullan.
        s = Path("tools/codex/dalga11_sabotaj.py").read_text(encoding="utf-8")
        bas = s.index("   satirlar=r.stdout")
        son = s.index("   assert b'--llvm'", bas)
        import textwrap
        karar = compile(textwrap.dedent(s[bas:son]), "istisna kanıtı", "exec")
        seri = "bekle.BeklemeAsimi: istisna seri iletisi: 15 sn sınırı, süreç rc="
        iz = ", son durum=b'K11_BOOT\\n'"
        ekran = "assert not diff,(diff,first)\nAssertionError: (786432, (0, 0, '0x102040', '0xaa0000'))"
        iletiler = {"ist": seri+"0"+iz, "oob": seri+"None"+iz, "ekran": ekran}
        for ad in iletiler:
            for kaynak, ileti in (iletiler | {"başka": "AssertionError: (8, 1)"}).items():
                r = subprocess.CompletedProcess([], 1, stdout=(ileti+"\nTanı dizini: build/istisna.xyz\n").encode())
                ortam = {"__builtins__": {}, "name": ad, "r": r}
                if ad == kaynak:
                    exec(karar, ortam)
                else:
                    with self.assertRaises(AssertionError):
                        exec(karar, ortam)
