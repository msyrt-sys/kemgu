"""QEMU faresi ve panodan gerçek terminal çocuğuna giden baytları ölç."""
from surec_elf import CODEGEN
import os
from pathlib import Path
import shutil
import sys

from dalga33_pencere_kahin import boot, derle, dugme, ekran, fare_olayi, git, imajlar, uygulamayi_kapat
from dalga36_terminal_kahin import satiri_bul
from surec_kahin import SurecConsole


def tikla(c, x, y, dugme_adi='left'):
    git(c,x,y)
    fare_olayi(c,'btn',button=dugme_adi,down=True)
    git(c,x+1,y)
    fare_olayi(c,'btn',button=dugme_adi,down=False)
    git(c,x,y)


def kos(w):
    derleyici = CODEGEN
    masa = w/'masaustu.elf'
    fare = w/'fareden.elf'
    kaynak = w/'fareden.kem'
    shutil.copyfile('tests/drivers/ekran/dalga36_fare_konuk.kem.in',kaynak)
    derle(derleyici,os.environ.get('DALGA36_TERMINAL_KAYNAK','test/kullanici/masaustu.kem'),masa)
    derle(derleyici,kaynak,fare)
    usb,nvme,sata = imajlar(w,{'masaustu.elf':masa.read_bytes(),'fareden.elf':fare.read_bytes()})
    with boot(w,usb[0],nvme,sata,klavye='ps2',fare='usb',ag_aygitlari=('-nic','none')) as (q,p,seri):
        c = SurecConsole(w,q,p,seri)
        bas = len(c.output())
        c.input('baslat masaustu terminal')
        ekran(c,((1,64,64),(2,192,128)),2,(0,0),'terminal açıldı',{1:['> '],2:['> ']})
        c.input('cd /diskler/usb0p2/bin')
        c.input('echo pano')
        x,y = satiri_bul(c,'pano')
        git(c,x+4,y+6)
        dugme(c,True)
        git(c,x+5,y+6)
        git(c,x+28,y+6)
        dugme(c,False)
        git(c,x+112,y+6)
        c.vurus('c','ctrl','shift')
        c.input('calistir fareden.elf')
        satiri_bul(c,'fare sgr hazir')
        tikla(c,236,193)
        satiri_bul(c,'fare sgr alindi')
        c.vurus('v','ctrl','shift')
        satiri_bul(c,'fare klasik hazir')
        tikla(c,236,193,'right')
        satiri_bul(c,'fare klasik alindi')
        c.vurus('v','ctrl','shift')
        satiri_bul(c,'fare kapali')
        tikla(c,236,193)
        c.vurus('x')
        satiri_bul(c,'fare bitti')
        satiri_bul(c,'> ',sonra=250)
        uygulamayi_kapat(c,bas,'baslat masaustu terminal')
        c.shutdown()
    print('VT FARE OK SGR ve klasik bas/bırak, parantezli ve ham pano, kapalı kip')


if __name__=='__main__':
    kos(Path(sys.argv[1]).resolve())
