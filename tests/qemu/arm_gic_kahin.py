"""Gerçek ARM OS açılışında seçilen kesme denetleyicisini DTB ve QMP ile sınar."""
import argparse
import os
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from qemu_arm import komut, qemu_ac

from arm_dtb import dugumler, kok_reg
from bekle import qmp_baglan
from calisma_dizini import calisma_dizini
from dalga12_kahin import Qmp, wait_for
from smp_kahin import bellek, sayac, semboller


def dogrula(q, w, elf, surum, seri):
    simge = semboller(elf)
    dtb = sayac(q,w,simge['kdl_dtb_adres'])
    baslik = bellek(q,w,dtb,40)
    boy = int.from_bytes(baslik[4:8],'big')
    assert 40 <= boy <= 16*1024*1024, boy
    agac = dugumler(bellek(q,w,dtb,boy))
    uyumlu = b'arm,gic-v3' if surum == 3 else b'arm,cortex-a15-gic'
    gic, = [d for p,d in agac.items() if p.count('/')==1 and 'interrupt-controller' in d
            and uyumlu in d.get('compatible',b'').split(b'\0')]
    alan = kok_reg(agac,gic)
    tik = sayac(q,w,simge['kem_tik'])
    assert tik >= 3 and sayac(q,w,simge['kgic_surum'],4)==surum, (surum,tik)
    assert len(q.call('query-cpus-fast'))==1
    assert re.search(fr'^GIC v{surum}\b'.encode(),seri,re.M), seri[-300:]
    if surum == 3:
        rd = sayac(q,w,simge['kgic_bsp_rd'])
        assert any(a <= rd and rd+0x20000 <= a+n for a,n in alan[1:]), (rd,alan)
        assert sayac(q,w,rd+8)>>32 == 0
        # KEMGU-OS ARM L1 tabanı. MAIR AttrIndx 0, Device kimlik bloğu olmalı.
        for adres in (rd,rd+0x1ffff):
            d = sayac(q,w,0x45000000+(adres>>30)*8)
            assert d == (((adres>>30)<<30)|0x401), (adres,d)
        assert not sayac(q,w,rd+0x14,4)&6
    return tik


def kos(elf, seri, surum, secenekler, el2=False):
    if el2:
        from arm_zaman_kahin import seviye
        secenekler[secenekler.index('-M')+1] += ',virtualization=on'
        secenekler.append('-S')
    with calisma_dizini(prefix='arm-gic-',dir=Path('build')) as td:
        w=Path(td).resolve()
        # UNIX soketinin adını kısa tut, uzun worktree yollarında da çalışsın.
        sock=Path(os.path.relpath(w/'qmp'))
        with (w/'qemu.log').open('wb') as log:
            with qemu_ac([*secenekler,'-qmp',f'unix:{sock},server=on,wait=off','-no-reboot'],stdout=log,stderr=log) as p:
                with qmp_baglan(sock,p) as s, s.makefile('rwb',buffering=0) as f:
                    q=Qmp(f,f)
                    if el2:
                        assert seviye(q) == 2
                        q.call('cont')
                    wait_for(p,lambda:seri.exists() and seri.read_bytes().splitlines()[-1:]==[b'KEMGU KEM-OS OK'],seconds=12)
                    q.call('stop')
                    if el2:
                        assert seviye(q) == 1
                        print('ARM EL2 giriş, EL1 tam OS son satırı doğrulandı', flush=True)
                    tik=dogrula(q,w,elf,surum,seri.read_bytes())
                    print(f'ARM GICv{surum}: konuk DTB, QMP bellek ve {tik} zamanlayıcı kesmesi doğrulandı',flush=True)


if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--el2', action='store_true')
    a.add_argument('elf',type=Path)
    a.add_argument('seri',type=Path)
    a.add_argument('surum',type=int,choices=(2,3))
    a.add_argument('hiz', choices=('tcg', 'kvm', 'auto'))
    a.add_argument('komut',nargs=argparse.REMAINDER)
    v=a.parse_args()
    kos(v.elf.resolve(),v.seri.resolve(),v.surum,komut(v.komut, hiz=v.hiz, gic=v.surum), v.el2)
