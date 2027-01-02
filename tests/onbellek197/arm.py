"""ARM64 EL0, FAT32 ve farklı PID'ler arasında geçersiz kılma."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from arm_ramfb_kahin import kabuk_ac
from kapi import io, IMAJ
from kapali import simge
from ortak import anlik, hazirla, tutarli, veriler
from smp_kahin import bellek, sayac
from yas115 import Sayac


def oku(w, elf):
    iz = Sayac(w, IMAJ.with_suffix('.elf'))
    with kabuk_ac(w/'tek', IMAJ, dosyalar={'bin':elf, **veriler()},
                  ek=('-no-reboot',*iz.ek)) as (c,q,_):
        c.komut('baslat d bos /ev', b'')
        c.komut('sonuc', b'0\n')
        for ad, istek in (('kucuk',3),('buyuk',65),('dizin',1)):
            for sicak in (False,True):
                once = io(q)
                bas = iz.oku()
                c.komut('baslat d '+ad+' /ev', b'')
                komut = sum(iz.fark(bas).values())
                fark = io(q)-once
                c.komut('sonuc', b'0\n')
                print('ARM',ad,komut,dict(fark),flush=True)
                tavan = (18000000 if sicak else 52000000) if ad=='buyuk' else 3000000
                assert 0<komut<tavan
                if sicak:
                    assert not fark
                else:
                    assert 0<fark['rd_operations']<=istek
                    assert fark['rd_bytes']<={'kucuk':6144,'dizin':1536,'buyuk':1064960}[ad]


def dene(w, elf):
    oku(w, elf)
    with kabuk_ac(w/'q', IMAJ, dosyalar={'bin':elf, **veriler()},
                  ek=('-no-reboot','-smp','2')) as (c,q,_):
        assert len(q.call('query-cpus-fast'))==2
        h = sayac(q, w, simge(IMAJ, 'afd_onbellek'))
        def kos(ad):
            once = io(q)
            c.komut('baslat d '+ad+' /ev', b'')
            kod = c.komut('sonuc')
            fark = io(q)-once
            print(ad,kod,dict(fark),flush=True)
            assert kod==b'0\n'
            return fark
        tutarli(kos, lambda: anlik(lambda a,n: bellek(q,w,a,n), h))
        kos('bayat')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    os.environ['KEMGU_ARM_HIZ'] = 'tcg'
    with TemporaryDirectory(dir='build', prefix='a197-') as td:
        w = Path(td).resolve()
        dene(w, hazirla(w, True))
