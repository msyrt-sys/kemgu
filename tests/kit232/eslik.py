"""Python'un sözlük, dizgi, bayt ve JSON işlemleri ile bağımsız eşlik."""
from contextlib import contextmanager
import ctypes as c
import json
from pathlib import Path
import random
import subprocess as sp
import tempfile

from kiyas import lig

# Yalnız C çağrı sınırında seçenekleri aç ve genel türleri somutlaştır.
KOD = {
    "dizi": ("temel/denetli sirali dizi eslem tablo", """
işlev tek232(x: Dizi<tam32>) -> Dizi<tam32> { ver benzersiz(x); }
işlev bir232(x: Dizi<metin>, y: Dizi<metin>) -> Dizi<metin> { ver birlesim(x,y); }
işlev bul232(x: Dizi<tam32>, y: Dizi<tam32>, k: tam32) -> tam32 {
    ver eslem_bul_ya_da(x,y,k,-1);
}
işlev al232(t: Dizi<tam32>, k: tam32) -> tam64 {
    eşleş tablo_bul(t,k) { değer(z) => { ver z olarak tam64; } hiç => { ver 4294967296; } }
    ver -1;
}
"""),
    "metin": ("metin", """
işlev ara232(s: metin, a: metin) -> tam32 {
    eşleş indeks(s,a) { değer(i) => { ver i; } hiç => { ver -1; } }
    ver -2;
}
"""),
    "json": ("json", """
işlev oku232(s: metin) -> metin {
    eşleş json_ayristir(s) {
        tamam(q) => {
            eşleş q {
                JsonDeger::Sayi(t) => { ver metin_birlestir("t",tam_metin(t)); }
                JsonDeger::Metin(m) => { ver metin_birlestir("m",m); }
                JsonDeger::Ondalik(x) => { ver "k"; }
                _ => { ver "?"; }
            }
        }
        hata(h) => { ver metin_birlestir("h",h); }
    }
    ver "";
}
işlev kesir232(s: metin) -> kesirli64 {
    eşleş json_ayristir(s) {
        tamam(q) => { eşleş q { JsonDeger::Ondalik(x) => { ver x; } _ => {} } }
        hata(h) => {}
    }
    ver 0.0;
}
"""),
    "dosya": ("dosya", """
işlev satir232(p: metin) -> Dizi<metin> {
    eşleş oku_satirlar(p) {
        tamam(l) => { dizi_ekle(l,"tamam"); ver l; }
        hata(h) => { ver ["hata",h]; }
    }
    ver [];
}
"""),
}

P, I, S = c.c_void_p, c.c_int32, c.c_char_p


class Dizi(c.Structure):
    _fields_ = [("veri", P), ("n", I), ("kap", I), ("en", I), ("bolge", P)]


D = c.POINTER(Dizi)


def dizi(liste, tip=I):
    n = len(liste)
    depo = (tip * n)(*liste)
    return Dizi(c.cast(depo, P), n, n, c.sizeof(tip), None)


def oku(d, tip=I):
    a = d.contents
    if not 0 <= a.n <= a.kap or a.en != c.sizeof(tip):
        raise ValueError("Geçersiz dizi başlığı")
    return c.cast(a.veri, c.POINTER(tip))[:a.n]


def bagla(lib, ad, sonuc, *girdi):
    f = getattr(lib, ad)
    f.argtypes = girdi
    f.restype = sonuc
    return f


@contextmanager
def bolge(lib):
    b = bagla(lib, "kdl_bolge_olustur", P)()
    try:
        yield b
    finally:
        bagla(lib, "kdl_bolge_serbest", None, P)(b)


class Fark(Exception):
    pass


def es(ad, gercek, beklenen):
    if gercek != beklenen:
        raise Fark(ad, str(gercek)[:120], str(beklenen)[:120])


def diziler(lib, r, tur, yol):
    tek = bagla(lib, "tek232", D, P, D)
    bir = bagla(lib, "bir232", D, P, D, D)
    bul = bagla(lib, "bul232", I, P, D, D, I)
    ac = bagla(lib, "tablo_olustur", D, P, I)
    koy = bagla(lib, "tablo_koy", I, P, D, I, I)
    al = bagla(lib, "al232", c.c_int64, P, D, I)
    sil = bagla(lib, "tablo_sil", c.c_bool, P, D, I)
    for j in range(tur):
        with bolge(lib) as b:
            n = [0, 1, 2, 3, 15, 16, 17, 18, 19, 513, 1025][j % 11]
            x = [r.randrange(-30, 30) for _ in range(n)]
            if j % 5 == 0:
                x = list(range(n))
            if j % 7 == 0 and n >= 3:
                x[:3] = [-9, -9, -9]
            if j == 6:
                x[:3] = [7, 8, 7]
            y = list(range(n))
            a, v = dizi(x), dizi(y)
            es("küme", oku(tek(b, a)), list(dict.fromkeys(x)))
            es("girdi", oku(c.pointer(a)), x)
            for k in [-1, -9, n, *x[-2:]]:
                es("eşlem", bul(b, a, v, k), x.index(k) if k in x else -1)
            z = [str(i).encode() for i in x[:65]]
            es("birleşim", oku(bir(b, dizi(z[:7], S), dizi(z[7:], S)), S), list(dict.fromkeys(z)))
            kap = [0, 1, 3, 4, 15, 16, 17, 32, 64, 127][j % 10]
            t, m = ac(b, kap), {}
            kap = max(1, kap)
            es("kur", oku(t), [kap] + [0]*(3*kap))
            for i in range(2*kap+8):
                k = ([-2**31, 2**31-1, -1, -1-kap, -1-2*kap][i] if i < 5
                     else r.randrange(-kap, kap))
                if i % 4 == 3:
                    es("sil", sil(b, t, k), k in m)
                    m.pop(k, None)
                else:
                    kod = 0 if k in m else (1 if len(m) < kap else -1)
                    es("koy", koy(b, t, k, i), kod)
                    if kod >= 0:
                        m[k] = i
                    if i == 0:
                        es("kova", oku(t)[1+k % kap], k)
                es("bul", al(b, t, k), m.get(k, 2**32))
            for k, deger in m.items():
                es("bul", al(b, t, k), deger)


def metinler(lib, r, tur, yol):
    tekrar = bagla(lib, "tekrarla", S, P, S, I)
    liste = bagla(lib, "birlestir_liste", S, P, D, S)
    sozluk = bagla(lib, "sozluk_karsilastir", I, P, S, S)
    ara = bagla(lib, "ara232", I, P, S, S)
    say = bagla(lib, "say", I, P, S, S)
    with bolge(lib) as b:
        es("indeks", ara(b, b"a"*60+b"sonu", b"sonu"), 60)
    for j in range(tur):
        with bolge(lib) as b:
            n = [0, 1, 2, 15, 16, 31, 32, 64, 126, 127, 128, 129, 256, 4096, 4097][j % 15]
            s = bytes(r.choices([1, 65, 66, 97, 128, 255], k=n))
            adet = [-1, 0, 1, 2, 4, 8, 12, 16, 28, 32, 47][j % 11]
            es("tekrar", tekrar(b, s, adet), s*adet)
            l = [s[:r.randrange(n+1)] for _ in range([0, 1, 2, 3, 4, 8, 64, 65][j % 8])]
            ay = [b"", b",", "İ".encode()][j % 3]
            es("liste", liste(b, dizi(l, S), ay), ay.join(l))
            for t in (s, s[:1]+b"z", s[:-1], s+b"x", b"", b"a"*7, s[-5:], s[15:26]):
                es("sözlük", sozluk(b, s, t), (s > t)-(s < t))
                es("indeks", ara(b, s, t), s.find(t))
                if len(t) >= 4:
                    es("sayı", say(b, s, t), s.count(t))


def sayilar(lib, r, tur, yol):
    ayr = bagla(lib, "oku232", S, P, S)
    kes = bagla(lib, "kesir232", c.c_double, P, S)
    with bolge(lib) as b:
        for n in (17, 64):
            es("denetim", ayr(b, b'"'+b"x"*(n-1)+b'\t"')[:1], b"h")
        for s in ["-", "01", "-00", "3.", "2e-", "0x", "1.0x", "9"*18+"x",
                  str(2**63), str(-2**63-1), "00"+"9"*17]:
            yanit = ayr(b, s.encode())
            es("red", yanit[:1], b"h")
        for x in (0, -1, 2**63-1, -2**63):
            es("tam", ayr(b, str(x).encode()), b"t"+str(x).encode())
        for j in range(tur):
            x = r.randrange(10**(1+j % 19))
            x = min(x, 2**63-1)
            s = ("-" if j % 2 else "")+str(x)
            es("tam", ayr(b, s.encode()), b"t"+str(json.loads(s)).encode())
            s = ("-" if j % 2 else "")+str(j)+"."+str(r.randrange(1000000))
            es("kesir", ayr(b, s.encode()), b"k")
            es("değer", kes(b, s.encode()).hex(), json.loads(s).hex())
            n = [15, 16, 17, 31, 62, 63, 64, 65, 127, 128, 129, 2048][j % 12]
            t = "".join(r.choices("ab yz", k=n))
            for i in (0, n-1, r.randrange(n)):
                s = ('"'+t[:i]+"\t"+t[i+1:]+'"').encode()
                es("denetim", ayr(b, s)[:1], b"h")
            for u in [t, t[:-1]+"\n", t[:15]+'"'+"ş"+t[16:]]:
                s = json.dumps(u, ensure_ascii=False).encode()
                es("dizgi", ayr(b, s), b"m"+u.encode())


def dosyalar(lib, r, tur, yol):
    satir = bagla(lib, "satir232", D, P, S)
    for j in range(tur):
        with bolge(lib) as b:
            n = [0, 1, 15, 16, 17, 64, 255, 256, 513, 65537][j % 10]
            s = bytes(r.choices([10, 13, 65, 252, 66], k=n))
            if j % 3 == 1 and n:
                i = r.randrange(n)
                s = s[:i]+b"\0"+s[i+1:]
            yol.write_bytes(s)
            *l, son = s.split(b"\n")
            bek = [x.removesuffix(b"\r") for x in l]+[son][:len(son)]+[b"tamam"]  # [D-1781] LF'siz CR veridir
            if b"\0" in s:
                bek = [b"hata", b"dosyada NUL bayti var"]
            es("satır", oku(satir(b, bytes(yol)), S), bek)


SINAMA = {"dizi": diziler, "metin": metinler, "json": sayilar, "dosya": dosyalar}


def kaynak(ad):
    moduller, ek = KOD[ad]
    return "\n".join(lig.kaynak(m, False) for m in moduller.split()) + "\n" + ek


def hazirla(d):
    sp.run(["clang", "-O2", "-fPIC", "-c", "runtime/kdl_runtime.c", "-o", d/"rt.o"],
           check=True, timeout=20)


def dene(d, ad, kod, tur=256, boz=False):
    ll = lig.derle(d, ad, kod)
    so = ll.with_suffix(".so")
    import nesne267
    nesne267.bagla(["-O1" if boz else "-O3", "-fPIC", "-shared", "-Wno-override-module",
                     ll, d/"rt.o", "-lm"], so, 25)
    SINAMA[ad.split("_")[0]](c.CDLL(str(so.resolve())), random.Random(232), tur, d/"satırlar")
    print(ad, tur, "tur geçti", flush=True)
    return ll


if __name__ == "__main__":
    lig.sinirla()
    with tempfile.TemporaryDirectory(dir="build", prefix="eslik232-") as tmp:
        d = Path(tmp)
        hazirla(d)
        for ad in KOD:
            dene(d, ad, kaynak(ad))
