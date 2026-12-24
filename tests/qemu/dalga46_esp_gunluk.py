"""Açılış halkasını gerçek QEMU imajı, FAT okuyucusu ve hata enjeksiyonuyla ölç."""

from datetime import timezone
from hashlib import sha256
from pathlib import Path
import re
import shutil
import sys

from acilis_kaydi import icerik
from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, gpt
from dalga12_kahin import RTC, Console, boot, fsck
from fat_yazici import seyrek_yaz
from surec_imaj import imajlar
from tani_esp import tani_esp


def kayitlar(veri):
    sonuc=[]
    acilis=int(RTC.replace(tzinfo=timezone.utc).timestamp())
    while veri:
        baslik,veri=veri.split(b'\n',1)
        m=re.fullmatch(rb'KEMGU ([1-9][0-9]*) ([0-9]+) ([1-9][0-9]*)',baslik)
        assert m,baslik
        no,zaman,boy=(int(x) for x in m.groups())
        assert acilis<=zaman<acilis+60 and 1<=boy<=min(len(veri),9216)
        icerik_,veri=veri[:boy],veri[boy:]
        assert b'ACILIS_BOLUMU ' in icerik_ and b'LOG dusen_satir' in icerik_,icerik_
        sonuc.append(no)
    return sonuc


def dene(w,kip):
    usb,nvme,sata=imajlar(w,{})
    hata=None
    if kip!='isaretsiz':
        ham=w/'tani.fat'
        seyrek_yaz(ham,tani_esp(usb[0].read()))
        usb=gpt(w/'tani.img',[(ham,0,ESP),(usb[1].disk,usb[1].start,DATA)])
    if kip=='salt':
        kural=w/'esp-salt.blkdebug'
        # İlk ESP yazısı artık yedek BPB yerine günlük başlığına gider.
        # Veri bölümünün kapanış yazılarına hata enjekte etme.
        kural.write_text('[inject-error]\nevent = "none"\niotype = "write"\n'
                         f'sector = "{usb[0].start+8}"\nerrno = "30"\n',encoding='ascii')
        hata=('usb',kural)
    once=sha256(usb[0].read()).digest()
    for sira in range(1,7 if kip=='halka' else 2):
        with boot(w,usb[0],nvme,sata,disk_hatasi=hata,ag_aygitlari=('-nic','none')) as (q,p,ser):
            c=Console(w,q,p,ser)
            c.run('echo dalga46-acilis',b'dalga46-acilis\n')
            c.shutdown()
        ham=usb[0].read()
        fat=Fat(ham)
        if kip=='halka':
            esp_rapor = icerik(fat, 'efi/kemgu/donanim.txt')
            ev_rapor = icerik(Fat(usb[1].read()), 'donanim.txt')
            assert esp_rapor == ev_rapor
            for etiket in (b'BELLEK bolge sayfa', b'ACPI_TABLO ', b'PCI_AYGIT ', b'PCI_BAG '):
                assert etiket in esp_rapor, etiket
            no=kayitlar(icerik(fat,'efi/kemgu/gunluk.txt'))
            assert no==list(range(max(1,sira-3),sira+1)),no
            fat.verify_info()
            fsck(w,usb[0],f'esp-{sira}')
            print('DALGA46 ESP kayıtları',no,flush=True)
        else:
            assert sha256(ham).digest()==once,kip
            print(f'DALGA46 ESP {kip}: açılış, kabuk ve kapanış tamam',flush=True)


if __name__=='__main__':
    kok=Path(sys.argv[1]).resolve()
    for kip in ('halka','isaretsiz','salt'):
        w=kok/kip
        w.mkdir()
        for ad in ('esp','k.elf'):
            kay=kok/ad
            if kay.is_dir():
                shutil.copytree(kay,w/ad)
            else:
                shutil.copy2(kay,w/ad)
        dene(w,kip)
