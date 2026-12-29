"""Dolu FAT32, süreçler arası değişiklik, kapatmadan kesinti ve yeni ortam."""
from pathlib import Path
import re
import struct
import sys
from tempfile import TemporaryDirectory

from arm_ramfb_kahin import kabuk_ac
from bekle import bekle
from dalga12_imaj import DATA, KEMGU, gpt
from dalga12_kahin import boot, Console
from imaj197 import bagla
from kabuk100 import seri_komut
from ortak import anlik, hazirla, veriler
from kapali import simge
from smp_kahin import bellek, sayac
from seri_akis import SeriAkis
from surec_imaj import dosyali_fat, imajlar
from surec_elf import derle


def ikili(w, arm):
    # Ebeveynin aynı açık tanıtıcısı çocuk sürecin yazısını görmeli.
    hazirla(w,arm)
    dizin = '/ev' if arm else '/diskler/nvme0p2'
    kok = '/ev' if arm else '/diskler/usb0p1'
    s = (w/'d.kem').read_text(encoding='utf-8')
    i = s.index('    eğer kag_esit(ad,"degistir")')
    j = s.index('    eğer kag_esit(ad,"dogrula")',i)
    ana = s[:i]+'''    eğer kag_esit(ad,"cikarildi") {
        değişken f: tam64=sis_ac(yaz,0);
        eğer f>=3 { ver 55; }
        ver 0;
    }
    eğer kag_esit(ad,"takildi") {
        eğer değil tek193(p,yaz,67) { ver 56; }
        ver 0;
    }
    eğer kag_esit(ad,"degistir") {
        değişken f: tam64=sis_ac(yaz,0);
        eğer f<3 veya sis_oku(f,p,1)!=1 veya sis_bayt_al(p)!=65 { ver 51; }
        değişken id: tam64=sis_baslat("DIZIN/bin/y.elf",0);
        eğer id<1 veya sis_bekle(id,p)!=0 veya sis_alan(p,0)!=0 veya sis_alan(p,1)!=0 { ver 52; }
        eğer sis_konumla(f,0,0)!=0 veya sis_oku(f,p,1)!=1 veya sis_bayt_al(p)!=66 { ver 53; }
        ver sis_kapat(f);
    }
'''.replace('DIZIN',dizin)+s[j:]
    cocuk = '''işlev kullanici_main(argc: tam64,argv: tam64) -> tam64 {
        değişken p: tam64=kag_ayir(4096);
        değişken f: tam64=sis_ac("KOK/veri/yaz",1);
        sis_bayt_koy(p,66);
        eğer f<3 veya sis_yaz(f,p,1)!=1 { ver 54; }
        ver sis_kapat(f);
    }
'''.replace('KOK',kok)
    elf = {}
    for ad, kaynak in [('d',ana),('y',cocuk)]:
        yol = w/(ad+'.kem')
        yol.write_text(kaynak,encoding='utf-8',newline='')
        hedef = w/(ad+'.elf')
        derle('build/codegen',yol,hedef,arm=arm)
        elf[hedef.name]=hedef.read_bytes()
    return elf


def doldur(w, veri):
    fat = w/'dolu.fat'
    dosyali_fat(fat, veri)
    with fat.open('rb') as f:
        f.seek(512+488)
        bos, = struct.unpack('<I',f.read(4))
    dosyali_fat(fat, {**veri, '':{'dolu.bin':bytes(512*bos)}})
    with fat.open('rb') as f:
        bas = f.read(1024)
        assert struct.unpack_from('<I',bas,512+488)[0]==0
        ayr, = struct.unpack_from('<H',bas,14)
        n, = struct.unpack_from('<I',bas,36)
        f.seek(512*ayr)
        tablo = f.read(512*n)
        assert tablo==f.read(512*n)
        adet = fat.stat().st_size//512-ayr-2*n
        assert min(struct.unpack_from(f'<{adet}I',tablo,8))>0
    return fat


def arm(w):
    imaj = Path('build/kem_os.img')
    veri = {'bin':ikili(w, True), **veriler()}
    fat = doldur(w, veri)
    disk = w/'dolu.img'
    gpt(disk,[(fat,0,DATA)])
    with kabuk_ac(w/'dolu', imaj, disk=disk) as (c,q,_):
        c.komut('baslat d dolu /ev',b'',sure=60)
        c.komut('sonuc',b'0\n')
        h = sayac(q,w,simge(imaj,'afd_onbellek'))
        adlar, _ = anlik(lambda a,n: bellek(q,w,a,n),h)
        assert '/veri/k' not in adlar and '/veri/yaz' in adlar, adlar
        print('ARM dolu OK',flush=True)
    with kabuk_ac(w/'ilk', imaj, dosyalar=veri) as (c,q,_):
        for ad in ('hazir','degistir'):
            c.komut('baslat d '+ad+' /ev',b'')
            c.komut('sonuc',b'0\n')
        q.call('quit')
    with kabuk_ac(w/'tekrar', imaj, disk=w/'ilk/disk.img') as (c,q,_):
        c.komut('baslat d dogrula /ev',b'')
        c.komut('sonuc',b'0\n')
        print('ARM kesinti ve yeniden bağlama OK',flush=True)


def pc(w):
    elf = ikili(w, False)
    usb, nvme, sata = imajlar(w,elf,ek_dizinler=veriler())
    fat = doldur(w,veriler())
    sata, = gpt(w/'dolu.img',[(fat,0,KEMGU)])
    yeni = w/'yeni.fat'
    dosyali_fat(yeni,{'veri':{'yaz':b'C'}})
    ortam = w/'yeni.img'
    gpt(ortam,[(yeni,0,DATA)])
    for tur in (0,1):
        with boot(w,usb[0],nvme,sata,smp=1,klavye='ps2',seri_stdio=True,hub_derinligi=1,acilis='nvme',
                  ag_aygitlari=('-nic','none')) as (q,p,seri), seri.open('rb') as f:
            c = Console(w,q,p,seri,disk='NVMe')
            f.seek(0,2)
            uart = SeriAkis(p,f)
            def komut(s):
                b = seri_komut(uart,s)
                assert b.startswith(b'\n') and b.endswith(b'KABUK_HAZIR\n'), b
                return b[1:-len(b'KABUK_HAZIR\n')]
            def kos(ad,disk='usb0p1'):
                b = komut('calistir /diskler/nvme0p2/bin/d.elf '+ad+' /diskler/'+disk)
                assert re.fullmatch(rb'\[d.elf pid=\d+ cikis=0\]\n',b), (ad,b)
                print('PC',ad,'OK',flush=True)
            if not tur:
                assert not komut('bagla --yazilabilir sata0p1')
                kos('dolu','sata0p1')
                h = int.from_bytes(c.mem(c.symbols['xfd_havuz'],8),'little')
                adlar, _ = anlik(c.mem,h)
                assert '/veri/k' not in adlar and '/veri/yaz' in adlar, adlar
                assert not komut('bagla --yazilabilir usb0p1')
                kos('hazir')
                kos('degistir')
                # Konuğa kapanış, ayırma veya ek eşitleme yaptırma.
                q.call('quit')
                continue
            kos('dogrula')
            q.call('device_del',{'id':'bellek'})
            kos('cikarildi')
            assert b'usb bellek cikarildi' in komut('cat /diskler/usb0p1/veri/yaz')
            q.call('blockdev-add',{'node-name':'yenidepo','driver':'raw',
                                  'file':{'driver':'file','filename':str(ortam)}})
            q.call('device_add',{'driver':'usb-storage','id':'ikinci','bus':'x.0',
                                 'port':'1.2','drive':'yenidepo'})
            bekle('yeni USB',lambda:komut('cat /diskler/usb1p1/veri/yaz'),
                  lambda b:b==b'C\n',sure=15,surec=p)
            kos('takildi','usb1p1')
            print('PC yeni ortam OK')
            q.call('quit')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build',prefix='kenar197-') as td:
        w = Path(td).resolve()
        if 'arm' in sys.argv:
            arm(w)
        else:
            bagla(w)
            pc(w)
