"""Panik ekranı, ESP kaydı ve bir sonraki açılış bildirimi."""

import gorunum139
from pathlib import Path
import re
import shutil
import sys

from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, gpt
from dalga12_kahin import boot, fsck, screendump, wait_for
from dalga41_kur_qemu import acilis_konsolu
from dalga42_masaustu_kahin import uygulama_hucre
from psf_kahin import font_yukle, glif_ciz, karsilastir
from surec_elf import derle
from surec_imaj import imajlar
from uefi_imaj import hazirla_uefi


def cik(c,ad):
    ilk=c.ser.stat().st_size
    c.vurus('esc')
    wait_for(c.p,lambda:b'cikis=0]\nKABUK_HAZIR\n' in c.ser.read_bytes()[ilk:])
    c.input(ad)


def piksel(piksel,gen,yuk,dokum):
    baslik,ileti,ozet=dokum[:4094].rstrip().decode().split('\n',2)
    assert baslik=='PANIK' and ileti=='SMP DURUS DENEYI'
    assert re.search(r'^RSP [0-9a-f]{16} RBP [0-9a-f]{16} CR3 [0-9a-f]{16}$',ozet,re.M)
    assert re.search(r'^YIGIN (?:cerceve yok|[0-9a-f]{16}.*)$',ozet,re.M)
    assert 'SON 20 GUNLUK SATIRI' in ozet and 'KABUK_HAZIR' in ozet
    font=font_yukle()
    beklenen=[0xaa0000]*(gen*yuk)
    for y,metin in ((8,baslik),(28,ileti),(76,ozet)):
        x=8
        for ch in metin:
            if y+16>yuk:
                break
            if ch=='\n':
                x=8
                y+=16
                continue
            glif_ciz(beklenen,gen,yuk,font,x,y,ord(ch),0xffffff,0xaa0000)
            x+=8
            if x+8>gen:
                x=8
                y+=16
    fark,ilk=karsilastir(piksel,beklenen,gen)
    assert fark==0,(fark,ilk)


def kos(w, derleyici):
    masa=w/'masaustu.elf'
    derle(derleyici,Path('test/kullanici/masaustu.kem'),masa)
    for aygit in ('usb','sata','isaretsiz'):
        e=w/aygit
        e.mkdir()
        shutil.copytree(w/'esp',e/'esp')
        shutil.copy2(w/'k.elf',e/'k.elf')
        usb,nvme,sata=imajlar(e,{})
        on=e/'panik-efi.img'
        isaret=aygit!='isaretsiz'
        hazirla_uefi(on,e/'esp/EFI/BOOT/BOOTX64.EFI',e/'k.elf',
                     tani=isaret,panik=isaret,masaustu=masa.read_bytes())
        esp,_=gpt(e/'panik-boot.img',[(on,2048,ESP),(usb[1].disk,usb[1].start,DATA)])
        once=esp.read()
        kip='sata' if aygit=='sata' else 'usb'
        sec=dict(acilis=kip,nvme_ns=False,gop_coz=(1280,800),ag_aygitlari=('-nic','none'))
        with boot(e,esp,nvme,sata,**sec) as (q,p,ser):
            c=acilis_konsolu(e,q,p,ser)
            uygulama_hucre(c, *gorunum139.hucre(), '> ')
            cik(c,'kesme sina')
            marka=b'PANIK.TXT yazildi' if aygit=='usb' else b'PANIK ONCEKI GUNLUK'
            wait_for(p,lambda:marka in ser.read_bytes(),seconds=10)
            gen,yuk,px=screendump(q.f,e/'panik.ppm',q.response)
        fat=Fat(esp.read())
        if aygit=='sata':
            # Dalga 80 ile iç ESP salt okunur. Seri panik ve kırmızı ekran zorunlu.
            assert b'SMP DURUS DENEYI' in ser.read_bytes() and b'PANIK.TXT yazildi' not in ser.read_bytes()
            assert px[:3]==bytes.fromhex('aa0000') and esp.read()==once
            fsck(e,esp,'panik-salt')
            continue
        if not isaret:
            assert 'PANIK.TXT' not in fat.get('/EFI/KEMGU')
            continue
        dokum=fat.get('/EFI/KEMGU/PANIK.TXT')
        assert dokum[4094]==49
        piksel(px,gen,yuk,dokum)
        fat.verify_info()
        fsck(e,esp,'panik')
        if aygit=='usb':
            with boot(e,esp,nvme,sata,**sec) as (q,p,ser):
                c=acilis_konsolu(e,q,p,ser)
                _,yol=uygulama_hucre(c,1032,744,'Önceki açılış hatayla bitti',arka=0x223249)
                shutil.copy2(yol,e/'bildirim.ppm')
                q.call('quit')
                assert p.wait(timeout=8)==0
            icerik=Fat(esp.read()).get('/EFI/KEMGU/PANIK.TXT')
            assert icerik[:4094]==dokum[:4094] and icerik[4094]==32
        print(f'DALGA46 PANIK {aygit}: kayıt ve pikseller eşleşti',flush=True)


if __name__=='__main__':
    kos(Path(sys.argv[1]).resolve(),sys.argv[2])
