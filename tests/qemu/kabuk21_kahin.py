"""Her iki klavyede kalıcı geçmiş, komut/yol tamamlama ve CPU döngüsünü kesme."""
import os
from pathlib import Path
import subprocess
import sys

from acilis_kaydi import icerik
from dalga12_fat import Fat
from dalga12_kahin import Console,boot,wait_for
from duzenle_kahin import tus,yaz
from surec_imaj import imajlar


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
                c.expected=c.output();c.run('echo kalici',b'kalici\n')
            else:
                tus(c,'up');tus(c,'ret')
                wait_for(p,lambda:b'kalici\nKABUK_HAZIR\n' in c.output())
                c.expected=c.output()
            c.shutdown()
        assert b'echo kalici\n' in icerik(Fat(usb[1].read()),'.gecmis')
    print('KABUK21',klavye,'iki açılış, geçmiş, Tab, yardım ve Ctrl+C',flush=True)


if __name__=='__main__':
    for kl in ('usb','ps2'):
        kos(Path(sys.argv[1]).resolve(),kl)
