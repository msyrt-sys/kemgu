"""OVMF seri devir işaretini gerçek kabuk istemi ve konuk TSC ölçümüyle eşler."""
from acilis_karar import cekisme_olc, karar
from bekle import bekle, seri_oku
import argparse
import os
import re
import time
from statistics import median
from pathlib import Path

from dalga12_kahin import Console, boot
from surec_imaj import imajlar

ASAMALAR = ['devir','bellek','acpi','pci','usb','diskler','kabuk']


def olc(w):
    # [D-794] Çekişme örneği kendi QEMU'muz kapalıyken alınır (açılıştan önce ve sonra).
    cekisme=cekisme_olc()
    usb,nvme,sata=imajlar(w,{})
    with boot(w,usb[0],nvme,sata) as (q,p,s):
        ilk=None
        def ornek():
            nonlocal ilk
            ham=seri_oku(s)
            simdi=time.monotonic_ns()
            if ilk is None and b'KEMGU EFI DEVIR' in ham: ilk=simdi
            return ham,simdi
        ham,simdi=bekle('EFI devir ve KABUK_HAZIR',ornek,lambda o:b'KABUK_HAZIR\n' in o[0],
                         sure=20,aralik=.002,surec=p)
        assert ilk is not None and ham.count(b'KABUK_HAZIR\n') == 1
        host=(simdi-ilk)/1e6
        damgalar=[(ad.decode(),int(t)) for ad,t in re.findall(rb'^ACILIS_TSC (\w+) (\d+)$',ham,re.M)]
        assert [ad for ad,_ in damgalar] == ASAMALAR,damgalar
        degerler=[v for _,v in damgalar]
        assert degerler[0] == 0 and all(a<b for a,b in zip(degerler,degerler[1:]))
        hiz=int(re.search(rb'^ACILIS_CEVRIM_MS (\d+)$',ham,re.M)[1])
        assert hiz > 0
        guest=degerler[-1]/hiz
        print('ACILIS_MS', ' '.join(f'{ad}={v/hiz:.1f}' for ad,v in damgalar),f'host={host:.1f}',flush=True)
        c=Console(w,q,p,s)
        c.shutdown()
    return host,guest,max(cekisme,cekisme_olc())


def tur(w,tekrar,esik):
    host,konuk,cekisme=zip(*(olc(w) for _ in range(tekrar)))
    print(f'ACILIS_MEDYAN host={median(host):.1f} konuk={median(konuk):.1f} esik={esik:.1f} '
          f'cekisme={max(cekisme)}',flush=True)
    return median(host),median(konuk),max(cekisme)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin',type=Path)
    p.add_argument('--tekrar',type=int,default=5)
    # [D-908] G44: eşik 650 → 900 ms. Özgün gerekçe (codex15): "normal dağılımın üstünde, eklenen 1,5 sn'lik
    # gecikmenin altında"; o gün medyan ~267 ms idi. Sonradan iki KASITLI donanım beklemesi eklendi (ölçüldü,
    # ACILIS_ARA ara damgalarıyla): APIC/TSC kalibrasyonu ~150 ms (PIT 10 tik = 100 ms penceresi + kanal-2
    # ölçümleri, kem_apic_hw) ve xHCI port gözlem penceresi ≥150 ms (USB debounce, usb_port_yoklama_sur).
    # Bugün sessizde C ~541/476, self ~641-649/555 ms (host/konuk) → 650 eşiği %0,5-1 pay bırakıyordu.
    # 900 aynı anlamı korur: 1,5 sn'lik yapay gerileme (usb gözlemi 150 → 1650 ms) 2051,8 ms ile kırmızı.
    p.add_argument('--esik',type=float,default=os.environ.get('KEMGU_ACILIS_ESIK','900'))
    a=p.parse_args()
    assert a.tekrar > 0 and a.esik > 0
    w=a.dizin.resolve()
    assert karar(lambda: tur(w,a.tekrar,a.esik),a.esik),'açılış süresi eşiği aşıldı'
