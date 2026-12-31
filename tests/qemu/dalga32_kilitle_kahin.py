"""Bağımsız VFS istemcilerinde paylaşım, çakışma ve süreç temizliği."""

from pathlib import Path
import sys

from dalga12_kahin import boot, wait_for
from yuk170 import olcum_elfi
from surec_imaj import imajlar


def kilit_elfi(w):
    # Ön planda ms=0 kilidi çıkışta bırakır. Arka işte kilidi serbest
    # bırakması gereken tek olay kâhinin sonlandırma komutudur.
    return olcum_elfi(w, 'kilitle', [
        ('eğer ms>0 { sis_uyu(ms); }', 'iken ms>0 { eğer sis_uyu(ms)!=0 { ver 3; } }'),
    ])


def kilit_kos(c):
    taban=c.sayi('kxs_pid_son')
    c.run('yaz deneme.txt icerik')

    def arka(komut,sira):
        c.input(komut)
        onek=f'pid={taban+sira}\n'.encode()
        izin=(onek+b'KABUK_HAZIR\nKILIT ALINDI\n',onek+b'KILIT ALINDI\nKABUK_HAZIR\n')
        def cikti():
            satir=c.output()[len(c.expected):]
            assert b'KILIT MESGUL' not in satir and b'HATA' not in satir, (komut,satir)
            return satir if satir in izin else None
        c.expected+=wait_for(c.p,cikti)

    def onplan(komut,sira,sonuc):
        mesaj=b'KILIT ALINDI\n' if sonuc==0 else b'KILIT MESGUL\n'
        c.run(komut,mesaj+f'[kilitle.elf pid={taban+sira} cikis={sonuc}]\n'.encode())

    arka('kilitle paylasimli deneme.txt 60000 &',1)
    onplan('kilitle paylasimli DENEME.TXT 0',2,0)
    onplan('kilitle ozel DENEME.TXT 0',3,1)
    c.run(f'sonlandir {taban+1}')
    arka('kilitle ozel deneme.txt 60000 &',4)
    onplan('kilitle paylasimli DENEME.TXT 0',5,1)
    c.run(f'sonlandir {taban+4}')
    onplan('kilitle ozel deneme.txt 0',6,0)
    onplan('kilitle ozel deneme.txt 0',7,0)
    print('VFS KILIT OK paylaşım, özel kilit çakışması, normal çıkış ve sonlandırmadan sonra edinme')


def kos(w):
    from boru_kahin import BoruConsole

    usb,nvme,sata=imajlar(w,{'kilitle.elf':kilit_elfi(w)})
    with boot(w,usb[0],nvme,sata,ag_aygitlari=('-nic','none')) as (q,p,seri):
        c=BoruConsole(w,q,p,seri)
        kilit_kos(c)
        c.shutdown()


if __name__=='__main__':
    kos(Path(sys.argv[1]).resolve())
