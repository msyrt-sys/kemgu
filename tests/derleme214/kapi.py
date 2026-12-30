"""Dalga 214. Kapı yalnız konak derleyicisini kullanır."""
import os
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
        satir += ["  ilk; son;", "  ver 0;", "}"]
        self.p.write_bytes("".join(s + ("\r", "\n", "\r\n")[i % 3] for i, s in enumerate(satir)).encode())
        yer = [(i + 2, 3, f"yok{i}") for i in range(260)] + [(262, 3, "ilk"), (262, 8, "son")]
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


if __name__ == "__main__":
    unittest.main(verbosity=2)
