"""Durmuş ARM64 konuğunda tek EL0 sürecinin adres alanı ve açık veri akışları."""
from struct import unpack

from dalga42_saglam_kahin import bos_baytlar
from smp_kahin import bellek, sayac


def tek_is(q, w, cekirdek):
    tablo = sayac(q, w, cekirdek['ael_isler'])
    r, = (r for r in unpack('<8Q', bellek(q, w, tablo, 64)) if r)
    return r


def acik_fd(q, w, r):
    return sum(sayac(q, w, r+160+16+i*48) == 1 for i in range(3, 16))


def kullanici_okuyucu(q, w, r):
    def oku(p):
        return sayac(q, w, p)

    # TTBR0 ve L1/L2/L3 üzerinden EL0'ın fiziksel sayfalarını oku.
    maske = 0x0000fffffffff000
    def veri(va, n):
        sonuc = bytearray()
        while n:
            pa = oku(r+8) & maske
            for kayma in (30, 21, 12):
                g = oku(pa+((va >> kayma) & 511)*8)
                assert g & 3 == 3, (va, kayma, g)
                pa = g & maske
            k = min(n, 4096-va%4096)
            sonuc.extend(bellek(q, w, pa+va%4096, k))
            va, n = va+k, n-k
        return sonuc
    return veri


def kullanici_canli(q, w, r, sim):
    veri = kullanici_okuyucu(q, w, r)
    bas = sim['__heap_start']
    son, serbest = (int.from_bytes(veri(sim[ad], 8), 'little') for ad in ('kem_bump', 'kem_bos'))
    assert bas < son <= sim['__heap_end']
    return son-bas-bos_baytlar(veri, bas, son, serbest)
