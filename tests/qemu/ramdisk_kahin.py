"""Konukta çerçeveye yüklenen bölüm imajını ve geçici VFS'yi host baytlarıyla sınar."""
import argparse
import hashlib
import re
import struct
from pathlib import Path

from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, gpt, images
from dalga12_kahin import Console, boot, fsck, sha
from fat_yazici import hazirla
from lfn_kahin import lfn_kos
from surec_imaj import imajlar
from uefi_imaj import hazirla_uefi


def ramdisk(w,tur):
    ic=w/'ramdisk.img'
    boy=34*2048
    hazirla(ic,tur=='gpt',toplam=boy)
    if tur=='mbr':
        veri=ic.read_bytes()
        mbr=bytearray(2048*512)
        struct.pack_into('<I',mbr,440,0xad160006)
        mbr[450]=0x0c
        struct.pack_into('<II',mbr,454,2048,boy)
        mbr[510:512]=bytes.fromhex('55aa')
        ic.write_bytes(mbr+veri)
    hedef=ic.read_bytes()
    usb,nvme,sata=images(w,'gpt')
    esp=w/'esp-ram.img'
    hazirla_uefi(esp,w/'esp/EFI/BOOT/BOOTX64.EFI',w/'k.elf',ic)
    usb=gpt(w/'ram-kaynak.img',[(esp,2048,ESP),(w/'dalga12-fs.fat',0,DATA)])
    from dalga12_imaj import veri_haricinde_ozet
    once=veri_haricinde_ozet(usb[1])
    aygit='nvme' if tur=='gpt' else 'usb'
    with boot(w,usb[0],nvme,sata,acilis=aygit,ram='512M') as (q,p,ser):
        c=Console(w,q,p,ser,disk='NVMe' if aygit=='nvme' else 'USB')
        m=re.search(rb'^RAMDISK fiziksel bayt (\d+) (\d+)$',ser.read_bytes(),re.M)
        assert m,ser.read_bytes()[-1800:]
        adres,n=map(int,m.groups())
        assert adres%4096==0 and n==len(hedef)
        oz=hashlib.sha256(c.mem(adres,n)).hexdigest()
        assert oz==hashlib.sha256(hedef).hexdigest()
        kaynak=Fat(hedef[2048*512:(2048+boy)*512])
        yol='/diskler/ram0p1'
        c.run('cat '+yol+'/merhaba.txt',kaynak.get('/merhaba.txt').rstrip(b'\n')+b'\n')
        c.run('bagla --yazilabilir ram0p1')
        c.run('yaz '+yol+'/ucucu.txt bellek')
        c.run('sync')
        c.run('cat '+yol+'/ucucu.txt',b'bellek\n')
        degisen=Fat(c.mem(adres+2048*512,boy*512))
        assert degisen.get('/ucucu.txt')==b'bellek'
        c.shutdown()
    assert veri_haricinde_ozet(usb[1])==once
    assert Fat(usb[0].read()).get('/RAMDISK.IMG')==hedef
    print('RAMDISK OK',tur,aygit,adres,n,oz,flush=True)


def gecici(w,kisa):
    dosyalar={p.name:p.read_bytes() for p in (w/'kullanici').glob('*.elf')}
    dosyalar['sinir.txt']=b'a'*33001
    usb,nvme,sata=imajlar(w,dosyalar)
    with boot(w,usb[0],nvme,sata) as (q,p,ser):
        c=BoruConsole(w,q,p,ser)
        assert b'ramdisk yok\n' in ser.read_bytes()
        c.run('ls /ram')
        c.run('mkdir /ram/gecici')
        c.run('yaz /ram/gecici/ilk.txt kemgu')
        c.run('mv /ram/gecici/ilk.txt /ram/gecici/metin.txt')
        c.run('ls /ram/gecici',b'metin.txt\n')
        if not kisa:
            c.run('cp /diskler/usb0p2/bin/merhaba.elf /ram/merhaba.elf')
            c.run('calistir /ram/merhaba.elf',b'/ram/merhaba.elf\n[merhaba.elf pid=1 cikis=1]\n')
            c.run('sil /ram/merhaba.elf')
            c.run('kedi < /ram/gecici/metin.txt',b'kemgu')
            c.run('kedi < /ram/gecici/metin.txt | bul kemgu > /ram/bul.txt')
            c.run('cat /ram/bul.txt',b'1:kemgu\n')
            c.run('cp /diskler/usb0p2/bin/sinir.txt /ram/dolu',b'HATA /ram cerceve siniri\n')
        c.run('sil /ram/gecici/metin.txt')
        c.run('ls /ram/gecici')
        c.run('rmdir /ram/gecici')
        c.run('yaz /ram/oturum.txt ilk')
        c.shutdown()
    with boot(w,usb[0],nvme,sata) as (q,p,ser):
        c=BoruConsole(w,q,p,ser)
        c.run('ls /ram')
        c.run('cat /ram/oturum.txt',b'HATA bulunamadi\n')
        c.shutdown()
    print('RAM_VFS OK',flush=True)


def dosya_araclari(w):
    usb,nvme,sata=imajlar(w,{'ilk.txt': b'kucuk', 'siginmaz.txt': b'a'*33001}, yazilacak=('sata',))
    esp_ilk=hashlib.sha256(usb[0].read()).digest()
    diskler={p:sha(p) for p in (nvme.disk,sata.disk)}

    def disk_alan(veri):
        fat=Fat(usb[1].read())
        bos=sum((x[0]&0x0fffffff)==0 for x in struct.iter_unpack('<I',fat.fat[8:4*(fat.count+2)]))
        assert veri==f'DF /diskler/usb0p2 {fat.count} {fat.count-bos} {bos} {fat.spc*512}\n'.encode(), veri

    def agac_alan(veri):
        fat=Fat(usb[1].read())
        def gez(k):
            ayrili=len(fat.chain(k))
            for ad,(c,_,dizin) in fat.directory(k).items():
                if ad not in ('.','..'):
                    ayrili+=gez(c) if dizin else len(fat.chain(c)) if c else 0
            return ayrili
        k,_,_=fat.directory(fat.root)['kalici']
        assert veri==f'{gez(k)}\t/ev/kalici\n'.encode(), veri

    with boot(w,usb[0],nvme,sata,klavye='ps2') as (q,p,ser):
        c=BoruConsole(w,q,p,ser)
        c.run('mkdir /ev/agac')
        c.run('mkdir /ev/agac/alt')
        c.run('yaz /ev/agac/alt/çığ.txt içerik')
        c.run('yaz /ev/agac/ad.bin başka')
        c.run('find /ev/agac -name *.txt','/ev/agac/alt/çığ.txt\n'.encode())
        c.run('find /ev/agac -name ?ığ.txt','/ev/agac/alt/çığ.txt\n'.encode())
        c.run('find /ev/agac -name z*')
        c.run('cp -r /ev/agac /ev/kalici')
        c.run('cp -r /ev/agac /ev/agac/alt',b'HATA kaynak kendi altina kopyalanamaz\n')
        c.run('cp -r /ev/agac /diskler/usb0p1/zarar',b'HATA ESP salt okunur\n')
        c.run('du /ev/kalici',agac_alan)
        c.run('df /ev/kalici',disk_alan)
        c.shutdown()

    fat=Fat(usb[1].read())
    assert fat.get('/kalici/alt/çığ.txt')=='içerik'.encode()
    assert fat.get('/kalici/ad.bin')=='başka'.encode()
    sayilar=[]

    def ram_alan(veri):
        kayit=re.fullmatch(rb'DF /ram (\d+) (\d+) (\d+) 4096\n',veri)
        assert kayit, veri
        toplam,dolu,bos=map(int,kayit.groups())
        assert toplam==dolu+bos
        sayilar.append((toplam,dolu,bos))

    with boot(w,usb[0],nvme,sata,klavye='ps2') as (q,p,ser):
        c=BoruConsole(w,q,p,ser)
        c.run('df /ram',ram_alan)
        c.run('cp -r /ev/agac /ram')
        c.run('du /ram/agac',b'8192\t/ram/agac\n')
        c.run('df /ram',ram_alan)
        c.run('rm -r /ram',b'HATA kok silinemez\n')
        c.run('du /ram/agac',b'8192\t/ram/agac\n')
        c.run('rm -r /ram/agac')
        c.run('ls /ram')
        c.run('cp -r /ev/bin /ram/dolu',b'HATA /ram cerceve siniri\n')
        c.run('ls /ram')
        c.run('df /ram',ram_alan)
        c.run('rm -r /',b'HATA kok silinemez\n')
        c.run('rm -r /ev/..',b'HATA kok silinemez\n')
        c.run('rm -r /diskler/usb0p1/EFI',b'HATA ESP salt okunur\n')
        c.run('bagla --yazilabilir nvme0p1',
              b'BOLUM RET nvme0 lba=2054 adet=1\nHATA ic disk salt okunur\n')
        c.run('rm -r /diskler/nvme0p1/notlar',b'HATA bolum salt okunur\n')
        c.run('rm -r /diskler/sata0p1/notlar',b'HATA rm -r yalniz acilis verisi ve /ram\n')
        c.run('cd /ev/agac/alt')
        c.run('rm -r /ev/agac',b'HATA gecerli dizin\n')
        c.run('cd /ev')
        c.run('rm -r /ev/agac')
        c.run('ls /ev/agac',b'HATA bulunamadi\n')
        c.shutdown()
    ilk,dolu,son=sayilar
    assert ilk==son and dolu==(ilk[0],ilk[1]+2,ilk[2]-2), sayilar
    fsck(w,usb[1],'dosya-araclari')
    fat=Fat(usb[1].read())
    fat.verify_info()
    assert 'agac' not in fat.directory(fat.root)
    assert fat.get('/kalici/alt/çığ.txt')=='içerik'.encode()
    assert hashlib.sha256(usb[0].read()).digest()==esp_ilk
    assert all(sha(p)==ozet for p,ozet in diskler.items())
    print('DOSYA_ARACLARI OK find/cp/rm/df/du, FAT zinciri ve dış disk SHA-256',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin',type=Path)
    p.add_argument('--tur',choices=('mbr','gpt','gecici','arac','lfn'))
    p.add_argument('--kisa',action='store_true')
    a=p.parse_args()
    for tur in ([a.tur] if a.tur else ('gpt','mbr','gecici','arac','lfn')):
        if tur=='gecici': gecici(a.dizin.resolve(),a.kisa)
        elif tur=='arac': dosya_araclari(a.dizin.resolve())
        elif tur=='lfn': lfn_kos(a.dizin.resolve())
        else: ramdisk(a.dizin.resolve(),tur)
