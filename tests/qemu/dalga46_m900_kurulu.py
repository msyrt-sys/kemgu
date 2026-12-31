"""Kurulu SATA masaüstü, Q35, e1000e, HDA ve xHCI."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
from threading import Thread

from acilis_kaydi import icerik
from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, KEMGU, gpt
from dalga12_kahin import boot,fsck,screendump,wait_for
from dalga29_ses_kahin import olc
from dalga41_kur_qemu import SISTEM, YEDEK, acilis_konsolu, imaj, komut
import gorunum139
from dalga42_masaustu_kahin import uygulama_hucre
from dalga53_ilk_acilis import sihirbazi_gec
from surec_elf import derle
from surec_imaj import dosyali_fat, kurulu_esp
from uefi_imaj import hazirla_uefi

w=Path(sys.argv[1]).resolve()
derleyici=Path(sys.argv[2])
masaustu=w/'masaustu.elf'
indir=w/'indir.elf'
derle(derleyici,Path('test/kullanici/masaustu.kem'),masaustu)
derle(derleyici,Path('test/kullanici/indir.kem'),indir)
eser=w/'kurucu-esp.img'
bos=w/'kurucu-veri.fat'
dosyali_fat(bos,{})
hazirla_uefi(eser,w/'esp/EFI/BOOT/BOOTX64.EFI',w/'k.elf',masaustu=masaustu.read_bytes(),
             guncel_indir=indir.read_bytes(),tani=True,panik=True)
# Aynı kurulu sistemle iki sınama. SATA'da yalnız KEMGU verisi, USB'de
# ayrıca ESP yazılabilir. Her ikisinde aynı çözünürlük, HDA ve indirme.
nvme=imaj(w,'nvme-bos.img',32*2048)
yedek=imaj(w,'bos.img',32768)
sistem=imaj(w,'sistem.img',32768)
with sistem.disk.open('r+b') as f:
    f.write((w/'k.elf').read_bytes())
for kip,tur in (('sata',KEMGU),('usb',DATA)):
    esp,a,_,veri=gpt(w/f'm900-{kip}.img',[(eser,2048,ESP),(sistem.disk,0,SISTEM),
                    (yedek.disk,0,YEDEK),(bos,0,tur)],kurulu_gpt=True,
                    bolum_boylari={SISTEM:32768,YEDEK:32768})
    kurulu_esp(esp)
    once=esp.read()
    fat=Fat(esp.read())
    assert fat.get('/KEMGU/CEKIRDEK.ELF')==(w/'k.elf').read_bytes()
    assert fat.get('/EFI/KEMGU/TANI.AC')==b''
    assert fat.get('/EFI/KEMGU/PANIK.TXT')==bytes(4096)
    assert a.read()[:4]==b'\x7fELF'
    beklenen=b'Dalga 46 M900\n'
    (w/'mini.txt').write_bytes(beklenen)
    handler=partial(SimpleHTTPRequestHandler,directory=w)
    with ThreadingHTTPServer(('127.0.0.1',0),handler) as sunucu:
        t=Thread(target=sunucu.serve_forever,daemon=True)
        t.start()
        try:
            for sira,(g,h) in enumerate(((1024,768),(1280,800)),1):
                dosya=f'net{g}.txt'
                wav=w/f'ses{kip}{g}.wav'
                ek=('-netdev','user,id=n0','-device','e1000e,netdev=n0,id=nic',
                    '-audiodev',f'wav,id=ses,path={wav},out.frequency=48000,out.channels=2,out.format=s16',
                    '-device','intel-hda','-device','hda-output,audiodev=ses',
                    '-device','usb-mouse,bus=x.0,port=3')
                with boot(w,esp,nvme,yedek,acilis=kip,nvme_ns=False,klavye='usb',fare='none',
                          pci_topolojisi='kok',gop_coz=(g,h),ag_aygitlari=ek) as (q,p,ser):
                    c=acilis_konsolu(w,q,p,ser)
                    sihirbazi_gec(c)
                    uygulama_hucre(c, *gorunum139.hucre(gen=g, yuk=h), '> ')
                    en,boy,_=screendump(q.f,w/f'm900-{kip}-{g}.ppm',q.response)
                    assert (en,boy)==(g,h),(en,boy)
                    ilk=len(c.output())
                    c.vurus('esc')
                    wait_for(p,lambda:b'cikis=0]\nKABUK_HAZIR\n' in c.output()[ilk:])
                    assert f'ACILIS_BOLUMU /diskler/{kip}0p1'.encode() in ser.read_bytes()
                    assert int.from_bytes(c.mem(c.symbols["ag_model"],4),"little")==2
                    assert b'indir tamam' in komut(c,f'baslat /KEMGU/INDIR.ELF http://10.0.2.2:{sunucu.server_port}/mini.txt /ev/{dosya}')
                    assert b'HDA PCM OK\n' in komut(c,'ses dene')
                    c.expected=c.output()
                    c.shutdown()
                ev=Fat(veri.read())
                assert icerik(ev,dosya)==beklenen
                fat=Fat(esp.read())
                if kip=='sata':
                    assert esp.read()==once
                else:
                    gunluk=fat.get('/EFI/KEMGU/GUNLUK.TXT')
                    assert b'KEMGU '+str(sira).encode()+b' ' in gunluk
                    assert fat.get('/EFI/KEMGU/DONANIM.TXT')==icerik(ev,'donanim.txt')
                fsck(w,esp,f'm900-esp-{g}')
                olc(wav,1000,(3000,12000))
                fsck(w,veri,f'm900-{g}')
                print('M900 KURULU',kip,g,h,flush=True)
        finally:
            sunucu.shutdown(); t.join()
