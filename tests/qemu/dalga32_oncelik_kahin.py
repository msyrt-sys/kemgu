"""Aynı işlemcide çalışan iki CPU yoğun sürecin dilim ve TSC paylaşımı."""

import os
from pathlib import Path
import struct
import sys

from dalga12_kahin import boot, wait_for
from surec_elf import derle
from surec_imaj import imajlar


def oncelik_kos(c):
    for secim in ('0 hesap', '17 hesap', '-1 hesap', '3'):
        c.run(f'oncelik {secim}',b'HATA oncelik <1-16> <program> [arg...]\n')

    tablo=c.symbols['kdl_dilim_tablo']
    taban=c.sayi('kxs_pid_son')

    def olc(komutlar):
        nonlocal taban
        pids=(taban+1,taban+2)
        taban+=2
        for pid,komut in zip(pids,komutlar):
            c.run(komut,f'pid={pid}\n'.encode())

        def sayaçlar():
            ham=c.mem(tablo,8*272)
            satirlar={r[21]:(r[23],r[33]) for r in struct.iter_unpack('<34Q',ham)}
            assert all(pid in satirlar for pid in pids), satirlar
            return tuple(satirlar[pid] for pid in pids)

        def yerles():
            sayac=sayaçlar()
            return sayac if all(s[0]>=8 for s in sayac) else None

        # İlk sistem çağrıları iki sürecin de işlemci bağını kurar.
        wait_for(c.p,yerles)

        def ps(seri):
            sutunlar=[satir.split() for satir in seri.splitlines()]
            pids_seri={int(a[0]) for a in sutunlar if a and a[0].isdigit()}
            assert set(pids)<=pids_seri, seri

        c.run('ps',ps)
        ilk=sayaçlar()

        def farklar():
            fark=tuple(tuple(b-a for a,b in zip(eski,yeni)) for eski,yeni in zip(ilk,sayaçlar()))
            return fark if sum(s[0] for s in fark)>=200 else None

        dusuk,yuksek=wait_for(c.p,farklar)
        for pid in pids:
            c.run(f'sonlandir {pid}')
            c.run(f'bekle {pid}',f'[hesap.elf pid={pid} SONLANDIRILDI: sonlandir (kullanici)]\n'.encode())
        assert dusuk[0]>0 and dusuk[1]>0, (dusuk,yuksek)
        return yuksek[0]/dusuk[0],yuksek[1]/dusuk[1],(dusuk[0],yuksek[0])

    taban_dilim,taban_cpu,taban_sayi=olc(('hesap uzun yerel &','hesap uzun yerel &'))
    assert .9<=taban_dilim<=1.1 and .8<=taban_cpu<=1.2, (taban_dilim,taban_cpu,taban_sayi)
    dilim,cpu,sayi=olc(('oncelik 1 hesap uzun yerel &','oncelik 4 hesap uzun yerel &'))
    print(f'ONCELIK payı 1:1 {taban_sayi} {taban_dilim:.3f}× dilim {taban_cpu:.3f}× TSC, '
          f'1:4 {sayi} {dilim:.3f}× dilim {cpu:.3f}× TSC',flush=True)
    assert 3.6<=dilim<=4.4 and 3.0<=cpu<=5.0, (dilim,cpu,sayi)


def kos(w):
    from boru_kahin import BoruConsole

    elf=w/'hesap.elf'
    derle(Path(os.environ['SUREC_KAHIN_DERLEYICI']),Path('test/kullanici/hesap.kem'),elf)
    usb,nvme,sata=imajlar(w,{'hesap.elf':elf.read_bytes()})
    with boot(w,usb[0],nvme,sata,ag_aygitlari=('-nic','none')) as (q,p,seri):
        c=BoruConsole(w,q,p,seri)
        oncelik_kos(c)
        c.shutdown()


if __name__=='__main__':
    kos(Path(sys.argv[1]).resolve())
