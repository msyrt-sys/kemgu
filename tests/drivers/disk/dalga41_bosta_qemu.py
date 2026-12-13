"""Kurulu konukta gerçek zamanlı boşta ve aralıklı masaüstü koşumu."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import re
import struct
import tempfile
import time

from dalga41_uzun_qemu import SeriKabuk, cekirdek_derle, kurulum_yap, olc
from dalga41_kur_qemu import acilis_konsolu, masa_fikstur
from dalga12_fat import Fat
from dalga12_kahin import boot, fsck
from dalga33_pencere_kahin import cubuk, ekran
from bekle import qmp_baglan
from guckes_kahin import durum
from program15_kahin import rtc_yolu


ALTI_SAAT=6*60*60


def disk_yuzdesi(veri):
    fat=Fat(veri.read())
    fat.verify_info()
    bos=struct.unpack_from('<I',fat.data,fat.info*512+488)[0]
    return (fat.count-bos)*100//fat.count


def masa_kullan(c,kabuk,veri):
    disk=disk_yuzdesi(veri)
    with ThreadPoolExecutor(max_workers=1) as havuz:
        sonuc=havuz.submit(kabuk.komut,'baslat /ev/masaustu.elf',30)
        try:
            ekran(c,((1,64,64),(2,192,128)),2,(0,0),'boşta koşum masaüstü')
            toplam=struct.unpack('<I',c.mem(c.sayi('uefi_surec_ayirici')+24,4))[0]
            bellek=(toplam-c.bos_cerceve())*100//toplam
            saat=cubuk(c,rtc_yolu(c.q),(1,2),2,durum=2,olcum=(disk,bellek))
        finally:
            c.vurus('esc')
        cikti=sonuc.result()
    assert re.search(rb'\[masaustu\.elf pid=\d+ cikis=0\]',cikti),cikti[-1000:]
    return saat


def kullanim(kabuk,sira):
    tanik=f'dalga41-bosta-{sira}'
    if sira:
        kabuk.komut('sil /ev/bosta.txt')
    kabuk.komut(f'yaz /ev/bosta.txt {tanik}')
    assert tanik.encode() in kabuk.komut('cat /ev/bosta.txt').splitlines()
    kabuk.komut('sync')
    assert re.search(rb'\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}',kabuk.komut('tarih'))
    return tanik.encode()


def izle(c,veri,kabuk,kayit,a):
    tanik=kullanim(kabuk,0)
    masa_kullan(c,kabuk,veri)
    bas=time.monotonic()
    onceki_tik=c.sayi('kap_lapic_tik')+c.sayi('kap_pit_tik')
    olc(c,kayit,'bosta',0,bas)
    print(f'DALGA41 BOSTA BASLA {a.derleyici} {datetime.now(timezone.utc).isoformat()} hedef={a.sure}',flush=True)
    if a.duraklat:
        c.q.call('stop')
    masa_no=0
    kullanim_no=0
    for sn in range(a.ornek_aralik,a.sure+1,a.ornek_aralik):
        hedef=bas+sn
        while time.monotonic()<hedef:
            assert c.p.poll() is None,c.p.returncode
            time.sleep(min(5,max(0,hedef-time.monotonic())))
        durum_qmp=c.q.call('query-status')
        assert durum_qmp['running'],durum_qmp
        tik=c.sayi('kap_lapic_tik')+c.sayi('kap_pit_tik')
        assert tik>onceki_tik,(tik,onceki_tik,sn)
        onceki_tik=tik
        assert c.ser.read_bytes().count(b'KEMGU-OS kabuk v0\n')==1
        if sn%a.kullanim_aralik==0:
            kullanim_no+=1
            tanik=kullanim(kabuk,kullanim_no)
        if sn%a.masa_aralik==0:
            masa_no+=1
            saat=masa_kullan(c,kabuk,veri)
            print(f'DALGA41 BOSTA MASA {a.derleyici} sn={sn} saat={saat}',flush=True)
        satir=olc(c,kayit,'bosta',sn,bas)
        if sn%a.kullanim_aralik==0 or sn==a.sure:
            print(f'DALGA41 BOSTA {a.derleyici} sn={sn} heap={satir["heap"]} cerceve={satir["bos_cerceve"]}',flush=True)
    sure=time.monotonic()-bas
    assert sure>=a.sure and kullanim_no==a.sure//a.kullanim_aralik and masa_no==a.sure//a.masa_aralik
    print(f'DALGA41 BOSTA SURE {a.derleyici} {sure:.3f} sn kullanim={kullanim_no} masa={masa_no}',flush=True)
    return tanik


def kos(w,a,kayit):
    cekirdek_derle(w,a.derleyici)
    nvme,sata,veri=kurulum_yap(w)
    masa_fikstur(w,veri,a.derleyici,Path('test/kullanici/masaustu.kem'),b'klavye=tr-q\n')
    with boot(w,nvme,nvme,sata,acilis='nvme',xhci=False,klavye='ps2',ag_aygitlari=('-nic','none'),seri_baglanti=True) as (q,p,ser):
        with qmp_baglan(w/'dalga12-uart.sock',p,okuma_suresi=70) as bag:
            kabuk=SeriKabuk(bag)
            c=acilis_konsolu(w,q,p,ser)
            tanik=izle(c,veri,kabuk,kayit,a)
            bag.sendall(b'kapat\r')
            assert p.wait(timeout=20)==0 and b'KABUK HATA ACPI S5' not in ser.read_bytes()
    assert durum(veri)==(0,True,0),durum(veri)
    fat=Fat(veri.read())
    dosya=next(x for x in fat.directory(fat.root) if x.casefold()=='bosta.txt')
    assert fat.get('/'+dosya)==tanik
    fat.verify_info()
    fsck(w,veri,'dalga41-bosta')
    print(f'DALGA41 BOSTA OK {a.derleyici}',flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('derleyici')
    p.add_argument('kayit',type=Path)
    p.add_argument('--sure',type=int,default=ALTI_SAAT)
    p.add_argument('--ornek-aralik',type=int,default=60)
    p.add_argument('--kullanim-aralik',type=int,default=600)
    p.add_argument('--masa-aralik',type=int,default=1800)
    p.add_argument('--duraklat',action='store_true')
    a=p.parse_args()
    if min(a.sure,a.ornek_aralik,a.kullanim_aralik,a.masa_aralik)<1 or any(
        v%a.ornek_aralik for v in (a.sure,a.kullanim_aralik,a.masa_aralik)
    ):
        p.error('süre ve kullanım aralıkları pozitif örnek aralığının katı olmalıdır')
    a.kayit.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='d41b-',dir='build') as gecici,a.kayit.open('w',encoding='utf-8') as kayit:
        kos(Path(gecici).resolve(),a,kayit)


if __name__=='__main__':
    main()
