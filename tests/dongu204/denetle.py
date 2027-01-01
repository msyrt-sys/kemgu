"""Kısa kapı. Süre gürültüsü yerine iki hedefte döngü gövdesi ve yürütülen komutlar."""
from pathlib import Path
import re
import resource
import subprocess as sp
import tempfile
from time import monotonic

from eslik import DENEY, boz, dene
from lig import ISLER, kos, kur, oku, sinirla, vektor, yaz

# 8192 öğe, clang 18 -O3. Tavanları yenilemeden önce sayaç çıktısını incele.
TAVAN = {
    "iki_adim": 10000, "atla_iki": 36000, "alan_yaz": 60000,
    "ara": 82000, "ic_ice": 145000, "duz_matris": 17000,
    "tam8": 4500, "dtam8": 4500, "tam16": 8500, "tam64": 28000,
    "kesirli32": 15000, "kesirli64": 26000,
}


def olcum(d):
    arm, x86 = kur(d, "build/kemgu")
    for mim, sonuc, alt in (("ARM64", arm, 47), ("x86_64", x86, 37)):
        say = sum(map(vektor, sonuc.values()))
        assert say >= alt and vektor(sonuc["iki_adim"]), (mim, say)
        assert all(vektor(sonuc[ad]) for ad in ("topla_boy", "iki_yerel", "uc_param", "komsu"))
        for ad, g in sonuc.items():
            if ad.startswith("kesirli"):
                assert not re.search(r"\b(?:fast|reassoc)\b", g), ad
        print(mim, say, "vektör yükü veya yazması olan döngü")
    # İkinci hedefte nesne de üret, yalnız konak ikilisini çalıştır.
    sp.run(["clang", "-target", "x86_64-linux-gnu", "-O3", "-Wno-override-module",
            "-c", d/"lig.ll", "-o", d/"x86.o"], timeout=20, check=True)
    for x, satir in zip(ISLER, kos(d, True), strict=True):
        ad, n, _, _, say = satir
        tavan = TAVAN.get(ad, TAVAN.get(x.tur, 22500))
        assert ad == x.ad and n == "8192" and 0 < int(say) <= tavan, (satir,tavan)
        print(ad, say, "/", tavan)


def olumsuz(d):
    kod = oku(DENEY).split("işlev aktar204")[0]
    yol = d/"ornek.kem"
    for ad, s, izin in [
        ("sabit", kod, True),
        ("tek", kod.replace("i+2", "i+1"), False),
        ("parametre", kod.replace("i+2", "i+ilk"), False),
        ("eşit", kod.replace("iken i<", "iken i<="), False),
        ("çift atama", kod.replace("i=i+2", "i=i+1; i=i+2"), False),
        ("gizli", kod+"işlev giz(a: sabitsüre<tam32>) -> sabitsüre<tam32> { ver a; }", True),   # D-1630: sayaç ve başlık açıktır
        ("gerçekzamanlı", kod+"gerçekzamanlı işlev bir204() -> tam32 { ver 1; }", False),
    ]:
        yaz(yol, s)
        ir = sp.check_output(["build/kemgu", "--llvm", yol], timeout=15).decode()
        assert ("add nsw i32" in ir) == izin, ad
        if ad == "gerçekzamanlı":
            assert not re.search(r"icmp ne ptr %\d+, null", ir), ad
    yaz(yol, kod)
    for mim in ("arm64","x86_64-none"):
        ir = sp.check_output(["build/kemgu", "--llvm", "--mimari", mim, yol], timeout=15)
        assert b"add nsw" not in ir and b"@kdl.gen(" not in ir, mim


if __name__ == "__main__":
    bas = monotonic()
    # panik182.sh: Linux borusunda 0 da döküm yardımcısını başlatır.
    _, ust = resource.getrlimit(resource.RLIMIT_CORE)
    resource.setrlimit(resource.RLIMIT_CORE, (1 if ust else 0, ust))
    sinirla()
    with tempfile.TemporaryDirectory(dir="build", prefix="dongu204-") as td:
        d = Path(td)
        olcum(d)
        olumsuz(d)
        boz(d, dene(d, "build/kemgu"))
    print(f"Döngü 204 geçti, {monotonic()-bas:.2f} sn")
