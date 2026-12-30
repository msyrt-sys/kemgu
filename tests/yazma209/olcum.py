"""Dalga 186 zaman penceresi ve QMP, PC için Dalga 115 komut sayacı."""
import argparse
from collections import Counter
from pathlib import Path
from denetle import denetle
import os
import re
import shutil
from tempfile import TemporaryDirectory
from arm_ramfb_kahin import kabuk_ac
from dalga12_kahin import boot, Console
from dalga12_imaj import gpt, ESP, DATA, KEMGU
from olc import parca
from seri_akis import SeriAkis
from surec_elf import derle
from surec_imaj import dosyali_fat, imajlar
from yas115 import Sayac

D = Path(__file__).parent
BOY = 96*1024**2//512
IS = dict(ekle=16, rastgele=32, tasi=1, dizin=16, kucuk=1000, sil=1000, akis=256)


def dizin_isleri(isler):
    secilen = dict(isler, liste=1000, ac=1, yok=1)
    del secilen['akis']
    return secilen


def hazirla(w, arm):
    saat = (parca('runtime/kullanici/arm64/parcalar/masaustu.kem', 'masa_profil_saat')
            + parca('runtime/mimari/arm64/kem_gic_hw.kem', 'kz_cntfrq')) if arm else (
            'işlev masa_profil_saat() -> tam64 { ver 0; }\nişlev kz_cntfrq() -> tam64 { ver 1; }\n')
    s = (D/'yuk.kem.in').read_text(encoding='utf-8')
    (w/'y.kem').write_text(saat+s, encoding='utf-8', newline='')
    derle('build/codegen', w/'y.kem', w/'y.elf', arm=arm)
    return {'y.elf': (w/'y.elf').read_bytes()}


def say(q, aygit):
    s, = [d['stats'] for d in q.call('query-blockstats') if d.get('device') == aygit]
    return Counter(okuma=s['rd_operations'], yazma=s['wr_operations'],
                   sektor=s['wr_bytes']//512, bosalt=s['flush_operations'])


def disk(w, elf, liste=False):
    ek = {"L": {str(i): b"" for i in range(1000)}} if liste else {}
    dosyali_fat(w/'v', {'bin':elf, '':{'A':b''}, **{f'D{i}':{} for i in range(4)}, **ek}, sektor=BOY)
    dosyali_fat(w/'e', {})
    return gpt(w/'d.img', [(w/'e', 0, ESP), (w/'v', 0, DATA)], bolum_boylari={DATA:BOY})[1]


def arm(w, imaj, isler):
    iz = None
    if 'liste' in isler:
        from olc212 import DizinSayac
        iz = DizinSayac(w, imaj.with_suffix('.elf'))
    os.environ['KEMGU_ARM_HIZ'] = 'tcg' if iz else 'kvm'
    v = disk(w, hazirla(w, True), bool(iz))
    with kabuk_ac(w/'q', imaj, disk=v.disk, ek=('-no-reboot', *(iz.ek if iz else []))) as (c,q,_):
        assert q.call('query-kvm')['enabled'] == (iz is None)
        for ad,n in isler.items():
            ilk = say(q,'d0')
            if iz:
                ilk_bayt, bas = iz.bayt(), iz.oku()
            b = c.komut(f'baslat y {ad} /ev {n}', sure=900)
            fark = say(q,'d0')-ilk
            if iz:
                komut = iz.fark(bas)
            assert c.komut('sonuc')==b'0\n', (ad,b,(w/'q/seri').read_bytes()[-300:])
            if iz:
                iz.bildir(ad,n,komut,fark,ilk_bayt)
                continue
            t,hz = map(int,b.split())
            print(ad,n,round(t*1e9/hz),dict(fark),flush=True)
    return v


def pc(w, imaj, isler):
    shutil.copytree(imaj/'esp', w/'esp')
    shutil.copy(imaj/'k.elf',w)
    elf = hazirla(w,False)
    usb,nvme,_ = imajlar(w,elf)
    disk(w,elf,'liste' in isler)
    v, = gpt(w/'s.img', [(w/'v',0,KEMGU)], kemgu_sektor=BOY)
    sayac = Sayac
    if 'liste' in isler:
        from olc212 import DizinSayac
        sayac = DizinSayac
    iz = sayac(w,w/'k.elf')
    with boot(w,usb[0],nvme,v,smp=1,klavye='ps2',seri_stdio=True,
              ag_aygitlari=('-nic','none'),qemu_ek=iz.ek) as (q,p,seri), seri.open('rb') as f:
        c = Console(w,q,p,seri)
        f.seek(0,2)
        uart = SeriAkis(p,f)
        for ad,n in [('bagla',0),*isler.items()]:
            cmd = f'calistir /diskler/usb0p2/bin/y.elf {ad} /diskler/sata0p1 {n}' if n else 'bagla --yazilabilir sata0p1'
            for i,b in enumerate(cmd.encode(),1):
                uart.gonder(bytes([b]))
                uart.bekle(b'> '+cmd[:i].encode(),5)
            ilk = say(q,'dsata')
            if 'liste' in isler:
                ilk_bayt = iz.bayt()
            bas = iz.oku()
            uart.gonder(b'\r')
            b = uart.bekle(b'KABUK_HAZIR\n',900)
            komut = iz.fark(bas)
            if n:
                assert re.fullmatch(rb'\n\[y.elf pid=\d+ cikis=0\]\nKABUK_HAZIR\n',b), (ad,b)
                if 'liste' in isler:
                    iz.bildir(ad,n,komut,say(q,'dsata')-ilk,ilk_bayt)
                    continue
                print(ad,n,sum(komut.values()),dict(say(q,'dsata')-ilk),Counter(komut).most_common(3),flush=True)
            else:
                assert b==b'\nKABUK_HAZIR\n',b
        c.expected = c.output()
        c.shutdown()
    return v


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    a = argparse.ArgumentParser()
    a.add_argument('tur',choices=['arm','pc'])
    a.add_argument('imaj',type=Path)
    a.add_argument('--kisa',action='store_true')
    a.add_argument('--dizin212',action='store_true')
    args = a.parse_args()
    with TemporaryDirectory(dir='build',prefix='y209-') as td:
        isler = dict(IS,kucuk=8,sil=8,akis=1) if args.kisa else IS
        if args.dizin212:
            isler = dizin_isleri(isler)
        v = (arm if args.tur=='arm' else pc)(Path(td).resolve(),args.imaj,isler)
        denetle(v, dict(akis=0, **isler) if args.dizin212 else isler)
