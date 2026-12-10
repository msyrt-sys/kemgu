"""Kabuk sinyalleri, kullanıcı işleyicisine giriş ve kesilen işe dönüş."""

import os
from pathlib import Path
import re
import sys

from dalga12_kahin import boot, wait_for
from surec_elf import derle
from surec_imaj import imajlar


def sinyal_kos(c):
    pid=c.sayi('kxs_pid_son')+1

    def bekle(komut,desen):
        c.input(komut)
        def sonuc():
            ham=c.output()[len(c.expected):]
            satirlar=ham.splitlines(keepends=True)
            if b'KABUK_HAZIR\n' not in satirlar:
                return None
            assert satirlar.count(b'KABUK_HAZIR\n')==1, ham
            icerik=b''.join(x for x in satirlar if x!=b'KABUK_HAZIR\n')
            assert b'HATA' not in icerik and b'cikis=138\n' not in icerik, (komut,ham)
            assert all(int(kod) in (10,15) for kod in re.findall(rb'^SINYAL (\d+)\n',icerik,re.M)), (komut,ham)
            return ham if re.fullmatch(desen,icerik) else None
        c.expected+=wait_for(c.p,sonuc)

    bekle('sinyal &',f'pid={pid}\nSINYAL HAZIR\n'.encode())
    bekle(f'oldur -DURDUR {pid}',rb'\[\d+\] durdu\n')

    def durum(seri):
        assert re.search(fr'^{pid} durdu sinyal.elf \d+\n'.encode(),seri,re.M), seri

    c.run('ps',durum)
    c.run(f'oldur -KULLANICI1 {pid}')
    c.run('ps',durum)
    bekle(f'oldur -SURDUR {pid}',b'SINYAL 10\nSINYAL DONDU\n')
    c.run(f'oldur -SONLANDIR {pid}')
    c.run(f'bekle {pid}',f'[sinyal.elf pid={pid} SONLANDIRILDI: sonlandir (kullanici)]\n'.encode())
    c.run('echo $?',b'143\n')
    c.run(f'oldur -KULLANICI1 {pid}',b'HATA pid bulunamadi\n')

    pid+=1
    bekle('sinyal sonlandir &',f'pid={pid}\nSINYAL HAZIR\n'.encode())
    bekle(f'oldur -SONLANDIR {pid}',rb'SINYAL 15\nSINYAL DONDU\n\[\d+\] sinyal\.elf bitti cikis=0\n')
    c.run(f'bekle {pid}',f'[sinyal.elf pid={pid} cikis=0]\n'.encode())

    pid+=1
    bekle('sinyal varsayilan &',f'pid={pid}\nSINYAL HAZIR\n'.encode())
    c.run(f'oldur -YOK {pid}',b'HATA oldur sinyal <pid>\n')
    c.run(f'oldur -KULLANICI1 {pid}')
    c.run(f'bekle {pid}',f'[sinyal.elf pid={pid} SONLANDIRILDI: kullanici1 (kullanici)]\n'.encode())
    c.run('echo $?',b'138\n')
    print('SINYAL OK durdur/sürdür, CPU döngüsüne sinyal, iki işleyici ve varsayılan davranışlar')


def kos(w):
    from boru_kahin import BoruConsole

    elf=w/'sinyal.elf'
    derle(Path(os.environ['SUREC_KAHIN_DERLEYICI']),Path('test/kullanici/sinyal.kem'),elf)
    usb,nvme,sata=imajlar(w,{'sinyal.elf':elf.read_bytes()})
    with boot(w,usb[0],nvme,sata,ag_aygitlari=('-nic','none')) as (q,p,seri):
        c=BoruConsole(w,q,p,seri)
        sinyal_kos(c)
        c.shutdown()


if __name__=='__main__':
    kos(Path(sys.argv[1]).resolve())
