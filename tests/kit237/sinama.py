"""Geçici kitaplıklarda bağımsız çıktı ve tek taraflı bozma denetimi."""
import ctypes as c
from pathlib import Path
import subprocess as sp
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit232"))
from eslik import D, I, P, S, Fark, bagla, bolge, dizi, es, hazirla, kaynak, lig


def metin(lib):
    tekrar = bagla(lib, "tekrarla", S, P, S, I)
    liste = bagla(lib, "birlestir_liste", S, P, D, S)
    for kez in (-1, 0, 1, 8, 12, 15, 16, 17, 20, 32, 64, 128):
        for boy in (0, 63, 16383, 16384, 16385, 32768):
            with bolge(lib) as b:
                s = (b"abc\xff" * ((boy+3)//4))[:boy]
                es("katlama", tekrar(b, s, kez), s * kez)
    for n in (0, 1, 2, 3, 4, 5, 31, 63, 64, 65, 129):
        with bolge(lib) as b:
            l = [str(i).encode() if i % 3 else b"" for i in range(n)]
            for ay in (b"", b",", "ış".encode()):
                es("liste", liste(b, dizi(l, S), ay), ay.join(l))
    ara = bagla(lib, "ara232", I, P, S, S)
    sirala = bagla(lib, "sozluk_karsilastir", I, P, S, S)
    with bolge(lib) as b:
        for n in (4, 5, 16, 17, 127, 128, 129):
            desen = b"x" + b"a" * (n - 2) + b"y"
            for boy in (0, 15, 16, 17, 125, 128, 510, 512, 2048, 32768):
                on = b"z" * boy
                for s in (on, on + desen, on + b"x" + b"b"*(n-2) + b"y" + desen):
                    es("aday", ara(b, s, desen), s.find(desen))
        for on in (b"", b"a", b"ab", b"z"*65):
            for a, t in ((b"", b"z"), (b"a", b"\xff"), (b"\x80", b"\x7f"), (b"q", b"q")):
                es("sıra", sirala(b, on+a, on+t), (a > t) - (a < t))


def tablolar(lib):
    kur = bagla(lib, "tablo_olustur", D, P, I)
    koy = bagla(lib, "tablo_koy", I, P, D, I, I)
    al = bagla(lib, "al232", c.c_int64, P, D, I)
    sil = bagla(lib, "tablo_sil", c.c_bool, P, D, I)
    for k in (1, 2, 3, 5, 16, 17, 31, 32, 33, 64):
        for bas in (0, k-1):
            with bolge(lib) as b:
                t = kur(b, k)
                m = {}
                # Aynı kovada sarma, dolu tablo, mezartaşından sonra güncelleme.
                anahtarlar = [bas + k*i for i in range(-1, k)]
                for i, x in enumerate(anahtarlar):
                    es("yer", koy(b, t, x, ~i), int(i < k)*2-1)
                    if i < k:
                        m[x] = ~i
                    es("bul", al(b, t, x), m.get(x, 2**32))
                es("sil", sil(b, t, anahtarlar[0]), True)
                del m[anahtarlar[0]]
                for x in anahtarlar[1:]:
                    es("yer", koy(b, t, x, x), int(x not in m))
                    m[x] = x
                for x in anahtarlar:
                    es("bul", al(b, t, x), m.get(x, 2**32))


def sayilar(lib):
    ayr = bagla(lib, "oku232", S, P, S)
    kes = bagla(lib, "kesir232", c.c_double, P, S)
    with bolge(lib) as b:
        for n in range(1, 20):
            s = (b"1234567890"*2)[:n]
            for isaret in (b"", b"-"):
                v = isaret + s
                es("tam", ayr(b, v), b"t" + str(int(v)).encode())
                for i in range(n):
                    for hata in (b"/", b":", b"\xff"):
                        bozuk = isaret + s[:i] + hata + s[i+1:]
                        es("rakam", ayr(b, bozuk)[:1], b"h")
        for n in range(2, 20):
            s = (b"1234567890"*2)[:n]
            for i in range(1, n):
                v = s[:i] + b"." + s[i:]
                es("kesir", ayr(b, v), b"k")
                es("kesir", kes(b, v).hex(), float(v).hex())
        for x in (2**63-1, -(2**63), 0):
            v = str(x).encode()
            es("tam", ayr(b, v), b"t"+v)
        for v in (str(2**63).encode(), str(-2**63-1).encode(), b"-", b"01", b"1e-", b"-012345678"):
            es("sınır", ayr(b, v)[:1], b"h")


GRUP = {
    "json": (sayilar, [
        ("rakam", "vektor_min(v) < 48 veya vektor_max(v) > 57", "vektor_min(v) < 47 veya vektor_max(v) > 57"),
        ("rakam", "vektor_min(v) < 48 veya vektor_max(v) > 57", "vektor_min(v) < 48 veya vektor_max(v) > 58"),
        ("tam", "m = m * 100000000 + sekiz;", "m = m * 10000000 + sekiz;"),
        ("tam", "ja_sekiz(b, ilk + 8)", "ja_sekiz(b, ilk + 7)"),
        ("sınır", "son > 7 + (ilk olarak tam64)", "son > 8 + (ilk olarak tam64)"),
    ]),
    "dizi": (tablolar, [
        ("bul", "t[isaret + bas] = 1;", "t[isaret + bas] = 2;"),
        ("bul", "ikinci == 1 ve t[1 + yuva]", "ikinci == 1 ve t[yuva]"),
        ("yer", "iken say < k {", "iken say < k - 1 {"),
    ]),
    "metin": (metin, [
        ("aday", "değişken baş = aday;", "değişken baş = aday + 1;"),
        ("aday", "aday = metin_ilk_aday(d, p[0], p[m - 1], m);",
         "aday = metin_ilk_aday(d, p[0], p[0], m);"),
        ("sıra", "ilk != öteki {", "ilk == öteki {"),
        ("sıra", "ikinci != diğer {", "ikinci == diğer {"),
        ("katlama", "n >= 16 ve (n & (n - 1)) == 0 {\n            ver metin_dortlu(s, n);",
         "n >= 16 ve (n & (n - 1)) == 0 {\n            ver metin_dortlu(s, n / 2);"),
        ("liste", "r = metin_birlestir(r, p);", 'r = metin_birlestir(r, "");'),
    ]),
}


def dene(d, ad, kod, sinama, boz=False):
    ll = lig.derle(d, ad, kod)
    so = ll.with_suffix(".so")
    sp.run(["clang", "-O1" if boz else "-O3", "-fPIC", "-shared",
            "-Wno-override-module", ll, d/"rt.o", "-lm", "-o", so],
           check=True, timeout=20)
    sinama(c.CDLL(str(so.resolve())))


def kirmizi(ad, islem, *args):
    try:
        islem(*args)
    except Fark as f:
        if f.args[0] != ad:
            raise
        print("KIRMIZI", ad, flush=True)
        return
    raise ValueError("Sessiz bozma " + ad)


def calistir():
    lig.sinirla()
    with tempfile.TemporaryDirectory(dir="build", prefix="kit237-") as td:
        d = Path(td)
        hazirla(d)
        for ad, (sina, bozmalar) in GRUP.items():
            kod = kaynak(ad)
            dene(d, ad, kod, sina)
            print("EŞLİK", ad, flush=True)
            for i, (hedef, eski, yeni) in enumerate(bozmalar):
                if kod.count(eski) != 1 or eski == yeni:
                    raise ValueError((ad, hedef, eski))
                kirmizi(hedef, dene, d, f"{ad}_{i}", kod.replace(eski, yeni), sina, True)


if __name__ == "__main__":
    calistir()
