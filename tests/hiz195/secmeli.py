"""İki seçmeli modülü yerel dizine kur ve dışarıdan çağır."""
from pathlib import Path
import subprocess as sp
import tempfile

from ortak import AYIKLA, KOK, bagla, derle, kaynak, oku, paralel, sinirla

ESKI = "(((h >> 7) & 33554431) % (boy / 16)) * 16"


def gruplu():
    s = kaynak("gruplu.kem.in", False)
    if s.count(ESKI) != 1:
        raise ValueError("Başlangıç hesabı değişmiş")
    return s.replace(ESKI, "grup_baslangic(h, boy)") + "\n" + oku(KOK / "grup.kem.in")


def kur(d):
    for ad, kaynak_kodu in (("gruplu", gruplu()), ("paralel", paralel())):
        (d / (ad + ".kem")).write_text(kaynak_kodu, encoding="utf-8", newline="")


def kos(d, ad, s):
    exe = bagla(derle(d, ad, s), *AYIKLA)
    return list(map(int, sp.check_output([exe], timeout=10).split()))


def dagilim(d):
    # 6 GiB'lık gerçek tabloyu ayırmadan, aynı ilk indis işlevini çalıştır.
    # python3 -c 'print(((715827882 + 15)//16)*16)'
    govde = """
işlev main() -> tam32 {
    için boy: [16, 272, 536870912, 536870928, 715827888] {
        değişken i = 0;
        iken i < 4096 {
            değişken x = i * 1664525 + 1013904223;
            yazdir_tam(grup_baslangic(grup_karma(x), boy));
            i = i + 1;
        }
    }
    ver 0;
}
"""
    bekle = []
    for boy in (16, 272, 2**29, 2**29+16, (715827882+15)//16*16):
        for i in range(4096):
            x = (i*1664525 + 1013904223) % 2**32
            h = ((x ^ (x >> 16))*1664525) % 2**32
            donen = ((h << 25) | (h >> 7)) % 2**32
            bekle.append(donen % (boy//16) * 16)
    s = gruplu()
    deger = kos(d, "indis", s+govde)
    ust = sum(i >= 2**29 for i in deger[-4096:])
    if deger != bekle or not ust:
        raise ValueError("Başlangıç grupları")
    eski = "alt + (ust << 25)"
    if s.count(eski) != 1 or kos(d, "dar", s.replace(eski, "alt")+govde) == bekle:
        raise ValueError("25 bit bozması")
    print("Gruplar", len(deger), "üst aralık", ust, "/ 4096, 25 bit KIRMIZI")


def dene(d):
    kur(d)
    dagilim(d)
    a = [i % 43 - 19 for i in range(8193)]
    bekle = []
    for i, x in enumerate(dict.fromkeys(a)):
        bekle.extend((x, 1 if i < 17 else -1))
    bekle.extend([0, 1, 88, 44])
    bekle.extend(x for x in a if x > 0)
    tablo = {}
    for x in set(a):
        y = x
        for _ in range(256):
            y = (y*y + 7 + 2**31) % 2**32 - 2**31
        tablo[x] = y
    b = [tablo[x] for x in a]
    bekle.extend([*b, sum(b), *a])
    if kos(d, "ithal", oku(KOK / "ithal.kem.in")) != bekle:
        raise ValueError("Seçmeli modül kâhini")
    print("İthalat", len(bekle), "sonuç birebir")


if __name__ == "__main__":
    sinirla()
    dizin = Path(tempfile.mkdtemp(dir="build", prefix="secmeli195-"))
    dene(dizin)
    print("Modüller", dizin)
