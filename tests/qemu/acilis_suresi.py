"""OVMF seri devir işaretini gerçek kabuk istemi ve konuk TSC ölçümüyle eşler."""
from contextlib import contextmanager
from acilis_karar import cekisme_olc, karar
from bekle import bekle, seri_oku
from cpu_cekisme import yuk_taramasi
from sure_takimi import kaydet
from hizlandirici import esik
import argparse
import os
import re
import sys
import time
from statistics import median
from pathlib import Path

from dalga12_kahin import Console, boot
from surec_imaj import imajlar

KOK = Path(__file__).resolve().parents[2]
sys.path.append(str(KOK / "tools/kapi"))
from kilitli import kilit_al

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
                         sure=20,aralik=.002,surec=p,ilerleme=lambda v: len(v[0]))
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


def olcum_cpulari(izin, kok=Path('/sys/devices/system/cpu')):
    """Heterojen konakta iki derleyiciyi aynı kapasite sınıfında ölç."""
    try:
        kapasiteler = {i: int((kok / f'cpu{i}/cpu_capacity').read_text(encoding='ascii'))
                       for i in izin}
    except (OSError, ValueError):
        return izin
    if not kapasiteler or min(kapasiteler.values()) <= 0:
        return izin
    # Aynı sınıftaki çekirdeklerde de küçük kalibrasyon farkları olabilir.
    en_yuksek = max(kapasiteler.values())
    return {i for i, k in kapasiteler.items() if 10*k >= 9*en_yuksek}


@contextmanager
def olcum_yerlesimi():
    if not all(hasattr(os, ad) for ad in ('sched_getaffinity', 'sched_setaffinity')):
        yield
        return
    izin = os.sched_getaffinity(0)
    secim = olcum_cpulari(izin)
    if secim == izin:
        yield
        return
    print('ACILIS_CPU', sorted(secim), flush=True)
    os.sched_setaffinity(0, secim)
    try:
        yield
    finally:
        os.sched_setaffinity(0, izin)


def tur(w,tekrar,esik):
    # C ve self ayrı imajlar üretse de aynı konağın duvar saatini ölçüyor.
    # Yalnız örnekleri sırala. Sessizlik beklerken diğer turu engelleme.
    with kilit_al(KOK / 'build/kilitler/acilis.lock'), olcum_yerlesimi():
        host,konuk,cekisme=zip(*(olc(w) for _ in range(tekrar)))
    print(f'ACILIS_MEDYAN host={median(host):.1f} konuk={median(konuk):.1f} esik={esik:.1f} '
          f'cekisme={max(cekisme)}',flush=True)
    return median(host),median(konuk),max(cekisme)


def olcumlu_karar(olc, sinir, **secenekler):
    """D-794 kararını değiştirmeden her derleyicinin yeniden ölçümünü say."""
    adet = 0
    def say():
        nonlocal adet
        if adet >= 2:
            raise AssertionError("İkinci yeniden ölçüm yasak")
        adet += 1
        return olc()

    try:
        assert karar(say, sinir, **secenekler), 'açılış süresi eşiği aşıldı'
    finally:
        tekrar_yaz(max(0, adet - 1))


def tekrar_yaz(tekrar):
    derleyici = Path(os.environ.get("SUREC_KAHIN_DERLEYICI", "tek")).stem
    print(f"ACILIS_YENIDEN {derleyici} {tekrar}/1", flush=True)
    if dizin := os.environ.get("KEMGU_ACILIS_RAPORU"):
        (Path(dizin) / f"{derleyici}.txt").write_text(str(tekrar), encoding="ascii")


def acilis_olc(olc, sinir):
    # Beş açılışın tüm işlevsel denetimleri tur içinde, karardan önce yapılır.
    host, konuk, cekisme = olc()
    neden = f'çekişme={cekisme}' if cekisme else ''
    if cekisme:
        tekrar_yaz(0)
    else:
        olcumlu_karar(lambda: (host, konuk, cekisme), sinir)
    kaydet('calistir_bm_x86_acilis_suresi', neden,
           f'host={host:.1f} konuk={konuk:.1f} ms')


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin',type=Path)
    p.add_argument('--tekrar',type=int,default=5)
    # Dalga 24: PIT kanalları aynı aralıkta ölçülür. USB port gözlemi ve
    # APIC kalibrasyon örnekleri korunur. Her iki medyan 650 ms altında olmalı.
    p.add_argument('--esik',type=float,default=os.environ.get('KEMGU_ACILIS_ESIK','650'))
    a=p.parse_args()
    assert a.tekrar > 0 and a.esik > 0
    w=a.dizin.resolve()
    hiz, sinir = esik('x86_64', a.esik)
    print(f'ACILIS_ESIK hizlandirici={hiz} ms={sinir:g}', flush=True)
    if yuk_taramasi():
        tur(w, a.tekrar, sinir)
    else:
        acilis_olc(lambda: tur(w, a.tekrar, sinir), sinir)
