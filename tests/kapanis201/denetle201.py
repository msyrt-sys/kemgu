"""Kısa kapı. Süre yerine çalışmış -O3 komutları ve davranış ölçülür."""
from pathlib import Path
import re
import subprocess as sp
import tempfile
from time import monotonic

from eslik import sinama
from olc import ISLER, KOK, bagla, hazirla, iyilestir, kimlik, sinirla, tanim, yaz
from lig import sayac

DERLEYICI = "build/kemgu"
# Lig sırası. tests/kapanis201/olc.py ile aynı 8 KiB, Clang 18 ARM64.
TAVAN = dict(zip(ISLER, (30000, 30000, 7500, 7500, 9000, 9500, 9500,
                          24000, 24000, 24000, 24000, 7500, 8500, 48000), strict=True))
KISA = """işlev katla(d: Dizi<tam32>, f: işlev(tam32) -> tam32) -> tam32 {
    değişken a = 0;
    için x: d { a = a + f(x); }
    ver a;
}
"""
CAGRI = "işlev tek(d: Dizi<tam32>) -> tam32 { ver katla(d, |x: tam32| x + 1); }"


def sekiller():
    yield "tek", KISA+CAGRI, True
    yield "yakalama", KISA+CAGRI.replace("ver katla", "değişken z=3; ver katla").replace("+ 1", "+ z"), False
    yield "çağrı", KISA+"işlev arttir201(x: tam32) -> tam32 { ver x+1; }"+CAGRI.replace("x + 1", "arttir201(x)"), False
    yield "blok", KISA+CAGRI.replace("x + 1", "{ ver x + 1; }"), False
    yield "takma ad", KISA.replace("için x", "değişken g = f; için x")+CAGRI, False
    yield "iki", KISA+CAGRI+CAGRI.replace("tek(", "iki("), False
    yield "özyineleme", KISA.replace("ver a;", "eğer a < 0 { ver katla(d,f); } ver a;")+CAGRI, False
    yield "büyük", KISA.replace("ver a;", "a = a + 1;"*8+"ver a;")+CAGRI, False
    yield "büyük ifade", KISA+CAGRI.replace("x + 1", "x"+" + 1"*12), False
    yield "gizli", KISA+CAGRI+"işlev giz(a: sabitsüre<tam32>) -> sabitsüre<tam32> { ver a; }", True   # D-1630: çağrısız kapanışta bariyer olamaz


def yapisal(d):
    p = d/"sekil.kem"
    for ad, kod, etkin in sekiller():
        yaz(p, kod)
        ir = sp.check_output([DERLEYICI, "--llvm", p], timeout=10).decode()
        assert ("$tek." in ir) == etkin, ad
        if etkin:
            assert "@kdl.alk.i32" in tanim(ir, "katla$tek.lambda_0")
            for mim in ("x86_64-none", "arm64"):
                y = sp.check_output([DERLEYICI, "--llvm", "--mimari", mim, p], timeout=10)
                assert b"$tek." not in y
        else:
            assert "extractvalue { ptr, ptr }" in tanim(ir, "katla"), ad
    print("Olumlu ve olumsuz çağrı biçimleri, iki çekirdek hedefi geçti")


def komutlar(d):
    ll = d/"lig.ll"
    ir = hazirla(d, DERLEYICI)
    assert len(re.findall(r"^define internal .*\$tek\.", ir, re.M)) == len(ISLER)
    yaz(ll, ir)
    opt = iyilestir(ll)
    for ad in ("indirgeme", "indirgeme_tam", "katla_sag", "harita_yerinde_tam", "harita", "say", "say_tam"):
        g = tanim(opt, kimlik("dizi."+ad))
        assert re.search(r"load <\d+ x i32>", g), ad
    yaz(ll, opt)
    exe = bagla(sayac(ll), KOK/"olcu.c", "-I"+str(d), "-I"+str(KOK))
    satirlar = sp.check_output([exe, "prova"], timeout=15).decode().splitlines()
    for satir, ad in zip(satirlar, ISLER, strict=True):
        isim, boy, _, _, sayi = satir.split()
        assert ad == isim and boy == "8192" and 0 < int(sayi) <= TAVAN[ad], satir
        print(ad, sayi, "/", TAVAN[ad])


if __name__ == "__main__":
    import resource
    basla = monotonic()
    # panik182.sh: Linux borusunda 0 da döküm yardımcısını başlatır.
    _, ust = resource.getrlimit(resource.RLIMIT_CORE)
    resource.setrlimit(resource.RLIMIT_CORE, (1 if ust else 0, ust))
    sinirla()
    with tempfile.TemporaryDirectory(dir="build", prefix="kapanis201-") as td:
        d = Path(td)
        yapisal(d)
        komutlar(d)
        sinama(d, DERLEYICI, boz=True)
    print(f"Kapanış 201 geçti, {monotonic()-basla:.2f} sn")
