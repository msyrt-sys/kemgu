"""Geçici kitaplıklarda bağımsız çıktı ve tek taraflı bozma denetimi."""
import ctypes as c
import re
from pathlib import Path
import subprocess as sp
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit232"))
from eslik import D, I, P, S, Fark, bagla, bolge, dizi, es, hazirla, kaynak, lig, oku


def metin(lib):
    tekrar = bagla(lib, "tekrarla", S, P, S, I)
    liste = bagla(lib, "birlestir_liste", S, P, D, S)
    for kez in (-1, 0, 1, 8, 12, 15, 16, 17, 20, 32, 64, 128):
        for boy in (0, 63, 16383, 16384, 16385, 32768):
            with bolge(lib) as b:
                s = (b"abc\xff" * ((boy+3)//4))[:boy]
                es("katlama", tekrar(b, s, kez), s * kez)
    for n in (0, 1, 2, 3, 4, 5, 31, 63, 64, 65, 127, 128, 129):
        with bolge(lib) as b:
            l = [str(i).encode() if i % 3 else b"" for i in range(n)]
            for ay in (b"", b",", "ış".encode()):
                es("liste", liste(b, dizi(l, S), ay), ay.join(l))
                for boy in (15, 16, 17, 128):
                    uzun = [b"u" * boy for _ in range(n)]
                    es("liste", liste(b, dizi(uzun, S), ay), ay.join(uzun))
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
    tek = bagla(lib, "tek232", D, P, D)
    with bolge(lib) as b:
        for n in (63, 64, 65, 66, 511, 512, 513, 519, 1024):
            for x in ([1]*n, list(range(n)), [i % 13 for i in range(n)]):
                es("altılı", oku(tek(b, dizi(x))), list(dict.fromkeys(x)))
        # Her ikilinin tek tekrar olduğu ilk grup, sonra önceki gruba dönüş.
        for j in range(6):
            for i in range(j):
                x = list(range(66))
                x[j] = x[i]
                es("altılı", oku(tek(b, dizi(x))), list(dict.fromkeys(x)))
            x = list(range(65))
            x[6+j] = x[0]
            es("altılı", oku(tek(b, dizi(x))), list(dict.fromkeys(x)))
    kur = bagla(lib, "tablo_olustur", D, P, I)
    koy = bagla(lib, "tablo_koy", I, P, D, I, I)
    al = bagla(lib, "al232", c.c_int64, P, D, I)
    # Değer okuma ve üyelik artık farklı ilk yoklamalar yapıyor.
    var = bagla(lib, "tablo_var_mi", c.c_bool, P, D, I)
    sil = bagla(lib, "tablo_sil", c.c_bool, P, D, I)
    for k in (1, 2, 3, 5, 16, 17, 31, 32, 33, 64):
        for bas in (0, k-1):
            with bolge(lib) as b:
                t = kur(b, k)
                m = {}
                # Aynı kovada sarma, dolu tablo, mezartaşından sonra güncelleme.
                anahtarlar = [bas + k*i for i in range(-1, k)]
                for i, x in enumerate(anahtarlar):
                    es("yer", koy(b, t, x, ~i), 1 if i < k else -1)
                    if i < k:
                        m[x] = ~i
                    es("bul", al(b, t, x), m.get(x, 2**32))
                    es("bul", var(b, t, x), x in m)
                es("sil", sil(b, t, anahtarlar[0]), True)
                del m[anahtarlar[0]]
                for x in anahtarlar[1:]:
                    es("yer", koy(b, t, x, x), int(x not in m))
                    m[x] = x
                for x in anahtarlar:
                    es("bul", al(b, t, x), m.get(x, 2**32))
                    es("bul", var(b, t, x), x in m)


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


def uc_boy(libler, dosya):
    # Lig 215'ten bağımsız olarak sıralamayı, baytları ve satırları da karşılaştır.
    tek = bagla(libler["dizi"], "tek232", D, P, D)
    buyuk = bagla(libler["metin"], "buyukharf", S, P, S)
    kod = bagla(libler["metin"], "kod_noktalari", D, P, S)
    ayr = bagla(libler["json"], "oku232", S, P, S)
    satir = bagla(libler["dosya"], "satir232", D, P, S)
    for n in (64, 2048, 32768):
        with bolge(libler["dizi"]) as b:
            x = [((i*i + 3*i) % 601)-300 for i in range(n//4)]
            es("küme", oku(tek(b, dizi(x))), list(dict.fromkeys(x)))
        with bolge(libler["metin"]) as b:
            for t in ("IimN-az", "aİıÇç", "ç🌍x"):
                s = (t*n)[:n]
                es("kod", oku(kod(b, s.encode())), list(map(ord, s)))
                if t.isascii():
                    es("harf", buyuk(b, s.encode()), s.replace("i", "İ").upper().encode())
        with bolge(libler["json"]) as b:
            s = b"a"*(n-2)
            es("dizgi", ayr(b, b'"'+s+b'"'), b"m"+s)
            es("denetim", ayr(b, b'"'+s[:-1]+b'\t"')[:1], b"h")
        with bolge(libler["dosya"]) as b:
            s = (b"\ncd\r\nef\n" * (n//8))
            dosya.write_bytes(s)
            es("satır", oku(satir(b, bytes(dosya)), S), s.splitlines()+[b"tamam"])
            dosya.write_bytes(s[:-1]+b"\0")
            es("NUL", oku(satir(b, bytes(dosya)), S), [b"hata", b"dosyada NUL bayti var"])


def desenler(lib):
    ara = bagla(lib, "esle187", S, P, S, S)
    for i in range(128):
        with bolge(lib) as b:
            for desen, son in ((b"Z[0-9]{2}", b"Z31"), (b"a[b-d]x", b"adx")):
                for on in (b"!", b"Z" if desen.startswith(b"Z") else b"a"):
                    s = b"!"*i + on + son + b"!" * (190-i)
                    m = re.search(desen, s)
                    es("maske", ara(b, s, desen), f"{m.start()},{len(m[0])}".encode())
    with bolge(lib) as b:
        for n in (64, 2048, 32768):
            s = b"-"*n
            es("maske", ara(b, s, b"Z[0-9]{2}"), b"-")
            es("maske", ara(b, s[:-1]+b"Z45", b"Z[0-9]{2}"), f"{n-1},3".encode())


GRUP = {
    "regex": (desenler, [
        ("maske", "vektor_alt(m) | vektor_ust(m)", "vektor_alt(m)"),
        ("maske", "değişken parça = a;", "değişken parça = e;"),
        *[("maske", f"(maske & {n}) == 0", f"(maske & {n}) >= 0") for n in (255, 15, 3, 1)],
    ]),
    "json": (sayilar, [
        ("rakam", "vektor_min(blok) < 48 veya vektor_max(blok) > 57", "vektor_min(blok) < 47 veya vektor_max(blok) > 57"),
        ("rakam", "vektor_min(blok) < 48 veya vektor_max(blok) > 57", "vektor_min(blok) < 48 veya vektor_max(blok) > 58"),
        ("tam", "m = m * 100000000 + sekiz;", "m = m * 10000000 + sekiz;"),
        ("tam", "ja_sekiz(b, ilk + 8)", "ja_sekiz(b, ilk + 7)"),
        ("sınır", "son > 7 + (ilk olarak tam64)", "son > 8 + (ilk olarak tam64)"),
    ]),
    "dizi": (tablolar, [
        ("bul", "t[isaret + bas] = 1;", "t[isaret + bas] = 2;"),
        ("bul", "ikinci == 1 ve t[1 + yuva]", "ikinci == 1 ve t[yuva]"),
        ("yer", "iken say < k {", "iken say < k - 1 {"),
        ("altılı", "xs[i] == a5", "xs[i] != a5"),
        *[("altılı", f"h{j} = h{j} + 1;", f"h{j} = 0;") for j in range(6)],
        *[("altılı", f"ve değil (a{i} == a{j})", "") for j in range(6) for i in range(j)],
    ]),
    "metin": (metin, [
        ("aday", "değişken baş = aday;", "değişken baş = aday + 1;"),
        ("aday", "aday = metin_ilk_aday(d, p[0], p[m - 1], m);",
         "aday = metin_ilk_aday(d, p[0], p[0], m);"),
        ("sıra", "ilk != öteki {", "ilk == öteki {"),
        ("sıra", "ikinci != diğer {", "ikinci == diğer {"),
        ("liste", "r = metin_birlestir(r, p);", 'r = metin_birlestir(r, "");'),
    ]),
}


def derle(d, ad, kod, boz=False):
    ll = lig.derle(d, ad, kod)
    so = ll.with_suffix(".so")
    sp.run(["clang", "-O1" if boz else "-O3", "-fPIC", "-shared",
            "-Wno-override-module", ll, d/"rt.o", "-lm", "-o", so],
           check=True, timeout=20)
    return c.CDLL(str(so.resolve()))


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
        libler = {}
        for ad, (sina, bozmalar) in GRUP.items():
            if ad == "regex":
                kod = lig.kaynak(ad, False) + "\n" + lig.oku("tests/hiz187/regex.kem.in")
            else:
                kod = kaynak(ad)
            libler[ad] = derle(d, ad, kod)
            sina(libler[ad])
            print("EŞLİK", ad, flush=True)
            for i, (hedef, eski, yeni) in enumerate(bozmalar):
                if kod.count(eski) != 1 or eski == yeni:
                    raise ValueError((ad, hedef, eski))
                bozuk = derle(d, f"{ad}_{i}", kod.replace(eski, yeni), True)
                kirmizi(hedef, sina, bozuk)

        libler["dosya"] = derle(d, "dosya", kaynak("dosya"))
        uc_boy(libler, d/"satir")
        print("EŞLİK 64 / 2048 / 32768", flush=True)


if __name__ == "__main__":
    calistir()
