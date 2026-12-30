"""Derleme ve zaman aşımını ret saymadan geçici masaüstü kopyasını boz."""
from pathlib import Path
from tempfile import TemporaryDirectory

from dosya import KAYNAK, degis, kos, oku

BOZ = {
    'sirala': ('dosya_once(g.ad,dizi_al(xs,j-ara).ad)', 'yanlış'),
    'd2000_ac': ('dizi_boyut(xs)>=2048', 'dizi_boyut(xs)>=1024'),
    'salt_yaz': ('a.sonuc== -30 { t.dosya.ileti="Bölüm salt okunur"', 'a.sonuc== -30 { t.dosya.ileti="Disk dolu"'),
    'dolu': ('a.sonuc== -28 { t.dosya.ileti="Disk dolu"', 'a.sonuc== -28 { t.dosya.ileti="Yer var"'),
    'ilerleme': ('". Biten "', '". Kalan "'),
}


def dene():
    s = oku(KAYNAK)
    for eski, yeni in BOZ.values():
        s = degis(s, eski, yeni)
    with TemporaryDirectory(dir='build', prefix='b281-') as td:
        hata = kos(Path(td).resolve(), s)
        assert set(BOZ) <= set(hata), hata
        print('KIRMIZI', *hata)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    dene()
