"""Dalga 214. Kapı yalnız konak derleyicisini kullanır."""
import os
import re
from pathlib import Path
import subprocess
import tempfile
import unittest

DER = os.getenv("DER214", "build/kemgu")


class Kapi(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory(dir="build", prefix="d214-")
        self.addCleanup(d.cleanup)
        self.d = Path(d.name)
        self.p = self.d / "ornek.kem"

    def kos(self, kip, durum, p=None, ek=()):
        r = subprocess.run([DER, kip, *ek, p or self.p], capture_output=True, timeout=30)
        self.assertEqual(r.returncode, durum, (r.stdout[:300], r.stderr[:300]))
        return r.stdout, r.stderr

    def test_satir(self):
        # Birden çok satır sonu, aynı kovaya düşen konumlar ve aynı satırda iki sütun.
        satir = ["işlev main() -> tam32 {"] + [f"  yok{i};" for i in range(260)]
        # 65599 % 2048 = 63. İlk iki T002 aynı yuvadan başlar.
        satir[1] = " " * 63 + satir[1]
        satir += ["  ilk; son;", "  ver 0;", "}"]
        self.p.write_bytes("".join(s + ("\r", "\n", "\r\n")[i % 3] for i, s in enumerate(satir)).encode())
        yer = [(i + 2, 66 if i == 0 else 3, f"yok{i}") for i in range(260)] + [(262, 3, "ilk"), (262, 8, "son")]
        bek = "".join(f"T002\t{s}\t{u}\n" for s, u, _ in yer)
        self.assertEqual(self.kos("--checkdump", 0), (bek.encode(), b""))
        hata = ""
        for s, u, ad in yer:
            gir = " " * (len(str(s)) + 1)
            hata += (f"hata[T002]: {ad} bu kapsamda tanımlı değil. Yazımı ve içe aktarmaları denetleyin.\n"
                     f"{gir}--> {self.p}:{s}:{u}\n{gir}|\n{s} | {satir[s-1]}\n{gir}|{' '*u}^\n\n")
        self.assertEqual(self.kos("--check", 1),
                         (f"HATA: {self.p} — toplam {len(yer)} hata.\n".encode(), hata.encode()))

    def test_yineleme(self):
        p = Path("test/check_korpus/c6_001_cagri.kem")
        ek = ("T022: Değiştirilebilir başvuru yolu geçersiz. Öğeyi yerel değişkende değiştirip "
              "dizi_yaz ile geri yazın.\n").encode()
        self.assertEqual(self.kos("--checkdump", 0, p), (b"T022\t7\t29\n", ek * 2))
        self.assertEqual(self.kos("--check", 1, p)[1].count(b"hata[T022]"), 1)

    def test_ayrilmis(self):
        adlar = """bir bölge_al dizi_al dizi_boyut dizi_ekle dizi_kapasite dizi_kapasite_ayarla
            dizi_olustur dizi_yaz dondur görev_başlat görev_birleştir ifşa kanal_al kanal_gönder
            kanal_oluştur mmio_oku16 mmio_oku32 mmio_oku64 mmio_yaz16 mmio_yaz32 mmio_yaz64
            sabitsüre_olustur sıfır soket_baglan tekkez_olustur vektor_buyuk vektor_doldur
            vektor_eleman vektor_eleman_yerlestir vektor_esit vektor_kucuk vektor_max vektor_min
            vektor_sakla vektor_sec vektor_topla vektor_ve_azalt vektor_veya_azalt vektor_yukle
            yetki_olustur""".split()
        self.assertEqual(len(set(adlar)), 41)
        kod = "".join(f"işlev {a}() -> tam32 {{ ver 1; }}\n" for a in adlar + ["dizi_az", "vektor_buyu"])
        self.p.write_text(kod, encoding="utf-8", newline="")
        bek = "".join(f"T024\t{i+1}\t1\n" for i in range(len(adlar)))
        self.assertEqual(self.kos("--checkdump", 0)[0], bek.encode())

    def govde(self, ir, ad):
        m = re.search(rb"^define [^\n]*@" + ad.encode() + rb"\([^\n]*\{\n(.*?)^}", ir, re.M | re.S)
        self.assertIsNotNone(m, ad)
        return m[1]

    def calistir(self, ir, bek):
        x = self.d / "program"
        subprocess.run(["clang", "-O2", "-x", "ir", "-", "-x", "none", "build/kdl_runtime.o",
                        "-o", x], input=ir, check=True, timeout=60)
        r = subprocess.run([x], capture_output=True, timeout=10)
        self.assertEqual((r.returncode, r.stdout, r.stderr), (42, bek, b""))

    def test_tablo(self):
        p = Path("test/cg_korpus/cg_dalga214_tablo.kem")
        for ek in ([], ["--tahliye"]):
            ir, _ = self.kos("--llvm", 0, p, ek)
            self.assertEqual(ir.count(b"@.kdl.veri."), 4)
            for ad in ("oku214", "genis214"):
                f = self.govde(ir, ad)
                self.assertIn(b"@.kdl.tablo.", f)
                self.assertNotIn(b"@kdl_dizi_olustur", f)
                self.assertNotIn(b"@kdl_dizi_ekle", f)
            for ad in ("yaz", "buyut", "ver", "alan", "takma", "kapanis", "is", "hesap"):
                f = self.govde(ir, ad + "214")
                self.assertIn(b"@kdl_dizi_olustur", f, ad)
                self.assertNotIn(b"@.kdl.tablo.", f, ad)
            self.calistir(ir, b"21\n8589934592\n5\n6\n1\n7\n8\n2\n23\n")
        ir, _ = self.kos("--llvm", 0, p, ["--mimari", "x86_64-none"])
        self.assertNotIn(b"@.kdl.tablo.", ir)

    def test_sinir(self):
        self.p.write_text("işlev main() -> tam32 { değişken d: Dizi<tam32> = [1, 2]; ver d[2]; }",
                          encoding="utf-8", newline="")
        ir, _ = self.kos("--llvm", 0)
        self.assertIn(b"@.kdl.tablo.", ir)
        x = (self.d / "sinir").resolve()
        subprocess.run(["clang", "-O2", "-x", "ir", "-", "-x", "none", "build/kdl_runtime.o",
                        "-o", x], input=ir, check=True, timeout=60)
        r = subprocess.run([x], capture_output=True, timeout=10, cwd=self.d)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(b"PANIK", r.stderr)

    def test_metin(self):
        p = Path("test/cg_korpus/cg_dalga214_metin.kem")
        for ek in ([], ["--tahliye"]):
            ir, _ = self.kos("--llvm", 0, p, ek)
            for ad in ("uret214", "sifir214"):
                f = self.govde(ir, ad)
                self.assertIn(b"call i32 @kdl.pay(", f)
                self.assertIn(b"call ptr @kdl.son_metin(", f)
            for ad in ("canli214", "ortak214", "dilim214", "adas214"):
                f = self.govde(ir, ad)
                self.assertNotIn(b"@kdl.son_metin(", f)
                self.assertIn(b"@kdl_metin_baytlardan", f)
            f = self.govde(ir, "kdl.son_metin")
            self.assertIn(b"%tam = and i1 %bayt, %es", f)
            self.assertIn(b"%ek = and i1 %ayni, %ilk_dolu", f)
            self.assertIn(b"store i8 0, ptr %p", f)
            self.assertIn(b"@kdl_metin_baytlardan", f)
            self.calistir(ir, b"\nABCD\nABCD\nABCDE\nABCDEFGH\nA\nA\nB\nB\nAB\n")
            # Yalnız doğrudan dönen dalda işaret bas. Tam dolan ikinci tampon kopyaya düşmeli.
            iz = b"store i8 0, ptr %p"
            self.assertEqual(ir.count(iz), 1)
            izle = ir.replace(iz, b"call void @kdl_yazdir_tam(i32 214)\n  " + iz)
            self.calistir(izle, b"\n214\nABCD\nABCD\n214\nABCDE\nABCDEFGH\n214\nA\nA\nB\nB\nAB\n")
        ir, _ = self.kos("--llvm", 0, p, ["--mimari", "x86_64-none"])
        self.assertNotIn(b"@kdl.son_metin", ir)

    def test_buyume(self):
        # Dolu ilk tampon ile bir veya daha çok büyümeden sonra dolan tamponu karşılaştır.
        kaplar = (-1, 0, 1, 2, 3, 4, 5, 7, 8, 15, 16, 31, 32, 63)
        kod = Path("test/cg_korpus/cg_dalga214_metin.kem").read_text(encoding="utf-8")
        kod = kod.split("işlev main()")[0] + """
işlev dene214(k: tam32) -> tam32 {
    değişken n: tam32 = 0;
    iken n < 70 { yazdir(uret214(k, n)); n = n + 1; }
    ver 0;
}
işlev main() -> tam32 {
"""
        kod += "".join(f"dene214({k if k >= 0 else '0 - 1'});\n" for k in kaplar)
        self.p.write_text(kod + "ver 42; }", encoding="utf-8", newline="")
        bek = b"".join(bytes(range(65, 65 + n)) + b"\n" for n in range(70))
        for ek in ([], ["--tahliye"]):
            ir, _ = self.kos("--llvm", 0, ek=ek)
            self.assertIn(b"call ptr @kdl.son_metin(", self.govde(ir, "uret214"))
            self.calistir(ir, bek * len(kaplar))

    def test_genislikler(self):
        # Tam32 taşıyıcısında işaret değişimi ve 64 bit öğenin kırpılmasını ayırt et.
        tipler = [(f"{on}tam{b}", (1 << (b - (on == ""))) - 1)
                  for b in (8, 16, 32, 64) for on in ("", "d")]
        islev, cagri = [], []
        for i, (tip, en) in enumerate(tipler):
            islev.append(f"işlev al{i}(i: tam32) -> {tip} {{ değişken d: Dizi<{tip}> = [11, {en}]; "
                         "ver d[i]; }")
            cagri.append(f"yazdir_tam64(al{i}(1) olarak tam64);")
        kod = "\n".join([*islev, "işlev main() -> tam32 {", *cagri, "ver 42; }"])
        self.p.write_text(kod, encoding="utf-8", newline="")
        ir, _ = self.kos("--llvm", 0, ek=["--tahliye"])
        self.assertEqual(ir.count(b"= private unnamed_addr constant { ptr, i32, i32, i32, ptr }"), 8)
        self.calistir(ir, "".join(f"{v if v < 1 << 63 else v - (1 << 64)}\n" for _, v in tipler).encode())


if __name__ == "__main__":
    if os.name == "posix":
        import resource
        # Linux çekirdek dökümünü boruya yöneltirse 0 da yardımcıyı çalıştırır.
        _, tavan = resource.getrlimit(resource.RLIMIT_CORE)
        resource.setrlimit(resource.RLIMIT_CORE, (1 if tavan != 0 else 0, tavan))
    unittest.main(verbosity=2)
