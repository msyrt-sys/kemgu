"""64 MiB'yi ext2 ve ext4 üzerinde gerçek NVMe ve kullanıcı okumasıyla doğrula."""

from hashlib import file_digest
import os
from pathlib import Path
import re
from statistics import median
import struct
import subprocess
import sys

from dalga12_imaj import DATA, gpt
from dalga12_kahin import boot, wait_for
from surec_elf import derle
from surec_imaj import imajlar

BOY=64*1024**2
PARCA=16384
BOLUM_BOYU=90*1024**2


def ozet(yol):
    with yol.open('rb') as f:
        return file_digest(f,'sha256').hexdigest()


def imaj(w):
    kaynak=w/'kok'
    kaynak.mkdir()
    girdi=kaynak/'buyuk.bin'
    parca=bytearray((i*31+i//251)&255 for i in range(PARCA))
    with girdi.open('wb') as f:
        for i in range(0,BOY,PARCA):
            struct.pack_into('<QQ',parca,0,i,1)
            f.write(parca)
    (kaynak/'ufak.txt').write_bytes(b'EXT32 KONTROL\n')
    with (kaynak/'seyrek.bin').open('wb') as f:
        f.write(b'A')
        f.seek(12288)
        f.write(b'Z')
    veri_ozeti=ozet(girdi)
    bolumler=[]
    for ad in ('ext2','ext4'):
        disk=w/f'{ad}.img'
        with disk.open('wb') as f:
            f.truncate(BOLUM_BOYU)
        subprocess.run(['mke2fs','-q','-F','-t',ad,'-b','4096','-d',kaynak,disk],check=True)
        subprocess.run(['e2fsck','-fn',disk],check=True)
        dump=w/f'{ad}-konak.bin'
        subprocess.run(['debugfs','-R',f'dump /buyuk.bin {dump}',disk],check=True)
        assert dump.stat().st_size==BOY and ozet(dump)==veri_ozeti
        dump.unlink()
        bolumler.append((disk,0,DATA))
    print(f'EXT32 64 MiB debugfs SHA-256 {veri_ozeti}',flush=True)
    return gpt(w/'ext-nvme.img',bolumler,bolum_sektor=BOLUM_BOYU//512)[0]


def islem_say(c):
    return next(b['stats']['rd_operations'] for b in c.q.call('query-blockstats') if b.get('device')=='dnvme')


def oku(c,ad):
    once=islem_say(c)
    heap=c.heap()
    komut=f'zaman buyuk oku-dogrudan /mnt/{ad}/buyuk.bin'
    c.input(komut)

    def sonuc():
        satir=c.output()[len(c.expected):]
        return satir if satir.endswith(b'KABUK_HAZIR\n') else None

    ham=wait_for(c.p,sonuc,seconds=300)
    m=re.fullmatch(rb'BUYUK AC 1\nBUYUK HAZIR 1\nBUYUK VERI OK\n'
                   rb'\[buyuk\.elf pid=\d+ cikis=0\]\n'
                   rb'ZAMAN GERCEK_US (\d+) KULLANICI_US (\d+)\nKABUK_HAZIR\n',ham)
    assert m, (ham[:1500],c.heap(),islem_say(c)-once)
    c.expected+=ham
    istek=islem_say(c)-once
    gercek,cpu=map(int,m.groups())
    assert 0<cpu<gercek and istek>0, (gercek,cpu,istek)
    buyume=c.heap()-heap
    print(f'EXT32 {ad} {gercek} µs, kullanıcı {cpu} µs, NVMe {istek} okuma, heap +{buyume}',flush=True)
    assert buyume<=4*1024**2, (ad,heap,buyume)
    if os.environ.get('DALGA32_EXT_KIP')!='taban':
        assert istek<3*BOY//PARCA, (ad,istek)
    return gercek,istek


def kos(w):
    from boru_kahin import BoruConsole

    nvme=imaj(w)
    once=ozet(nvme.disk)
    elf=w/'buyuk.elf'
    derle(Path(os.environ['SUREC_KAHIN_DERLEYICI']),Path('tests/drivers/fs/buyuk_disk_konuk.kem'),elf)
    usb,_,sata=imajlar(w,{elf.name:elf.read_bytes()})
    olcum={'ext2':[],'ext4':[]}
    tekrar=int(os.environ.get('DALGA32_EXT_TEKRAR','1'))
    assert tekrar>0
    for _ in range(tekrar):
        with boot(w,usb[0],nvme,sata,klavye='ps2',ag_aygitlari=('-nic','none')) as (q,p,seri):
            c=BoruConsole(w,q,p,seri)
            for i,ad in enumerate(olcum,1):
                c.run(f'bagla {ad} nvme0p{i} /mnt/{ad}')
                c.run(f'cat /mnt/{ad}/ufak.txt',b'EXT32 KONTROL\n')
                olcum[ad].append(oku(c,ad))
                pid=c.sayi('kxs_pid_son')+1
                c.run(f'buyuk oku-seyrek /mnt/{ad}/seyrek.bin',
                      f'BUYUK SEYREK OK\n[buyuk.elf pid={pid} cikis=0]\n'.encode())
                c.run(f'cat /mnt/{ad}/eksik',b'HATA bulunamadi\n')
            c.shutdown()
    assert ozet(nvme.disk)==once
    for ad,sayilar in olcum.items():
        print(f'EXT32 MEDYAN {ad} {median(n[0] for n in sayilar)} µs, '
              f'NVMe {median(n[1] for n in sayilar)} okuma',flush=True)


if __name__=='__main__':
    kos(Path(sys.argv[1]).resolve())
