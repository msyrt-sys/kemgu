"""Zaman ölçümünde reaped ve yetim alt süreçleri kullanıcı CPU süresinde ayır."""
import os
from pathlib import Path
import re
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot
from surec_elf import derle
from surec_imaj import imajlar


def sure(c,komut):
    pid=c.sayi('kxs_pid_son')+1
    sonuc=[]
    def karsilastir(veri):
        m=re.fullmatch(fr'\[agacden.elf pid={pid} cikis=0\]\n'
                       r'ZAMAN GERCEK_US (\d+) KULLANICI_US (\d+)\n',veri.decode())
        assert m,veri
        sonuc.extend(map(int,m.groups()))
    c.run(komut,karsilastir)
    c.run('echo $?',b'0\n')
    return tuple(sonuc)


def kos(w):
    elf=w/'agacden.elf'
    derle(os.environ['SUREC_KAHIN_DERLEYICI'],Path('test/kullanici/agacden.kem'),elf)
    usb,nvme,sata=imajlar(w,{elf.name:elf.read_bytes()})
    with boot(w,usb[0],nvme,sata,ag_aygitlari=('-nic','none')) as (q,p,seri):
        c=BoruConsole(w,q,p,seri)
        _,yaprak=sure(c,'zaman agacden yaprak')
        assert yaprak>100000,yaprak
        duvar,agac=sure(c,'zaman agacden')
        assert 1.7*yaprak<=agac<=2.3*yaprak and agac<=duvar,(yaprak,agac,duvar)

        # Kökün beklediği ara süreç biter. Torun yeni ebeveyniyle de aynı ağaca aittir.
        _,yetim=sure(c,'zaman agacden yetim')
        pid=c.sayi('kxs_pid_son')
        c.run(f'bekle {pid}',f'[agacden.elf pid={pid} cikis=0]\n'.encode())
        assert .8*yaprak<=yetim<=1.2*yaprak,(yaprak,yetim)

        # İkinci dalı gören ilk ölçümün son anında alt süreç hâlâ uyuyordur.
        _,canli=sure(c,'zaman agacden canli')
        pid=c.sayi('kxs_pid_son')
        c.run(f'oldur -SONLANDIR {pid}')
        c.run(f'bekle {pid}',f'[agacden.elf pid={pid} SONLANDIRILDI: sonlandir (kullanici)]\n'.encode())
        assert .8*yaprak<=canli<=1.2*yaprak,(yaprak,canli)

        pid=c.sayi('kxs_pid_son')+1
        c.run('agacden iki-parca &',f'pid={pid}\n'.encode())
        def kabuk(veri):
            assert re.fullmatch(rb'eski\nZAMAN GERCEK_US \d+ KULLANICI_US 0\n',veri),veri
        c.run('zaman echo eski',kabuk)
        _,son=sure(c,'zaman agacden yaprak')
        assert .8*yaprak<=son<=1.2*yaprak,(yaprak,son)
        c.run(f'oldur -SONLANDIR {pid}')
        c.run(f'bekle {pid}',f'[agacden.elf pid={pid} SONLANDIRILDI: sonlandir (kullanici)]\n'.encode())
        c.shutdown()
    print(f'ZAMAN AĞAÇ OK yaprak {yaprak} µs, ağaç {agac} µs, yetim {yetim} µs, canlı {canli} µs',flush=True)


if __name__=='__main__':
    kos(Path(sys.argv[1]).resolve())
