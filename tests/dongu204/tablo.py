"""Beş bağımsız lig çıktısının ortancası. Sıra ve biçim eksilirse dur."""
from pathlib import Path
from statistics import median
import sys

from lig import ISLER, oku

BOY = (1, 8, 16, 64, 8192, 1048576)


def birlestir(yollar):
    tablo = {}
    for yol in yollar:
        satir = oku(yol).splitlines()[1:]
        assert len(satir) == len(ISLER)*len(BOY)
        for (ad, n), s in zip([(x.ad, b) for x in ISLER for b in BOY], satir, strict=True):
            isim, boy, c, k, oran, arm, x86 = s.split()
            assert (isim, int(boy)) == (ad, n)
            tablo.setdefault((ad,n), []).append((float(c), float(k), arm, x86))
    for anahtar, t in tablo.items():
        c, k, arm, x86 = zip(*t)
        assert len(t)==5 and len(set(arm))==len(set(x86))==1
        yield (*anahtar, median(c), median(k), arm[0], x86[0])


def yaz(eski, yeni):
    print("biçim", "öğe", "taban_ns", "C_ns", "KEMGU_ns", "C_yüzde", "ARM_SIMD", "x86_SIMD", "engel", sep="\t")
    for a,b in zip(birlestir(eski), birlestir(yeni), strict=True):
        assert a[:2]==b[:2]
        ad,n,c,k,arm,x86=b
        engel = "-"
        if c < 0.9*k:
            if ad == "ic_ice":
                engel = "satır denetimi"
            elif ad == "ters_yaz":
                engel = "ters kopya"
            elif ad.startswith(("uc_", "kopyala_", "iki_")) and ad != "iki_adim":
                engel = "çoklu başlık"
            elif n <= 64:
                engel = "kısa döngü"
            else:
                engel = "ölçüm farkı"
        print(ad,n,a[3],c,k,round(c*100/k,2),arm,x86,engel,sep="\t")


if __name__ == "__main__":
    assert len(sys.argv)==11
    yaz(sys.argv[1:6], sys.argv[6:])
