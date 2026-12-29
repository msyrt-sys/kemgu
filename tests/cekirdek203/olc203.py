"""Dalga 200 pencerelerinde TCG dağılımı ve dönüşümlü KVM/Linux ölçümü."""
from array import array
from pathlib import Path
import os
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from olc200 import IS, MASA, arm_olc, denetle, elfler, kaynak, linux, oku


def harita(w, elf, imaj):
    os.environ['KEMGU_ARM_HIZ']='tcg'
    v, sayi, _ = arm_olc(w/'tcg',elf,None,imaj,True,izle=True)
    denetle(v)
    nm = subprocess.check_output(['llvm-nm','-n',imaj.with_suffix('.elf')],text=True)
    islev = [(int(a,16),ad) for satir in nm.splitlines() if len(t:=satir.split())==3
             for a,tur,ad in [t] if tur in ('t','T') and not ad.startswith('$')]
    with (w/'say.bin').open('rb') as f:
        f.seek(4096)
        veri = array('I')
        veri.fromfile(f,64+3*2**20)
    assert veri[0]>0 and veri[24]>0
    okumalar = dict(zip(IS,veri[1:24:2],strict=True))
    print('PL011',okumalar,'dışarıda',sum(veri[:25:2]))
    for i,ad in enumerate(('pid','boru','cift')):
        def indis(adr):
            return 64+i*2**20+max(0,min(2**20,(adr-0x40080000)//4))
        tablo = [(sum(veri[indis(a):indis(b)]),isim)
                 for (a,isim),(b,_) in zip(islev,islev[1:])]
        print(ad,sorted(tablo,reverse=True)[:14])
    return sayi,okumalar


if __name__=='__main__':
    with TemporaryDirectory(dir='build', prefix='iz203-') as td:
        w=Path(td).resolve()
        elf=elfler(w,True,kaynak(True,oku(MASA)))
        for i,imaj in enumerate(sys.argv[1:]):
            d=w/str(i)
            d.mkdir()
            harita(d,elf,Path(imaj))
