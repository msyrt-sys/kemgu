"""Kurulu SATA masaüstü, Q35, e1000e, HDA ve xHCI."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
from threading import Thread

from acilis_kaydi import icerik
from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, gpt
from dalga12_kahin import boot,fsck,screendump,wait_for
from dalga29_ses_kahin import olc
from dalga41_kur_qemu import acilis_konsolu,bolumler,imaj,komut
from dalga42_masaustu_kahin import uygulama_hucre
from dalga53_ilk_acilis import sihirbazi_gec
from surec_elf import derle
from surec_imaj import dosyali_fat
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
usb,_=gpt(w/'m900-kurucu.img',[(eser,2048,ESP),(bos,0,DATA)])
sata=imaj(w,'m2-sata.img',160*2048)
nvme=imaj(w,'nvme-bos.img',32*2048)
with boot(w,usb,nvme,sata,nvme_ns=False,klavye='usb',ag_aygitlari=('-nic','none')) as (q,p,ser):
    c=acilis_konsolu(w,q,p,ser)
    uygulama_hucre(c,72,92,'> ')
    ilk=len(c.output())
    c.vurus('esc')
    wait_for(p,lambda:b'cikis=0]\nKABUK_HAZIR\n' in c.output()[ilk:])
    assert b'KUR TAMAM\n' in komut(c,'kur sata0 --evet')
    c.expected=c.output()
    c.shutdown()

esp,sistem,_,veri=bolumler(sata.disk)
fat=Fat(esp.read())
assert fat.get('/KEMGU/CEKIRDEK.ELF')==(w/'k.elf').read_bytes()
assert fat.get('/EFI/KEMGU/TANI.AC')==b''
assert fat.get('/EFI/KEMGU/PANIK.TXT')==bytes(4096)
assert fat.get('/EFI/KEMGU/GUNLUK.TXT').startswith(b'KEMGU 1 ')
assert sistem.read()[:4]==b'\x7fELF'
beklenen=b'Dalga 46 M900\n'
(w/'mini.txt').write_bytes(beklenen)
handler=partial(SimpleHTTPRequestHandler,directory=w)
with ThreadingHTTPServer(('127.0.0.1',0),handler) as sunucu:
    t=Thread(target=sunucu.serve_forever,daemon=True)
    t.start()
    try:
        for sira,(g,h) in enumerate(((1024,768),(1280,800)),2):
            dosya=f'net{g}.txt'
            wav=w/f'ses{g}.wav'
            ek=('-netdev','user,id=n0','-device','e1000e,netdev=n0,id=nic',
                '-audiodev',f'wav,id=ses,path={wav},out.frequency=48000,out.channels=2,out.format=s16',
                '-device','intel-hda','-device','hda-output,audiodev=ses',
                '-device','usb-mouse,bus=x.0,port=3')
            with boot(w,sata,nvme,nvme,acilis='sata',nvme_ns=False,klavye='usb',fare='none',
                      pci_topolojisi='kok',gop_coz=(g,h),ag_aygitlari=ek) as (q,p,ser):
                c=acilis_konsolu(w,q,p,ser)
                sihirbazi_gec(c)
                uygulama_hucre(c,72,92,'> ')
                en,boy,_=screendump(q.f,w/f'm900-{g}.ppm',q.response)
                assert (en,boy)==(g,h),(en,boy)
                ilk=len(c.output())
                c.vurus('esc')
                wait_for(p,lambda:b'cikis=0]\nKABUK_HAZIR\n' in c.output()[ilk:])
                assert b'ACILIS_BOLUMU /diskler/sata0p1' in ser.read_bytes()
                assert int.from_bytes(c.mem(c.symbols["ag_model"],4),"little")==2
                assert b'indir tamam' in komut(c,f'baslat /KEMGU/INDIR.ELF http://10.0.2.2:{sunucu.server_port}/mini.txt /ev/{dosya}')
                assert b'HDA PCM OK\n' in komut(c,'ses dene')
                c.expected=c.output()
                c.shutdown()
            ev=Fat(veri.read())
            assert icerik(ev,dosya)==beklenen
            fat=Fat(esp.read())
            gunluk=fat.get('/EFI/KEMGU/GUNLUK.TXT')
            assert b'KEMGU '+str(sira).encode()+b' ' in gunluk
            assert fat.get('/EFI/KEMGU/DONANIM.TXT')==icerik(ev,'donanim.txt')
            fsck(w,esp,f'm900-esp-{g}')
            olc(wav,1000,(3000,12000))
            fsck(w,veri,f'm900-{g}')
            print('M900 KURULU',g,h,flush=True)
    finally:
        sunucu.shutdown(); t.join()
