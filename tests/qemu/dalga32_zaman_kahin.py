"""Zaman, süreç kaynak özeti ve bekle çıkış kodlarını ayrı süreçlerde ölç."""

import os
from pathlib import Path
import re
import struct
import sys

from dalga12_kahin import boot, wait_for
from surec_elf import derle
from surec_imaj import imajlar


def zaman_kos(c):
    c.run('zaman',b'HATA zaman <komut>\n')
    c.run('ps yanlis',b'HATA ps [-kaynak]\n')
    pid=c.sayi('kxs_pid_son')+1

    def zaman(komut,kod):
        ad=komut.split(maxsplit=1)[1]
        deger=[]
        def denetle(veri):
            desen=fr'\[{ad.split()[0]}.elf pid={pid} cikis={kod}\]\nZAMAN GERCEK_US (\d+) KULLANICI_US (\d+)\n'
            m=re.fullmatch(desen.encode(),veri)
            assert m, veri
            deger.extend(map(int,m.groups()))
        c.run(komut,denetle)
        c.run('echo $?',f'{kod}\n'.encode())
        return deger

    donen,cpu=zaman('zaman hesap',0)
    assert 100_000<=cpu<=donen, (donen,cpu)
    pid+=1
    uyku,uyku_cpu=zaman('zaman surecden cocuk',17)
    assert 20_000<=uyku and 0<=uyku_cpu<uyku//4, (uyku,uyku_cpu)

    pid+=1
    c.run('oncelik 3 surecden uzun-uyku &',f'pid={pid}\n'.encode())

    # Kabuk istemi süreç hazır kuyruğuna konduğunda gelir. Kaynak
    # satırını sınamadan önce konukta uyku geçişini QMP'den gözle.
    tablo = c.symbols['kdl_dilim_tablo']
    def uyuyor():
        kayitlar = c.mem(tablo, 8 * 272)
        return any(struct.unpack_from('<QQ', kayitlar, i * 272 + 160) == (5, pid)
                   for i in range(8))
    wait_for(c.p, uyuyor, seconds=10)

    def kaynak(veri):
        satirlar=veri.splitlines()
        assert satirlar[0]==b'PID DURUM AD DILIM CPU_US BELLEK FD AGIRLIK',veri
        m=re.fullmatch(fr'{pid} uyuyor surecden\.elf (\d+) (\d+) (\d+) (\d+) 3'.encode(),satirlar[1])
        assert m and len(satirlar)==2, veri
        assert int(m[3])>=1024*1024 and int(m[4])<=32, veri

    c.run('ps -kaynak',kaynak)
    def durdu(veri):
        assert re.fullmatch(rb'\[\d+\] durdu\n',veri), veri

    c.run(f'oldur -DURDUR {pid}',durdu)
    c.run(f'bekle {pid}')
    c.run('echo $?',b'148\n')
    c.run(f'oldur -SONLANDIR {pid}')
    c.run(f'bekle {pid}',f'[surecden.elf pid={pid} SONLANDIRILDI: sonlandir (kullanici)]\n'.encode())
    c.run('echo $?',b'143\n')
    c.run(f'bekle {pid}',b'HATA pid bulunamadi\n')
    c.run('echo $?',b'1\n')
    print(f'ZAMAN OK CPU {donen}/{cpu} us, uyku {uyku}/{uyku_cpu} us, kaynaklar ve bekle çıkış kodları',flush=True)


def kos(w):
    from boru_kahin import BoruConsole

    derleyici=Path(os.environ['SUREC_KAHIN_DERLEYICI'])
    uygulamalar={}
    for ad in ('hesap','surecden'):
        elf=w/f'{ad}.elf'
        derle(derleyici,Path(f'test/kullanici/{ad}.kem'),elf)
        uygulamalar[elf.name]=elf.read_bytes()
    usb,nvme,sata=imajlar(w,uygulamalar)
    with boot(w,usb[0],nvme,sata,ag_aygitlari=('-nic','none')) as (q,p,seri):
        c=BoruConsole(w,q,p,seri)
        zaman_kos(c)
        c.shutdown()


if __name__=='__main__':
    kos(Path(sys.argv[1]).resolve())
