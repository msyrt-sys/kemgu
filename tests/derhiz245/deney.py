"""Ürün dosyalarına yazmadan tohum IR'ının deney kopyalarını kur."""
from pathlib import Path
import re
import subprocess
import sys

from agac import agac
from tur import tur
from olc import girdiler, kur, metin, olc, topla, yaz


def govde(ir, ad, islem):
    desen = rf"(^define [^\n]+ @{ad}\([^\n]+\nentry:\n)([\s\S]*?)(^}})"
    ir, n = re.subn(desen, lambda m: m[1]+islem(m[2])+m[3], ir, flags=re.M)
    if n != 1:
        raise ValueError(ad)
    return ir


def sayi(ir, ad, onek, bit):
    # Sabitler durum taşımaz. İşaretsiz karşılaştırma negatifleri de eler.
    boy = 5 + len(onek)
    tablo = ", ".join(f'[{boy} x i8] c"{onek}{i}' + r'\00'*(boy-len(onek+str(i))) + '"'
                      for i in range(4096))
    tur = f"[4096 x [{boy} x i8]]"
    ir += f"\n@{ad}.tablo = private constant {tur} [{tablo}]\n"
    yavas = """  %r = call ptr @kdl_tam_metin_r(ptr %rho, i64 %a0)
  ret ptr %r
"""
    return govde(ir, ad, lambda eski: f"""  %kisa = icmp ult i{bit} %a0, 4096
  br i1 %kisa, label %kucuk, label %uzun
kucuk:
  %s = getelementptr {tur}, ptr @{ad}.tablo, i32 0, i{bit} %a0
  ret ptr %s
uzun:
""" + (eski if onek else yavas))


def mangle(ir):
    # Boş önekte nokta da yok. Diğer durumda üç parça tek tahsis.
    ir += '\n@nokta245 = private constant [2 x i8] c".\\00"\n'
    ir += 'declare ptr @kdl_metin_uc_r(ptr, ptr, ptr, ptr)\n'
    return govde(ir, "mangle", lambda _: """  %n = call i32 @kdl_metin_uzunluk(ptr %a0)
  %bos = icmp eq i32 %n, 0
  br i1 %bos, label %tek, label %uc
tek:
  ret ptr %a1
uc:
  %r = call ptr @kdl_metin_uc_r(ptr %rho, ptr %a0, ptr @nokta245, ptr %a1)
  ret ptr %r
""")


def cocuklar(ir):
    # Dört çocuk için ilk tamponu aynı yerel bölgede başlıkla birlikte al.
    # Beşinci öğe olağan büyütme ve kopyalama yolunu kullanır.
    if "%struct.KdlDizi = type { ptr, i32, i32, i32, ptr }" not in metin(Path("build/kdl_runtime_lto.ll")):
        raise ValueError("Dizi yerleşimi değişti")

    def yerel(s):
        d = re.findall(r"(%\d+) = call ptr @kdl_bolge_olustur\(\)", s)
        if len(d) != 1 or s.count(f"@kdl_dizi_olustur(ptr {d[0]}, i32 4)") != 1:
            raise ValueError("Yerel çocuk dizisi değişti")
        return s.replace(f"@kdl_dizi_olustur(ptr {d[0]}, i32 4)", f"@cocuk245(ptr {d[0]})")

    for ad in ("ver", "degisken", "eger", "sonek", "blok_ic"):
        ir = govde(ir, "parse_"+ad, yerel)
    return ir + """
define internal ptr @cocuk245(ptr %bolge) {
entry:
  %d = call ptr @kdl_bolge_ayir(ptr %bolge, i64 48)
  %v = getelementptr i8, ptr %d, i64 32
  %n = getelementptr i8, ptr %d, i64 8
  %k = getelementptr i8, ptr %d, i64 12
  %e = getelementptr i8, ptr %d, i64 16
  %b = getelementptr i8, ptr %d, i64 24
  store ptr %v, ptr %d
  store i32 0, ptr %n
  store i32 4, ptr %k
  store i32 4, ptr %e
  store ptr %bolge, ptr %b
  ret ptr %d
}
"""


def aday(ir):
    ir = sayi(ir, "tam64_str", "", 64)
    ir = sayi(ir, "reg_str", "%", 32)
    return tur(agac(cocuklar(mangle(ir)), govde), govde)


def incele(d, ir):
    adlar = kur(d, ir)
    for ad, args in girdiler(d).items():
        veri = olc(d, adlar, args)
        print(ad, {e: topla(v) for e, v in veri.items()}, flush=True)


if __name__ == "__main__":
    d = Path(sys.argv[1])
    d.mkdir()
    ir = aday(metin(Path("build/codegen.ll")))
    yaz(d/"aday.ll", ir)
    incele(d, ir)
    subprocess.run(["clang", "-O2", "-flto", d/"aday.ll", "build/kdl_runtime_lto.o",
                    "-o", d/"aday"], check=True)
