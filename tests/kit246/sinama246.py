"""Amaçlı bozmalarda yalnız yeni gövdeyi değiştir, sonucu bağımsız sına."""
import ctypes
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit237"))
from sinama import D, I, P, S, bagla, bolge, derle, es, hazirla, kaynak, kirmizi, lig, oku


def sayi(lib):
    oku = bagla(lib, "oku232", S, P, S)
    kesir = bagla(lib, "kesir232", ctypes.c_double, P, S)
    tam = bagla(lib, "tam246", S, P, ctypes.c_int64)
    kisa = bagla(lib, "kesirli64_kisa", S, P, ctypes.c_double)
    with bolge(lib) as b:
        for x in (0, -1, 2**63-1, -(2**63), 1000000000, -1000000001, 1234000056780099):
            es("dörtlü", tam(b, x), str(x).encode())
        for x in (1.5, 10.5, 100.25, 1000.125, 10000.25, 123456789.125, 12345678901234.5):
            es("basamak", kisa(b, x), str(x).encode())
        for i in range(100):
            for on in (b"1", b"-999", b"123456789", b"-123456789012"):
                s = on + f"{i:02}".encode()
                es("çift", oku(b, s), b"t"+s)
                s = on + b"." + f"{i:02}".encode()
                es("kesir", kesir(b, s).hex(), float(s).hex())
        for c in (b"/", b":", b"\xff"):
            for s in (b"1"+c+b"0", b"10"+c, b"1.0"+c, b"-0."+c):
                es("sınır", oku(b, s)[:1], b"h")
        for s in (b"-0.00", b"1.0", b"12.34", b"123.45e2", b"0.00000000000001"):
            es("kesir", kesir(b, s).hex(), float(s).hex())


def tablo(lib):
    kur = bagla(lib, "tablo_olustur", D, P, I)
    koy = bagla(lib, "tablo_koy", I, P, D, I, I)
    al = bagla(lib, "al232", ctypes.c_int64, P, D, I)
    var = bagla(lib, "tablo_var_mi", ctypes.c_bool, P, D, I)
    sil = bagla(lib, "tablo_sil", ctypes.c_bool, P, D, I)
    for k in (1, 3, 5, 15, 16, 17, 18, 19, 32, 33, 65):
        for bas in (0, k-1, k//2):
            with bolge(lib) as b:
                t = kur(b, k)
                yeni = kur(b, k*2)
                m = {}
                for i in range(k):
                    x = bas + (i-1)*k
                    es("ekle", koy(b, t, x, ~i), 1)
                    m[x] = ~i
                    es("değer", al(b, t, x), ~i)
                    es("üyelik", var(b, t, x), True)
                es("dolu", koy(b, t, bas+k*k, 42), -1)
                es("sil", sil(b, t, bas-k), True)
                del m[bas-k]
                for x, v in m.items():
                    es("güncelle", koy(b, t, x, v+1), 0)
                    es("taşı", koy(b, yeni, x, al(b, t, x)), 1)
                for a in (t, yeni):
                    for i in range(-1, k+1):
                        x = bas+i*k
                        es("üyelik", var(b, a, x), x in m)
                        es("değer", al(b, a, x), m[x]+1 if x in m else 2**32)


def metin(lib):
    noktalar = bagla(lib, "kod_noktalari", D, P, S)
    with bolge(lib) as b:
        for n in (0, 15, 16, 17, 31, 32, 63, 64, 65, 79, 80, 127, 128, 129, 511, 512):
            es("ASCII", oku(noktalar(b, b"a"*n)), [ord("a")]*n)
            for i in range(n):
                s = b"a"*i + bytes([255]) + b"b"*(n-i-1)
                es("karma", oku(noktalar(b, s)), list(map(ord, s.decode(errors="replace"))))
        for i in range(16):
            for harf in ("ç", "€", "🌍"):
                for s in (harf+"z"*(64+i), harf+"z"*48+harf+"z"*i):
                    es("kuyruk", oku(noktalar(b, s.encode())), list(map(ord, s)))


GRUP = {
    "metin": (metin, "", [
        ("karma", "vektor_min(blok) >= 0 { sınır", "doğru { sınır"),
        ("karma", "vektor_min(v) >= 0 { son", "doğru { son"),
        ("karma", "vektor_min(kuyruk) >= 0 { son", "doğru { son"),
        ("karma", "dene = sınır + 1;", "sınır = sınır + 1;"),
    ]),
    "dizi": (tablo, "", [
        ("değer", "ver değer(t[1 + k + bas]);", "ver değer(t[1 + bas]);"),
        ("değer", "değişken sıradaki = bas + 1;", "değişken sıradaki = bas + 2;"),
        ("değer", "değer(t[1 + k + sıradaki])", "değer(t[1 + sıradaki])"),
        ("değer", "sıradaki = sıradaki + 1;", "sıradaki = sıradaki + 2;"),
        ("üyelik", "durum == 1 ve t[1 + yuva]", "durum == 2 ve t[1 + yuva]"),
        ("üyelik", "eğer bas == 0 { ver -1; }", "ver -1;"),
    ]),
    "json": (sayi, "işlev tam246(x: tam64) -> metin { ver yaz(JsonDeger::Sayi(x)); }", [
        ("dörtlü", "d[i + 2] = çift[alt];", "d[i + 2] = çift[üst];"),
        ("basamak", "boy = boy + 4; }", "boy = boy + 5; }"),
        ("çift", "a * 10 + c) olarak tam64", "a * 9 + c) olarak tam64"),
        ("kesir", "m * 10 + (rakam olarak tam64)", "m * 10 + (0 olarak tam64)"),
        ("sınır", "(rakam olarak dtam32) > 9", "(rakam olarak dtam32) > 10"),
    ]),
}


def calistir():
    lig.sinirla()
    with tempfile.TemporaryDirectory(dir="build", prefix="kit246-") as td:
        d = Path(td)
        hazirla(d)
        for ad, (sina, ek, bozmalar) in GRUP.items():
            kod = kaynak(ad) + "\n" + ek
            sina(derle(d, ad, kod))
            print("EŞLİK", ad, flush=True)
            for i, (hedef, eski, yeni) in enumerate(bozmalar):
                if kod.count(eski) != 1 or eski == yeni:
                    raise ValueError((ad, hedef, eski, kod.count(eski)))
                bozuk = derle(d, f"{ad}_{i}", kod.replace(eski, yeni), True)
                kirmizi(hedef, sina, bozuk)


if __name__ == "__main__":
    calistir()
