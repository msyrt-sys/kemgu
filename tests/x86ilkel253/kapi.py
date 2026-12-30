"""Yalnız x86 QEMU. Geçici nesneler, TCG komut bütçesi ve bağımsız RAM deneyi."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic

from olc import ADLAR, BOYLAR, kaynak, konuk, kur, olc, sayac_kur


def denetle(v):
    i = BOYLAR.index(4096)*len(ADLAR)
    # Genel yordamlar 4 KiB, ardından dört sayfa işlemi ve AP gidiş dönüşü.
    olcum = v[i:i+len(ADLAR)] + v[-5:]
    sinir = [600, 600, 600, 3200, 600, 11000, 11000, 1800, 540, 1150, 3600, 51]
    assert len(v) == len(BOYLAR)*len(ADLAR)+5 and min(v)>0
    assert len(olcum) == len(sinir)
    for n, tavan in zip(olcum, sinir):
        assert n <= tavan, (olcum, sinir)
    return olcum


def yazmac(asm):
    yasak = ('%xmm', '%ymm', '%zmm', '\tstd', '%mm', '%st(')
    assert not any(ad in asm for ad in yasak)


def kapi():
    bas = monotonic()
    with TemporaryDirectory(dir='build', prefix='ilkel253-') as t:
        w = Path(t).resolve()
        sayac_kur(w)
        v = olc(w, True)
        deger = denetle(v)
        bozuk = 0
        for i in [*range(BOYLAR.index(4096)*len(ADLAR), (BOYLAR.index(4096)+1)*len(ADLAR)),
                  *range(-5, 0)]:
            hata = v.copy()
            hata[i] *= 2
            try:
                denetle(hata)
            except AssertionError:
                bozuk += 1
        assert bozuk == len(deger)
        # Zaman diliminde yalnız tam sayı yazmaçları kullanılabilir.
        asm = subprocess.check_output(['llvm-objdump', '-d', '--no-show-raw-insn',
                                       w/'ilkel.o'], text=True)
        yazmac(asm)
        for ek in ('\tstd', 'pxor %xmm1, %xmm1'):
            try:
                yazmac(asm+ek)
            except AssertionError:
                bozuk += 1
        assert bozuk == len(deger)+2
        kur(w, True, kaynak(True), '-DESLIK')
        konuk(w, True, b'ES253 200000')
        print('X86ILKEL253 OK 200000 tur, 4096 hiza, 2 boş sayfa, LAPIC ve AP,',
              bozuk, 'bozma, komutlar', deger, round(monotonic()-bas, 2), 'sn')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    kapi()
