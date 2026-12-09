"""Her iki klavyede kalıcı geçmiş, komut/yol tamamlama ve CPU döngüsünü kesme."""
import os
from pathlib import Path
import subprocess
import sys

from acilis_kaydi import icerik
from dalga12_fat import Fat
from dalga12_kahin import Console,boot,wait_for
from duzenle_kahin import tus,yaz
from psf_kahin import font_yukle, glif_ciz, screendump
from surec_imaj import imajlar


def arama_satiri(c, metin):
    font = font_yukle()
    satir_boyu = len(metin)*8
    beklenen = [0x102040]*(satir_boyu*16)
    for i, harf in enumerate(metin):
        glif_ciz(beklenen, satir_boyu, 16, font, i*8, 0, ord(harf), 0xffffff, 0x102040)
    rgb = b''.join(renk.to_bytes(3,'big') for renk in beklenen)
    bayt_boyu = satir_boyu*3

    def cizildi():
        gen, yuk, piksel = screendump(c.q.f, c.w/'gecmis-ara.ppm', c.q.response)
        for y in range(8, yuk-15, 16):
            if all(piksel[3*((y+i)*gen+8):3*((y+i)*gen+8)+bayt_boyu] ==
                   rgb[i*bayt_boyu:(i+1)*bayt_boyu] for i in range(16)):
                return True
        return False

    wait_for(c.p, cizildi, seconds=8)


def satir_kisayollari(c):
    def gonder(cikti):
        once = c.expected
        tus(c, 'ret')
        beklenen = cikti+b'KABUK_HAZIR\n'

        def yazildi():
            s = c.output()[len(once):]
            if s.endswith(b'KABUK_HAZIR\n'):
                assert s==beklenen, (s,beklenen)
                return True
            return False

        wait_for(c.p, yazildi)
        c.expected += beklenen

    yaz(c, 'echo gorunmez')
    tus(c, 'a', ctrl=True)
    yaz(c, 'echo bas ')
    tus(c, 'k', ctrl=True)
    tus(c, 'left')
    tus(c, 'e', ctrl=True)
    yaz(c, 'son')
    gonder(b'bas son\n')
    c.run('echo arama eski',b'arama eski\n')
    c.run('echo arama yeni',b'arama yeni\n')
    tus(c, 'r', ctrl=True)
    yaz(c, 'arama')
    arama_satiri(c, "> ara 'arama': echo arama yeni")
    tus(c, 'r', ctrl=True)
    arama_satiri(c, "> ara 'arama': echo arama eski")
    gonder(b'arama eski\n')

    c.run('echo ağaç', 'ağaç\n'.encode())
    tus(c, 'r', ctrl=True)
    tus(c, 'r', ctrl=True)
    arama_satiri(c, "> ara '': echo ağaç")
    yaz(c, 'ağaçz')
    arama_satiri(c, "> ara 'ağaçz': eşleşme yok")
    tus(c, 'backspace')
    arama_satiri(c, "> ara 'ağaç': echo ağaç")
    gonder('ağaç\n'.encode())

    yaz(c, 'echo iptal')
    tus(c, 'r', ctrl=True)
    yaz(c, 'yokz')
    arama_satiri(c, "> ara 'yokz': eşleşme yok")
    tus(c, 'ret')
    arama_satiri(c, "> ara 'yokz': eşleşme yok")
    assert c.output()==c.expected
    tus(c, 'esc')
    gonder(b'iptal\n')


def kos(w,klavye):
    elf=w/'sonsuz.elf'
    subprocess.run([sys.executable,'tests/qemu/surec_elf.py',str(elf),'--kaynak','tests/qemu/sonsuz_konuk.kem','--derleyici',os.environ['SUREC_KAHIN_DERLEYICI']],check=True)
    usb,nvme,sata=imajlar(w,{'sonsuz.elf':elf.read_bytes()})
    for tur in (1,2):
        with boot(w,usb[0],nvme,sata,klavye=klavye,i8042=klavye=='ps2') as (q,p,ser):
            c=Console(w,q,p,ser)
            if tur==1:
                c.run('yaz kalem.txt Deneme')
                yaz(c,'pw');tus(c,'tab');tus(c,'ret')
                wait_for(p,lambda:b'/ev\nKABUK_HAZIR\n' in c.output());c.expected=c.output()
                yaz(c,'cat kal');tus(c,'tab');tus(c,'ret')
                wait_for(p,lambda:b'Deneme\nKABUK_HAZIR\n' in c.output());c.expected=c.output()
                c.run('yardim pwd','pwd çalışma dizinini gösterir.\n'.encode())
                c.input('calistir /ev/bin/sonsuz.elf')
                wait_for(p,lambda:int.from_bytes(c.mem(c.symbols['kxs_on_pid'],8),'little')>0)
                c.q.call('send-key',{'keys':[{'type':'qcode','data':k} for k in ('ctrl','c')],
                                     'hold-time':12})
                wait_for(p,lambda:b'^C\n' in c.output() and c.output().endswith(b'KABUK_HAZIR\n'),seconds=6)
                if klavye=='usb':
                    kayit=int.from_bytes(c.mem(c.symbols['bh_kayitlar'],8),'little')
                    wait_for(p,lambda:c.mem(kayit+56,8)==bytes(8),seconds=5)
                c.expected=c.output()
                satir_kisayollari(c)
                c.run('echo kalici',b'kalici\n')
            else:
                tus(c,'up');tus(c,'ret')
                wait_for(p,lambda:b'kalici\nKABUK_HAZIR\n' in c.output())
                c.expected=c.output()
            c.shutdown()
        assert b'echo kalici\n' in icerik(Fat(usb[1].read()),'.gecmis')
    print('KABUK21',klavye,'iki açılış, geçmiş, Ctrl+A/E/K/R, Tab, yardım ve Ctrl+C',flush=True)


if __name__=='__main__':
    for kl in ('usb','ps2'):
        kos(Path(sys.argv[1]).resolve(),kl)
