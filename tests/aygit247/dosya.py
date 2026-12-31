"""Bağımsız imajdan, boş sektör önbelleği ve BPB'den başlayarak ölç."""
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from evre import D, olc, kur
from fat_yazici import fat_taban
from boz import reddet


def denetle(ad, yaz, islem, tur):
    assert yaz == (10 if ad == 'oku' else 6), ('sektör', ad, yaz)
    assert 0 < islem <= (87000 if ad == 'oku' else 34500)+850*tur, ('maliyet', ad, islem, tur)


def calistir(eski=False, tekrar=1):
    s = olc.kaynak('nvme')
    s = s[:s.index('işlev aktar238(')]+olc.oku(D/'dosya.kem.in')+s[s.index('işlev bm_calis('):]
    imaj = fat_taban()
    # İlk LFN alanında U+0131. Üst bayt atılırsa ASCII '1' olur.
    eski_ad = 'merha'.encode('utf-16le')
    assert imaj.count(eski_ad) == 1
    imaj = imaj.replace(eski_ad, 'merhı'.encode('utf-16le'))
    with TemporaryDirectory(dir='build', prefix='fat247-') as td:
        w = Path(td)
        tablo, aralik = olc.derle(w, 'nvme', eski, s, kur)
        olc.sayac(w, tablo, aralik)
        for _ in range(tekrar):
            olc.sifirla(w, tablo, 2)
            b = olc.calistir(w, olc.komut(w, 'nvme')+['-kernel', w/'k.elf'], imaj, b'BM_NVME OK FAT247')
            assert (w/'disk.img').read_bytes() == imaj
            io = re.findall(rb'SAY238\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)', b)
            assert len(io) == 2, b
            for ad, x, say in zip(('oku', 'liste'), olc.oku_sayac(w, tablo, 2), io):
                oku, yaz, tur, us = map(int, say)
                islem = sum(x.values())-x.get('bm_gc_olay_bekle', 0)
                if not eski:
                    denetle(ad, yaz, islem, tur)
                    reddet('sektör', denetle, ad, yaz+2, islem, tur)
                    reddet('maliyet', denetle, ad, yaz, islem+100000, tur)
                print(ad, islem, oku, yaz, tur, us, sep='\t')


if __name__ == '__main__':
    calistir('--taban' in sys.argv, 5)
