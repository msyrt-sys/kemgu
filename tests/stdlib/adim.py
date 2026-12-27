"""Kurulum dışında kalan LLVM dallarını ve dönüşleri say. Süre ölçülmez."""

from pathlib import Path
import re
import subprocess as sp
import tempfile
from ortak import kutuphane

# Aynı ikiliye n ve 4n. Kurulum main'de. Öbek girdisi azalan, arama girdisi artan sırada.
DENEY = {
    "obek": ("obek_kur(d)", 5),
    "obek_boyut": ("obek_boyut(d)", 1),
    "sirali_boyut": ("sirali_boyut(d)", 1),
    "sirali_ekle": ("sirali_ekle(d,0)", 4.1),
    "sirali_birlestir": ("birlestir_sirali(d,d)", 4.1),
    "arama_ikili": ("ikili_ara(d,0)", 1.6),
    "arama_ust": ("ust_sinir(d,0)", 1.6),
    "arama_dogrusal": ("dogrusal_ara(d,0)", 4.1),
    "dizi_kopyala": ("kopyala(d)", 4.1),
    "dizi_ters": ("ters_cevir(d)", 4.1),
    "dizi_benzersiz": ("benzersiz(d)", 16.1),
    "dizi_toplam": ("toplam_tam(d)", 4.1),
    "metin": ('tekrarla("ç",dizi_boyut(d))', 1.6),
    "arama": ("alt_sinir(d,0)", 1.6),
    "sirali": ("sirali_konum(d,0)", 1.6),
    "dizi": ("uzunluk(d)", 1),
    "eslem": ("eslem_boyut(d)", 1),
    "matris": ("mat_eleman_sayisi(d)", 1),
    "kuyruk": ("kuyruk_boyut(d)", 1),
    "yigin": ("yigin_boyut(d)", 1),
    "istatistik": ("ist_toplam(d)", 4.1),
}
MAIN = """
işlev main() -> tam32 {
    değişken n: tam32 = metin_tam(dosya_oku("boy")) olarak tam32;
    değişken d: Dizi<tam32> = [];
    iken n > 0 { dizi_ekle(d, ELEMAN); n = n - 1; }
    CAGRI;
    ver 0;
}
"""
SAYAC = """
#include <stdio.h>
static unsigned long long sayi;
void adim90(void) { ++sayi; }
void yaz90(void) { printf("%llu\\n", sayi); }
"""


def olc(td, ad, cagri):
    kaynak = kutuphane(ad.split("_")[0]) + MAIN.replace("CAGRI", cagri).replace(
        "ELEMAN", "n" if ad == "obek" else "0 - n"
    )
    kem, ir, c, exe = [td / f"adim.{uz}" for uz in ("kem", "ll", "c", "exe")]
    kem.write_text(kaynak, encoding="utf-8")
    kod = sp.check_output(["build/kemgu", "--llvm", kem], encoding="utf-8", timeout=30)

    # İşlev ve uzmanlaşmaların tamamını say. main hangi sırada çıkarsa çıksın dışarıda.
    def ekle(m):
        blok = m[0]
        if "@kdl." in blok.split("\n", 1)[0]:
            return blok  # derleyicinin satır içi dizi/metin yardımcısı: adım değil, main de çağırır
        if "@main(" in blok:
            return re.sub(r"^  ret ", "  call void @yaz90()\n  ret ", blok, flags=re.M)
        return re.sub(r"^  (?=br |ret )", "  call void @adim90()\n  ", blok, flags=re.M)

    kod = re.sub(r"^define .*?^}", ekle, kod, flags=re.S | re.M)
    ir.write_text(kod + "\ndeclare void @adim90()\ndeclare void @yaz90()\n", encoding="utf-8")
    c.write_text(SAYAC, encoding="utf-8")
    sp.run(["clang", ir, c, "build/kdl_runtime.o", "-o", exe], check=True, timeout=30)
    for n in [128, 512]:
        (td / "boy").write_text(str(n), encoding="ascii")
        yield int(sp.check_output([exe.resolve()], cwd=td, timeout=20))


if __name__ == "__main__":
    hatalar = []
    with tempfile.TemporaryDirectory(dir="build") as td:
        for ad, (cagri, tavan) in DENEY.items():
            a, b = olc(Path(td), ad, cagri)
            print(f"{cagri} {a} → {b} ({b/a:.3f}×, tavan {tavan})")
            if a <= 0 or b < a or b > a * tavan:
                hatalar.append(ad)
    if hatalar:
        raise SystemExit("Adım sınırı aşıldı " + ", ".join(hatalar))
