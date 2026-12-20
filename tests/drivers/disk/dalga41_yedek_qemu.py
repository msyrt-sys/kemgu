"""Kurulu sistemin USB ZIP yedeğini konak okuyucusu ve yeniden açılışla denetle."""

import argparse
from io import BytesIO
import os
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile

from dalga41_kur_qemu import HEDEF_SEKTOR, acilis_konsolu, bolumler, imaj, komut, ozet, tr_ayar_komutu
from dalga12_fat import Fat
from dalga12_imaj import DATA, gpt
from dalga12_kahin import boot, fsck
from surec_imaj import dosyali_fat, usb_hazirla


YEDEK='yedekle /diskler/usb0p1/yedek.zip'
GERI='geri_yukle /diskler/usb0p1/yedek.zip'
AYAR=('ayarlar','sistem.cfg')
TANIK=b'dalga41-yedek-baytlari'
KAPALI_AG=dict(klavye='ps2',ag_aygitlari=('-nic','none'))


def fat_oku(parti,yol):
    fat=Fat(parti.read())
    adlar=[]
    k=fat.root
    for ad in yol:
        bulunan=next(aday for aday in fat.directory(k) if aday.casefold()==ad.casefold())
        adlar.append(bulunan)
        sonuc=fat.get('/'+'/'.join(adlar))
        if isinstance(sonuc,bytes):
            return sonuc
        # Alt dizin anahtarlarını doğrudan FAT okuyucusundan al.
        k=fat.directory(k)[bulunan][0]
    raise AssertionError(yol)


def kur(w,usb,nvme,sata):
    with boot(w,usb,nvme,sata,**KAPALI_AG) as (q,p,ser):
        c=acilis_konsolu(w,q,p,ser)
        sonuc=komut(c,'kur nvme0 --evet')
        assert b'KUR TAMAM' in sonuc,sonuc
    return bolumler(nvme.disk)[3]


def kos(w,derleyici,kaynak):
    subprocess.run(['bash','test/bm_x86_uefi_harness.sh'],check=True,env={
        **os.environ,'UEFI_DERLEYICI':derleyici,'UEFI_CALISMA_DIZINI':str(w),
        'UEFI_YALNIZ_DERLE':'1','UEFI_KAYNAK':kaynak})
    usb,_=usb_hazirla(w,{})
    kaynak_disk=imaj(w,'kaynak.img',HEDEF_SEKTOR)
    hedef_disk=imaj(w,'hedef.img',HEDEF_SEKTOR)
    sata=imaj(w,'sata.img',32*2048)
    veri=kur(w,usb,kaynak_disk,sata)
    hedef_veri=kur(w,usb,hedef_disk,sata)
    bozuk=BytesIO()
    with ZipFile(bozuk,'w') as f:
        f.writestr('ev/',b'')
        f.writestr('ayarlar/',b'')
        f.writestr('bilinmeyen/dosya',b'ret')
    dosya=w/'yedek.fat'
    dosyali_fat(dosya,{'':{'bozuk.zip':bozuk.getvalue()}})
    aktarim,=gpt(w/'aktarim.img',[(dosya,0,DATA)])
    with boot(w,kaynak_disk,aktarim,sata,acilis='nvme',**KAPALI_AG) as (q,p,ser):
        c=acilis_konsolu(w,q,p,ser)
        for satir in ('mkdir /ev/belge','yaz /ev/belge/tanik.txt dalga41-yedek-baytlari','ayarlar yaz oturum=acik'):
            sonuc=(tr_ayar_komutu if '=' in satir else komut)(c,satir)
            assert b'HATA' not in sonuc,sonuc
        assert b'USB veri bolumu gerekli' in komut(c,'yedekle /ev/yedek.zip')
        sonuc=komut(c,'bagla --yazilabilir usb0p1')
        assert b'HATA' not in sonuc,sonuc
        sonuc=komut(c,YEDEK)
        assert b'YEDEK TAMAM' in sonuc,sonuc
        assert b'USB hedefi zaten var' in komut(c,YEDEK)
        c.expected=c.output()
        c.shutdown()
    ayar=fat_oku(veri,AYAR)
    assert b'oturum=acik' in ayar,ayar
    arsiv=fat_oku(aktarim,('yedek.zip',))
    with ZipFile(BytesIO(arsiv)) as f:
        assert f.testzip() is None
        adlar={ad.casefold():ad for ad in f.namelist()}
        assert f.read(adlar['ev/belge/tanik.txt'])==TANIK
        assert f.read(adlar['ayarlar/sistem.cfg'])==ayar
        assert not any(ad.startswith('ev/ayarlar/') for ad in adlar)
    ilk_usb=ozet(aktarim.disk)
    with boot(w,hedef_disk,aktarim,sata,acilis='nvme',**KAPALI_AG) as (q,p,ser):
        c=acilis_konsolu(w,q,p,ser)
        ilk=ozet(hedef_disk.disk)
        sonuc=komut(c,'geri_yukle /diskler/usb0p1/bozuk.zip')
        assert b'gecersiz arsiv koku' in sonuc and ozet(hedef_disk.disk)==ilk,sonuc
        sonuc=tr_ayar_komutu(c,'ayarlar yaz oturum=kapali')
        assert b'HATA' not in sonuc,sonuc
        komut(c,'sync')
        ilk=ozet(hedef_disk.disk)
        sonuc=komut(c,GERI)
        assert b'geri yukleme hedefi farkli' in sonuc and ozet(hedef_disk.disk)==ilk,sonuc
        assert b'HATA' not in komut(c,'sil /ayarlar/sistem.cfg')
        sonuc=komut(c,GERI)
        assert b'GERI YUKLE TAMAM' in sonuc,sonuc
        sonuc=komut(c,GERI)
        assert b'GERI YUKLE TAMAM' in sonuc,sonuc
        c.expected=c.output()
        c.shutdown()
    assert ozet(aktarim.disk)==ilk_usb
    assert fat_oku(hedef_veri,AYAR)==ayar
    assert fat_oku(hedef_veri,('belge','tanik.txt'))==TANIK
    with boot(w,hedef_disk,hedef_disk,sata,acilis='nvme',xhci=False,**KAPALI_AG) as (q,p,ser):
        c=acilis_konsolu(w,q,p,ser)
        assert b'oturum=acik' in komut(c,'ayarlar')
        assert TANIK+b'\n' in komut(c,'cat /ev/belge/tanik.txt')
    fsck(w,aktarim,'dalga41-yedek-usb')
    fsck(w,hedef_veri,'dalga41-yedek-veri')
    print(f'DALGA41 YEDEK OK {derleyici}',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('derleyici')
    parser.add_argument('kaynak',nargs='?',default='test/ornekler/kem_os_x86_kabuk.kem')
    args=parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='d41y-',dir='build') as work:
        kos(Path(work).resolve(),args.derleyici,args.kaynak)
