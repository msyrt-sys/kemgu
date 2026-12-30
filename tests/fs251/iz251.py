"""Konuktan alınan bütün imajları ve her ara yazmayı karşılaştır."""
import hashlib
from pathlib import Path
import struct
import subprocess as sp
import sys
from collections import Counter
from olc251 import TemporaryDirectory, derle, kos, ext2, fat32
from kahin import icerik


def olaylar(p, ex, fa):
    veri = p.read_bytes()
    i = 0
    say = Counter()
    diskler = {0x44000000:bytearray(ex.read_bytes()),0x4c000000:bytearray(fa.read_bytes())}
    sira = hashlib.sha256()
    while i < len(veri):
        assert i+8 <= len(veri)
        a, n = struct.unpack_from('<II',veri,i)
        i += 8
        taban = 0x44000000 if a < 0x4c000000 else 0x4c000000
        o = a-taban
        # Kısa kapıda e2fsprogs sürümünden bağımsız aygıt, sıra ve boy.
        sira.update(struct.pack('<II', taban, n))
        d = diskler[taban]
        assert 0 <= o <= len(d)-n and i+n <= len(veri) and n%512==0
        if not n:
            assert o == 0
        else:
            d[o:o+n] = veri[i:i+n]
        i += n
        say[('ext2' if taban==0x44000000 else 'fat')+('Y' if n else 'F')] += 1
    for a, ad in zip(diskler,('ext2','sektor')):
        assert diskler[a] == (p.parent/(ad+'.son')).read_bytes(), ad
    assert len(say)==4
    return say, sira.hexdigest()


def esle(adet, tur):
    with TemporaryDirectory(dir='build',prefix='iz251-') as td:
        w = Path(td)
        ex, fa = ext2(w), fat32(w)
        for eski in (True,False):
            derle(w/str(int(eski)), eski, yuk='iz')
        toplam = Counter()
        for i in range(tur):
            tohum = 251+i*5000
            for kip in ('1','0'):
                kos(w/kip,ex,fa,None,tohum,adet)
            for ad in ('ext2.son','fat.son','sektor.son','iz.son'):
                sp.run(['cmp', w/'1'/ad, w/'0'/ad],check=True)
            say, sira = olaylar(w/'0/iz.son',ex,fa)
            say.update(icerik(w/'0',tohum,adet))
            print(tohum,adet,say,sira,flush=True)
            toplam.update(say)
        print('IZ251 OK',adet*tur,toplam)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    esle(1000,50) if '--uzun' in sys.argv else esle(100,1)
