"""ARM64 EL0, FAT32 ve farklı PID'ler arasında geçersiz kılma."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from arm_ramfb_kahin import kabuk_ac
from kapi import io, IMAJ
from kapali import simge
from ortak import anlik, hazirla, tutarli, veriler
from smp_kahin import bellek, sayac


def dene(w, elf):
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


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    os.environ['KEMGU_ARM_HIZ'] = 'tcg'
    with TemporaryDirectory(dir='build', prefix='a197-') as td:
        w = Path(td).resolve()
        dene(w, hazirla(w, True))
