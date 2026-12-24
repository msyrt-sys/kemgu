"""Kurulum dışında kalan LLVM dallarını ve dönüşleri say. Süre ölçülmez."""
from pathlib import Path
import re
import subprocess as sp
import tempfile
from ortak import kutuphane, oku

# Aynı ikiliye n ve 4n. Kurulum main'de. Veri ters sıralı ve tekil.
DENEY = {
    "obek": ("obek_kur(d)", 5),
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
    CAGRİ;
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
    kaynak = kutuphane(ad) + MAIN.replace("CAGRİ", cagri).replace(
        "ELEMAN", "n" if ad == "obek" else "0 - n")
    kem, ir, c, exe = [td / f"adim.{uz}" for uz in ("kem","ll","c","exe")]
    kem.write_text(kaynak, encoding="utf-8")
    kod = sp.check_output(["build/kemgu","--llvm",kem], encoding="utf-8",timeout=30)
    # İşlev ve uzmanlaşmaların tamamını say. main hangi sırada çıkarsa çıksın dışarıda.
    def ekle(m):
        blok = m[0]
        if "@main(" in blok:
            return re.sub(r"^  ret ", "  call void @yaz90()\n  ret ", blok, flags=re.M)
        return re.sub(r"^  (?=br |ret )", "  call void @adim90()\n  ", blok, flags=re.M)
    kod = re.sub(r"^define .*?^}", ekle, kod, flags=re.S|re.M)
    ir.write_text(kod+"\ndeclare void @adim90()\ndeclare void @yaz90()\n",encoding="utf-8")
    c.write_text(SAYAC,encoding="utf-8")
    sp.run(["clang", ir,c,"build/kdl_runtime.o","-o",exe],check=True,timeout=30)
    for n in [128,512]:
        (td/"boy").write_text(str(n),encoding="ascii")
        yield int(sp.check_output([exe.resolve()],cwd=td,timeout=20))


if __name__ == "__main__":
    hatalar = []
    with tempfile.TemporaryDirectory(dir="build") as td:
        for ad,(cagri,tavan) in DENEY.items():
            a,b = olc(Path(td),ad,cagri)
            print(f"{ad} {a} → {b} ({b/a:.3f}×, tavan {tavan})")
            if a <= 0 or b < a or b > a*tavan:
                hatalar.append(ad)
    if hatalar:
        raise SystemExit("Adım sınırı aşıldı " + ", ".join(hatalar))
